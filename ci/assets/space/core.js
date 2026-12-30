// What a scene shows once some of its nodes are open. It draws nothing and
// touches no page, so every view in three dimensions can hold itself to the
// same answers: `ci/scene-vectors.json` lists them, and `docs/ref/scenes.md`
// states the rules.

/** A scene with its nodes by id, and what each holds. */
export function index(scene) {
  const byId = new Map(scene.nodes.map(node => [node.id, node]))
  const inside = new Map([[null, []], ...scene.nodes.map(node => [node.id, []])])
  for (const node of scene.nodes) inside.get(node.in).push(node)
  return { scene, byId, inside }
}

/** What holds a node, outermost first, without the node. */
export function holders(ix, id) {
  const up = []
  for (let at = ix.byId.get(id).in; at !== null; at = ix.byId.get(at).in) up.unshift(at)
  return up
}

/** The nodes in sight, a holder before what it holds. */
export function shown(ix, open) {
  const found = []
  const visit = node => {
    found.push(node)
    if (open.has(node.id)) ix.inside.get(node.id).forEach(visit)
  }
  ix.inside.get(null).forEach(visit)
  return found
}

/** The node in sight that stands for this one: itself, or the outermost of
 * its holders that is closed. */
export function standsFor(ix, open, id) {
  return holders(ix, id).find(up => !open.has(up)) ?? id
}

function gather(pairs) {
  const found = new Map()
  for (const [from, to, link] of pairs) {
    const key = JSON.stringify([from, to])
    const one = found.get(key) || { from, to, count: 0, dashed: true, kinds: [],
      colour: link.colour ?? null }
    one.count += 1
    if (one.colour !== (link.colour ?? null)) one.colour = null
    one.dashed = one.dashed && Boolean(link.dashed)
    if (!one.kinds.includes(link.kind)) one.kinds.push(link.kind)
    found.set(key, one)
  }
  return [...found.values()]
}

/** The links in sight: each drawn between what stands for its ends, those
 * between the same two gathered and counted, those inside one closed node left
 * out. One is dashed when every link it gathers is, and has a colour when they
 * all have that one. */
export function ties(ix, open) {
  return gather(ix.scene.links
    .map(link => [standsFor(ix, open, link.from), standsFor(ix, open, link.to), link])
    .filter(([from, to]) => from !== to))
}

/** The links that leave one node, or anything inside it, gathered by what
 * stands for their far ends. The node itself stands for its own side. */
export function tiesOf(ix, open, id) {
  const within = end => end === id || holders(ix, end).includes(id)
  return gather(ix.scene.links
    .map(link => [link, within(link.from), within(link.to)])
    .filter(([, from, to]) => from !== to)
    .map(([link, from]) => from ? [id, standsFor(ix, open, link.to), link]
      : [standsFor(ix, open, link.from), id, link]))
}

/** The kinds of link a node has with itself, which no line can draw. */
export function loops(ix, id) {
  return [...new Set(ix.scene.links.filter(link => link.from === id && link.to === id)
    .map(link => link.kind))]
}

/** What is open to begin with: whole levels from the outside in, while no more
 * than `most` nodes are in sight. A level too wide to show whole stays shut. */
export function atFirst(ix, most = 60) {
  const open = new Set()
  let level = ix.inside.get(null)
  for (let count = level.length; ;) {
    const next = level.flatMap(node => ix.inside.get(node.id))
    count += next.length
    if (!next.length || count > most) return open
    for (const node of level) if (node.parts) open.add(node.id)
    level = next
  }
}
