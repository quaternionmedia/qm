// The talk about one thing on the To do list. `ci/triage.py` holds it, and
// qmcp behind that; this opens it, draws it, and sends what is typed. Every
// word drawn is set as text, never as markup: a model wrote some of them.
const main = document.querySelector('main[data-dock]')
const part = name => document.querySelector(`[data-triage-pane] ${name}`)
const make = (tag, className, textContent) => Object.assign(document.createElement(tag), { className, textContent })
const LABELS = { approve: 'Let it read', hold: 'Do not', again: 'Ask again', check: 'Check this answer' }
const box = part('textarea')
const send = part('form button')
let key = null
let timer = null
let drawn = ''
let reached = ''
let asking = false      // a question waits for its answer
let begun = false       // the talk holds something, so it can be added to
let going = false       // the harness is on something, so a message has to wait
let trouble = ''        // why the last press came to nothing, until the next one
let reads = 0           // so a late answer never draws over a newer one
const sends = new Map() // by talk, what was just sent, until the talk holds it
let since = 0           // when the wait on the screen began

const store = {
  get: name => { try { return sessionStorage.getItem(name) || '' } catch { return '' } },
  set: (name, value) => { try { sessionStorage.setItem(name, value) } catch { /* not kept */ } },
}
key = store.get('qm:triage') || null

// ---- the bar at the foot, which is the same whatever the talk is doing -----

function bar() {
  const words = !begun && !going ? 'Press Triage beside something first'
    : asking ? 'Answer the question above first'
    : going ? 'It is still working. Write now, send when it is done'
      : 'Ask about it, or add what it should know'
  box.placeholder = words
  box.disabled = !begun && !going
  const wait = !begun || going || sends.has(key)
  send.toggleAttribute('data-busy', sends.has(key))
  if (wait || !box.value.trim()) send.setAttribute('aria-disabled', 'true')
  else send.removeAttribute('aria-disabled')
  // As tall as what is typed, up to what the stylesheet allows.
  box.style.height = 'auto'
  if (box.scrollHeight) box.style.height = `${box.scrollHeight + box.offsetHeight - box.clientHeight}px`
  part('[data-left]').textContent = box.value.length > box.maxLength - 200
    ? `${box.maxLength - box.value.length} left` : ''
}

// ---- drawing ---------------------------------------------------------------

/** Text, with what stands between backticks set as code. */
function said(element, text) {
  element.append(...text.split(/`([^`\n]+)`/).map((bit, at) => at % 2 ? make('code', '', bit) : bit))
  return element
}

function waiting(words, from) {
  const row = make('li', 'wait', '')
  row.append(make('span', 'dots', ''), make('span', 'words', words))
  const clock = make('span', 'clock', '')
  clock.setAttribute('aria-hidden', 'true')       // a second is not news
  row.append(clock)
  since = from
  tick()
  return row
}

function tick() {
  const clock = part('.clock')
  if (!clock || !since) return
  const seconds = Math.max(0, Math.round((Date.now() - since) / 1000))
  clock.textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`
}
setInterval(tick, 1000)

function copy(at, text) {
  const button = make('button', '', 'Copy')
  button.type = 'button'
  button.dataset.hold = `talk ${at} copy`
  button.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(text); button.textContent = 'Copied' } catch { button.textContent = 'Not copied' }
    setTimeout(() => { button.textContent = 'Copy' }, 1500)
  })
  return button
}

/** The act a person may make: where to press, and the command that does the
 *  same. This page makes neither. */
function proposed(act, at) {
  const row = make('li', 'state proposal', '')
  const lead = act.holds.length ? `Before you ${act.act} it: ${act.holds.join('; ')}. `
    : act.suggested ? `To ${act.act} it is your press. ` : `Whether to ${act.act} it is yours to decide. `
  row.append(lead + 'This page does not do it. ')
  if (act.page) {
    const link = make('a', '', 'Open its settings on GitHub')
    link.href = act.page
    link.dataset.hold = `talk ${at} page`
    row.append(link, ', or run ')
  } else row.append('Run ')
  row.append(make('code', '', act.command), '. Then press Done beside it. ', copy(`${at} command`, act.command))
  return row
}

