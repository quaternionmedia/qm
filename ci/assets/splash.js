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
 * thing pressed here ended: its row may be out of sight. */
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
