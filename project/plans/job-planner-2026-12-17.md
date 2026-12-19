# A job of many pieces, planned before it is made: a plan

*A plan, dated. Built: slices 1 to 3, a plan read, nested and written as files
([planner.md](../../../../docs/planner.md)). Built beside it: tiles, one part cut several times
on one piece of stock ([cam.md](../../../../docs/cam.md#tiles)), and a set of badges laid out a gap
apart ([the badges plan](badges-2026-12-17.md)). Decided: the answers under
[Decided](#decided).*

## What this plans

A job makes one part. It is one kept file, sent to one machine, and it makes one piece
or a grid of one part's tiles. Making a dozen things of several sizes is a dozen jobs,
and everything between them is worked out by hand: which pieces share a sheet, which
file is cut first, when the bit is changed, whether the filament will last.

This plans a **plan**: one job of many pieces of several parts, on a router and a
printer, worked out before anything is made. A plan says what goes on which sheet and
which plate, the order the files are made in, the bit, nozzle and filament each needs,
the changes made by hand between them, and the material used and left.

A plan starts nothing. Each of its files is started as a job is today.

## The job it plans

The worked example is a job of emoji ornaments. Each ornament is the part `badge` with
`kind` emoji and a hole to hang it by. The job asks for a dozen of them, of several
emoji, in three of the badge's sizes. Half are cut from sheet on the router and half are
printed.

The example is small and it is not easy. `sized` in `apothecary/projects/parts/badge.py`
gives each size its own bit, its own thickness and its own margin of stock. So three
sizes are up to three bits and three thicknesses of sheet. The tiles row refuses tiles
that differ in either. Every page and test of every slice plans this one job.

## What is there to build on

| | |
|---|---|
| A job | `Operation`, `Job` and their store (`apothecary/jobs.py`). A job is begun by `start_print` in `apothecary/firmware/devices.py`, and what a machine would refuse is in `apothecary/firmware/can.py` |
| A part planned for a machine | `MachinePlan`: one part and one file for one machine of a site (`apothecary/machine_plans.py`). `makers_of` in `apothecary/api.py` says which machines of a site make a piece |
| A part's cuts | `Cuts`: one piece of stock, one tool, feeds and operations in the order they are made (`apothecary/cam/models.py`) |
| A file's length | `toolpath.write` returns a `Toolpath` with `length_mm`, `rapid_mm` and `time_s` (`apothecary/cam/toolpath.py`). The travel between cuts is already counted |
| Several pieces on one stock | `tiles.tiled`: a grid, each column as wide as its widest tile, one tool and one thickness (`apothecary/cam/tiles.py`) |
| The bit fitted | `service.fitted_to` holds a part's cuts to the bit on the router (`apothecary/cam/service.py`). `measured.applied` is the allowance kept for that bit (`apothecary/cam/measured.py`) |
| An outline | `Ink`: closed lines joined, set in or out, measured and compared (`apothecary/badges/ink.py`) |
| Badges laid out | `BadgeSet`: a row, a grid or places, a gap, and `problems` that say `touching`, `too_close` and `off_bed` (`apothecary/badges/sets.py`) |
| What is changed by hand | `apothecary/switching.py`: a machine's slots, filament and plate, the setups kept for it, and `set_up`. The tools kept at a site are in `apothecary/rack.py` |
| A slice | `slice_into` slices one part to one file (`apothecary/slicer/service.py`). Its `Estimate` has the filament in millimetres and grams (`apothecary/slicer/models.py`) |
| A printer's plate | `print_area.area`: the part of the bed a print may use (`apothecary/slicer/print_area.py`). The filament loaded is in `apothecary/slicer/filaments.py` |
| Pieces made | A drawer for each piece made, by variant (`apothecary/cabinet.py`) |

Not there:

- A sheet, a material, an offcut or a spool. A part's `cuts` names its own blank, and a
  printer keeps the profile loaded and not how much is left.
- A second tool in one file, and tabs as a cut of a part's own.
  [cam.md](../../../../docs/cam.md#not-built) lists both.
- Outside a plan, any placing of pieces but the grid, and any order of cuts but the
  order declared.
- More than one part in a slice.

## Decided

1. **The job it plans is emoji ornaments.** The planner is general. The ornament job is
   its worked example, on every page and in every test.
2. **Material is named on the job.** A plan lists the sheets and the filament it may
   use. Nothing is kept between jobs yet. The model is shaped so that stock kept for a
   site can feed a plan in a later slice.
3. **A plan is optimised four ways.** Pieces are nested onto sheets. A file's cuts are
   ordered. Files are grouped by bit and setup. Printed pieces fill plates.
4. **The plan is read before anything is built.** This document is the first draft.
5. **Pieces are placed outline against outline**, not as rows of the squares round
   them.
6. **The hold on a nested sheet is a field of the plan**: a skin, tabs, or as the part
   draws it. A choice between workable ways is a field with a value it starts at.

## How it goes

The first three parts are built, and [planner.md](../../../../docs/planner.md) is their reference.
What is said of them here is what was decided in building them. The rest is planned.

### The plan

A plan is data: JSON written by hand or by a command, and never in source.

- **Pieces.** Each names a part, a preset and numbers, how many, and what makes it: the
  router, a printer, or either.
- **Stock.** Sheets, each with a size, a thickness, a material, how many, and whether it
  has a grain. Filament, each with a profile and the grams there are.
- **Machines.** Sizes named on the plan, so it is worked out with no site.

Built so. Not built: a saved variant of a part named by a piece, a site's own machines
read, and a plan kept by the server.

### Nesting onto sheets

Each cut piece has an outline: what its part's cuts cut it round, a circle or a
rectangle. The bit cuts a kerf its own width outside the outline. The pieces are placed
on the sheets of their thickness, a gap of sheet between two kerfs and a margin at the
sheet's edge. A piece is turned a quarter only on a sheet with no grain.

A piece goes where it touches what is already laid, and a round piece settles into the
hollow between two others. Where rows of squares hold more, the rows are kept.

The plan says the share of each sheet used. It says each offcut left as a rectangle,
since a rectangle is what a later job can use.

Built so. An outline is read from the part's own cuts, so no part was changed for it.

### The order of cuts

A file's cuts are ordered by three rules. A piece's inner cuts are made before the
piece is cut round. Small pieces are cut round before large ones. The next cut is the
nearest one left.

More than one order keeps the rules, so each is written and the one that travels least
is kept. `Toolpath.rapid_mm` measures it. A file says the travel in the order kept and
in the order laid, so the saving is a number read and not one claimed.

What holds a piece once it is cut round is a field of the plan: a skin, tabs, or as
the part draws it.

Built so.

### Bit and setup

A file holds one bit. A plan groups its files so that each bit is fitted once, each
sheet is clamped once, and each nozzle, filament and plate is changed once. Between two
files the plan lists the changes made by hand, each a step of `switching.py`.

A bit the plan needs that is not on the rack is a problem the plan says.

### Plates and filament

Printed pieces are grouped by filament and nozzle. Each group is arranged on the fewest
plates inside `print_area.area`, a gap apart, as a batch of badges is arranged. One file
is sliced for each plate.

The filament each plate uses is its slice's `Estimate`. The plan sums it against the
grams the job names and says when it falls short.

### What a plan says

A plan is read top to bottom as the job will go:

1. The sheets, each with its pieces drawn in place.
2. The files in order, each with its machine, its bit or nozzle, and its time.
3. The changes made by hand between them.
4. The material used and left.
5. The problems.

A problem is said and the plan is still made, as a badge's problems are.

The command says the first of these, and each file with its time, in three commands:
`plan read`, `plan nest` and `plan files`. One reading of the whole job is not built.

## Slices

Each is a short stack of its own, in the order given, with a walkthrough page that
plans the ornament job.

| | Slice | |
|---|---|---|
| 1 | **The plan.** The model, the ornament job, and a command that reads a plan | built: `planner/models.py`, `reading.py`, `example.py`, `apothecary plan read` |
| 2 | **Nesting.** Pieces onto sheets, the share used and the offcuts | built: `planner/nesting.py`, `drawing.py`, `apothecary plan nest` |
| 3 | **A sheet's file.** One file for each sheet and bit, its cuts ordered, its pieces held | built: `planner/files.py`, `apothecary plan files` |
| 4 | **Bit and setup.** The files grouped, and the changes by hand between them | not built |
| 5 | **Plates.** Printed pieces onto plates, and filament | not built |
| 6 | **Stock kept.** Sheets, offcuts and spools kept for a site | not built |
| 7 | **The Plan window.** A plan read and changed in the page | not built |

Walkthrough page 68 plans the ornament job through the first three.

### What each of the rest starts from

**4, bit and setup.** `files.files(plan)` answers the files, each with its `tool`, its
sheet and its `time_s`. Grouping is an order of that list: every file of one bit
together, and within a bit one sheet after another. `switching.py` says what a machine
is switched between and `rack.py` which bits a site keeps, and both are a site's. So
this slice is the first that needs a site, or it names on the plan what each machine
is fitted with. That is to ask before it is built.

**5, plates.** A printed piece has its size and its part's problems, and nothing else
yet. A plate is laid as a sheet is: `nesting.lay` takes a size, a gap and a margin, and
a printed piece has no kerf. `BadgeSet` in `apothecary/badges/sets.py` arranges a batch
of badges and says `off_bed` of one. `slicer/service.slice_into` slices one part, so a
plate of several parts is one part made of them, or a slicer told of several files.
Filament comes from each slice's `Estimate`, which needs the slicer installed: the
page for this slice runs where OrcaSlicer is.

**6, stock kept.** A plan's `stock` is the shape a kept record has to fill. An offcut
is already a rectangle with a thickness and a material, which is a sheet. Kept per
site in the state folder, as a machine's plan and a rack are.

**7, the Plan window.** The first slice to touch a page file. A nest drawn is an SVG
now. In the world it is pieces on a sheet on the router's table, which `stockOn` in the
template already draws for one piece of stock.

Before any of these, two things the first three left:

- **A piece made either way.** It is read and not placed. Which machine takes it is
  decided nowhere. Slice 4 or 5 needs it decided: the plan's to say, or worked out from
  room on the sheets and the plates.
- **A file sent.** No file of a plan has run on a router, simulated or real. A file is
  not fitted to a router's end mill or its measured allowance, as
  `cam/service.fitted_to` fits a part's. A file kept beside the Cut card's would be
  sent as any other is.

## Open, for the slice that reaches it

Each is laid out with its costs and asked, not settled in passing. Where the ways are
all workable, the answer is a field of the plan ([Decided](#decided), 6).

- **A piece made either way.** Said above.
- **What a machine is fitted with.** Read from a site, or named on the plan.
- **A set of badges.** The planner places each badge of a set itself, or it takes a set
  as one piece laid out by its part. A joined set's outline is not convex, which
  nesting does not take yet.
- **Turning a piece.** A sheet's grain forbids it. Whether an engraved face does is the
  part's to say, and no part says it yet.
- **Where a plan is kept.** The state folder's `plans/` holds a machine's plan already.
- **A piece larger than the table.** How a plan's files meet the several files of one
  piece in [split cuts](split-cuts-2026-12-13.md).

Closed in building: how pieces are placed ([Decided](#decided), 5), the hold (6), and a
dependency for packing, which needed none beyond `pyclipper`.

## What this is not

- A queue that starts machines one after another.
- A schedule across days, or across people.
- What a job costs.
- A second tool in one file.