function drawTurn(turn, at, title) {
  const rows = [make('li', 'mine', turn.said || `On the list of ${title}.`)]
  if (turn.answer) rows.push(said(make('li', 'theirs', ''), turn.answer))
  for (const one of turn.checkers) {
    const row = make('li', 'theirs checker', '')
    row.dataset.stands = one.stands
    row.append(make('b', '', `${one.name} ${one.stands}`))
    rows.push(said(row, `: ${one.reason}`))
  }
  if (turn.proposal) rows.push(proposed(turn.proposal, at))
  if (turn.status === 'asking') {
    rows.push(make('li', 'state', turn.checks
      ? 'The harness asks: may three readers check that answer against the files there? They cannot change them.'
        + (turn.reader && ` The model is ${turn.reader}.`)
      : 'The harness asks: may the model on this computer read the files there? It cannot change them.'
        + (turn.reader && ` It is ${turn.reader}.`)))
  } else if (turn.busy) rows.push(waiting(turn.words, Date.parse(turn.at) || Date.now()))
  else if (!turn.answer || turn.status === 'failed' && !turn.checkers.length) rows.push(make('li', 'state', turn.words))
  const acts = make('li', 'acts', '')
  for (const act of turn.offers) {
    const button = make('button', '', act === 'approve' && turn.checks ? 'Let them read' : LABELS[act])
    button.type = 'button'
    button.dataset.say = act
    button.dataset.hold = `talk ${at} ${act}`
    acts.append(button)
  }
  if (turn.answer && turn.status === 'done') {
    acts.append(copy(at, [turn.answer, ...turn.checkers.map(c => `${c.name} ${c.stands}: ${c.reason}`)].join('\n')))
  }
  if (acts.childElementCount) rows.push(acts)
  return rows
}

/** Told once to whoever listens rather than looks: the talk itself is not live. */
function news(turn) {
  part('[data-news]').textContent = !turn || turn.busy ? '' : turn.status === 'asking' ? 'The harness asks a question.'
    : turn.answer ? `It answered: ${turn.answer}` : turn.words
}

function draw(talk) {
  const last = talk.turns.at(-1)
  begun = talk.turns.length > 0
  going = talk.going
  asking = last?.status === 'asking'
  const why = trouble || talk.why
  const open = begun || going || why
  part('[data-empty]').hidden = Boolean(open)
  part('[data-talk]').hidden = !open
  bar()
  if (!open) return
  part('[data-why]').textContent = why
  const sent = sends.get(key)
  // A word of progress changes its own row and nothing else, so what a person
  // is reading, has marked or is about to press stays as it is.
  const shape = JSON.stringify([sent, talk.key, talk.id, talk.where, going,
    talk.turns.map(turn => turn.busy ? { ...turn, words: '', at: '' } : turn)])
  if (drawn === shape) {
    if (last?.busy && part('.words')) part('.words').textContent = last.words
    return
  }
  drawn = shape
  if (begun) part('h3').textContent = talk.id || talk.title || 'Triage'
  part('[data-where]').textContent = talk.where ? `The agent reads files in ${talk.where}.`
    : begun ? 'From GitHub and this computer, computed by qmcp. No model read anything.' : ''
  const rows = talk.turns.flatMap((turn, at) => drawTurn(turn, at, talk.title))
  if (!begun && going) rows.push(waiting('asking the harness', Date.now()))
  if (sent && last?.said !== sent) rows.push(make('li', 'mine', sent), waiting('sending', Date.now()))
  const list = part('ol')
  const held = list.contains(document.activeElement) ? document.activeElement.dataset.hold || 'gone' : ''
  list.replaceChildren(...rows)
  if (held) (list.querySelector(`[data-hold="${held}"]`) || part('h3')).focus({ preventScroll: true })
  // A new question or a new answer is brought into view; a word of progress is not.
  const at = `${talk.key} ${rows.filter(row => row.className === 'mine').length} ${last?.status}`
  if (at !== reached) {
    rows.findLast(row => row.className === 'mine')?.scrollIntoView({ block: 'start' })
    news(last)
  }
  reached = at
}

