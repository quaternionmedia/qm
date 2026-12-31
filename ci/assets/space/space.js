// The Space panel: one scene, drawn in three dimensions beside a list of the
// same nodes. `ci/scene.py` makes the scene, `core.js` says what is in sight,
// and this draws both. Everything the drawing says, the list says too: it is
// the way through by keyboard, and the whole panel where nothing can be drawn.
import { atFirst, holders, index, loops, shown, ties, tiesOf } from './core.js'

const main = document.querySelector('main[data-dock]')
const panel = document.querySelector('section[data-panel="space"]')
const part = name => panel.querySelector(`[data-space="${name}"]`)
const [pick, trail, said, view, list, about, alone] =
  ['pick', 'trail', 'said', 'view', 'list', 'about', 'alone'].map(part)
const still = matchMedia('(prefers-reduced-motion: reduce)')
const make = (tag, words = '', more = {}) => Object.assign(document.createElement(tag),
  { textContent: words, ...more })
const FIRST = 'index/estate'

let ix = null          // the scene, indexed
let open = new Set()
let chosen = null      // a node's id
let space = null       // the drawing, or null where there is none
let asked = 0
const kept = new Map()  // a scene's id -> what was open in it, and chosen

const many = (n, one, more = `${one}s`) => `${n} ${n === 1 ? one : more}`
const holds = node => node.parts > 0

/** A node's measure in words. Four counts, and never one score. */
function measure(node) {
  const inside = !holds(node) ? 'Holds nothing'
    : `Holds ${node.parts} directly` + (node.within > node.parts
      ? `, ${node.within} in all, ${node.levels} levels deep` : '')
  return `${inside}. ${node.ties ? many(node.ties, 'link leaves', 'links leave') : 'No link leaves'} it.`
}

// ---- the list --------------------------------------------------------------

const rows = () => [...list.children]
const rowOf = id => rows().find(row => row.dataset.id === id)

function writeList() {
  const focused = list.contains(document.activeElement)
  list.replaceChildren(...shown(ix, open).map(node => {
    const mates = ix.inside.get(node.in)
    const row = make('li')
    row.dataset.id = node.id
    row.setAttribute('role', 'treeitem')
    row.setAttribute('aria-level', holders(ix, node.id).length + 1)
    row.setAttribute('aria-setsize', mates.length)
    row.setAttribute('aria-posinset', mates.indexOf(node) + 1)
    if (holds(node)) row.setAttribute('aria-expanded', open.has(node.id))
    row.style.paddingInlineStart = `${holders(ix, node.id).length * 14 + 22}px`
    row.append(make('span', node.label), ' ',
      make('small', node.kind + (holds(node) ? `, holds ${node.within}` : '')))
    return row
  }))
  markList()
  if (focused) rowOf(chosen)?.focus({ preventScroll: true })
}

function markList() {
  for (const row of rows()) {
    const on = row.dataset.id === chosen
    row.setAttribute('aria-selected', on)
    row.tabIndex = on ? 0 : -1
  }
}

function writeAbout() {
  const node = ix.byId.get(chosen)
  const button = (words, act) => make('button', words, { type: 'button', onclick: act })
  const acts = make('div', '', { className: 'acts' })
  if (holds(node)) acts.append(button(open.has(node.id) ? 'Close it' : 'Open it', () => toggle(node.id)))
  if (node.opens) acts.append(button('Go into it', () => goInto(node)))
  const repository = node.opens?.match(/^project\/(.+)\/[^/]+$/)?.[1]
  if (repository && document.getElementById(`system-${repository}`)) {
    acts.append(make('a', 'About the repository', { href: `#system-${repository}` }))
  }
  const near = tiesOf(ix, open, node.id).map(tie => {
    const out = tie.from === node.id
    const other = ix.byId.get(out ? tie.to : tie.from)
    const row = make('li', out ? 'to ' : 'from ')
    row.append(button(other.label, () => { choose(other.id, true); rowOf(other.id).focus() }),
      make('small', ` ${tie.kinds.join(', ')}${tie.count > 1 ? `, ${tie.count} links` : ''}`))
    return row
  })
  const links = make('ul')
  links.append(...near, ...loops(ix, node.id).map(kind => make('li', `to itself, ${kind}`)))
  about.replaceChildren(make('h3', node.label), make('p', `${node.kind}. ${measure(node)}`),
    ...(node.note && node.note !== node.label ? [make('p', node.note, { className: 'note' })] : []),
    acts, ...(links.children.length ? [make('h4', 'What it is tied to'), links] : []))
  const up = holders(ix, node.id).map(id => ix.byId.get(id))
  trail.replaceChildren(...up.flatMap(one => [button(one.label, () => {
    choose(one.id, true); rowOf(one.id).focus()
  }), ' \u203a ']), node.label)
}

