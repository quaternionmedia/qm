// The standard window: a page's panels in one Golden Layout dock.
//
// `ci/dock.py` writes the page this reads. Every `<section data-panel>` in
// `<main data-dock>` is a panel. At 768px and wider they are tabs in a dock;
// below that, and without this script, they are the page, one after another.
// A panel is moved between the two and never built twice, so its scroll and
// whatever is typed in it survive.
import { GoldenLayout, LayoutConfig } from './golden-layout.js'

const main = document.querySelector('main[data-dock]')
const wide = matchMedia('(min-width: 768px)')
const panels = new Map([...main.querySelectorAll('section[data-panel]')]
  .map(section => [section.dataset.panel, section]))
const titleOf = id => panels.get(id).dataset.title
const groupOf = id => panels.get(id).dataset.group || ''
// The groups in the order the page declares them; none where no panel names one.
const groups = [...new Set([...panels.keys()].map(groupOf).filter(Boolean))]
const key = `qm:dock:${main.dataset.dock}`
const seenKey = `${key}:seen`
const news = document.getElementById('fresh')
const button = document.getElementById('panels-button')
const menu = document.getElementById('panels-menu')
let gl = null
let host = null
let saving = null
let decorating = false
let fresh = []

const store = {
  get(name) { try { return localStorage.getItem(name) } catch { return null } },
  set(name, value) { try { localStorage.setItem(name, value) } catch { /* not kept */ } },
  drop(name) { try { localStorage.removeItem(name) } catch { /* nothing kept */ } },
}

// ---- the arrangement ----------------------------------------------------

const component = id => ({ type: 'component', componentType: id, id, title: titleOf(id) })

/** `ci/dock.py`'s spelling of an arrangement, as Golden Layout's. */
function expand(node) {
  const kind = ['row', 'column', 'stack'].find(name => node[name])
  const content = node[kind].map(child => kind === 'stack' ? component(child) : expand(child))
  return { type: kind, content, ...(node.size ? { size: node.size } : {}) }
}

const builtIn = JSON.parse(main.dataset.layout)
const dressed = root => ({
  root,
  settings: { reorderEnabled: true },
  // Golden Layout adds up the least size of every tab in a stack, not the widest,
  // so these are small: six tabs at 220px would leave a divider nowhere to go.
  dimensions: { headerHeight: groups.length ? 46 : 30, borderWidth: 5, borderGrabWidth: 13, defaultMinItemWidth: '24px', defaultMinItemHeight: '12px' },
  // Without `close` Golden Layout also keeps a stack's last tab from closing or
  // moving, so it is on, and `dock.css` hides the button it adds.
  header: { popout: false, close: 'Close all', maximise: 'Maximise', minimise: 'Restore' },
})

const idsIn = node => node.type === 'component'
  ? [node.componentType] : (node.content || []).flatMap(idsIn)

/** The kept arrangement, or null where it names a panel this page lacks. */
function kept() {
  try {
    const layout = JSON.parse(store.get(key))
    const ids = idsIn(layout.root)
    const sound = ids.length && new Set(ids).size === ids.length && ids.every(id => panels.has(id))
    return sound ? layout.root : null
  } catch { return null }
}

function keep() {
  clearTimeout(saving)
  saving = setTimeout(() => {
    if (!gl || !gl.isInitialised) return
    const { root } = LayoutConfig.fromResolved(gl.saveLayout())
    if (root) store.set(key, JSON.stringify({ root }))
  }, 250)
}

function load(root) {
  gl.loadLayout(dressed(root))
}

/** The panels this browser has been shown in the dock, or null where it kept no list. */
function seen() {
  try {
    const ids = JSON.parse(store.get(seenKey))
    return Array.isArray(ids) ? ids : null
  } catch { return null }
}

/** Open each panel a kept arrangement has never been shown, behind the tab in
 * front, and say which. A panel is opened this way once: the list of what has
 * been shown then names it, so closing it lasts. An arrangement kept with no
 * list is taken to have been shown the panels it names. */
