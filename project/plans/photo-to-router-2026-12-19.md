# A photograph to the router, through an SVG: a plan

*A plan, dated. Nothing of it is built. Decided: the answers under
[Decided](#decided).*

## What this plans

A photograph becomes pieces in Read a drawing. Its shapes are found, each is named after
a word, and each stands up as a piece to design and print
([walkthrough 28](../../../../walkthrough/28-a-whiteboard-to-a-model.md)). None of those
pieces can be cut. A shape is kept as its word and a box, so the line round the shape is
gone before the router could follow it.

This plans **Cut a photograph**, a journey beside Read a drawing. A photograph's shapes
are traced as the lines round them. Those lines are kept as an SVG, and the SVG is cut on
the router. The SVG is the hand-off. It opens in a drawing program, and it comes back
changed. An SVG drawn anywhere else enters the journey at the same stage.

## The worked example

The worked example is a drawing on the garage's whiteboard: a closed freehand outline that
is none of the words, with a ring drawn inside it for a hole to hang the piece by. Its
walkthrough pages draw it, as page 28 draws its whiteboard, so what is traced is known.
Every page and test of every slice traces this one drawing. A real photograph of it is
the bench's.

## What is there to build on

| | |
|---|---|
| A picture pinned, squared and sized | A view of a site, its corners and its scale (`apothecary/routes/views.py`). `whiteboard.square` redraws a leaning whiteboard square (`apothecary/vision/whiteboard.py`), and `ScaleReference` sizes a picture (`apothecary/vision/models.py`) |
| Shapes found | The `plain`, `outline` and `stated` finders (`apothecary/vision/`). A `FoundShape` has a field `points` for its outline, and only `stated` fills it (`apothecary/vision/stated.py`). The others keep a family and a box, read from a picture shrunk to `WORKING_EDGE` (`apothecary/vision/plain.py`) |
| A line round a set of points | `geometry.outline`, which is the convex hull. It fills every hollow (`apothecary/vision/geometry.py`) |
| An SVG read | `paths.of_svg` and `paths.lines` (`apothecary/badges/paths.py`): every path's data as closed lines, holes by the nonzero rule, Y turned up. A `badge_set` plate takes it as a `path` mark, typed or read by SVG file… in Parameters (`apothecary/static/widgets/part_controls.js`) |
| An SVG cut | A plate whose one mark is a path cuts each of the path's closed lines as a groove, then cuts the plate round (`BadgeSetPart.cuts` with `made` plate, `apothecary/projects/parts/badge_set.py`) |
| Lines joined and offset | `Ink` (`apothecary/badges/ink.py`) and the planner's nesting (`apothecary/planner/nesting.py`), both over Clipper. `pyclipper` is a dependency |
| A router's cuts | `Pocket`, `Hole`, `Outline`, `Disc` and `Groove` (`apothecary/cam/models.py`), written by `toolpath.write` (`apothecary/cam/toolpath.py`). `Outline` is a rectangle and `Disc` a circle. `Groove` runs the tool's centre along a line |
| A toolpath previewed | From the file kept, by its G-code (`print_preview`, `apothecary/firmware/devices.py`). Any cut the writer writes is drawn |
| Measured and fed back | A named cut's `Feature`, inside or outside (`apothecary/cam/models.py`), and the allowance kept for a router and its bit (`apothecary/cam/measured.py`) |
| Stages to share | Read a drawing's Board and Picture, and Cut a badge's Toolpath, See, Send, Watch and Feedback (`apothecary/journeys.py`) |

Not there:

- A shape's own outline from a photograph, with its hollows and its holes.
- An SVG written from anything but a nest (`apothecary/planner/drawing.py`).
- An SVG's `transform`, `viewBox` and units, read. `paths.lines` scales a path to the size
  it is asked for, so a path's own size is not kept.
- A cut round an outline that is neither a rectangle nor a circle, offset by the tool's
  radius.
- A plate of any outline but a circle and a rounded rectangle
  ([the badges plan](badges-2026-12-17.md)).
- Any outline nested but a circle or a rectangle (`apothecary/planner/reading.py`).

## Decided

1. **Cut a photograph stands beside Read a drawing.** It shares Read a drawing's Board and
   Picture stages. Read a drawing keeps its Pieces stage, which hands to design. The two
   journeys end on different machines.
2. **The SVG is the hand-off between the picture and the router.** It is kept, drawn in a
   window and downloaded. An SVG from elsewhere enters at the same stage.
3. **A choice between workable ways is a field with a value it starts at.** How closely a
   line is traced, the resolution it is traced at, whether a shape is cut out or
   engraved, the side a line is cut on, and the hold are each a field.

## The journey

| Stage | What the page shows | Built by |
|---|---|---|
| Board | The whiteboard on the garage's wall, where a picture can lie | Read a drawing |
| Picture | A photograph pinned there, squared and sized | Read a drawing |
| Trace | Each shape's outline and its holes, drawn over the picture | Traced |
| SVG | The SVG at its size in millimetres, drawn in its window and offered as a download. An SVG dropped there takes its place | Written as an SVG, Read as it is drawn |
| Part | The traced part in Parameters: how it is cut, the stock, the tool and the depth, with what is finer than the tool drawn on it. It is saved as a variant | Engraved first, The traced part |
| Toolpath, See, Send, Watch, Feedback | As in Cut a badge | Cut a badge |

## How it goes

### Traced

The finder that found the shapes traces them. A traced line is the edge of the finder's
own mask. For `plain` that is the blob. For `outline` it is the middle of the stroke,
which is where the finder already sizes a shape. The edge is followed pixel by pixel at a
resolution of its own, finer than the one the finder reads at, and then simplified to
within a tolerance in millimetres. The outline fills `FoundShape.points`. A cut drawn
inside it fills `points` on its `Cut`, a field `Cut` gains. The points stay fractions of
the picture, as every position of a shape is.

### Written as an SVG

Each shape is one `<path>`. Its holes run the other way round, so the nonzero rule that
`paths.py` reads makes them holes. A sized picture writes millimetres: a `viewBox` in
millimetres, and a `width` and `height` in `mm`. An unsized picture writes fractions of
the picture and says so. The router's stages refuse it until the picture is sized. A
traced SVG read back by `paths.of_svg` gives the lines that were traced, which tests both
halves.

### Read as it is drawn

`of_svg` reads the `transform` of a path and of the groups round it, and the root's
`viewBox` and units. A file it cannot place is refused, and the refusal says what the
file holds. A path keeps its own size when it has one.

### Engraved first

Trace › To a plate puts the SVG on a `badge_set` plate as a `path` mark, saved as a
variant. Cut a badge's stages cut it as they stand. This is the first photograph the
router cuts, and it is engraved: the tool's centre runs along each line.

### Cut round an outline

`Profile` is a cut of `apothecary/cam/models.py`: a closed outline and its holes, cut
outside, inside or on the line, to a depth. The writer offsets the outline by the tool's
radius and the allowance with Clipper. An inside corner comes out as round as the tool.
The outline is cut in passes, as a disc is, and held by a skin or by tabs, as a nested
sheet is. A named profile is a `Feature`: outside, across X, for an outline, and inside,
across, for a hole.

### The traced part

`traced` is a part (`apothecary/projects/parts/traced.py`). Its numbers are an SVG's data
and its size, the stock, the tool, the depth and `cut_as`. Cut out, its cuts are a
`Profile` for each outline. Engraved, they are a `Groove` for each line. Its `problems`
say what is finer than the tool, from `Ink`, as a badge's do. Its SCAD is the outline
extruded, so it is drawn in the world. A variant of it is saved in git as a badge's is,
and what is measured of it is filed under that variant.

### In the page

Pictures gains Trace, and draws the outlines over the picture. An SVG window draws the
SVG, offers it as a download and takes a dropped file. To a plate and Cut hand the SVG
on. The journey stands in `apothecary/journeys.py`, with its words in `docs/tour.md`.

## What it costs

- A trace is as true as the picture is square and sized. A photograph taken at a slant
  traces a slanted outline unless it is squared first, and a whiteboard's corners are
  the only thing that squares one.
- An outline traced from pixels has steps. Simplifying takes them out, and it rounds a
  sharp corner by up to the tolerance.
- A drawn stroke has a width. A person who drew the outside edge of a shape gets a piece
  half a stroke smaller than drawn, since the middle of the stroke is traced.
- Engraving and cutting out make different pieces from one SVG. Engraving keeps every
  line. Cutting out leaves what is too narrow for the tool, and says where.
- A traced outline is seldom convex. Until the planner nests any outline, a traced piece
  is nested as its convex hull, and its hollows are wasted.

## To decide when it is built

- The tolerance and the trace resolution's starting values, from the drawn pictures and
  one real photograph.
- What `cut_as` starts at: cut out, or engraved.

## Slices

Each slice is one pull request with its tests and its walkthrough page.

1. **Traced.** Outlines and holes on the found shapes, on a hermetic page.
2. **Written as an SVG.** The SVG of a picture's shapes, `apothecary photo svg`, and a
   route that serves a view's SVG. Its page reads the SVG back through `paths.of_svg`.
3. **Read as it is drawn.** Transforms, the `viewBox` and units in `of_svg`, and a
   path's own size kept.
4. **Engraved first.** Trace › To a plate, and the plate cut through Cut a badge's stages
   against the simulated router.
5. **Cut round an outline.** `Profile`, written, checked in GRBL's dialect, cut on the
   simulated router and measured from its trace.
6. **The traced part.** `traced`, its problems, its SCAD and its variants.
7. **In the page.** Trace in Pictures, the SVG window and the journey, walked in a
   browser, with its pictures.
8. **At the bench.** The worked example photographed, cut on the real router and
   measured across, which is the only measure of a trace.

## What this is not

- Traced outlines nested on a sheet. That is the job planner's, once it nests any
  outline ([the job planner](job-planner-2026-12-17.md)).
- An area cleared as a pocket, and relief from a picture's shades.
- Arcs written as arcs. A curve is short straight pieces, as `paths.py` draws it.
- A phone that sends its photograph
  ([the whiteboard loop](whiteboard-loop-2026-11-09.md#what-it-leaves)).
