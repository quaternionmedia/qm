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
let going = false       // the harness is on something, so a message has to wait
let sending = ''        // what was just sent, until the talk holds it
let since = 0           // when the wait on the screen began

const store = {
  get: name => { try { return sessionStorage.getItem(name) || '' } catch { return '' } },
  set: (name, value) => { try { sessionStorage.setItem(name, value) } catch { /* not kept */ } },
}
key = store.get('qm:triage') || null

// ---- the bar at the foot, which is the same whatever the talk is doing -----

function bar() {
  const words = !key ? 'Press Triage beside something first'
    : asking ? 'Answer the question above first'
    : going ? 'It is still working. Write now, send when it is done'
      : 'Ask about it, or add what it should know'
  box.placeholder = words
  box.disabled = !key
  const wait = !key || going || Boolean(sending)
  send.toggleAttribute('data-busy', Boolean(sending))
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
  row.append(make('span', 'dots', ''), make('span', '', words))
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

function copy(text) {
  const button = make('button', '', 'Copy')
  button.type = 'button'
  button.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(text); button.textContent = 'Copied' } catch { button.textContent = 'Not copied' }
    setTimeout(() => { button.textContent = 'Copy' }, 1500)
  })
  return button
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
  if (turn.status === 'asking') {
    rows.push(make('li', 'state', turn.checks
      ? 'The harness asks: may three readers check that answer against the files there? They cannot change them.'
      : 'The harness asks: may the model on this computer read the files there? It cannot change them.'))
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
    acts.append(copy([turn.answer, ...turn.checkers.map(c => `${c.name} ${c.stands}: ${c.reason}`)].join('\n')))
  }
  if (acts.childElementCount) rows.push(acts)
  return rows
}

function draw(talk) {
  going = talk.going
  asking = talk.turns.at(-1)?.status === 'asking'
  const open = talk.turns.length > 0 || talk.why || key
  part('[data-empty]').hidden = Boolean(open)
  part('[data-talk]').hidden = !open
  bar()
  if (!open || drawn === JSON.stringify(talk)) return
  drawn = JSON.stringify(talk)
  if (talk.turns.length) part('h3').textContent = talk.id || talk.title || 'Triage'
  part('[data-where]').textContent = talk.where ? `The agent reads files in ${talk.where}.` : ''
  part('[data-why]').textContent = talk.why
  const rows = talk.turns.flatMap((turn, at) => drawTurn(turn, at, talk.title))
  if (sending) rows.push(make('li', 'mine', sending), waiting('sending', Date.now()))
  part('ol').replaceChildren(...rows)
  // A new question or a new answer is brought into view; a word of progress is not.
  const at = `${talk.key} ${rows.filter(row => row.className === 'mine').length} ${talk.turns.at(-1)?.status}`
  if (at !== reached) rows.findLast(row => row.className === 'mine')?.scrollIntoView({ block: 'start' })
  reached = at
}

// ---- asking the page's server ------------------------------------------------

async function read() {
  clearTimeout(timer)
  if (!key) return bar()
  const of = key
  try {
    const answer = await fetch(`/triage.json?of=${encodeURIComponent(of)}`, { cache: 'no-store' })
    if (!answer.ok) throw new Error(`the dashboard answered ${answer.status}`)
    const talk = await answer.json()
    if (of !== key) return
    draw(talk)
    if (talk.going) timer = setTimeout(read, 1500)
  } catch {
    if (of !== key) return
    drawn = ''
    part('[data-why]').textContent = 'The dashboard is not answering. Trying again.'
    timer = setTimeout(read, 5000)
  }
}

async function press(act, text = '') {
  const of = key
  part('[data-why]').textContent = ''
  try {
    const answer = await fetch('/triage', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: of, act, text }),
    })
    const { said: why } = await answer.json()
    if (of !== key) return answer.ok
    sending = ''
    drawn = ''
    // The act starts a moment after it is asked for, and then says so itself.
    await read()
    clearTimeout(timer)
    timer = setTimeout(read, 1500)
    if (why) part('[data-why]').textContent = why
    return answer.ok
  } catch {
    if (of === key) {
      sending = ''
      drawn = ''
      await read()
      part('[data-why]').textContent = 'The dashboard is not answering, so that was not sent. Try again.'
    }
    return false
  }
}

document.addEventListener('click', event => {
  const opener = event.target.closest('button[data-triage]')
  if (opener) {
    key = opener.dataset.triage
    drawn = sending = ''
    going = true
    asking = false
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
  sending = text
  box.value = ''
  bar()
  part('ol').append(make('li', 'mine', text), waiting('sending', Date.now()))
  part('ol').lastElementChild.scrollIntoView({ block: 'nearest' })
  const taken = await press('say', text)
  // One that was not taken goes back where it was typed, unless more was typed since.
  if (!taken && of === key && !box.value) box.value = text
  store.set(`qm:draft ${of}`, taken ? '' : text)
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