function welcome(saved) {
  const known = seen() || idsIn(saved)
  fresh = [...panels.keys()].filter(id => !known.includes(id) && !gl.findFirstComponentItemById(id))
  const fronts = [...panels.keys()].map(id => gl.findFirstComponentItemById(id))
    .filter(item => item && item.parent.getActiveComponentItem() === item)
  fresh.forEach(place)
  for (const item of fronts) item.parent.setActiveComponentItem(item, false)
  announce()
}

function announce() {
  if (!news) return
  news.hidden = !fresh.length
  if (!fresh.length) return
  const names = fresh.map(id => {
    const name = Object.assign(document.createElement('button'), { type: 'button', textContent: titleOf(id) })
    name.dataset.fresh = id
    return name
  })
  const hide = Object.assign(document.createElement('button'), { type: 'button', textContent: 'Hide this' })
  hide.dataset.fresh = ''
  news.replaceChildren('New since this layout was kept: ', ...names.flatMap((name, i) => i ? [', ', name] : [name]),
    '. Each is open as a tab. Close one and it stays closed. ', hide)
}
news?.addEventListener('click', event => {
  const pressed = event.target.closest('button[data-fresh]')
  if (!pressed) return
  if (pressed.dataset.fresh && gl) {
    show(pressed.dataset.fresh)
    document.getElementById(`tab-${pressed.dataset.fresh}`)?.focus()
  } else { fresh = []; announce(); button.focus() }
})

// ---- the dock and the page it stands in for -----------------------------

function open() {
  host = document.createElement('div')
  host.className = 'dock'
  if (groups.length) host.dataset.grouped = ''
  main.after(host)
  main.hidden = true
  gl = new GoldenLayout(host)
  // Follow the window at once: the default waits until resizing stops.
  gl.resizeWithContainerAutomatically = true
  gl.resizeDebounceInterval = 0
  gl.resizeDebounceExtendedWhenPossible = false
  for (const id of panels.keys()) {
    gl.registerComponentFactoryFunction(id, container => {
      container.element.append(panels.get(id))
      // A closed panel waits in the page, which is hidden, until it reopens.
      container.on('beforeComponentRelease', () => main.append(panels.get(id)))
    })
  }
  gl.on('stateChanged', () => { keep(); decorate() })
  gl.on('activeContentItemChanged', decorate)
  gl.on('tabCreated', decorate)
  host.addEventListener('keydown', onKey)
  const saved = kept()
  try { load(saved || expand(builtIn)) } catch (error) {
    if (!saved) throw error
    store.drop(key)
    load(expand(builtIn))
  }
  if (saved && gl.findFirstComponentItemById(idsIn(saved)[0])) welcome(saved)
  store.set(seenKey, JSON.stringify([...panels.keys()]))
  button.hidden = false
}

function close() {
  closeMenu()
  button.hidden = true
  if (news) news.hidden = true
  clearTimeout(saving)
  // In the order the page declares them, whatever the dock did with them.
  for (const section of panels.values()) main.append(section)
  gl.destroy()
  host.remove()
  gl = host = null
  main.hidden = false
}

/** Bring a panel forward, back beside the panels it shares a stack with by
 * default if it was closed; never a second copy. */
function show(id) {
  const item = gl.findFirstComponentItemById(id) || place(id)
  const stack = item.parent
  if (gl.maximisedStack && gl.maximisedStack !== stack) gl.maximisedStack.minimise()
  stack.setActiveComponentItem(item, true)
}

/** Put a panel that is not in the dock beside the panels it shares a stack with by default. */
function place(id) {
  const mates = stacksOf(builtIn).find(stack => stack.includes(id)) || []
  const beside = mates.map(mate => gl.findFirstComponentItemById(mate)).find(Boolean)
  if (beside) beside.parent.addItem(component(id))
  else gl.addItem(component(id))
  return gl.findFirstComponentItemById(id)
}

const stacksOf = node => node.stack ? [node.stack] : (node.row || node.column).flatMap(stacksOf)

// ---- roles and keys, which Golden Layout does not give its tabs ----------

