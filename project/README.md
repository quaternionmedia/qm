# apothecary — what it plans, and what was found

`project/` holds what this project plans and what was found of it, beside
[`adr/`](../adr/README.md), which holds what it decided. The application's own
repository holds the application: its code, its reference documentation and its
walkthrough.

A path written `project/...` is this branch's. Any other path a page here names, and
every link that leaves this folder, is the application repository's, and holds where
this branch stands at `governance/qm` in a clone of it.

| | |
|---|---|
| [ROADMAP.md](ROADMAP.md) | What apothecary claims is built, in the order to take it, each line naming the journey or the walkthrough pages that show it. `qmcp tour` reads it beside the running application's journeys and the feedback kept on each stage. |
| [todo.md](todo.md) | What is open: each item what is left of something built, or a plan not started. |

## The checklists

These are ticked by hand before a stack is pulled and before a tag is cut. The suites
hold everything else.

| Checklist | |
|---|---|
| [The integration checklist](integration-checklist.md) | A stack, before it is pulled: the tree that will land, the suite, the pictures, the docs, preflight, the pull requests and the landing |
| [The bench checklist](bench-checklist.md) | The Ender 3, an ESP32 and the router confirmed on the real machines, section by section |
| [The models checklist](models-checklist.md) | Image models through qmcp walked by hand against the simulated qmcp, with each way qmcp can be missing |

## Plans

Each open plan says what is decided and what is not built. They are grouped by how far
each has come. What a finished plan left is in [project/todo.md](todo.md).

### Being built

Some of each is in the tree, and the row says what is left.