// ---- asking the page's server ------------------------------------------------

async function read() {
  clearTimeout(timer)
  if (!key) return bar()
  const mine = ++reads
  try {
    const answer = await fetch(`/triage.json?of=${encodeURIComponent(key)}`, { cache: 'no-store' })
    if (!answer.ok) throw new Error(`the dashboard answered ${answer.status}`)
    const talk = await answer.json()
    if (mine !== reads) return
    draw(talk)
    if (talk.going) timer = setTimeout(read, 1500)
  } catch {
    if (mine !== reads) return
    part('[data-empty]').hidden = true
    part('[data-talk]').hidden = false
    part('[data-why]').textContent = trouble || 'The dashboard is not answering. Trying again.'
    timer = setTimeout(read, 5000)
  }
}

/** Send a press. Whether it was taken is returned: what was typed goes back if not. */
async function press(act, text = '') {
  const of = key
  trouble = ''
  let taken = false
  let why = ''
  try {
    const answer = await fetch('/triage', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: of, act, text }),
    })
    taken = answer.ok
    why = (await answer.json()).said
  } catch {
    why = 'The dashboard did not answer, so that may not have been sent. See what the talk holds before you send it again.'
  }
  if (act === 'say') sends.delete(of)
  if (of !== key) return taken
  trouble = why
  drawn = ''
  // The act starts a moment after it is asked for, and then says so itself.
  await read()
  if (of === key) {
    clearTimeout(timer)
    timer = setTimeout(read, 1500)
  }
  return taken
}

document.addEventListener('click', event => {
  const opener = event.target.closest('button[data-triage]')
  if (opener) {
    key = opener.dataset.triage
    clearTimeout(timer)
    reads++                       // what is still coming is about the last one
    drawn = reached = trouble = ''
    begun = asking = false
    going = true
    store.set('qm:triage', key)
    main.dispatchEvent(new CustomEvent('dock:show', { detail: 'triage' }))
    part('[data-empty]').hidden = true
    part('[data-talk]').hidden = false
    part('h3').textContent = opener.getAttribute('aria-label').replace('Triage: ', '')
    part('[data-where]').textContent = ''
    part('ol').replaceChildren(waiting('asking the harness', Date.now()))
    part('h3').focus()
    box.value = store.get(`qm:draft ${key}`)
    bar()
    press('open')
    return
  }
  const button = event.target.closest('button[data-say]')
  if (!button || button.getAttribute('aria-disabled')) return
  for (const each of button.parentElement.querySelectorAll('[data-say]')) each.setAttribute('aria-disabled', 'true')
  button.setAttribute('data-busy', '')
  press(button.dataset.say)
})

part('form').addEventListener('submit', async event => {
  event.preventDefault()
  const text = box.value.trim()
  if (!text || send.getAttribute('aria-disabled')) return
  const of = key
  sends.set(of, text)
  box.value = ''
  store.set(`qm:draft ${of}`, '')
  bar()
  part('ol').append(make('li', 'mine', text), waiting('sending', Date.now()))
  part('ol').lastElementChild.scrollIntoView({ block: 'nearest' })
  const taken = await press('say', text)
  // One that was not taken goes back where it was typed, unless more was typed since.
  if (!taken && !store.get(`qm:draft ${of}`)) {
    store.set(`qm:draft ${of}`, text)
    if (of === key && !box.value) box.value = text
  }
  bar()
})

box.addEventListener('input', () => { store.set(`qm:draft ${key}`, box.value); bar() })
box.addEventListener('keydown', event => {
  if (event.key !== 'Enter' || event.shiftKey || event.isComposing) return
  event.preventDefault()
  part('form').requestSubmit()
})

if (key) box.value = store.get(`qm:draft ${key}`)
read()