function decorate() {
  if (decorating) return
  decorating = true
  queueMicrotask(() => {
    decorating = false
    if (!gl) return
    host.dataset.open = [...panels.keys()].filter(id => gl.findFirstComponentItemById(id)).length
    for (const id of panels.keys()) {
      const item = gl.findFirstComponentItemById(id)
      const tab = item && item.tab && item.tab.element
      if (!tab) continue
      const front = item.parent.getActiveComponentItem() === item
      tab.id = `tab-${id}`
      tab.dataset.tab = id
      tab.setAttribute('role', 'tab')
      tab.setAttribute('aria-label', titleOf(id))
      tab.setAttribute('aria-selected', String(front))
      tab.setAttribute('aria-controls', `body-${id}`)
      tab.setAttribute('aria-keyshortcuts', 'Delete')
      tab.tabIndex = front ? 0 : -1
      tab.parentElement.setAttribute('role', 'tablist')
      tab.parentElement.setAttribute('aria-label', 'Panels')
      tab.querySelector('.lm_close_tab')?.setAttribute('aria-hidden', 'true')
      const body = item.container.element
      body.id = `body-${id}`
      body.setAttribute('role', 'tabpanel')
      body.setAttribute('aria-labelledby', tab.id)
    }
    // Over each stack, what its tabs are for, where they share one purpose or two.
    for (const header of host.querySelectorAll('.lm_header')) {
      const here = new Set([...header.querySelectorAll('.lm_tab[data-tab]')].map(tab => groupOf(tab.dataset.tab)))
      const named = groups.filter(group => here.has(group))
      if (named.length && named.length <= 2 && !here.has('')) header.dataset.group = named.join(' \u00b7 ')
      else delete header.dataset.group
    }
    for (const control of host.querySelectorAll('.lm_controls > :not(.lm_close)')) {
      control.setAttribute('role', 'button')
      control.setAttribute('aria-label', control.title || 'More tabs')
      control.tabIndex = 0
    }
  })
}

const step = (list, at, pressed) => ({
  ArrowRight: list[(at + 1) % list.length], ArrowDown: list[(at + 1) % list.length],
  ArrowLeft: list[(at - 1 + list.length) % list.length],
  ArrowUp: list[(at - 1 + list.length) % list.length],
  Home: list[0], End: list[list.length - 1],
}[pressed])

function onKey(event) {
  const press = event.key === 'Enter' || event.key === ' '
  const tab = event.target.closest('.lm_tab[data-tab]')
  if (tab) {
    const tabs = [...tab.parentElement.querySelectorAll('.lm_tab[data-tab]')]
    const next = step(tabs, tabs.indexOf(tab), event.key)
    if (press) { show(tab.dataset.tab); tab.focus() }
    else if (next) next.focus()
    else if (event.key === 'Delete') {
      gl.findFirstComponentItemById(tab.dataset.tab).close()
      button.focus()
    } else return
    event.preventDefault()
  } else if (press && event.target.closest('.lm_controls > [role="button"]')) {
    event.preventDefault()
    event.target.click()
  }
}

// ---- the Panels menu ------------------------------------------------------

const root = document.documentElement
const scheme = () => root.dataset.scheme || 'dark'

function openMenu(last) {
  const entry = (name, note, act) => {
    const item = document.createElement('button')
    item.type = 'button'
    item.setAttribute('role', 'menuitem')
    item.append(name)
    if (note) item.append(Object.assign(document.createElement('small'), { textContent: note }))
    item.addEventListener('click', () => { closeMenu(); act() })
    const row = document.createElement('li')
    row.setAttribute('role', 'none')
    row.append(item)
    return row
  }
  const rule = document.createElement('li')
  rule.setAttribute('role', 'separator')
  const other = scheme() === 'dark' ? 'light' : 'dark'
  const heading = group => {
    const row = Object.assign(document.createElement('li'), { className: 'heading', textContent: group })
    row.setAttribute('role', 'presentation')
    return row
  }
  const listed = id => entry(titleOf(id),
    !gl.findFirstComponentItemById(id) ? 'closed' : fresh.includes(id) ? 'new' : '',
    () => { show(id); setTimeout(() => document.getElementById(`tab-${id}`)?.focus()) })
  const ids = [...panels.keys()]
  menu.replaceChildren(
    ...(groups.length
      ? ['', ...groups].flatMap(group => {
        const mine = ids.filter(id => groupOf(id) === group)
        return mine.length ? [...(group ? [heading(group)] : []), ...mine.map(listed)] : []
      })
      : ids.map(listed)),
    rule,
    entry('Reset layout', '', () => {
      store.drop(key); load(expand(builtIn)); fresh = []; announce(); button.focus()
    }),
    entry(`Use the ${other} scheme`, '', () => {
      root.dataset.scheme = other; store.set('qm:scheme', other); button.focus()
    }))
  menu.hidden = false
  button.setAttribute('aria-expanded', 'true')
  const items = menu.querySelectorAll('button')
  items[last ? items.length - 1 : 0].focus()
}

