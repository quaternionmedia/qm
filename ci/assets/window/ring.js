/* The ring on every page the QM window shows, its own and everyone else's: back,
 * forward, reload, and QM. rad decides what a gesture means; this draws it and
 * carries it out. `qm` is what `ci/app.py` writes in `settings.js`.
 *
 * Right-click opens it: click a wedge, or hold, drag to one and let go. The Menu
 * key opens it for the keyboard, a held finger for touch. Shift with a right-click,
 * a right-click where a person types, and one on selected text are the browser's. */
'use strict';
(() => {
  if (window.top !== window) return;
  const home = location.href.startsWith(qm.home);
  const lost = location.protocol === 'chrome-extension:';
  const SVG = 'http://www.w3.org/2000/svg';
  const items = () => [
    { id: 'qm', label: 'QM', action: 'home' },
    { id: 'forward', label: 'Forward', action: 'forward' },
    { id: 'reload', label: lost ? 'Try again' : 'Reload', action: 'reload' },
    { id: 'back', label: 'Back', action: 'back', enabled: history.length > 1 },
  ];
  const acts = {
    home: () => location.assign(qm.home),
    forward: () => history.forward(),
    // The page that did not answer is an entry of its own, under this one.
    back: () => history.go(lost ? -2 : -1),
    reload: () => (lost ? location.replace(new URLSearchParams(location.search).get('at'))
      : location.reload()),
  };

  const host = document.createElement('div');
  const root = host.attachShadow({ mode: 'closed' });
  const sheet = new CSSStyleSheet();
  sheet.replaceSync(`:host{all:initial;${Object.entries(qm.colours).map((pair) => pair.join(':')).join(';')}}
    svg{position:fixed;inset:0;width:100vw;height:100vh;z-index:2147483647;outline:0;touch-action:none}
    path,circle{fill:var(--qm-surface);stroke:var(--qm-line)}
    [role=menuitem].on path{fill:var(--qm-accent)} [role=menuitem].on text{fill:var(--qm-ground)}
    [aria-disabled=true]{opacity:.4}
    text{fill:var(--qm-ink);font:600 13px system-ui,sans-serif;text-anchor:middle;pointer-events:none}
    button{position:fixed;left:12px;bottom:12px;z-index:2147483646;padding:0 14px;height:36px;
      border-radius:18px;border:1px solid var(--qm-line);background:var(--qm-surface);color:var(--qm-ink);
      font:600 13px system-ui,sans-serif;cursor:pointer}
    button:focus-visible{outline:2px solid var(--qm-accent);outline-offset:2px}
    @media print{:host{display:none}}`);
  root.adoptedStyleSheets = [sheet];
  const el = (name, given = {}) => {
    const made = document.createElementNS(SVG, name);
    for (const [k, v] of Object.entries(given)) made.setAttribute(k, v);
    return made;
  };

  let layer = null, at = null, before = null;
  const session = rad.createSession({
    resolve: () => ({ title: 'QM', items: items() }),
    onIntent: (intent) => { close(); acts[intent.action](); },
    onEffect: (effect) => (effect.t === 'cancel' ? close() : draw()),
  });

  function draw() {
    const view = session.view;
    if (!view) return;
    const { r0, r1 } = view.geometry, half = 180 / view.items.length;
    const ring = el('g', { role: 'menu', 'aria-label': 'QM' });
    view.items.forEach((item, i) => {
      const turn = rad.itemCenterDeg(i, view.items.length), on = view.highlight === i;
      const wedge = el('g', { role: 'menuitem', id: `w${i}`, 'aria-label': item.label,
        'aria-disabled': !item.enabled, class: on ? 'on' : '' });
      wedge.append(el('path', { d: rad.arcPath(at.x, at.y, r0 + 3, r1 + (on ? 8 : 0),
        turn - half + 1.2, turn + half - 1.2) }));
      const reach = (r0 + r1) / 2, name = el('text', { dy: '0.35em',
        x: at.x + reach * Math.cos(turn * Math.PI / 180), y: at.y + reach * Math.sin(turn * Math.PI / 180) });
      name.textContent = item.label;
      wedge.append(name);
      ring.append(wedge);
    });
    ring.append(el('circle', { cx: at.x, cy: at.y, r: r0 - 2 }));
    layer.replaceChildren(ring);
    layer.setAttribute('aria-activedescendant', view.highlight === null ? '' : `w${view.highlight}`);
  }

  const polar = (e) => ({ r: Math.hypot(e.clientX - at.x, e.clientY - at.y),
    thetaDeg: Math.atan2(e.clientY - at.y, e.clientX - at.x) * 180 / Math.PI });

  function open(x, y, mode) {
    close();
    const width = innerWidth, height = innerHeight;
    at = rad.clampRingCentre(x, y, width, height, 108);
    before = document.activeElement;
    layer = el('svg', { tabindex: -1 });
    root.append(layer);
    for (const kind of ['down', 'move', 'up'])
      layer.addEventListener(`pointer${kind}`, (e) => {
        e.preventDefault();
        session.input({ type: kind, ...polar(e) });
      });
    session.openAt({ type: 'canvas', targetIds: [], position: { x, y } }, { width, height }, mode);
    layer.focus({ preventScroll: true });
  }

  function close() {
    if (!layer) return;
    layer.remove();
    layer = at = null;
    if (session.isOpen) session.close();
    if (before && before !== document.body) before.focus({ preventScroll: true });
  }

  /* --- what opens it --- */
  const typing = (e) => e.composedPath().some((n) => n.isContentEditable
    || (n.matches && n.matches('input:not([type=button]):not([type=checkbox]):not([type=radio]):not([type=submit]),textarea,select')));
  const theirs = (e) => (e.shiftKey && e.button === 2) || typing(e) || !getSelection().isCollapsed;
  let pressed = null, held = 0, dragged = false;

  addEventListener('contextmenu', (e) => {
    if (!e.isTrusted) return;
    // A drag's own release, which Windows says after the ring has gone.
    if (layer || dragged) { e.preventDefault(); dragged = false; return; }
    if (theirs(e)) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    // The Menu key says where the focus is, which may be a corner.
    if (e.button === 2) open(e.clientX, e.clientY, 'idle');
    else open(innerWidth / 2, innerHeight / 2, 'idle');
  }, true);
  addEventListener('pointerdown', (e) => {
    dragged = false;
    if (layer || !e.isTrusted) return;
    pressed = { x: e.clientX, y: e.clientY, button: e.button };
    if (e.button === 2 && theirs(e)) pressed = null;
    if (e.pointerType === 'touch' && !typing(e))
      held = setTimeout(() => { if (pressed) open(pressed.x, pressed.y, 'tracking'); }, 350);
  }, true);
  addEventListener('pointermove', (e) => {
    if (!pressed || layer || Math.hypot(e.clientX - pressed.x, e.clientY - pressed.y) <= 10) return;
    clearTimeout(held);
    // Held on the right button and moved: one gesture, which letting go ends.
    if (pressed.button === 2 && e.buttons & 2) {
      dragged = true;
      open(pressed.x, pressed.y, 'tracking');
      session.input({ type: 'move', ...polar(e) });
    }
    pressed = null;
  }, true);
  for (const kind of ['pointerup', 'pointercancel'])
    addEventListener(kind, () => { clearTimeout(held); pressed = null; }, true);
  addEventListener('keydown', (e) => {
    if (!layer) return;
    e.stopImmediatePropagation();
    if (e.key === 'Tab') { e.preventDefault(); close(); return; }
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Enter', 'Escape'].includes(e.key)) {
      e.preventDefault();
      session.input({ type: 'key', key: e.key });
    }
  }, true);
  addEventListener('blur', () => close());
  addEventListener('resize', () => close());

  /* Away from QM there is a button too: a gesture nobody was told of helps nobody. */
  const put = () => {
    document.documentElement.append(host);
    if (home || lost) return;
    const button = document.createElement('button');
    button.textContent = '\u2190 QM';
    button.title = 'Back to QM. Right-click anywhere for back, forward and reload.';
    button.addEventListener('click', () => acts.home());
    root.append(button);
  };
  if (document.documentElement) put();
  else new MutationObserver((_, seen) => {
    if (document.documentElement) { seen.disconnect(); put(); }
  }).observe(document, { childList: true });
})();
