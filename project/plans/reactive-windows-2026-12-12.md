# Windows that make room: a plan

*A plan, dated. Decided: all four behaviours below, and the answers under
[Decided](#decided). To decide: whether a window just opened is moved in the page
(under [Decided](#decided), settled in the building). Built: every behaviour in the
window manager
([viewer.md](../../../../docs/viewer.md#the-windows)), the measure of what each stage leaves under a
fold, and the own layout of the two windows the measure found worst, Parameters and
Selected. Not built: the own layout of the Machine, Print and Feedback, which ask for
room for one thing each and are otherwise as they were.*

## What this plans

A window opens at a share of its column and keeps it. What it holds changes afterwards:
a card appears, a slice ends and says what it used, a list fills. The window does not
grow, so what was added is under its fold, and nothing says so. Options are buried in
windows that have room beside them.

Three places it shows, each seen on the page:

- **A machine's first arming.** The Caution card is drawn in the Machine. In a short
  Machine window its words fill the window, and *I have read this. Arm control* and
  *Not now* are under the fold.
- **The Print window after a slice.** What the slice took and what it used are drawn
  under ▶ Print and the job's bar. The values are a list 7.5rem tall that scrolls
  inside a window that scrolls.
- **Part › Feedback.** *Take turn* stands beside *Keep*, under the rows for measured,
  seen and note. Whether it is in view depends on how many rows the piece has.

## What the page does now

The windows are one GoldenLayout, managed by `apothecary/static/panels.js`
([viewer.md](../../../../docs/viewer.md#the-windows)). What it already does about room:

| | |
|---|---|
| Where a window opens | Its `home`: a stack in the column beside the world, a tab, beside the world, or under it. A column holds four stacks, then a new window is a tab |
| The share it gets | A new stack splits its column. Beside the world it takes at most 28 per cent of the row and never leaves the world under 400 pixels. Under the world, at most 26 per cent |
| A least height | A window may be registered with `least`, pixels. Its stack is given that from its neighbours when it opens or a view is laid out. No window passes one today |
| Nothing to show | A window the page calls empty gives the front to a neighbour. A stack of only empty windows is minimised to its tabs and has its height back when one has something |
| Must be seen | A `loud` window is the front tab of its stack wherever it is placed |
| What a person did | Sizes dragged, tabs moved and stacks minimised are remembered per browser |

So room is decided once, when a window is placed, and from then on only by a person's
drag. Nothing reads what a window holds.

## What reactive could mean

Four behaviours answer the complaint. They are not exclusive, and each has a cost.

### A. A window fits what it holds

Each window's body is watched. When what it holds is taller than the window, its stack
takes the difference from its neighbours, down to their tabs or a floor each. When it
holds less, it gives the room back.

- **Gives:** nothing is under a fold while the column has room.
- **Costs:** stacks move while a person reads, whenever a poll redraws a window. Two
  tall windows in one column take from each other. It needs a floor for every window
  and a rule for which neighbour gives first.

### B. The window in use has the room

The window a person is acting in grows to fit what it holds, and the others in its
column shrink to a floor or to their tabs. In use means its tab pressed, a click or a
key in it, opened by a ring's verb, or brought forward by a stage of the tour.

- **Gives:** the options of the window in hand are in view, and the layout moves only
  when a person moves.
- **Costs:** a window being watched while another is worked in, such as Comms beside
  the Machine, shrinks unless it can be held open. It needs that hold, drawn on the
  stack.

### C. A window asks for room when something must be seen

Sizes stay as they are until a window says a thing in it must be seen: the Caution
card, a refusal, what a slice took. Its stack is then given room for that thing and
the window is scrolled to it. This is `least` and `loud` made into something a window
can say at any time.

- **Gives:** the cases above, with the least movement. Each ask is a line in the
  window's own code, so each can be tested.
- **Costs:** only what a window was written to ask for is ever seen. A window nobody
  taught still buries its options.

### D. A window lays itself out for the room it has

The stack's size is left alone and the window changes with it. The acts it cannot be
used without stay in its pinned bar, which does not scroll. Its sections fold by how
much room there is, each folded section naming what it holds.

- **Gives:** the acts are in view at any size, and nothing moves a neighbour.
- **Costs:** it is done window by window, and the page's rule that every section is a
  window of its own stands against folds inside one.

## Decided

All four are wanted, A, B, C and D. They are layers of one rule, not a choice:

- **D** is each window's own layout: its acts in the pinned bar, its sections folding for
  the room it has.
- **A** is the default for every window: it follows what it holds, growing and
  shrinking, after a short settle.
- **B** breaks a tie: when two windows of a column want more than there is, the one in
  use has it.
- **C** is a window's ask, which outranks both: what must be seen is given room and
  scrolled to.

The answers that shape them:

| | |
|---|---|
| A stack sized by hand | A growing window may borrow its room, and the stack returns to the size it was dragged to when the need ends |
| The world | Windows may take room from the world, down to its 400 pixel floor |
| A column with no room left | The window that needs room is moved to another column, beside the world or under it, where there is room |
| A hold | A stack can be held: a mark in its header keeps its size while the others react |
| Movement | A window follows what it holds both ways, growing and shrinking |
| Page sizes | The desktop page. A narrow or phone-sized page is left as it is |
| In a tour | Only the stage's windows keep their room. Every other stack is minimised to its tabs, one press away |
| Which window is moved | One whose ask its column cannot meet, or one just opened into a column with no room. A window being pressed in is never moved. It goes only where its need is met whole, never while the pointer is over it |
| Parameters' own layout | A field is one line, its caption its tooltip and under the field with the focus. Columns of fields where the window is wide. The preset, Apply and Revert in its pinned bar while it is in front |
| Selected's own layout | Its sections become windows: Device, Camera and Picture views, each a window of the Part group, opened when a piece that has it is selected and the column has room. Selected keeps the piece's name, place, facts and part, and a block whose window is closed |

Settled in the building:

- **The settle** before a window follows its content is 180 milliseconds.
- **Where a moved window goes back to**: the stack it left, at the place it had among
  its tabs and in front. Where that stack is gone, a stack of its own at the place it
  had in its column. Where the column is gone it stays, and it stays where a person
  drags it. A window moved for its ask goes back as soon as it asks no more.
- **An ask takes more than content-following does**: the others of the column give down
  to their tabs for a thing that must be seen, where following what a window holds
  leaves each its tabs and a little.
- **A held stack** keeps what it had borrowed while it is held and gives it back when it
  is let go. It is not put aside by a stage of the tour.
- **Width** is taken from the world alone, and only for a control that a window's width
  cuts off. Words wider than a window, a log's long line, borrow nothing. Height from
  the world is taken by what is docked under it.
- **A column with no room** for a window just opened is one that can give it less than
  200 pixels while it holds more: it opened as a sliver. A window that opens with room
  to work in and scrolls for the rest stays where it opens.
- **Moving a window just opened is built and not turned on in the page**
  (`moveOpened` in `panels.js`, tested on the window manager's own page). Turned on, a
  Machine opened in the garage moved its Print window beside the world: the world went
  from 867 to 508 pixels wide on a page 1280 wide, and stayed 508 when the armed pad
  opened, where the pad opens beside the world with room from it
  (`tests/e2e/test_printer_ui.py`, the armed pad's test, failed on it). The pad's place
  is a rule decided before this plan. Which gives way is to be decided: a window whose
  ask cannot be met is moved either way.

## Slices

1. **Measure before changing.** Built: `tests/e2e/test_windows_have_room.py` takes the
   page to every stage of every journey and counts the controls of the stage's own
   windows that cannot be seen, held under a ceiling that only comes down. What it
   found first: about a third of those controls are buried, nearly all under a fold in
   two windows, Parameters and Selected, which hold four to five times the height they
   have. A few are behind another tab of their stack. The test prints the worst
   stages and writes the whole list beside its run.
2. **The behaviours, in the window manager alone.** Built, in `panels.js` and tested on
   the window manager's own page: within a column a window follows what it holds (A),
   the window in use is served first (B), a window's ask is served before either (C), a
   stack can be held, room is taken from the world down to its floor, a window is moved
   beside or under the world where its column has none to give and goes back, and a
   stack is remembered at its own size with a hand-sized column remembered as sized.
3. **The windows that need it.** Built: Parameters lays itself out a line a field, in
   columns where it is wide, with its acts pinned; Selected's Device, Camera and Picture
   views are windows of their own. The Caution card at a machine's first arming, what a
   slice took in the Print window and Part › Feedback's **before** row ask for room.
   Not built: any other change to the Machine, Print or Feedback.
4. **The tour's stages.** Built: a stage keeps the stacks of its windows and puts every
   other stack aside, minimised to its tabs, and a column with none of them is narrowed
   whole (`setAside` in `panels.js`). The windows it keeps follow what they hold, take
   from the world and ask as any do, and a stage that keeps Selected keeps the piece's
   own windows with it.
5. **The docs and the walkthrough.** Built: `docs/viewer.md` says each rule, and the
   pictures whose windows changed are recorded again by the tests that take them.

## What it must not break

- The world keeps its aspect as the windows beside it change
  (`tests/e2e/test_world_resize.py`).
- A remembered layout opens as it was left.
- A see-through window stays where the world shows through it.
- A walkthrough picture is taken once the layout has settled, so a window that is
  still growing does not make every picture differ.