function toggle(id, way = !open.has(id)) {
  const node = ix.byId.get(id)
  if (!holds(node) || way === open.has(id)) return
  if (way) open.add(id)
  else {
    open.delete(id)
    if (holders(ix, chosen).includes(id)) chosen = id
  }
  said.textContent = `${node.label} ${way ? `open, ${node.parts} inside` : 'closed'}`
  writeList()
  writeAbout()
  space?.show()
  space?.look(way ? node : ix.byId.get(chosen), way)
}

function choose(id, look = false) {
  for (const up of holders(ix, id)) if (!open.has(up)) { open.add(up); chosen = null }
  if (chosen === null) { chosen = id; writeList(); space?.show() }
  chosen = id
  markList()
  rowOf(id).scrollIntoView({ block: 'nearest' })
  writeAbout()
  space?.mark()
  if (look) space?.look(ix.byId.get(id))
}

const address = id => `#space=${encodeURIComponent(id)}`

/** To another scene, so that Back comes to this one, whatever the address said. */
function go(id) {
  if (ix && named() !== ix.scene.id) history.pushState(null, '', address(ix.scene.id))
  location.hash = address(id)
}
const goInto = node => go(node.opens)

list.addEventListener('click', event => {
  const row = event.target.closest('li')
  if (!row) return
  // The mark that opens it is drawn in the room before the name.
  const mark = event.clientX < row.firstChild.getBoundingClientRect().left
  choose(row.dataset.id, true)
  rowOf(row.dataset.id).focus()
  if (mark) toggle(row.dataset.id)
})
list.addEventListener('dblclick', event => {
  const row = event.target.closest('li')
  if (row) act(ix.byId.get(row.dataset.id))
})

/** Open or close what holds something; go into what is only a way in. */
function act(node) {
  if (holds(node)) toggle(node.id)
  else if (node.opens) goInto(node)
}

let typed = ''
let typing = null
list.addEventListener('keydown', event => {
  if (event.ctrlKey || event.metaKey || event.altKey) return
  const all = rows()
  const at = all.findIndex(row => row.dataset.id === chosen)
  const node = ix.byId.get(chosen)
  const to = row => row && (choose(row.dataset.id, true), rowOf(chosen).focus())
  if (event.key === 'ArrowDown') to(all[at + 1])
  else if (event.key === 'ArrowUp') to(all[at - 1])
  else if (event.key === 'Home') to(all[0])
  else if (event.key === 'End') to(all[all.length - 1])
  else if (event.key === 'ArrowRight') {
    if (holds(node) && !open.has(node.id)) toggle(node.id, true)
    else if (holds(node)) to(all[at + 1])
  } else if (event.key === 'ArrowLeft') {
    if (open.has(node.id)) toggle(node.id, false)
    else if (node.in !== null) to(rowOf(node.in))
  } else if (event.key === 'Enter' || (event.key === ' ' && !typed)) act(node)
  else if (event.key.length === 1) {
    clearTimeout(typing)
    typing = setTimeout(() => { typed = '' }, 700)
    typed += event.key.toLowerCase()
    const from = typed.length > 1 ? at : at + 1
    to([...all.slice(from), ...all.slice(0, from)]
      .find(row => row.firstChild.textContent.toLowerCase().startsWith(typed)))
  } else return
  event.preventDefault()
})

// ---- the drawing -----------------------------------------------------------

const token = name => getComputedStyle(document.documentElement).getPropertyValue(`--qm-${name}`).trim()

