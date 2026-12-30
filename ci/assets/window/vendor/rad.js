/* rad, QM's radial menu: its platform-free core, its session, and its own replay of
 * its vectors, cut whole from `index.html` of https://github.com/quaternionmedia/rad
 * at 1df42ef (Apache-2.0). Never edited here. `vectors.json` beside it is that commit's
 * `conformance/vectors.json`, and `ci/tests/test_window.py` replays it. */
'use strict';
const rad = (() => {
/* ============================================================
 * CORE — platform-free. geometry + state machine.
 * This block has no DOM references; the conformance runner
 * exercises exactly these functions. (Seam per the contract.)
 * ============================================================ */
const GEOM = { startDeg: -90, clockwise: true, r0: 36, r1: 108, cancelScale: 1.35, longPressMs: 350, slop: 10 };
const MAX_ITEMS = 8;                 // contract §1; the resolver enforces it
/* The committing band, identical in both commit styles (contract §2/§3).
 * Inward of r0 is the dead-zone cancel; outward of r_cancel is its mirror.
 * Before this bound existed, release-select had no outer limit at all and
 * tap-select cancelled at 1.35·r1 — the same point committed or cancelled
 * depending on how the menu had been opened. */
function rCancel(g = GEOM) { return g.r1 * g.cancelScale; }
function inBand(r, g = GEOM) { return r > g.r0 && r <= rCancel(g); }

/* Fitting the ring to a viewport. Contract §2: clamp by shifting the centre
 * inward, never by shrinking below minimums. Two cases it did not cover:
 *
 *  - a viewport too small for the ring at its natural radius. Shrinking r1
 *    *toward* the stated band minimum (r0 + 56, the radius at which a wedge at
 *    N=8 still clears a 44-unit target) is not shrinking below a minimum, and
 *    it is strictly better than overflowing.
 *  - a viewport too small even for that. A naive clamp INVERTS its own bounds
 *    here and returns the upper one, which pushes the ring off the opposite
 *    edge — measured: a 320x260 viewport put the centre at y=88 with r1=108,
 *    i.e. 20 units above the top edge. Centring is the only choice that keeps
 *    the overflow symmetric, so no wedge is less reachable than another.
 */
const RING = { bandMin: 56, margin: 8, topInset: 64, bottomInset: 40 };
function fitRing(vw, vh, g = GEOM) {
  const avail = Math.min(vw, vh) / 2 - RING.margin;
  return { r0: g.r0, r1: Math.max(g.r0 + RING.bandMin, Math.min(g.r1, avail)) };
}
function clampRingCentre(x, y, vw, vh, r1) {
  const m = r1 + 24;
  const axis = (v, lo, hi, extent) => (lo > hi ? extent / 2 : Math.min(Math.max(v, lo), hi));
  return {
    x: axis(x, m, vw - m, vw),
    y: axis(y, Math.max(m, RING.topInset), vh - m - RING.bottomInset, vh),
  };
}

function normDeg(d) { return ((d % 360) + 360) % 360; }
function angleToIndex(thetaDeg, n, startDeg = GEOM.startDeg) {
  const rel = normDeg(thetaDeg - startDeg);
  return Math.round(rel / (360 / n)) % n;
}
function itemCenterDeg(i, n, startDeg = GEOM.startDeg) { return startDeg + i * (360 / n); }

/* ---- cell core (pure) ----
 * The nine cells, numbered as a numeric keypad, per
 * adr/DRAFT-the-menu-addresses-nine-cells.md.
 *
 *     7 8 9        up-left    up    up-right
 *     4 5 6   =    left      BACK   right
 *     1 2 3        down-left  down  down-right
 *
 * A cell is an ADDRESS for an item, not a second geometry. `angleToIndex` is
 * untouched and every polar vector still holds: an index identifies an item,
 * and a cell identifies the same item by a name that does not move when the
 * highlight does.
 *
 * WHERE THE ADDRESS AND THE DRAWING AGREE, AND WHERE THEY DO NOT. Cardinal-
 * first placement puts a four-item menu at up/right/down/left, which is where
 * the ring draws it — so at n<=4 a cell's direction IS its wedge's angle. Above
 * four they diverge, and by a lot: at n=8 item 3 is drawn at 45 degrees and
 * addressed as cell 4, which points at 180. Both are correct and they are
 * answering different questions. A ring host renders by angle; a grid host
 * renders by cell; neither may reassign what a cell number means.
 *
 * `cellAgreesWithRing` is exported so the divergence is a measured bound rather
 * than a claim, and the vectors pin it on both sides of n=4. */
const BACK_CELL = 5;
const PLACEMENT = [8, 6, 2, 4, 9, 3, 1, 7];
const CELL_XY = {
  7: [0, 0], 8: [1, 0], 9: [2, 0],
  4: [0, 1], 5: [1, 1], 6: [2, 1],
  1: [0, 2], 2: [1, 2], 3: [2, 2],
};
const XY_CELL = Object.fromEntries(Object.entries(CELL_XY).map(([c, xy]) => [xy.join(), +c]));
const CELL_STEP = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
/* The direction a cell means, in the contract's screen convention. The centre
 * has no direction and is absent on purpose: asking for it is a bug. */
const CELL_DEG = { 8: -90, 9: -45, 6: 0, 3: 45, 2: 90, 1: 135, 4: 180, 7: -135 };
/* Keyed on the sorted pair, so up-then-left and left-then-up are one corner. */
const CELL_DIAGONAL = { 'left,up': 7, 'right,up': 9, 'down,left': 1, 'down,right': 3 };

function placeCells(n) {
  if (n > PLACEMENT.length) {
    throw new Error(`${n} items will not fit: the grid holds ${PLACEMENT.length} around a centre that always backs out.`);
  }
  const chosen = PLACEMENT.slice(0, n);
  const byCell = {};
  chosen.forEach((cell, i) => { byCell[cell] = i; });
  return { byCell, byIndex: chosen };
}

/* One press of a direction, as a step on the grid. Movement stops at the edge
 * rather than wrapping: a ring wraps because it has no ends, a grid has
 * corners, and a cursor that leaps between columns must be watched rather than
 * predicted. */
function cellStep(cell, dir) {
  const d = CELL_STEP[dir];
  if (!d) return cell;
  const [x, y] = CELL_XY[cell];
  return XY_CELL[[Math.min(Math.max(x + d[0], 0), 2), Math.min(Math.max(y + d[1], 0), 2)].join()];
}

/* The diagonal two directions name together, or null. Order does not matter. */
function cellChord(a, b) {
  return CELL_DIAGONAL[[a, b].sort().join()] ?? null;
}

/* The item nearest the pressed direction, NOT a walk along the row.
 *
 * A menu of four sits at the cardinals, so walking left from 8 passes through
 * the empty corner 7 and reaches the edge without ever turning down — which
 * leaves cell 4 unreachable by arrows in the commonest menu size there is.
 * That defect is why the record states reachability as a clause, and why this
 * scores every occupied cell instead of stepping. Cells behind the cursor are
 * never chosen: pressing left may not move you right, however close something
 * is. The centre is never a candidate; it is reached by pressing 5. */
function cellStepToItem(cell, dir, placement, allowed = null) {
  const d = CELL_STEP[dir];
  if (!d) return cell;
  const [cx, cy] = CELL_XY[cell];
  let best = cell, bestScore = null;
  for (const key of Object.keys(placement.byCell)) {
    const cand = +key;
    if (cand === cell || cand === BACK_CELL) continue;
    if (allowed && !allowed.includes(cand)) continue;
    const [x, y] = CELL_XY[cand];
    const along = (x - cx) * d[0] + (y - cy) * d[1];
    if (along <= 0) continue;
    const across = Math.abs((x - cx) * d[1] - (y - cy) * d[0]);
    const score = [along, -across];
    if (!bestScore || score[0] > bestScore[0] || (score[0] === bestScore[0] && score[1] > bestScore[1])) {
      best = cand; bestScore = score;
    }
  }
  return best;
}

/* Whether every item's cell points where the ring draws it, at this size.
 * True at n<=4 and false above it — see the block comment. */
function cellAgreesWithRing(n, startDeg = GEOM.startDeg) {
  const wrap = d => ((d % 360) + 540) % 360 - 180;
  return placeCells(n).byIndex.every(
    (cell, i) => Math.abs(wrap(wrap(itemCenterDeg(i, n, startDeg)) - CELL_DEG[cell])) < 1e-9);
}

/* ---- search core (pure) ----
 * adr/DRAFT-typing-in-an-open-ring-finds-an-item.md. Letters typed in an open
 * ring search its whole tree; a result carries its address, the cells of its
 * path from the root as placeCells seats them; Tab completes and Enter presses
 * the address. Nothing here is seated: a search moves no cell (clause 7).
 *
 * A token is a run of letters and digits, or any other character that is not
 * a space, on its own, lower-cased. An item matches when every token of the
 * query starts a token of its path (its labels from the root, joined by
 * SEARCH_SEP). The order: own label before path, fewer keys first, then the
 * tree's own order -- an item before its children, a ring's items in order. */
const SEARCH_SEP = ' › ';
// Keys pressed on their own to change another: no key of the query's nor the ring's.
const SEARCH_MODIFIERS = new Set(['Shift', 'Control', 'Alt', 'AltGraph', 'Meta', 'OS', 'CapsLock', 'Dead', 'Unidentified', 'Process']);
function searchTokens(text) {
  return String(text ?? '').toLowerCase().match(/[\p{L}\p{N}]+|[^\p{L}\p{N}\s]/gu) ?? [];
}
function searchMenu(spec, query) {
  const want = searchTokens(query);
  if (!want.length) return [];
  const holds = (tokens) => want.every((w) => tokens.some((t) => t.startsWith(w)));
  const found = [];
  let order = 0;
  const walk = (items, labels, address) => {
    const cells = placeCells(items.length).byIndex;
    items.forEach((item, i) => {
      const label = item.label ?? '';
      const path = [...labels, label];
      const keys = address + cells[i];
      const at = order++;
      if (holds(searchTokens(path.join(SEARCH_SEP)))) {
        found.push({ id: item.id, label, path: path.join(SEARCH_SEP), address: keys,
          enabled: item.enabled !== false, hasChildren: !!item.children, own: holds(searchTokens(label)), at });
      }
      if (item.children) walk(item.children, path, keys);
    });
  };
  walk(spec.items, [], '');
  found.sort((a, b) => (b.own - a.own) || (a.address.length - b.address.length) || (a.at - b.at));
  return found.map(({ at, ...result }) => result);
}
/* The query as shown: the text typed, or the path of the result Tab is on. */
function queryText(spec, state) {
  if (state.pick == null) return state.typed;
  const results = searchMenu(spec, state.typed);
  return results.length ? results[state.pick % results.length].path : state.typed;
}
/* One key pressed in an open ring, read by the query (clauses 1 and 5).
 * `state` is { typed, pick }: the text typed, and the result Tab is on (null
 * for none). Returns { state, text, passed, chosen }: `text` is the query as
 * shown, `passed` that the key is the ring's and the query let it go by, and
 * `chosen` the result Enter chose. A key held with Ctrl, Alt or Meta reaches
 * here named with it ("Ctrl+b") and is never the query's. */
function typeQuery(spec, state, key) {
  const st = { typed: state?.typed ?? '', pick: state?.pick ?? null };
  const shown = queryText(spec, st);
  const out = (next, chosen = null, passed = false) => ({ state: next, text: queryText(spec, next), passed, chosen });
  const none = { typed: '', pick: null };
  if (SEARCH_MODIFIERS.has(key)) return out(st, null, true);  // a modifier alone is no key: nothing changes
  if ([...key].length === 1 && key !== ' ' && !/^[0-9]$/.test(key)) return out({ typed: shown + key, pick: null });
  if (!shown) return out(none, null, true);                 // no query: the key is the ring's
  if (key === ' ') return out({ typed: shown + ' ', pick: null });
  if (key === 'Backspace') return out({ typed: [...shown].slice(0, -1).join(''), pick: null });
  if (key === 'Escape') return out(none);
  if (key === 'Tab' || key === 'Enter') {
    const results = searchMenu(spec, st.typed);
    if (!results.length) return out(st);                    // nothing found: nothing done
    if (key === 'Tab') return out({ typed: st.typed, pick: st.pick == null ? 0 : (st.pick + 1) % results.length });
    return out(none, results[(st.pick ?? 0) % results.length]);
  }
  return out(none, null, true);                             // a digit, an arrow: the ring's, and the query goes
}

/* ---- time core (pure) ----
 * MIDI clock = 24 ppqn 0xF8 ticks. Tempo from the median inter-tick
 * period (robust to USB jitter). Quantization maps a wall-clock time
 * onto a grid {phase, period}; scheduler commits at max(now, gridT). */
const TIME = { ppqn: 24, chordGapMs: 30, burstSplitMs: 250 };

function medianOf(xs) {
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}
function estimateBpm(tickTimes, ppqn = TIME.ppqn) {
  if (tickTimes.length < 2) return null;
  const diffs = [];
  for (let i = 1; i < tickTimes.length; i++) diffs.push(tickTimes[i] - tickTimes[i - 1]);
  const p = medianOf(diffs);
  return p > 0 ? 60000 / (p * ppqn) : null;
}
function quantizeTime(t, phase, period, policy) {
  if (policy === 'nearest') return phase + Math.round((t - phase) / period) * period;
  return phase + Math.ceil((t - phase - 1e-9) / period) * period;   // 'next' (on-grid stays)
}
/* ---- chord core (pure) ----
 * A CharaChorder chord arrives as a word whose inter-key gaps are
 * machine-fast; serial typing is human-slow. Same words, same verbs —
 * `chorded` only affects IPA accounting (a chord is one input). */
function splitBursts(evts, splitGap = TIME.burstSplitMs) {
  const out = [];
  for (const e of evts) {
    const cur = out[out.length - 1];
    if (!cur || e.t - cur[cur.length - 1].t > splitGap) out.push([e]);
    else cur.push(e);
  }
  return out;
}
function classifyBurst(evts, chordGap = TIME.chordGapMs) {
  const word = evts.map(e => e.k).join('');
  let chorded = evts.length >= 2;
  for (let i = 1; i < evts.length; i++) if (evts[i].t - evts[i - 1].t > chordGap) chorded = false;
  return { word, chorded };
}

/* Reducer-style machine. step(state, ev) -> { state, effects[] }
 * ev: {type:'down'|'longpress'|'move'|'up'|'open'|'key'|'cell'|'close', r, thetaDeg, key, cell}
 * Effects: {t:'highlight',i} {t:'commit',item} {t:'cancel'} {t:'submenu',item} {t:'back'} {t:'open'}
 */
/* Contract §1: at most 8 items per ring, and the resolver enforces it rather
 * than a reviewer noticing. Checked here so submenu rings are covered too —
 * overflow is a design error, and thinner-than-44-unit wedges are what it
 * silently produces. */
function assertRing(items, where) {
  if (!Array.isArray(items) || items.length < 1)
    throw new RangeError(`rad: ${where} ring must hold at least one item`);
  if (items.length > MAX_ITEMS)
    throw new RangeError(`rad: ${where} ring has ${items.length} items, contract §1 caps a ring at ${MAX_ITEMS} — group into a submenu`);
}
/* The machine carries the geometry it was opened with. Reading a module global
 * made the committing band a property of the page rather than of the menu, so
 * a ring fitted to a small viewport would have been drawn at one radius and
 * judged at another. */
function createMachine(spec, geom = GEOM) {
  assertRing(spec.items, spec.title || 'root');
  return {
    geom,
    status: 'closed',          // closed | pending | open
    mode: null,                // 'tracking' (release-select) | 'idle' (tap-select)
    stack: [spec],             // submenu stack; top = current MenuSpec
    highlight: null,
    pressIndex: null,
    opened: false, committed: null, cancelled: false,
  };
}
function mItems(s) { return s.stack[s.stack.length - 1].items; }

function step(s, ev) {
  const fx = [];
  const items = mItems(s);
  const n = items.length;
  /* A highlight effect carries the resolved label and id, not just an index
   * (contract §3). A batch can replace the ring — `submenu` does — so an index
   * alone is ambiguous by the time the consumer reads it: it names the ring
   * that was current when the effect was emitted, and the consumer sees the
   * ring that is current after the whole batch. */
  const setHl = (i) => {
    if (i === s.highlight) return;
    s.highlight = i;
    const it = i == null ? null : items[i];
    fx.push({ t: 'highlight', i, id: it ? it.id : null, label: it ? (it.label ?? '') : '' });
  };
  const g = s.geom ?? GEOM;
  const beyond = (r) => r > rCancel(g);

  switch (ev.type) {
    case 'open':                     // explicit open -> tap-select mode
      s.status = 'open'; s.mode = 'idle'; s.opened = true; fx.push({ t: 'open' });
      break;

    case 'down':
      if (s.status === 'closed') { s.status = 'pending'; break; }
      if (s.status === 'open' && s.mode === 'idle') {
        if (ev.r <= g.r0) { s.pressIndex = 'hub'; break; }      // latch the back/cancel affordance
        if (beyond(ev.r)) { close(s, fx, true); break; }
        s.pressIndex = angleToIndex(ev.thetaDeg, n); setHl(s.pressIndex);
      }
      break;

    case 'longpress':                // pending press matured -> release-select mode
      if (s.status === 'pending') { s.status = 'open'; s.mode = 'tracking'; s.opened = true; fx.push({ t: 'open' }); }
      break;

    case 'move':
      if (s.status !== 'open') break;
      // A latched hub press can no longer commit a wedge, so it must not
      // highlight one: a highlight that cannot commit is the interface lying
      // about its own next state, and it fires a haptic for a non-event.
      if (s.pressIndex === 'hub') break;
      if (inBand(ev.r, g)) {
        const i = angleToIndex(ev.thetaDeg, n);
        setHl(i);
        // drag-through submenu entry (release-select only)
        if (s.mode === 'tracking' && ev.r > g.r1 + 12 && items[i] && items[i].children) {
          enterSub(s, fx, items[i]);
        }
      } else setHl(null);            // inside the dead zone, or beyond r_cancel
      break;

    case 'up':
      if (s.status === 'pending') { close(s, fx, true); break; }   // short press: never opened
      if (s.status !== 'open') break;
      if (s.mode === 'tracking') {
        if (inBand(ev.r, g) && s.highlight != null) commit(s, fx, items[s.highlight]);
        else close(s, fx, true);                                   // dead zone or beyond r_cancel
      } else { // idle / tap-select
        if (s.pressIndex === 'hub') { s.pressIndex = null; back(s, fx); break; }
        if (s.pressIndex != null && inBand(ev.r, g) && angleToIndex(ev.thetaDeg, n) === s.pressIndex) {
          commit(s, fx, items[s.pressIndex]);
        }
        s.pressIndex = null;
      }
      break;

    case 'key':
      if (s.status !== 'open') break;
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') setHl(s.highlight == null ? 0 : (s.highlight + 1) % n);
      else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') setHl(s.highlight == null ? n - 1 : (s.highlight - 1 + n) % n);
      else if (ev.key === 'Enter') { if (s.highlight != null) commit(s, fx, items[s.highlight]); }
      else if (ev.key === 'Escape') back(s, fx);
      break;

    case 'cell': {                   // host integration standard §2b: the item placed at that cell
      if (s.status !== 'open') break;
      if (ev.cell === BACK_CELL) { back(s, fx); break; }
      const i = n <= PLACEMENT.length ? placeCells(n).byCell[ev.cell] : undefined;
      if (i != null) commit(s, fx, items[i]);   // an empty cell holds nothing to choose
      break;
    }

    case 'close': close(s, fx, true); break;
  }
  return fx;

  function enterSub(st, fx2, item) {
    assertRing(item.children, item.label || item.id);
    st.stack.push({ items: item.children, title: item.label });
    st.highlight = null; st.pressIndex = null;
    fx2.push({ t: 'submenu', item });
  }
  function back(st, fx2) {
    if (st.stack.length > 1) { st.stack.pop(); st.highlight = null; fx2.push({ t: 'back' }); }
    else close(st, fx2, true);
  }
  function commit(st, fx2, item) {
    if (!item || item.enabled === false) { close(st, fx2, true); return; }
    if (item.children) { enterSub(st, fx2, item); if (st.mode === 'tracking') st.mode = 'idle'; return; }
    st.committed = item; st.status = 'closed';
    fx2.push({ t: 'commit', item });
  }
  function close(st, fx2, cancelled) {
    st.status = 'closed'; st.cancelled = !!cancelled; st.highlight = null;
    fx2.push({ t: 'cancel' });
  }
}

const TEMPO_RANGE = { bpm: [30, 300], aps: [0.25, 8] };
const DIVS = [0.5, 1, 2, 3, 4];
function clampTo(v, [lo, hi]) { return Math.min(hi, Math.max(lo, v)); }
function apsFromTempo(bpm, div) { return (bpm / 60) * div; }
function ccToRange(cc, lo, hi) { return lo + (clampTo(cc, [0, 127]) / 127) * (hi - lo); }
function ccToDiv(cc, divs = DIVS) { return divs[Math.min(divs.length - 1, Math.floor(clampTo(cc, [0, 127]) / 128 * divs.length))]; }
const CHORD_MAP = {
  pin: 'pin', hd: 'hide', del: 'delete', nbr: 'select-neighbors',
  fit: 'fit', lay: 'relayout', add: 'add-node', un: 'show-hidden',
  sp: 'spread', cl: 'cluster', ds: 'clear-selection',
  red: 'color:signal', blu: 'color:sky', tea: 'color:calm',
  vio: 'color:royal', gld: 'color:gold',
};
function prefixCollisions(words) {
  const out = [];
  for (const a of words) for (const b of words) if (a !== b && b.startsWith(a)) out.push(`${a} ⊂ ${b}`);
  return out.sort();
}

/* runConformanceWith(v) takes the vector set as an argument so a test runner
 * can replay conformance/vectors.json — the GOVERNED file — rather than the
 * inline copy the page ships for offline use. The two are kept identical by
 * scripts/sync-vectors.mjs and a drift test; this is what makes that
 * verifiable rather than assumed. */
function runConformanceWith(V) {
  const results = [];
  for (const c of V.cases) {
    let pass = true, why = '';
    if (c.fit) {
      for (const k of c.fit) {
        const got = fitRing(k.vw, k.vh).r1;
        if (Math.abs(got - k.expectR1) > 1e-9) { pass = false; why = `${k.vw}x${k.vh} → r1 ${got}, want ${k.expectR1}`; break; }
      }
    } else if (c.clamp) {
      for (const k of c.clamp) {
        const got = clampRingCentre(k.x, k.y, k.vw, k.vh, k.r1);
        if (Math.abs(got.x - k.expectX) > 1e-9 || Math.abs(got.y - k.expectY) > 1e-9) {
          pass = false; why = `(${k.x},${k.y}) in ${k.vw}x${k.vh} r1=${k.r1} → (${got.x},${got.y}), want (${k.expectX},${k.expectY})`; break;
        }
      }
    } else if (c.ceiling) {
      for (const k of c.ceiling) {
        let threw = false;
        try { createMachine({ items: Array.from({ length: k.n }, (_, i) => ({ id: 'i' + i, label: 'i' + i })) }); }
        catch { threw = true; }
        if (threw !== k.expectThrows) { pass = false; why = `n=${k.n} threw ${threw}`; break; }
      }
    } else if (c.vocab) {
      const words = c.vocab.words ?? Object.keys(CHORD_MAP);
      const cols = prefixCollisions(words);
      if ((cols.length === 0) !== c.vocab.expectPrefixFree) { pass = false; why = `collisions ${JSON.stringify(cols)}`; }
      else if (c.vocab.expectCollisions && JSON.stringify(cols) !== JSON.stringify(c.vocab.expectCollisions))
        { pass = false; why = `collisions ${JSON.stringify(cols)}`; }
    } else if (c.aps) {
      for (const k of c.aps) {
        const got = apsFromTempo(k.bpm, k.div);
        if (Math.abs(got - k.expectAps) > 1e-9) { pass = false; why = `bpm=${k.bpm} div=${k.div} → ${got}`; break; }
      }
    } else if (c.cc) {
      for (const k of c.cc) {
        const got = ccToRange(k.cc, k.lo, k.hi);
        if (Math.abs(got - k.expect) > 1e-9) { pass = false; why = `cc=${k.cc} → ${got}, want ${k.expect}`; break; }
      }
    } else if (c.ccdiv) {
      for (const k of c.ccdiv) {
        const got = ccToDiv(k.cc);
        if (got !== k.expect) { pass = false; why = `cc=${k.cc} → ${got}, want ${k.expect}`; break; }
      }
    } else if (c.grid) {
      for (const k of c.grid) {
        const got = (60000 / k.bpm) / k.div;
        if (Math.abs(got - k.expectMs) > 1e-9) { pass = false; why = `bpm=${k.bpm} div=${k.div} → ${got}ms`; break; }
      }
    } else if (c.quant) {
      for (const q of c.quant) {
        const got = quantizeTime(q.t, q.phase, q.period, q.policy);
        if (Math.abs(got - q.expectT) > 1e-6) { pass = false; why = `t=${q.t} → ${got}, want ${q.expectT}`; break; }
      }
    } else if (c.tempo) {
      const times = []; let t = 1000;
      for (const p of c.tempo.periods) { times.push(t); t += p; }
      if (c.tempo.periods.length) times.push(t);
      const got = estimateBpm(times);
      if (c.tempo.expectBpm === null ? got !== null : Math.abs(got - c.tempo.expectBpm) > c.tempo.tol)
        { pass = false; why = `bpm ${got}`; }
    } else if (c.chord) {
      const r = classifyBurst(c.chord.evts);
      if (r.word !== c.chord.expectWord || r.chorded !== c.chord.expectChorded)
        { pass = false; why = `${r.word}/${r.chorded}`; }
    } else if (c.split) {
      const words = splitBursts(c.split.evts).map(b => b.map(e => e.k).join(''));
      if (JSON.stringify(words) !== JSON.stringify(c.split.expectWords))
        { pass = false; why = JSON.stringify(words); }
    } else if (c.cells) {
      for (const k of c.cells) {
        if (k.place != null) {
          let got = null, threw = false;
          try { got = placeCells(k.place).byIndex; } catch { threw = true; }
          if (threw !== !!k.expectThrows) { pass = false; why = `place ${k.place} threw ${threw}`; break; }
          if (!threw && JSON.stringify(got) !== JSON.stringify(k.expectCells)) {
            pass = false; why = `place ${k.place} → ${JSON.stringify(got)}`; break;
          }
        } else if (k.step) {
          const got = cellStep(k.from, k.step);
          if (got !== k.expectCell) { pass = false; why = `${k.from} ${k.step} → ${got}, want ${k.expectCell}`; break; }
        } else if (k.toItem) {
          const got = cellStepToItem(k.from, k.toItem, placeCells(k.n), k.allowed ?? null);
          if (got !== k.expectCell) { pass = false; why = `n=${k.n} ${k.from} ${k.toItem} → ${got}, want ${k.expectCell}`; break; }
        } else if (k.chord) {
          const got = cellChord(k.chord[0], k.chord[1]);
          if (got !== k.expectCell) { pass = false; why = `${k.chord.join('+')} → ${got}, want ${k.expectCell}`; break; }
        } else if (k.agreesWithRing != null) {
          const got = cellAgreesWithRing(k.agreesWithRing);
          if (got !== k.expectAgrees) { pass = false; why = `n=${k.agreesWithRing} agrees ${got}`; break; }
        } else if (k.centre != null) {
          const held = Object.keys(placeCells(k.centre).byCell).map(Number);
          if (held.includes(BACK_CELL)) { pass = false; why = `n=${k.centre} placed an item in the centre`; break; }
        }
      }
    } else if (c.search) {
      const spec = V.menus[c.search.menu];
      for (const k of c.search.find ?? []) {
        const got = searchMenu(spec, k.query);
        const pairs = got.map((r) => [r.id, r.address]);
        if (JSON.stringify(pairs) !== JSON.stringify(k.expect)) { pass = false; why = `${JSON.stringify(k.query)} → ${JSON.stringify(pairs)}`; break; }
        if (k.expectEnabled && JSON.stringify(got.map((r) => r.enabled)) !== JSON.stringify(k.expectEnabled)) {
          pass = false; why = `${JSON.stringify(k.query)} enabled ${JSON.stringify(got.map((r) => r.enabled))}`; break;
        }
      }
      for (const k of pass ? c.search.type ?? [] : []) {
        let state = { typed: '', pick: null }, text = '', chosen = null;
        const passed = [];
        for (const key of k.keys) {
          const r = typeQuery(spec, state, key);
          state = r.state; text = r.text; passed.push(r.passed);
          if (r.chosen) chosen = r.chosen;
        }
        const keys = JSON.stringify(k.keys);
        if (text !== k.expectText) { pass = false; why = `${keys} → text ${JSON.stringify(text)}`; break; }
        if (JSON.stringify(passed) !== JSON.stringify(k.expectPassed)) { pass = false; why = `${keys} → passed ${JSON.stringify(passed)}`; break; }
        if (JSON.stringify(chosen ? [chosen.id, chosen.address] : null) !== JSON.stringify(k.expectChosen ?? null)) {
          pass = false; why = `${keys} → chose ${chosen ? chosen.id + ' ⌗' + chosen.address : 'nothing'}`; break;
        }
      }
      for (const k of pass ? c.search.walk ?? [] : []) {
        const st = createMachine(spec);
        step(st, { type: 'open' });
        const effects = [];
        for (const d of k.address) for (const f of step(st, { type: 'cell', cell: Number(d) })) if (f.t !== 'highlight') effects.push(f.t);
        const committed = st.committed ? st.committed.id : null;
        if (JSON.stringify(effects) !== JSON.stringify(k.expectEffects)) { pass = false; why = `⌗${k.address} → ${JSON.stringify(effects)}`; break; }
        if (committed !== k.expectCommitted) { pass = false; why = `⌗${k.address} committed ${committed}`; break; }
        if ((st.status === 'open') !== k.expectOpen) { pass = false; why = `⌗${k.address} status ${st.status}`; break; }
        if (k.expectDepth != null && st.stack.length !== k.expectDepth) { pass = false; why = `⌗${k.address} depth ${st.stack.length}`; break; }
      }
    } else if (c.pure) {
      for (const p of c.pure) {
        const got = angleToIndex(p.thetaDeg, c.n);
        if (got !== p.expectIndex) { pass = false; why = `θ=${p.thetaDeg} → ${got}, want ${p.expectIndex}`; break; }
      }
    } else {
      const spec = { items: Array.from({ length: c.n }, (_, i) => ({ id: 'i' + i, label: 'i' + i })) };
      const st = createMachine(spec, c.geom ? { ...GEOM, ...c.geom } : GEOM);
      const hl = [], labels = [];
      for (const ev of c.trace) {
        for (const f of step(st, ev)) if (f.t === 'highlight') { hl.push(f.i); if (f.i != null) labels.push(f.label); }
      }
      const e = c.expect;
      const committedIdx = st.committed ? Number(st.committed.id.slice(1)) : null;
      if (JSON.stringify(hl) !== JSON.stringify(c.expectHighlights)) { pass = false; why = `highlights ${JSON.stringify(hl)}`; }
      else if (c.expectLabels && JSON.stringify(labels) !== JSON.stringify(c.expectLabels)) { pass = false; why = `labels ${JSON.stringify(labels)}`; }
      else if (committedIdx !== e.committed) { pass = false; why = `committed ${committedIdx}`; }
      else if (st.cancelled !== e.cancelled) { pass = false; why = `cancelled ${st.cancelled}`; }
      else if ('opened' in e && st.opened !== e.opened) { pass = false; why = `opened ${st.opened}`; }
      else if (e.stillOpen && st.status !== 'open') { pass = false; why = `status ${st.status}`; }
    }
    results.push({ name: c.name, pass, why });
  }
  return results;
}

function createSession(opts = {}) {
  const { resolve, onIntent, onEffect = () => {}, geometry } = opts;
  if (typeof resolve !== 'function')
    throw new TypeError('rad: a host must supply resolve(context) → MenuSpec');
  if (typeof onIntent !== 'function')
    throw new TypeError('rad: a host must supply onIntent(intent)');

  let machine = null, ctx = null, geom = null;

  function dispatch(ev) {
    if (!machine) return [];
    const fx = step(machine, ev);
    for (const f of fx) {
      if (f.t === 'commit') {
        const item = f.item, context = ctx;
        machine = null; ctx = null;
        // The intent is plain data: a verb, the context it applies to, and the
        // item id that produced it. Nothing here is a closure, which is what
        // lets a host serialize, queue, replay or send it over a wire.
        onIntent({ action: item.action, context, itemId: item.id });
      } else {
        if (f.t === 'cancel') { machine = null; ctx = null; }
        onEffect(f);
      }
    }
    return fx;
  }

  return {
    /** Is a menu open? */
    get isOpen() { return machine !== null; },
    /** The ring currently on screen, or null. Read-only view for a renderer. */
    get view() {
      if (!machine) return null;
      const top = machine.stack[machine.stack.length - 1];
      return {
        title: top.title ?? null,
        items: top.items.map((i) => ({ id: i.id, label: i.label ?? '', swatch: i.swatch ?? null,
          enabled: i.enabled !== false, destructive: !!i.destructive, hasChildren: !!i.children })),
        highlight: machine.highlight,
        depth: machine.stack.length,
        geometry: geom,
      };
    },
    /** Open a menu for `context`, fitted to `viewport` ({width,height}). */
    openAt(context, viewport, mode = 'idle') {
      const spec = resolve(context);
      assertRing(spec.items, spec.title || 'root');
      geom = { ...GEOM, ...fitRing(viewport.width, viewport.height), ...(geometry ?? {}) };
      ctx = context;
      machine = createMachine(spec, geom);
      if (mode === 'tracking') { machine.status = 'pending'; return dispatch({ type: 'longpress' }); }
      return dispatch({ type: 'open' });
    },
    /** Feed one input event: down | move | up | key | longpress | close. */
    input(ev) { return dispatch(ev); },
    /** Cancel without committing. */
    close() { return dispatch({ type: 'close' }); },
  };
}

function arcPath(cx, cy, r0, r1, a0, a1) {
  const p = (r, a) => [cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)];
  const [x0, y0] = p(r1, a0), [x1, y1] = p(r1, a1), [x2, y2] = p(r0, a1), [x3, y3] = p(r0, a0);
  const large = (a1 - a0) > 180 ? 1 : 0;
  return `M${x0},${y0} A${r1},${r1} 0 ${large} 1 ${x1},${y1} L${x2},${y2} A${r0},${r0} 0 ${large} 0 ${x3},${y3} Z`;
}


return Object.freeze({ createSession, clampRingCentre, itemCenterDeg, arcPath, runConformanceWith });
})();
