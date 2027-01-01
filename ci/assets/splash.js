// What the dashboard's buttons do. The page is drawn by `ci/splash.py`, which
// decides what is offered; this sends a press and reads the page again until
// what was started has ended. `ci/manage.py` holds every refusal.
const main = document.querySelector('main[data-dock]')
const notice = Object.assign(document.createElement('p'), { id: 'said' })
notice.setAttribute('role', 'status')
document.body.append(notice)
const running = () => document.querySelector('[data-running]')
const pressed = new Set()
let timer = null

const again = () => main.dispatchEvent(new Event('dock:again'))

/** Read the page every second while something is under way, then say how each
 * press here ended: its row may be out of sight. */
function follow() {
  clearInterval(timer)
  timer = setInterval(() => {
    for (const id of pressed) {
      const row = document.querySelector(`[data-said="${CSS.escape(id)}"]`)
      if (!row || row.dataset.before) continue
      pressed.delete(id)
      notice.textContent = `${row.dataset.name || id}: ${row.textContent}`
    }
    if (running() || pressed.size) again()
    else clearInterval(timer)
  }, 1000)
}

document.addEventListener('click', async event => {
  const button = event.target.closest('button[data-act]')
  if (!button || button.getAttribute('aria-disabled')) return
  const { act, repository } = button.dataset
  button.setAttribute('aria-disabled', 'true')
  notice.textContent = ''
  // How the last press on it ended is not how this one does.
  document.querySelectorAll(`[data-said="${CSS.escape(repository)}"]`)
    .forEach(old => { old.dataset.before = 'true' })
  try {
    const answer = await fetch('/act', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ repository, act }),
    })
    const { said, ended } = await answer.json()
    if (!answer.ok) throw new Error(said)
    if (ended || repository === '*') notice.textContent = said
    else pressed.add(repository)
  } catch (error) {
    notice.textContent = `${repository === '*' ? 'Not done' : repository}: ${error.message}`
  }
  again()
  follow()
})
if (running()) follow()

// A press that shows a panel, and a place in it where it names one: the
// header's names, and the doors and links of Home.
document.addEventListener('click', event => {
  const button = event.target.closest('button[data-show]')
  if (!button) return
  main.dispatchEvent(new CustomEvent('dock:show', { detail: button.dataset.show }))
  const place = button.dataset.at && document.getElementById(button.dataset.at)
  if (!place) return
  place.scrollIntoView({ block: 'start' })
  place.focus({ preventScroll: true })
})

// On a first run Home comes forward once, whatever arrangement a browser kept.
try {
  if (document.querySelector('[data-first-run]') && !sessionStorage.getItem('qm:welcomed')) {
    sessionStorage.setItem('qm:welcomed', '1')
    main.dispatchEvent(new CustomEvent('dock:show', { detail: 'home' }))
  }
} catch { /* nothing is kept, so nothing is moved */ }

// What Triage still needs is drawn in Home; its own panel shows the same.
function needs() {
  const slot = document.querySelector('[data-triage-pane] [data-needs]')
  const from = document.querySelector('[data-panel="home"] [data-triage-needs]')
  if (!slot) return
  const fresh = from ? from.innerHTML : ''
  if (slot.dataset.drawn === fresh) return
  slot.dataset.drawn = fresh
  slot.innerHTML = fresh
}
main.addEventListener('dock:read', needs)
needs()

// A note's way back to the entry it was kept beside, in To do.
document.addEventListener('click', event => {
  const button = event.target.closest('button[data-entry]')
  if (!button) return
  const entry = [...document.querySelectorAll('button[data-triage]:not([data-note])')]
    .find(press => press.dataset.triage === button.dataset.entry)
  if (!entry) { notice.textContent = 'To do no longer holds that entry.'; return }
  main.dispatchEvent(new CustomEvent('dock:show', { detail: 'todo' }))
  for (let fold = entry.closest('details'); fold; fold = fold.parentElement.closest('details')) fold.open = true
  entry.scrollIntoView({ block: 'center' })
  entry.focus({ preventScroll: true })
})