/** The drawing, or a refusal the page can say. */
async function drawing() {
  const three = await import('./three.module.min.js')
  const canvas = view.querySelector('canvas')
  const names = part('names')
  const renderer = new three.WebGLRenderer({ canvas, antialias: true, alpha: true })
  const world = new three.Scene()
  const camera = new three.PerspectiveCamera(45, 1, 0.1, 1000)
  const lamp = new three.DirectionalLight(0xffffff, 2.2)
  lamp.position.set(0.5, 1, 1)
  camera.add(lamp)
  world.add(camera, new three.AmbientLight(0xffffff, 1.4))
  const ball = new three.IcosahedronGeometry(1, 2)
  const box = new three.BoxGeometry(1.15, 1.15, 1.15)
  const point = new three.ConeGeometry(0.35, 1.1, 8).translate(0, -0.55, 0).rotateX(Math.PI / 2)
  const cage = new three.EdgesGeometry(new three.IcosahedronGeometry(1, 1))
  const eye = { at: new three.Vector3(), far: 10, yaw: 0.5, pitch: 0.35 }
  let drawn = []           // what is in the world now, to be let go
  let picks = []           // the meshes a pointer can land on
  let sight = []           // the nodes in sight
  let moving = null
  let due = false
  let over = null
  const labels = new Map()

  const place = node => new three.Vector3(...node.at)

  function colour(node) {
    const found = new three.Color(node.colour || token('muted'))
    // A graph's colours are chosen for the dark scheme.
    if (document.documentElement.dataset.scheme === 'light') {
      const { h, s, l } = found.getHSL({})
      found.setHSL(h, s, Math.min(l, 0.38))
    }
    return found
  }

  const material = more => new three.MeshLambertMaterial(more)

  function solids(nodes, shape, stuff, scale = 1) {
    const mesh = new three.InstancedMesh(shape, stuff, nodes.length)
    const matrix = new three.Matrix4()
    nodes.forEach((node, i) => {
      const size = node.size * scale
      matrix.makeScale(size, size, size).setPosition(...node.at)
      mesh.setMatrixAt(i, matrix)
      mesh.setColorAt(i, colour(node))
    })
    mesh.userData.nodes = nodes
    mesh.computeBoundingSphere()
    return mesh
  }

  /** The links' own colours, or one hue for all of them. */
  const hues = (some, hue) => some.map(tie => hue ? new three.Color(hue) : colour(tie))

  function lines(some, stuff, hue) {
    const ends = some.flatMap(tie => [...ix.byId.get(tie.from).at, ...ix.byId.get(tie.to).at])
    const shape = new three.BufferGeometry()
    shape.setAttribute('position', new three.Float32BufferAttribute(ends, 3))
    shape.setAttribute('color', new three.Float32BufferAttribute(
      hues(some, hue).flatMap(one => [...one.toArray(), ...one.toArray()]), 3))
    const found = new three.LineSegments(shape, stuff)
    if (stuff.isLineDashedMaterial) found.computeLineDistances()
    return found
  }

  /** Which end a link points to: a cone where it meets the far node. */
  function points(some, hue) {
    const mesh = new three.InstancedMesh(point, new three.MeshBasicMaterial(), some.length)
    const colours = hues(some, hue)
    const dummy = new three.Object3D()
    some.forEach((tie, i) => {
      const [from, to] = [ix.byId.get(tie.from), ix.byId.get(tie.to)]
      const [a, b] = [place(from), place(to)]
      const way = b.clone().sub(a).normalize()
      dummy.position.copy(b).addScaledVector(way, -to.size)
      dummy.lookAt(b)
      dummy.scale.setScalar(Math.min(from.size, to.size))
      dummy.updateMatrix()
      mesh.setMatrixAt(i, dummy.matrix)
      mesh.setColorAt(i, colours[i])
    })
    return mesh
  }

  function clear() {
    for (const each of drawn) {
      world.remove(each)
      if (![ball, box, point, cage].includes(each.geometry)) each.geometry.dispose()
      each.material.dispose()
      each.dispose?.()
    }
    drawn = []
  }

  function show() {
    clear()
    sight = shown(ix, open)
    const shut = sight.filter(node => holds(node) && !open.has(node.id))
    const single = sight.filter(node => !holds(node))
    const wide = sight.filter(node => open.has(node.id))
    picks = [solids(single, ball, material()), solids(shut, box, material())]
    const shells = solids(wide, ball, material({
      transparent: true, opacity: 0.1, depthWrite: false, side: three.BackSide }))
    const tied = ties(ix, open)
    const near = tied.filter(tie => tie.from === chosen || tie.to === chosen)
    const rest = tied.filter(tie => !near.includes(tie))
    const reach = ix.scene.size
    for (const [some, hue] of [[rest, null], [near, token('accent')]]) {
      const faint = { vertexColors: true, transparent: true, opacity: hue ? 1 : 0.5 }
      drawn.push(lines(some.filter(tie => !tie.dashed), new three.LineBasicMaterial(faint), hue),
        lines(some.filter(tie => tie.dashed), new three.LineDashedMaterial(
          { ...faint, dashSize: reach / 60, gapSize: reach / 90 }), hue), points(some, hue))
    }
    const at = ix.byId.get(chosen)
    const ring = new three.LineSegments(cage, new three.LineBasicMaterial({
      color: token('accent'), transparent: true, opacity: open.has(chosen) ? 0.35 : 1 }))
    ring.position.set(...at.at)
    ring.scale.setScalar(at.size * 1.08)
    drawn.push(...picks, shells, ring)
    world.add(...drawn)
    draw()
  }

  /** Names over the drawing: the chosen, the pointed at, then the largest in
   * view, leaving out any that would cover another. */
  function write(wide, tall) {
    const want = []
    const middle = new three.Vector3()
    for (const node of sight) {
      middle.set(...node.at).applyMatrix4(camera.matrixWorldInverse)
      const away = -middle.z
      if (away <= 0) continue
      const half = node.size / away / Math.tan(camera.fov * Math.PI / 360) * tall / 2
      middle.applyMatrix4(camera.projectionMatrix)
      const x = (middle.x + 1) / 2 * wide
      // Above what it names, so the thing itself stays in sight.
      const y = (1 - middle.y) / 2 * tall - half - 10
      const first = node.id === chosen ? 2e9 : node.id === over ? 1e9 : 0
      if (!first && half < 5) continue
      if (x < 0 || x > wide || y < 0 || y > tall) continue
      want.push({ node, x, y, rank: first + half })
    }
    want.sort((a, b) => b.rank - a.rank)
    const kept = []
    for (const one of want) {
      const width = Math.min(one.node.label.length, 32) * 7 + 10
      const clear = kept.every(k => Math.abs(k.x - one.x) > (k.width + width) / 2
        || Math.abs(k.y - one.y) > 18)
      if (clear && kept.length < 60) kept.push({ ...one, width })
    }
    const ids = new Set(kept.map(one => one.node.id))
    for (const [id, label] of labels) if (!ids.has(id)) { label.remove(); labels.delete(id) }
    for (const { node, x, y } of kept) {
      let label = labels.get(node.id)
      if (!label) {
        label = make('span', node.label)
        labels.set(node.id, label)
        names.append(label)
      }
      label.classList.toggle('on', node.id === chosen)
      label.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -50%)`
    }
  }

  function render() {
    due = false
    const wide = view.clientWidth
    const tall = view.clientHeight
    if (!wide || !tall || !ix) return
    if (moving) {
      const t = Math.min(1, (performance.now() - moving.since) / 450)
      const ease = t * (2 - t)
      eye.at.lerpVectors(moving.from.at, moving.to.at, ease)
      eye.far = moving.from.far * (moving.to.far / moving.from.far) ** ease
      if (t === 1) moving = null
    }
    const flat = Math.cos(eye.pitch) * eye.far
    camera.position.set(Math.sin(eye.yaw) * flat, Math.sin(eye.pitch) * eye.far,
      Math.cos(eye.yaw) * flat).add(eye.at)
    camera.lookAt(eye.at)
    camera.aspect = wide / tall
    camera.near = eye.far / 500
    camera.far = eye.far + ix.scene.size * 4 + eye.at.length()
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
    renderer.setSize(wide, tall, false)
    renderer.render(world, camera)
    write(wide, tall)
    canvas.dataset.nodes = sight.length
    if (moving) draw()
  }

  function draw() {
    if (!due) { due = true; requestAnimationFrame(render) }
  }

  function move(at, far) {
    const to = { at, far }
    if (still.matches) { moving = null; eye.at.copy(at); eye.far = far }
    else moving = { from: { at: eye.at.clone(), far: eye.far }, to, since: performance.now() }
    draw()
  }

  /** Far enough back for a sphere of this size to fit whichever way is narrower. */
  const fit = size => {
    const narrow = Math.min(1, view.clientWidth / Math.max(1, view.clientHeight))
    return Math.max(size, 1.5) / Math.sin(camera.fov * Math.PI / 360) / Math.max(narrow, 0.3) * 1.08
  }
  const whole = () => move(new three.Vector3(), fit(ix.scene.size))
  /** Turn to a node: near enough to see it whole, or with what is round it. */
  function look(node, closely = false) {
    const round = node.in === null ? ix.scene.size : ix.byId.get(node.in).size
    move(place(node), fit(closely ? node.size : Math.max(node.size, Math.min(round, node.size * 6))))
  }
  function turn(yaw, pitch) {
    eye.yaw += yaw
    eye.pitch = Math.max(-1.5, Math.min(1.5, eye.pitch + pitch))
    draw()
  }
  function nearer(by) {
    moving = null
    eye.far = Math.max(2, Math.min(fit(ix.scene.size) * 3, eye.far * by))
    draw()
  }

  const ray = new three.Raycaster()
  function under(event) {
    const bounds = canvas.getBoundingClientRect()
    ray.setFromCamera(new three.Vector2(
      (event.clientX - bounds.left) / bounds.width * 2 - 1,
      1 - (event.clientY - bounds.top) / bounds.height * 2), camera)
    const [hit] = ray.intersectObjects(picks, false)
    return hit ? hit.object.userData.nodes[hit.instanceId] : null
  }

  let held = null
  canvas.addEventListener('pointerdown', event => {
    held = { x: event.clientX, y: event.clientY, moved: 0 }
    canvas.setPointerCapture(event.pointerId)
  })
  canvas.addEventListener('pointermove', event => {
    if (held) {
      const [x, y] = [event.clientX - held.x, event.clientY - held.y]
      held = { x: event.clientX, y: event.clientY, moved: held.moved + Math.abs(x) + Math.abs(y) }
      if (held.moved > 4) turn(-x * 0.008, y * 0.008)
      return
    }
    const id = under(event)?.id ?? null
    if (id !== over) { over = id; canvas.classList.toggle('over', Boolean(id)); draw() }
  })
  canvas.addEventListener('pointerup', event => {
    if (held && held.moved <= 4) { const node = under(event); if (node) choose(node.id) }
    held = null
  })
  canvas.addEventListener('pointercancel', () => { held = null })
  canvas.addEventListener('dblclick', event => { const node = under(event); if (node) act(node) })
  // Only once it has the focus, so a page scrolling past is not caught.
  canvas.addEventListener('wheel', event => {
    if (document.activeElement !== canvas) return
    event.preventDefault()
    nearer(Math.exp(Math.sign(event.deltaY) * 0.12))
  }, { passive: false })
  canvas.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const does = {
      ArrowLeft: () => turn(-0.12, 0), ArrowRight: () => turn(0.12, 0),
      ArrowUp: () => turn(0, 0.12), ArrowDown: () => turn(0, -0.12),
      '+': () => nearer(0.85), '=': () => nearer(0.85), '-': () => nearer(1 / 0.85),
      Home: whole, Enter: () => act(ix.byId.get(chosen)),
      Escape: () => rowOf(chosen).focus(),
    }[event.key]
    if (!does) return
    event.preventDefault()
    does()
  })
  part('nearer').addEventListener('click', () => nearer(0.8))
  part('farther').addEventListener('click', () => nearer(1.25))
  part('whole').addEventListener('click', whole)
  canvas.addEventListener('webglcontextlost', () => { said.textContent = 'The drawing was lost. The list has all of it.' })
  new ResizeObserver(draw).observe(view)
  new MutationObserver(() => ix && show())
    .observe(document.documentElement, { attributeFilter: ['data-scheme'] })
  return { show, mark: show, look, whole, eye: () => ({ ...eye, at: eye.at.toArray(), moving: Boolean(moving) }) }
}

// ---- choosing a scene ------------------------------------------------------

async function read(url) {
  const answer = await fetch(url, { cache: 'no-store' })
  const body = await answer.json()
  if (!answer.ok) throw new Error(body.said || `the page's server answered ${answer.status}`)
  return body
}

const named = () => {
  const at = location.hash.match(/^#space=(.+)$/)
  return at && decodeURIComponent(at[1])
}

async function load(id) {
  const turn = ++asked
  said.textContent = /^project\//.test(id) ? 'Reading its code, which can take a minute' : 'Reading'
  try {
    const scene = await read(`/scene.json?of=${encodeURIComponent(id)}`)
    if (turn !== asked) return
    if (!scene.nodes.length) throw new Error('this graph has nothing in it')
    if (ix) kept.set(ix.scene.id, { open, chosen })
    ix = index(scene)
    // As it was left, for whoever goes into a node and comes back.
    const was = kept.get(id)
    open = new Set(was ? [...was.open].filter(one => ix.byId.has(one)) : atFirst(ix))
    chosen = was && ix.byId.has(was.chosen) && holders(ix, was.chosen).every(up => open.has(up))
      ? was.chosen : scene.nodes[0].id
    pick.value = id
    writeList()
    writeAbout()
    const from = scene.source
    part('says').textContent = [scene.says,
      scene.left_out ? `${many(scene.left_out, 'edge names', 'edges name')} something the graph lacks, and are left out.` : '',
      `From ${from.from}`
      + (from.commit ? `: ${from.repo} at ${from.commit.slice(0, 7)}, of ${from.committed_at.slice(0, 10)}` : '')
      + (from.read_at ? `. Read ${new Date(from.read_at).toLocaleString()}` : '') + '.'].filter(Boolean).join(' ')
    said.textContent = `${scene.title}: ${many(scene.nodes.length, 'node')}, ${many(scene.links.length, 'link')}`
    list.setAttribute('aria-label', scene.title)
    space?.show()
    space?.whole()
  } catch (error) {
    if (turn === asked) said.textContent = `Not drawn: ${error.message}`
  }
}

async function offer() {
  const { scenes } = await read('/scenes.json')
  const groups = new Map()
  for (const scene of scenes) {
    if (!groups.has(scene.group)) groups.set(scene.group, make('optgroup', '', { label: scene.group }))
    groups.get(scene.group).append(make('option', scene.title, { value: scene.id }))
  }
  pick.replaceChildren(...groups.values())
  if (ix) pick.value = ix.scene.id
}

function arrange() {
  panel.classList.toggle('alone', alone.checked || !space)
}

/** Everything waits until the panel is first in sight, as most visits to the
 * page never open it. */
let begun = false
async function begin() {
  if (begun) return
  begun = true
  said.textContent = 'Reading'
  try { alone.checked = localStorage.getItem('qm:space:alone') === 'yes' } catch { /* not kept */ }
  try { space = await drawing() } catch {
    part('refused').hidden = false
    alone.disabled = true
  }
  arrange()
  try { await offer() } catch (error) { said.textContent = `Not read: ${error.message}` }
  await load(named() || FIRST)
  panel.dataset.ready = ''
}

pick.addEventListener('change', () => go(pick.value))
alone.addEventListener('change', () => {
  try { localStorage.setItem('qm:space:alone', alone.checked ? 'yes' : 'no') } catch { /* not kept */ }
  arrange()
})
async function follow() {
  if (!named()) return
  main.dispatchEvent(new CustomEvent('dock:show', { detail: 'space' }))
  if (begun && ix?.scene.id !== named()) {
    await load(named())
    rowOf(chosen)?.focus()
  }
}
addEventListener('hashchange', follow)
addEventListener('focus', () => { if (begun) offer().catch(() => {}) })
new IntersectionObserver(seen => { if (seen.some(one => one.isIntersecting)) begin() }).observe(panel)
follow()

// For a walk of the page: where the eye is.
panel.eye = () => space?.eye()
