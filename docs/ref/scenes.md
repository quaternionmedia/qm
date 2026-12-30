# Scenes

A scene is a graph with a place in space for everything in it: what is inside
what, how much each thing holds, and what is tied to what. It is one JSON
document, `scene/1`. Every view in three dimensions reads it and works out
nothing of its own, so two views of one graph show the same thing in the same
place.

`ci/scene.py` makes a scene when it is asked for one, and no scene is
committed. The [splash page](ci/demos.md#the-splash-page)'s **Space** panel asks
for them and draws them in a browser. A view that is not a page asks the same
server, or runs the command. A scene packed into an application is made when
the application is built, and is no more tracked than the rest of the build.

```sh
uv run qm scene                              # every scene there is
uv run qm scene project/rad/code             # one, as JSON
uv run qm scene project/rad/code --out FILE  # into a file, for a view that is not a page
uv run qm scene --check FILE                 # is a file a sound scene?
```

## Which there are

| The id | It is | It is made from | It is there |
|---|---|---|---|
| `index/estate` | every family and its repositories | the roster, the family [record](../ref/glossary.md#record){ .glossary-term }, and the contracts and links registries | always |
| `family/<name>/estate` | one family, the families within it, and what its repositories are linked to | the same | always |
| `project/<name>/code` | its directories, files and symbols | its clone, by codecartographer's own command | where the repository is public, on the roster and cloned beside this one, and codecartographer's clone has its environment |
| `live/...` | the [harness](../ref/glossary.md#harness){ .glossary-term }'s capabilities and topologies, and the words of each language | codecartographer's own answer | while it is serving |

**Nothing here reads a generated file.** The families are what a person wrote,
as it stands in this checkout. What only the host knows, such as whether a
repository is archived, is in no scene. A private repository has its reference
and nothing said of it.

**Code is one commit's.** It is the default branch as the clone last fetched it,
so nothing uncommitted is in it, and `source` gives the commit, its date and
when it was read. It is as current as the last fetch, which the **Repositories**
panel repeats. A commit is read once while a server runs. Reading a large
repository takes a minute or more, and the panel says that it is reading.
Imports, and modules from elsewhere, are left out and counted in `says`.

## What a scene says

| Field | It is |
|---|---|
| `schema` | `scene/1` |
| `id`, `title` | its address, and its name for a person |
| `says` | what the graph says of its own limits, to be shown with it |
| `source` | `from`, what it was made from; `read_at`, when; and for code the `repo`, the `commit` and `committed_at` |
| `size` | the radius of the sphere, about the origin, that holds everything |
| `left_out` | how many edges named a node the graph lacks |
| `nodes` | everything there is, each after the node that holds it |
| `links` | every tie: `from`, `to`, `kind`, and `dashed` and `colour` where the graph drew it so |

A node:

| Field | It is |
|---|---|
| `id`, `label`, `kind` | its address, its name, and what sort of thing it is |
| `in` | the id of the node that holds it, or null |
| `at`, `size` | its centre, as x, y and z with y up, and its radius |
| `parts` | how many nodes it holds directly |
| `within` | how many it holds in all |
| `levels` | how many levels are under it |
| `ties` | how many links cross its edge, its own and those of what it holds |
| `colour` | the graph's own colour for it, where it has one |
| `note` | a line about it, where the graph has one |
| `opens` | the id of another scene that is this same thing in more detail |

**The measure is counts.** `parts`, `within`, `levels` and `ties` are four
different answers to how much there is to a thing, and nothing adds them
together: a number that did would hide which of them is large.

**A node can stand for a whole graph.** What it holds is inside its sphere, to
any depth. `opens` goes further: it names a scene of its own.

**A place means nothing but nesting.** Distance is what the packing left, and
says nothing of how close two things are. The same graph is always placed the
same way.

**A kind a graph leaves out** is `unstated`. An edge with no kind, from a node
drawn shallower than the one it reaches, is read as holding it: that is how
codecartographer joins a file to its symbols.

## What a view does with one

- **It opens and closes.** A closed node stands for everything in it. A link is
  drawn between whatever stands for its ends; those between the same two are
  gathered and counted, and one inside a single closed node is not drawn.
- **A gathered link is dashed only when all it gathers are**, and has a colour
  only when they share one.
- **It starts with whole levels open**, from the outside in, while no more than
  sixty nodes are in sight.
- **A link from a node to itself has no line.** The view says it in words.
- **It has a list of the same nodes**, opening and closing with the drawing,
  which is the way through by keyboard and the whole view where nothing can be
  drawn.
- **It shows `says` and `source`** with the drawing.

`ci/scene-vectors.json` holds a small graph, its scene, and the right answer to
each of these for it. A view answers the same ones in its own tests.
`ci/tests/test_scene.py` holds `ci/scene.py` and `ci/assets/space/core.js` to
them.

A new field a view may ignore leaves the schema as it is. A field that goes, or
means something else, is a new schema, and a view refuses one it does not know.

## The Space panel

| To | By keyboard | By pointer |
|---|---|---|
| Move along the list | the arrows, Home, End, or the first letters of a name | |
| Choose a node | moving to it | press it, in the list or the drawing |
| Open or close one | right and left arrows, or Enter | press its mark, or press it twice |
| Go into the graph it stands for | Enter, where it holds nothing here | **Go into it** |
| Come back | the browser's Back | the same |
| Turn the drawing | Tab to it, then the arrows | drag |
| Move nearer or farther | plus and minus | the wheel, once the drawing has been pressed |
| See all of it | Home, on the drawing | **All of it** |
| Leave the drawing for the list | Escape | |

The eye moves to what is chosen, and jumps there where the system asks for less
motion. **List alone** puts the drawing away, and a browser that refuses to draw
shows the list and says so. LibreWolf asks before it lets a page use WebGL, and draws
once it is allowed and the page is loaded again. The address names the scene, so a link to one can be
kept.

A closed node that holds something is a box, an open one is a shell round what
it holds, and one that holds nothing is a ball.

## Replace the drawing library

`ci/assets/space/three.module.min.js` is three.js 0.160.0, as published under
`build/` in its package.
`records/DRAFT-three-dimensions-in-a-browser-are-drawn-with-three.md` says why
it is that one. To replace it, put the new version's file there, change the
version here and in `REUSE.toml`, and run `uv run qm app --walk`.