| Page | What is left |
|---|---|
| [A job of many pieces, planned before it is made](plans/job-planner-2026-12-17.md) | A plan of many pieces is read and its cut pieces nested onto sheets ([planner.md](../../../docs/planner.md)). Left: the order of cuts, files grouped by end mill and setup, printed pieces on plates, stock kept for a site, and the Plan window |
| [Chess on the rotary](plans/chess-on-the-rotary-2026-12-17.md) | The six pieces are parts, a pawn's profile is read from OpenSCAD's cut of it, and a turned cut writes the pawn's toolpath from a bar ([cam.md](../../../docs/cam.md#on-the-rotary)). Left: the other pieces, bars of round stock in a plan, a piece parted from its bar, and the bench |
| [A grid of badges and a chess board, each a site](plans/badge-and-chess-sites-2026-12-18.md) | A set of badges defined as a grid, the sites badges and chess, lists that group a site's pieces and page them, the Characters window as a palette, and a ring of two words are built. Left: a variant as a site, the cap of 24, a board that can be cut, paths and relief for a batch |
| [Windows that make room](plans/reactive-windows-2026-12-12.md) | A window keeps its room while what it holds grows, and a stack is put aside for a stage. Left: a layout of their own for the Machine, Print and Feedback windows, and which window gives way |
| [A board's circuit, and what is wrong with it](plans/circuits-2026-12-14.md) | A board's circuit, its readings and a diagnosis are built ([circuits.md](../../../docs/circuits.md)). Left: a walkthrough page, a KiCad board file, and a circuit read in from KiCad |
| [The viewer as a way to explore](plans/viewer-review-2026-11-19.md) | The groupings are built through their fourth slice, and the selection is said once as an event. Left: the level said the same way, the fifth slice, and the rest of the order |
| [Each machine keeps its own](plans/machine-identity-2026-11-07.md) | One answer to which board is on a port and what kind of machine it is. Left: its sixth slice |
| [A part through the subtractive loop](plans/subtractive-loop-2026-11-04.md) | Declared cuts, the app's own toolpath and Cut from here are built. Left: the bench, and a cut watched |
| [An irl hub of ShowRunner's class](plans/irl-hub-2026-11-02.md) | The hub, its members and a procedure delivered over `family/1` are built ([family.md](../../../docs/family.md)). Left: the later steps of its order |
| [A workspace, seen from every kind of evidence at once](plans/working-space-view-2026-10-30.md) | The first two steps of its first slice are built ([working-space.md](../../../docs/working-space.md)). Left: the rest |
| [Image models through qmcp](plans/image-models-through-qmcp-2026-10-30.md) | A prototype of its first slice and the journeys are built. Left: the rest |
| [A synth rig photographed through a concert, held in carlos](plans/carlos-concert-rig-2026-10-29.md) | A rig's controls read off a picture and held in carlos: slices 1 and 2. Left: slices 5 and 6 |
| [The bench as a rig carlos can draw](plans/qm-family-carlos-2026-10-29.md) | Carlos holds and draws the bench: slices 1 and 4. Left: slices 2 and 3 |
| [Focused systems](plans/focused-systems-2026-10-22.md) | The Airgap as the standard, one registry and the first systems are built. Left: the next systems |
| [Iterating on a part, tightened](plans/part-iteration-2026-10-12.md) | The part and SCAD loops are tightened. Left: its next phase |

### Decided or proposed, and not started

| Page | |
|---|---|
| [A piece larger than the table, cut in parts](plans/split-cuts-2026-12-13.md) | A piece longer than the router's travel cut as several files with the stock moved between: what there is to build on, how it could go, what it costs, what was decided, and the slices. Tiles, which are built, are the other thing |
| [A job that outlives the host, and a page that finds its work again](plans/jobs-that-outlive-the-host-2026-12-18.md) | What a stop of the page, the server or the host takes, where a job can be held so that a stop does not end it (the machine's card, a second computer), what the page keeps over a reload, and the slices. Nothing is decided |
| [A photograph to the router, through an SVG](plans/photo-to-router-2026-12-19.md) | Cut a photograph, a journey beside Read a drawing: a photograph's shapes traced as the lines round them, kept as an SVG, and cut on the router, engraved first and then cut out round the outline. What there is to build on, what it costs, what is decided, and the slices |
| [Pictures in the world: what is open](plans/pictures-the-rest-2026-10-13.md) | The two phases of the pictures plan that are not built: gathering as an extra, and the old photo routes closed |
| [The shape finder, with a model behind it](plans/photo-finders-local-models-2026-09-21.md) | Optional local models behind the photo finder: the seam, the plugin shape, what reach is lawful, the phases |
| [A review cycle at ten times the requests](plans/review-cycle-2026-10-24.md) | How requests are reviewed and landed, measured, and a proposed cycle that holds at ten times as many |

### Reviews and sweeps being worked off

| Page | |
|---|---|
| [Governance, brought up to the corpus](plans/governance-2026-10-13.md) | The audit of apothecary's governance documents against the corpus, and what is decided |
| [Reviewed: the systems, the tests and the docs](plans/review-2026-10-24.md) | The systems, the tests and the docs read once for gaps, each gap with its evidence and a next step |
| [The documentation, swept](plans/timeless-docs-2026-10-12.md) | Every durable text brought under the governance record on durable text, with its notes on each area in [its folder](plans/timeless-docs-2026-10-12/) |
| [One page for every effort](plans/ui-coordination-2026-10-31.md) | The viewer's windows, doors and words across the efforts in flight: where they collide, and the order the collisions are settled in |

### How the open plans stand to one another

- **Several pieces on one stock** are placed three ways. Tiles lay one part's cuts in a
  grid for the router ([cam.md](../../../docs/cam.md#tiles)). A set of badges lays itself out as a
  batch, for a printer or the router ([parts/badge_set](../../../parts/badge_set/README.md)).
  The job planner nests pieces of several parts onto sheets ([planner.md](../../../docs/planner.md)).
  How a nested sheet holds its pieces is the same question as a joined set's hold.
- **Chess on the rotary waits on the job planner** for bars of round stock and for files
  grouped by end mill and setup. Its turned cut is written and has cut nothing yet.
- **The job planner's grouping by setup stands on switching**
  ([switching.md](../../../docs/switching.md)): the Rotary and Flat table setups are what a plan would
  ask a person to change between files.
- **A piece larger than the table** is split cuts' alone, and the job planner and a set of
  badges both leave it there.
- **The level said once as an event**, the viewer review's, would finish what the
  selection's event began for the windows that follow a piece.

## History

Plans and research that are finished, newest first. Each is a dated record of what was
decided and why. What is still true of it is stated in the application's guides, the governance
records, or the code it describes. A plan whose work is done leaves the table above for
this list.

- 2026-12-17, [Badges: marks on plates, shown with what is wrong](plans/badges-2026-12-17.md): a badge built in Python from marks and ink, several badges as one part, what is wrong with a badge drawn on it, fields and windows that apply to the part selected, and renders tested by rendering. Its four slices are built ([parts/badge](../../../parts/badge/README.md), [parts/badge_set](../../../parts/badge_set/README.md), [viewer.md](../../../docs/viewer.md#windows-of-the-part-group)). What it left is in [project/todo.md](todo.md).
- 2026-11-11, [Journeys: window sets and a rail of steps](plans/journeys-2026-11-11.md): a path through the page held as one, its windows laid out as a view. Its slices are built, and [tour.md](../../../docs/tour.md) says how a journey is stepped now.
- 2026-11-09, [A whiteboard to a model, and round again](plans/whiteboard-loop-2026-11-09.md): a drawing in marker as a way in, the fifth loop. Every slice is built ([walkthrough 30](../../../walkthrough/30-a-whiteboard-round-twice-through-the-page.md)). What it left is in [project/todo.md](todo.md).
- 2026-11-07, [The family's journeys through the viewer](plans/family-journeys-2026-11-07.md): the page shaped round the paths through the family's work, in four slices, all built ([family.md](../../../docs/family.md)).
- 2026-11-07, [The Stream Deck + at the bench](plans/stream-deck-2026-11-07.md): a part on the workbench, a device programmed from here, and a controller whose knobs jog a machine. It is built, and [stream-deck.md](../../../docs/stream-deck.md) says how it is now: the fourth knob has since become the router's rotary axis.
- 2026-11-07, [Integrating the local stacks](plans/integration-2026-11-07.md): every local stack cut from `main` at 1e12ec58 merged into one tree, tested once as a whole, and landed.
- 2026-11-07, [One way of doing each thing](plans/standardization-2026-11-07.md): what the package did two ways, and the one standard each folded into, in ten slices, all built.
- 2026-11-04, [One page for two machines](plans/ui-refresh-2026-11-04.md): the kinds' words in one module, one badge grammar and one palette. What it left is in [project/todo.md](todo.md).
- 2026-10-20, [Landing the stack on main](plans/landing-the-stack-2026-10-20.md): every open pull request reviewed once as a whole and merged into `main` bottom first. What is still open of its *After* is in [project/todo.md](todo.md).
- 2026-10-10, [A managed slicer](plans/slicer-2026-10-10.md): OrcaSlicer behind a slicer interface, installed like OpenSCAD, with the printer's profile kept with its part.
- 2026-10-09, [A Rust geometry kernel](plans/rust-geometry-kernels-2026-10-09.md): a survey of which Rust kernel could render scenes to STL without OpenSCAD, by licence, build, coverage and maturity. Manifold's bindings come first.
- 2026-10-08, [The loops through the page](plans/ui-flows-2026-10-08.md): designing a part, editing its SCAD, firmware, and a picture to a print, each held end to end by a browser test.
- 2026-10-08, [Rust](plans/rust-2026-10-08.md): firmware in Rust for the ESP32 behind modular toolchains, a Rust geometry kernel compared by numbers, and a Rust service and core stubbed.
- 2026-10-04, [Cameras and clutter](plans/cameras-and-clutter-2026-10-04.md): a camera as a part of the site, pictures sized and taken from it, and less on the screen.
- 2026-10-03, [Consolidation](plans/consolidation-2026-10-03.md): one page and one place per thing.
- 2026-09-27, [Designing a part from the browser](plans/part-editing-in-the-browser-2026-09-27.md): a spike measuring the part loop, OpenSCAD 2021.01 against a Manifold snapshot, and what other tools do.
- 2026-09-26, [Pictures in the world](plans/pictures-in-the-world-2026-09-26.md): a picture pinned at a place as a view, and its shapes made into pieces standing there (Phases 0 and 2 to 4; Phases 1 and 7 continue in [what is open](plans/pictures-the-rest-2026-10-13.md)).
- 2026-09-20, [One screen](plans/one-screen-2026-09-20.md): the world as the one page, and the census as the meter.

### Records from the bench

- 2026-11-14, [What was said of the tour](validation/2026-11-14-what-was-said-of-the-tour.md): the five words given in the tour's box while it still took the roadmap's lines, as they were kept, and what came of each.
- 2026-11-07, [The garage's two machines, read from what is recorded](validation/2026-11-07-machine-setup.md): where the relief over the router comes from, the Ender's stored mesh against its probes, the router's settings, and the boxes the bench needs.
- 2026-11-05, [The family started through the hub](validation/2026-11-05-family-started.md): one procedure with a step for every member, carlos and joe real and started by the hub.
- 2026-11-05, [Family integrations](validation/2026-11-05-family-integrations.md): how each family member's seam with apothecary stands, each checked against the member itself.
- 2026-11-03, [The router walked in the demo](validation/2026-11-03-router-walk.md): the router's Machine, pad, cut and stop against the simulated controller, step by step.
- 2026-10-12, [OpenSCAD runs at once](validation/2026-10-12-openscad-runs-at-once.md): the timing behind the queue's default of two.
- 2026-10-11, [Walkthrough picture drift](validation/2026-10-11-walkthrough-picture-drift.md): how far two runs' pictures differ, behind CI's tolerance.
- 2026-10-10, [What the installs reach](validation/2026-10-10-what-the-installs-reach.md): the hosts the Rust and slicer installs reached under strace, and that a build and a slice reach none.
- 2026-09-21, [Local integration run-through](validation/2026-09-21-local-integration.md): a checklist for the review branch, section by section.
- 2026-09-20, [Ender bench](validation/2026-09-20-ender-bench.md): the printer seam against a real Marlin board, and what the bed measured.
- 2026-08-28, [Gathering thresholds](validation/2026-08-28-gathering-thresholds.md): what the gathering's and the finder's thresholds were measured at.
