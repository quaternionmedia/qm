// Choosing a system, and finding one. `ci/systems.py` draws the Map, Inventory
// and System panels; the address says which system is chosen, so Back returns
// to the one before.
const main = document.querySelector('main[data-dock]')
const all = selector => [...document.querySelectorAll(`section[data-panel] ${selector}`)]
const sought = {}

const chosen = () => {
  const at = decodeURIComponent(location.hash.slice(1))
  return all('article[data-system]').find(article => article.id === at)
}

/** Draw the choice: its article alone, its chips, its links and their far ends. */
function mark() {
  const article = chosen()
  const id = article?.dataset.system
  for (const each of all('article[data-system]')) each.hidden = each !== article
  for (const hint of all('[data-none]')) hint.hidden = Boolean(article)
  const near = new Set([id])
  for (const link of all('.link')) {
    const on = id && (link.dataset.from === id || link.dataset.to === id)
    link.classList.toggle('on', Boolean(on))
    if (on) near.add(link.dataset.from).add(link.dataset.to)
  }
  for (const map of all('.map')) map.classList.toggle('chosen', Boolean(id))
  const chips = all('.chip')
  // One stop for Tab, and the arrows move between them.
  const stop = chips.find(chip => chip === document.activeElement)
    || chips.find(chip => chip.dataset.system === id) || chips[0]
  for (const chip of chips) {
    chip.classList.toggle('near', near.has(chip.dataset.system))
    chip.toggleAttribute('aria-current', chip.dataset.system === id)
    chip.setAttribute('tabindex', chip === stop ? '0' : '-1')
  }
}

function choose() {
  mark()
  const article = chosen()
  if (!article) return
  main.dispatchEvent(new CustomEvent('dock:show', { detail: 'system' }))
  article.querySelector('h3').focus()
}

function find() {
  const text = (sought.text || '').trim().toLowerCase()
  const rows = all('tr[data-row]')
  for (const row of rows) {
    row.hidden = !(row.textContent.toLowerCase().includes(text)
      && ['family', 'activity', 'roster'].every(key => !sought[key]
        || (key === 'family' ? row.dataset.family.split(' ') : [row.dataset[key]]).includes(sought[key])))
  }
  for (const count of all('[data-count]')) {
    count.textContent = `${rows.filter(row => !row.hidden).length} of ${rows.length}`
  }
}

document.addEventListener('input', event => {
  const { filter } = event.target.dataset
  if (!filter) return
  sought[filter] = event.target.value
  find()
})

/** The nearest chip in the direction pressed, along a row or to another. */
function beside(chip, key) {
  // By their middles: some browsers count an outline in a box, and the chip
  // with the focus has the wider one.
  const drawn = each => each.querySelector('rect').getBoundingClientRect()
  const from = drawn(chip)
  const middle = box => box.left + box.width / 2
  const centre = box => box.top + box.height / 2
  const across = key === 'ArrowLeft' || key === 'ArrowRight'
  const ahead = key === 'ArrowRight' || key === 'ArrowDown' ? 1 : -1
  const far = box => across ? (middle(box) - middle(from)) * ahead : (centre(box) - centre(from)) * ahead
  const aside = box => across ? Math.abs(centre(box) - centre(from)) : Math.abs(middle(box) - middle(from))
  return all('.chip').filter(other => other !== chip)
    .map(other => [other, drawn(other)])
    .filter(([, box]) => far(box) > 1 && (!across || aside(box) < 1))
    .sort(([, a], [, b]) => (across ? far(a) - far(b)
      : Math.round(far(a)) - Math.round(far(b)) || aside(a) - aside(b)))[0]?.[0]
}

document.addEventListener('keydown', event => {
  const chip = event.target.closest('.chip')
  if (chip && event.key.startsWith('Arrow')) {
    event.preventDefault()
    const next = beside(chip, event.key)
    if (next) { next.focus(); mark() }
  } else if (event.key === 'Escape' && event.target.closest('article[data-system]')) {
    const { system } = event.target.closest('article[data-system]').dataset
    main.dispatchEvent(new CustomEvent('dock:show', { detail: 'map' }))
    all('.chip').find(each => each.dataset.system === system)?.focus()
  }
})

// Choosing the system already chosen changes no address, and still shows it.
document.addEventListener('click', event => {
  const link = event.target.closest('a[href^="#system-"]')
  if (link && link.getAttribute('href') === location.hash) choose()
})
addEventListener('hashchange', choose)

// What is folded away stays as a person left it.
const unfolded = new Set()
document.addEventListener('toggle', ({ target }) => {
  if (target.dataset.fold) unfolded[target.open ? 'add' : 'delete'](target.dataset.fold)
}, true)

// A reading replaces what is in a panel; put the choice and the search back.
main.addEventListener('dock:read', () => {
  for (const fold of all('details[data-fold]')) fold.open = unfolded.has(fold.dataset.fold)
  for (const control of all('[data-filter]')) control.value = sought[control.dataset.filter] || ''
  find()
  mark()
})
mark()
if (chosen()) choose()
