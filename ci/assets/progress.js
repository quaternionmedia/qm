// The Progress panel's presses. `ci/progress.py` draws the panel; this asks it
// for another span or another scope, and asks again after each reading of the
// page, which draws the first view.
const main = document.querySelector('main[data-dock]')
const KEY = 'qm:progress'
let asking = 0
const panel = () => document.querySelector('section[data-panel="progress"] [data-progress]')

function chosen() {
  try { return JSON.parse(sessionStorage.getItem(KEY)) || {} } catch { return {} }
}

async function draw(choice) {
  const here = panel()
  if (!here) return
  try { sessionStorage.setItem(KEY, JSON.stringify(choice)) } catch { /* the choice lasts until the next reading */ }
  const asked = new URLSearchParams(Object.entries(choice).filter(([, value]) => value))
  // The first view is what the page draws, and a view still standing is left alone.
  if (![...asked].length || here.dataset.drawn === `${asked}`) return
  const mine = ++asking
  const answer = await fetch(`/progress.html?${asked}`)
  if (!answer.ok) return
  const page = new DOMParser().parseFromString(await answer.text(), 'text/html')
  if (mine !== asking) return        // a later press has asked since
  const fresh = page.querySelector('[data-progress]')
  // The press or the choice that asked keeps the focus in what replaces it.
  const held = here.contains(document.activeElement) && ['progressScale', 'progressAt', 'progressScope', 'progressTop']
    .find(name => name in document.activeElement.dataset)
  if (!fresh) return
  here.replaceChildren(...fresh.childNodes)
  here.dataset.drawn = `${asked}`
  const next = {
    progressScale: '[data-progress-scale][aria-pressed="true"]', progressScope: '[data-progress-scope]',
    progressTop: '[data-progress-top][aria-pressed="true"]',
  }[held]
  if (next) here.querySelector(next)?.focus({ preventScroll: true })
}

document.addEventListener('click', event => {
  const button = event.target.closest('[data-progress] button')
  if (!button || button.getAttribute('aria-disabled')) return
  const { progressScale: scale, progressAt: at, progressTop: top } = button.dataset
  // Another span starts from today; Earlier and Later move the one in view.
  // What full height stands for is kept across both.
  if (scale) draw({ ...chosen(), scale, at: '' })
  else if (at) draw({ ...chosen(), at })
  else if (top) draw({ ...chosen(), top })
})
document.addEventListener('change', event => {
  const select = event.target.closest('[data-progress-scope]')
  if (select) draw({ ...chosen(), scope: select.value })
})
main.addEventListener('dock:read', () => draw(chosen()))
draw(chosen())