function closeMenu() {
  menu.hidden = true
  button.setAttribute('aria-expanded', 'false')
}

button.addEventListener('click', () => menu.hidden ? openMenu() : closeMenu())
button.addEventListener('keydown', event => {
  if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return
  event.preventDefault()
  openMenu(event.key === 'ArrowUp')
})
menu.addEventListener('keydown', event => {
  const items = [...menu.querySelectorAll('button')]
  const next = step(items, items.indexOf(document.activeElement), event.key)
  if (next) { event.preventDefault(); next.focus() }
  else if (event.key === 'Escape') { closeMenu(); button.focus() }
  else if (event.key === 'Tab') closeMenu()
})
document.addEventListener('pointerdown', event => {
  if (!event.target.closest('.panels')) closeMenu()
}, true)

// ---- reading the page again -----------------------------------------------

// The page says how often. Each panel's contents are replaced in place, so the
// arrangement, the scroll and the focused link stand. Selected text, a command
// about to be copied, puts the swap off for three readings at most, so a
// forgotten selection cannot leave an old status standing.
let putOff = 0
// One reading at a time: a server slower than those who ask is not asked again
// until it has answered, and then once, for whoever asked meanwhile.
let asking = false
let asked = false
const still = new Map([...panels].filter(([, section]) => 'still' in section.dataset)
  .map(([id, section]) => [id, section.innerHTML]))
async function again() {
  if (asking) { asked = true; return }
  asking = true
  try { await read() } finally { asking = false }
  if (asked) { asked = false; again() }
}
async function read() {
  if (document.hidden) return
  if (String(getSelection()) && putOff < 3) { putOff += 1; return }
  putOff = 0
  const lost = document.getElementById('lost')
  try {
    const answer = await fetch(location.pathname, { cache: 'no-store' })
    if (!answer.ok) throw new Error(answer.status)
    const page = new DOMParser().parseFromString(await answer.text(), 'text/html')
    const name = item => item.dataset.hold || item.href
    const held = document.activeElement?.closest('section[data-panel]') && name(document.activeElement)
    for (const [id, section] of panels) {
      const fresh = page.querySelector(`section[data-panel="${CSS.escape(id)}"]`)
      if (!fresh || still.get(id) === fresh.innerHTML) continue
      if (still.has(id)) still.set(id, fresh.innerHTML)
      section.replaceChildren(...fresh.childNodes)
    }
    document.getElementById('status').replaceChildren(...page.getElementById('status').childNodes)
    if (held) [...document.querySelectorAll('section[data-panel] :is(a, [data-hold])')]
      .find(item => name(item) === held)?.focus({ preventScroll: true })
    lost.hidden = true
    main.dispatchEvent(new Event('dock:read'))
  } catch { lost.hidden = false }
}
main.addEventListener('dock:again', again)
main.addEventListener('dock:show', ({ detail }) => {
  if (gl) show(detail)
  else panels.get(detail).scrollIntoView()
})
if (main.dataset.refresh) {
  setInterval(again, Number(main.dataset.refresh) * 1000)
  document.addEventListener('visibilitychange', again)
}

// The query and its event can both report one crossing, so each asks what stands.
function follow() {
  if (wide.matches && !gl) open()
  else if (!wide.matches && gl) close()
}
wide.addEventListener('change', follow)
follow()
