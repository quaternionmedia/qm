// The talk about one thing on the To do list. `ci/triage.py` holds it, and
// qmcp behind that; this opens it, draws it, and sends what is typed. Every
// word drawn is set as text, never as markup: a model wrote some of them.
const main = document.querySelector('main[data-dock]')
const part = name => document.querySelector(`[data-triage-pane] ${name}`)
const LABELS = { approve: 'Let it read', hold: 'Do not', again: 'Ask again', check: 'Check this answer' }
let key = null
let timer = null
let drawn = ''
let reached = ''

try { key = sessionStorage.getItem('qm:triage') } catch { /* not kept */ }

const line = (kind, text) => Object.assign(document.createElement('li'), { className: kind, textContent: text })

function draw(talk) {
  const open = talk.turns.length > 0 || talk.why
  part('[data-empty]').hidden = Boolean(open)
  part('[data-talk]').hidden = !open
  part('form').hidden = !talk.turns.length
  if (!open || drawn === JSON.stringify(talk)) return
  drawn = JSON.stringify(talk)
  part('h3').textContent = talk.id || talk.title || 'Triage'
  part('[data-where]').textContent = talk.where ? `The agent reads files in ${talk.where}.` : ''
  part('[data-why]').textContent = talk.why
  part('ol').replaceChildren(...talk.turns.flatMap((turn, at) => {
    const rows = [line('mine', turn.said || `On the list of ${talk.title}.`)]
    if (turn.answer) rows.push(line('theirs', turn.answer))
    for (const one of turn.checkers) {
      const row = line('theirs checker', `: ${one.reason}`)
      row.dataset.stands = one.stands
      row.prepend(Object.assign(document.createElement('b'), { textContent: `${one.name} ${one.stands}` }))
      rows.push(row)
    }
    const state = line(turn.answer ? 'state' : 'state wait', turn.status === 'asking'
      ? turn.checks
        ? 'The harness asks: may three readers check that answer against the files there? They cannot change them.'
        : 'The harness asks: may the model on this computer read the files there? It cannot change them.'
      : turn.answer && (turn.status === 'done' || turn.checkers.length) ? '' : turn.words)
    if (state.textContent) rows.push(state)
    if (turn.offers.length) {
      const acts = Object.assign(document.createElement('li'), { className: 'acts' })
      acts.append(...turn.offers.map(act => {
        const button = Object.assign(document.createElement('button'),
          { type: 'button', textContent: act === 'approve' && turn.checks ? 'Let them read' : LABELS[act] })
        button.dataset.say = act
        button.dataset.hold = `talk ${at} ${act}`
        return button
      }))
      rows.push(acts)
    }
    return rows
  }))
  // A new question or a new answer is brought into view; a word of progress is not.
  const at = `${talk.key} ${talk.turns.length} ${talk.turns.at(-1)?.status}`
  if (at !== reached) [...document.querySelectorAll('[data-triage-pane] ol .mine')].at(-1)?.scrollIntoView({ block: 'start' })
  reached = at
}

async function read() {
  clearTimeout(timer)
  if (!key) return
  const of = key
  try {
    const talk = await (await fetch(`/triage.json?of=${encodeURIComponent(of)}`, { cache: 'no-store' })).json()
    if (of !== key) return
    draw(talk)
    if (talk.going) timer = setTimeout(read, 1500)
  } catch { timer = setTimeout(read, 5000) }
}

async function press(act, text = '') {
  const of = key
  part('[data-why]').textContent = ''
  try {
    const answer = await fetch('/triage', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: of, act, text }),
    })
    const { said } = await answer.json()
    if (of !== key) return false
    // The act starts a moment after it is asked for, and then says so itself.
    await read()
    clearTimeout(timer)
    timer = setTimeout(read, 1500)
    if (said) {
      part('[data-empty]').hidden = true
      part('[data-talk]').hidden = false
      part('[data-why]').textContent = said
    }
    return answer.ok
  } catch (error) {
    part('[data-why]').textContent = error.message
    return false
  }
}

document.addEventListener('click', event => {
  const opener = event.target.closest('button[data-triage]')
  if (opener) {
    key = opener.dataset.triage
    drawn = ''
    try { sessionStorage.setItem('qm:triage', key) } catch { /* not kept */ }
    main.dispatchEvent(new CustomEvent('dock:show', { detail: 'triage' }))
    part('[data-empty]').hidden = true
    part('[data-talk]').hidden = false
    part('form').hidden = true
    part('h3').textContent = opener.getAttribute('aria-label').replace('Triage: ', '')
    part('[data-where]').textContent = 'Asking the harness.'
    part('ol').replaceChildren()
    part('h3').tabIndex = -1
    part('h3').focus()
    press('open')
    return
  }
  const button = event.target.closest('button[data-say]')
  if (!button || button.getAttribute('aria-disabled')) return
  button.setAttribute('aria-disabled', 'true')
  drawn = ''
  press(button.dataset.say)
})

document.addEventListener('submit', async event => {
  if (!event.target.closest('[data-triage-pane]')) return
  event.preventDefault()
  const box = part('textarea')
  const text = box.value.trim()
  if (text && await press('say', text)) box.value = ''
})
read()
