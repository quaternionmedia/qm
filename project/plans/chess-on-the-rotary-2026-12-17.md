# Chess on the rotary: a plan

*A plan, dated. Built: slice 1, the source brought in
([parts/chess](../../../../parts/chess/README.md)), slice 2, a pawn's profile read
([walkthrough page 69](../../../../walkthrough/69-a-pawns-profile-read.md)), and slice 3, a
profile turned ([walkthrough page 70](../../../../walkthrough/70-a-pawn-turned.md)). Nothing of it has been asked of a machine.
Built beside it: the rotary's indexed and wrapped toolpaths
([cam.md](../../../../docs/cam.md#on-the-rotary)), a machine switched between setups
([switching.md](../../../../docs/switching.md)), and a plan read and nested
([planner.md](../../../../docs/planner.md)). Decided: the answers under [Decided](#decided). Open:
everything under [Open](#open-for-the-slice-that-reaches-it).*

## What this plans

A demo for the router's fourth axis: chess pieces cut from round bar held in the rotary,
from the OpenSCAD of `quaternionmedia/scad-chess`.

The demo is to show three things:

1. **The rotary cutting.** Every box of the rotary's section of [the bench
   checklist](../bench-checklist.md#the-rotary-axis) is open. A chess piece is a shape
   everyone can judge by eye.
2. **A part from another repository, cut from its own source.** The shape cut is the
   shape its SCAD draws, and no second drawing of it is kept here.
3. **A job on round stock, planned before it is made.** A side of a set is sixteen
   pieces of six kinds, along several bars, with more than one bit. It is the second job
   [the job planner](job-planner-2026-12-17.md) would plan, and the first that is not
   sheet.

One pawn is a demo. A side is the same demo with harder pieces.

## The source

`quaternionmedia/scad-chess` is the one OpenSCAD chess set in the organisation
(`gh search code --owner quaternionmedia chess`). It is under CC BY 4.0, and its README
names the people it builds on. It is a submodule at `parts/chess/scad-chess`, pinned at
`ff6c6266`.

`chess_set.scad` lays one side on squares of 32 mm. It has `SCALE` for the whole set,
`$fn` for how many sides every piece has, and `CUTOUTS` for the rook. Each piece is a
file of its own. Each body is `rotate_extrude` of a profile in `profiles/`, an SVG drawn
on a page 10 mm by 40 mm.

| Piece | In a side | Its body | Besides its body |
|---|---|---|---|
| Pawn | 8 | `pawn_profile.svg`, revolved | Nothing |
| Rook | 2 | `rook_profile.svg`, revolved. The profile has a cup in its top | Wedges taken out of the rim, one at each of `cutouts` angles |
| Bishop | 2 | `bishop_profile.svg`, revolved | A slab 2 mm thick taken out of the head at a slant |
| Queen | 1 | `queen_profile.svg`, revolved | `queen_crown2.stl`, a mesh, stood on top |
| King | 1 | `king_profile_body.svg`, revolved | A cross: `king_profile_cross.svg` extruded 3 mm and stood on top |
| Knight | 2 | `knight_profile.svg`, revolved. It is the base alone | `horse3.stl`, a mesh: the horse |

Three things follow from the source as it is.

- **Only the pawn is a profile and nothing else.** Every other piece has a cut or an
  addition that no turning makes.
- **`$fn` is how many sides a piece has.** Its README shows 4 as square pieces, 6 as
  hexagonal and 64 or more as round. `chess_set.scad` is committed with `$fn = 6`, so
  the set as its source draws it is six-sided.
- **Its size is what OpenSCAD makes of its SVGs.** Its README says the pieces changed
  size between OpenSCAD versions. Each part's box is measured from a render by the
  OpenSCAD pinned here, and a test holds a render to it (`apothecary parts info
  chess_pawn`).

## What is there to build on

| | |
|---|---|
| The rotary | The kit as a part, the router's **rotary** slot, A turned and zeroed behind the latch, and **Set for the rotary** ([cnc.md](../../../../docs/cnc.md#the-rotary-axis)) |
| Round stock | `RoundStock`: a diameter and a length, held between the chuck and the tailstock. The work zero is on the axis, X 0 at the tailstock end (`apothecary/cam/models.py`) |
| Indexed cuts | `Flats`, flats round the stock, and `OnFaces`, a flat part's cuts on each face. A turns only with the tool clear of the stock (`apothecary/cam/rotary.py`) |
| Wrapped cuts | `Ring`, `Helix` and `Wrapped`: A turns while the tool cuts. `rotary.wrapped_feed` gives each line its F |
| A file that turns A | Kept, checked and started only where the rotary is fitted. Its turn is not held to one turn, and its preview is drawn wrapped onto the stock ([toolpath-preview.md](../../../../docs/toolpath-preview.md)) |
| Worked examples | `parts/rotary_coupon`, flats and a hole in each, and `parts/rotary_text`, a word drawn in Python from the strokes its toolpath follows. Each names its own bar among its numbers |
| The bit fitted | `service.fitted_to` holds a part's cuts to the end mill on the router and refuses a cut deeper than its cutting length (`apothecary/cam/service.py`) |
| Setups | The router ships *Flat table* and *Rotary*. A site keeps more of its own, and a bit is switched to from the site's rack ([switching.md](../../../../docs/switching.md)) |
| A plan | Pieces, stock, machines, and how each piece is made: `cut`, `printed` or `either` ([planner.md](../../../../docs/planner.md)) |
| A part from elsewhere | `parts/gridfinity` wraps a library kept as a submodule. A SCAD in a submodule is edited as an overlay beside it ([parts-authoring.md](../../../../docs/parts-authoring.md), [geometry-from-elsewhere.md](../../../../docs/geometry-from-elsewhere.md)) |
| A path read | `fontTools.svgLib.path` reads an SVG path's curves. fontTools is a dependency already |

Not there:

- **A toolpath from a mesh**, and a ball-nose bit. A tool is one end mill with a
  diameter and flutes ([cam.md](../../../../docs/cam.md#not-built)).
- **A second tool in one file.**
- **A cut on a face that passes the axis.** A face's cuts are held short of it
  (`rotary._on_faces`).
- **A cut into the end of the bar.** The tool stands across the axis and never along it.
- **Parting.** A `Ring` as deep as the stock's radius is left out, and said.
- **X zeroed alone on the pad.** The kit's manual zeroes X once the bar is in.
- **Round stock in a plan.** A plan's stock is sheets and filament. `apothecary plan
  read` of a plan that cuts `rotary_coupon` stops on an error and reads nothing, where a
  plan with problems is meant to be read.
- **Anything at the bench.** Every box of the rotary's section is open.

## Decided

1. **The source comes in as a submodule.** scad-chess stands under `parts/` as
   `parts/gridfinity` has its library: pinned to a commit, with a wrapper here for each
   piece. Its licence stays in its own repository.
2. **A body is turned, round.** A turns without stopping while the tool follows the
   profile. It is a new kind of cut, and the first the demo builds.
3. **The size is the source's, and it stays a number.** A piece is cut at `scale` 1 from
   a bar a little over 20 mm across. The scale and the bar are numbers of the piece, so a
   larger set from a wider bar is the same part at other numbers.
4. **What no turning makes is simplified, by an optional parameter.** The knight's horse
   and the queen's crown are meshes. With the parameter on, each is a shape the rotary
   cuts. With it off, the piece is the source's as it is, which a printer makes.
5. **A profile is read from OpenSCAD's own section of the piece.** OpenSCAD cuts the
   piece through its axis and the outline it writes is read. It is the shape and the
   size a render has, whatever the SVG's units and transforms. The cut is kept beside
   the piece's SCAD and read from there, and a test cuts it again wherever OpenSCAD is
   installed. So a toolpath is written with no OpenSCAD, and the walkthrough stays
   hermetic.

6. **Everything is doable with a 1 mm end mill.** A piece names its end mill among its
   numbers, 1 mm as shipped, and a cut is planned so that a bit that narrow makes it. A
   wider bit is a number changed.
7. **The end that faces the tailstock is a number of the piece**, the base as shipped.

## A body, turned

A body is its profile turned about the bar's axis.

The rotary turns A without stopping. The tool stands over the axis and steps along X,
and Z follows the profile. The bar is roughed in passes, each no deeper than the bit
allows, and then finished in one pass along the profile. It makes the round set, the
source at `$fn` 64.

- **The profile** is the piece's radius along its axis, read from OpenSCAD's section of
  it (`chess.profile`).
- **Each line's F** is `rotary.wrapped_feed`'s, so the feed along the surface holds as
  the radius changes.
- **A counts up.** The kit turns without end, and a file's turn is not held to one turn.
- **The bit's width is the narrowest hollow.** A flat end mill cuts a slope in steps as
  fine as X is stepped.
- **The preview** draws any file that turns A, and the simulated router has an A.

It is built as `Turned` ([cam.md](../../../../docs/cam.md#on-the-rotary)): a helix whose depth follows
the profile.

Two other ways were weighed, and each stays possible beside it.

| | Turned | Indexed on faces | In steps |
|---|---|---|---|
| How | A turns under the tool | The rotary turns to each face and stands still while the tool follows the profile | Cylinders, each a `Helix` at one depth with a `Ring` at each shoulder |
| What it makes | The round set | The six-sided set, the source as it is committed | A stepped likeness |
| In the CAM | Built | A new kind of cut | Nothing new |
| How A moves | With X, under load | Alone, the tool clear | With X, under load |
| What it asks of the rotary | A feed held across X and A | An angle turned to and held | A feed held across X and A |

## Besides the body

| Piece | The cut | On the rotary | Built |
|---|---|---|---|
| Rook | Slots in the rim | Wrapped: a line along the bar at each angle, as deep as the rim is thick | Yes, as slots with straight sides the bit's width. The source's are wedges |
| Rook | The cup in its top | None. It opens along the axis | On the flat table, as a `Hole` bored with the piece stood up. Or left solid |
| Bishop | The slanted slab | Indexed at one angle: a narrow bit along one straight line across the head, through it | No. It passes the axis. It is as wide as its bit, 2 mm at the source's size |
| King | The cross's plate | Indexed: two flats that leave the plate between them | Yes, `Flats` on two faces |
| King | The cross's outline | Indexed on the plate: its outline cut through, with a bit narrow enough for its inside corners | No. It passes the axis |
| Queen | The crown | From a mesh | No. Simplified |
| Knight | The horse | From a mesh | No. Simplified |

The parameter that simplifies the horse and the crown could carry the other rows too: a
rook left solid, a bishop without its slab, a king without its cross. Whether it does is
[open](#open-for-the-slice-that-reaches-it).

## The stock

**What the kit holds.** Its jaws hold 2 to 37 mm across mounted forward and 20 to 67 mm
reversed. With the tailstock it holds 20 to 195 mm of length. These are its manual's
figures, and none is checked at the machine. The manual's own sample job is cut from a
bar 18 mm across with a ball-nose bit 2 mm across.

**What the source asks.** A profile's page is 10 mm by 40 mm, so a piece at `scale` 1 is
about 20 mm across. The pawn is the shortest and the king, with its cross, the tallest
(`apothecary parts info chess_king`). The bar is a little wider than the piece, and the
jaws are mounted forward.

**The bar is the piece's own.** A part cut on the rotary names its bar among its
numbers, as the rotary coupon does. The garage keeps the rotary as fitted, with stock
40 mm across by 120 mm long (`apothecary machine show cnc_router`). Those two are the
part's defaults, and they are for a flat part cut on faces or wrapped.

**How many pieces a bar holds.** A piece takes its height along the bar. Between two
pieces a neck is left, at least the bit's width. The chuck takes a grip at one end, and
the tailstock's centre takes a land at the other. A plan taught bars counts it
([below](#what-the-planner-would-say)).

**What holds a piece while it is parted.** Nothing parts a piece on the machine. A piece
cut free under a turning bit is thrown. A neck is left, the bar is taken out, and each
piece is sawn off and its stub sanded by hand. One piece to a bar is the same with one
neck.

**Which end faces the tailstock.** The centre presses a dimple into the end it holds. A
base toward the tailstock hides the dimple under the piece, and puts the neck at the
head. A head toward the tailstock puts the neck under the base, where a sawn face is
sanded flat, and leaves the dimple in the crown.

## Bits and setups

The router is fitted with the end mill it ships with: 6 mm, two flutes, 20 mm of cutting
length. The site's rack holds no other (`apothecary machine show cnc_router`). So a
second bit is put on the rack before a plan can name it ([tool.md](../../../../docs/tool.md#the-rack)).

- **A body's hollows** are no narrower than the bit that cuts them. At the source's
  size, a 1 mm end mill reaches every hollow of the pawn but the bottom of the crease
  under its head ([walkthrough page 70](../../../../walkthrough/70-a-pawn-turned.md)).
- **A narrow bit is slow and short.** The toolpath says its time. The pawn's deepest cut
  is far past the cutting length a 1 mm end mill usually has, and the router refuses a
  cut deeper than the cutting length kept for the bit fitted.
- **A slot** is as wide as its bit: the rook's slots, the bishop's slab, the cross's
  inside corners. At the source's size the slab is 2 mm thick, and the others are not
  much wider.
- **A file holds one bit.** A piece that takes two bits is two files, with the bit
  changed by hand between them and Z zeroed again.

The changes by hand, in the order a bar goes:

1. Switch the router to *Rotary*, once. Bolt the rotary on and plug it into A-Motor.
2. Arm, and press **Set for the rotary**, once.
3. Clamp the bar in the chuck and bring the tailstock up.
4. Zero X, Y, Z and A as the kit's manual does. X alone is zeroed from a terminal.
5. Cut the file for the first bit.
6. Change the bit, zero Z again, and cut the file for the next.
7. Take the bar out. Saw each piece off and sand its stub.
8. For a rook's cup, if it is cut: switch to *Flat table*, stand each rook up, and bore.

## What the planner would say

A plan already holds a side as pieces: six parts, each with its count and how it is
made. A knight made `printed` beside a pawn made `cut` is a plan it can write down
today.

It cannot yet read one. What it would need to be taught, in the order a chess job meets
it:

1. **A piece cut on the rotary, read.** Its stock is round, with a diameter and a
   length and no thickness. A piece whose bar the plan does not name is a problem said.
2. **Bars.** `stock.bars`, each a diameter, a length, a material and a count, beside
   `stock.sheets`.
3. **Pieces along a bar.** A nest along one line: each piece's length, the neck between
   two, the grip and the land. A plan says the pieces on each bar in order, the bar
   used, and the length left.
4. **A bar's files.** One file for each bar and bit, with the order of its cuts. The
   order on a bar is not the order on a sheet. What holds the bar stiff is cut last.
5. **Bit and setup.** The planner's own fourth slice, with *Rotary* and *Flat table* as
   setups and Z zeroed again as a change by hand.
6. **A piece at one of two shapes.** A knight is simplified where it is cut and the
   source's where it is printed. A piece made `either` way is then two shapes, and the
   plan says which it took.

Read top to bottom, a plan of a side would say the bars with their pieces along them,
the files in order with each one's bit and time, the changes by hand between them, the
bar used and left, and the problems.

## What only the bench shows

- Everything in [the rotary's section of the bench
  checklist](../bench-checklist.md#the-rotary-axis): which way +A turns, the steps a
  degree, where the axis stands, the zero on the tailstock's centre.
- **A's rate.** A wrapped line asks A for up to the kit's 3000° a minute. As last read,
  the controller keeps `$113` at the 1000 it shipped with. What the controller does with
  a move of X and A together past its own rate is not checked.
- **A flat end mill over the axis.** Whether its bottom leaves a clean surface there, or
  cuts cleaner stood off the axis along Y.
- **The room in Z.** The tool stands clear over the bar while A turns. Whether Z has
  that room with the bit fitted, and whether the spindle's nut clears the bar beside a
  deep cut. The CAM knows a bit's cutting length and nothing of the nut.
- **A thin neck under the bit.** Whether a pawn's neck, or the neck between two pieces,
  holds or chatters.
- **The tailstock's hold** as a bar thins, and whether it is brought up again mid-job.
- **Z after a bit is changed**, with the tailstock centre's point under the bar.
- **The time.** A toolpath says its time at the feeds written. The clock says what A's
  rate made of it.
- **The finish**: what the bit leaves, and what sanding and sawing add by hand.

## Slices

Each is a short stack of its own, smallest demo first.

1. **The source brought in.** Built. scad-chess is a submodule, and each piece is a part
   at its own numbers: `scale`, `segments`, and a piece's own. Each part's SCAD calls
   the source's module. `apothecary parts info` says each one's size. Nothing is cut.
2. **A pawn's profile read.** Built. `chess.section` is a piece as OpenSCAD cuts it
   through its axis, and `chess.profile` the radius along the axis. [Walkthrough page
   69](../../../../walkthrough/69-a-pawns-profile-read.md) reads the pawn's. A section is of
   the piece whole, so a body alone, without a rook's cuts or a knight's horse, is for
   the slice that turns one.
3. **A profile turned.** Built. `Turned` is the cut, and the pawn says its `cuts`: its
   profile, a neck, its bar and its end mill. [Walkthrough page
   70](../../../../walkthrough/70-a-pawn-turned.md) writes the file and draws it, and the
   simulated router runs it to its end. With a 1 mm end mill the crease under the pawn's
   head is left a little proud, and the file says so.
4. **A pawn at the bench.** The bench checklist's rotary section, then the pawn.
5. **Pawns along a bar.** Necks, the grip and the land. The planner taught bars: a plan
   of eight pawns read and laid along its bars.
6. **The simplified pieces.** The parameter, and the knight and the queen at it.
7. **A second bit.** The rook's slots and the king's plate, which are built, as a second
   file with the bit changed between. The planner's bit and setup.
8. **The cuts that pass the axis.** The bishop's slab and the cross's outline, unless the
   parameter leaves them out.
9. **A side planned.** One plan of sixteen pieces, read, laid out and made.

Slice 4 is the first at a machine. Slice 5 is the first to change the planner, and waits
for its lane.

## Open, for the slice that reaches it

Each is laid out with what it costs. None is settled here.

**1. What a simplified piece is.** The knight and the queen's crown, for slice 6.

- *Cuts that are built.* A crown as slots round a turned rim, and a knight's head as two
  flats on a turned body. Nothing new in the CAM. The knight is the furthest from a
  horse.
- *A cut the plan needs anyway.* A knight's head with one slanted cut, the bishop's kind.
  It waits for the cut that passes the axis.
- *A mark engraved.* A turned body with a mark wrapped on it, as `rotary_text` engraves
  a word. It is built, and the piece is told by its mark alone.

**2. Where the parameter is written.**

- *In scad-chess*, by a pull request there. The set gains a simple form for everyone
  who uses it, and the submodule's pin moves to it.
- *Here, in each piece's wrapper.* The source is untouched. The simple shapes are drawn
  in a second place, in Python, as `rotary_text` is.

**3. How far the parameter goes.** A rook's slots are straight where the source has
wedges. Its cup, the bishop's slab and the cross's outline are each a cut the rotary
does not make yet.

- *It carries them.* A rook left solid, a bishop without its slab, a king without its
  cross. Slice 8 is not built, and the pieces are further from the source.
- *It carries the meshes alone.* Each other cut is built, and drawn as it is cut.

**4. A bit that is not flat.** A flat end mill leaves the crease under the pawn's head
proud, and cuts a slope in steps.

- *Flat end mills alone*, the tool the CAM knows. What a bit cannot reach is said.
- *A ball-nose or a V bit*, as the kit's own sample is cut with a ball-nose. It is a new
  tool for the CAM, the rack and the preview.

Which bits are on hand is named on the job.

**5. The first cut on the real rotary.**

- *The coupon first.* Its flats say what is wrong with a setup: Z, Y or the steps a
  degree. The pawn comes later.
- *The pawn first.* The demo is sooner. A pawn cut wrong does not say why.

**6. The planner's second example.** The job planner is decided to plan the ornament
job on every page and in every test. Chess is a second example for it, or a job it reads
without being an example.

## What this is not

- A chess set designed here. The shapes are scad-chess's, and a simplified piece is a
  choice of its part.
- A lathe. The bit turns and the bar turns slowly. Nothing here is a tool rest or a
  parting tool.
- A toolpath from a mesh.
- The board.
- A fifth axis, or a cut into the end of a bar.
- A queue that cuts bar after bar.
- A promise of a size. A piece is measured when it is cut.
