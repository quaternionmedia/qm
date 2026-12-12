# Handoff — the window as the harness's one pane

**Stamped 2026-11-29.** `qm` `main` at `9133d93`; `codecartographer` `main` at
`0eb0b72`, with its open stack ending at codecartographer#193 at `42ba926`;
`apothecary` `main` at `6986cd4`. Every figure here was true at those commits
and nowhere else. Re-derive each with `gh` and the tree before acting on it.

The aim is codecartographer's window as the main browser front end of the
harness: whatever another surface shows or does of the harness is shown or
done in the window, or named as that surface's alone. This page is the plan
from the stack's head on. [`qm-queue.md`](qm-queue.md) §4 holds the state of
each pull request in the stack and what clears it;
[`the-web-window.md`](the-web-window.md) is the phases the window came from.

## 1. State

- **The stack.** codecartographer#172 to #177 and #180 to #193 are open, each
  stacked on the one before, each merged by a person in that order, each
  retargeted onto `main` before the branch beneath it is deleted.
- **What the window reads of the harness** is what `GET /harness/coverage`
  lists as read, and what another surface calls that the window does not use
  is what `GET /harness/surfaces` lists. Ask those two; this page does not
  restate their counts.
- **The tour** is in the window from codecartographer#192: journeys grouped by
  who takes them, each a grouping of windows and of state, stepped in one box.
  §3 is what it holds and what it lacks.

## 2. The routes left, in order

Each route another surface calls is taken in the window one pull request at a
time, reads before writes. The reads are taken: a conversation's deltas
(#190) and the list of tools (#191). What is left is writes and the speech
engine's routes, in this order:

1. **Answering a held question** (`POST /v1/human/responses`) is taken in
   #193: an answer sent from a held question's row under a name typed,
   offered only where the instruction form is offered, with the harness's
   refusal shown as its sentence. Not in it: a question's `context` shown
   on its row, and the name checked against anything.
2. **Running a tool** (`POST /v1/tools/{name}`). The Harness panel lists the
   tools and what each takes. Done is a form built from a tool's schema, a
   run sent on a press, and its result shown; a tool that reaches another
   service says so before it runs.
3. **Importing the archive, and indexing it again** (`POST /v1/threads/import`,
   `POST /v1/threads/reindex`). Done is each as a press in the Threads panel
   with what the harness answered, and the list read again after.
4. **The speech engine's four** (a spoken answer to a held question, the
   voices, and an instruction spoken or read back) are joe's: its Voice
   window owns them, and the window shows that window itself, as a Voice
   panel holding joe's `/joe/voice/` in a frame (codecartographer#200, on
   joe#66 and joe#72). The window builds no voice controls of its own, so
   there is one of each to keep. Typing an answer or an instruction stays
   the window's own, in its Harness panel.

**Not settled, and a person's:** whether the first of those writes merges
before a record states what the window may write. #193 is built and the
record is not drafted. The window makes two other writes, an instruction
and a saved design, with no such record. The record is drafted in `qm` on
`project/codecartographer`'s chain either way; the question is only the
order at merge.

## 3. The tour

The mechanism is apothecary's (`apothecary/journeys.py`,
`apothecary/static/widgets/tour_popover.js`, `docs/tour.md` there), fitted to
the window. A journey is a path through the windows a stage at a time. A
stage brings windows forward, owns the ones that say a person is on it, and
names what the window does to stand there, each thing done only where it is
not so already. One box is where a journey is chosen and stepped; a window
chosen that another stage owns moves the box and takes the window nowhere.

**In the window from #192:**

- journeys under three groups of people: reading code, running the harness,
  keeping the organisation;
- each journey as a grouping of windows (what each stage brings forward and
  owns) and of state (what each stage draws on the canvas);
- the box: floating, dragged, folded, kept by the browser, opened again on a
  reload with nothing drawn;
- every stage a read.

**Not in it, each a pull request of its own, in this order:**

1. **State beyond a drawing.** A stage that needs a conversation chosen in
   Threads, a kind chosen in Compose, a shape chosen in Designer or a
   repository opened. Each panel keeps that state to itself today; done is
   the state a stage names held where the tour can put it and the panel reads
   it, and a journey that primes a panel for one press.
2. **A journey's view.** The dock laid out for a journey, as apothecary lays
   out a view, where today a stage only brings windows forward in whatever
   layout is there. Done is a layout per journey, entered with it and left
   with *Reset to built-in default*.
3. **What to try.** Each stage naming the docs heading or walkthrough step
   that goes through it, as a link in the box.
4. **A stage in the address**, so a link opens the box on a stage. The
   address holds a Show drawing and nothing else today; done says how the two
   share it.
5. **Docked.** The box as a window of the dock.
6. **A word on a stage** (it works, or it is off and why), kept by the
   window's server per build. This is a write to the window's own disk and
   waits on the same record as §2.
7. **Journeys for the writes of §2**: a held question answered, which #193
   builds with no stage for it, and a tool run, added with its route.

The groups of people are a property of a journey and nothing else: they do
not filter the `+` menu or the rail. Whether they should is open.

## 4. The status page

What is deployed on the machine and whether each thing answers is dossier's
reading first: a status document and a terminal page over it, built in
dossier. The window mirrors it afterwards by reading that document, in the
Estate panel or beside it, and adds nothing dossier does not say. Done for
the mirror is the window's liveness table and dossier's agreeing because one
reads the other. The window's part does not start until dossier's document
has a shape.

## 5. Blocked on a person

- Every merge in the codecartographer stack, and dossier#66.
- The order of the record and the first write, §2.

## 6. Not verified

- The tour against a harness with more than its own delta per conversation,
  or one that is down for only some routes: the browser tests stub every
  harness route as down, and the pure tests model the page.
- The box at a window narrower than itself.
- A journey taken end to end by someone who has not seen the window.

## 7. Standing constraints

- The demo's backend reads the harness on the machine and writes nothing to
  it; a seeded harness stands in only where a test must write.
- codecartographer and dossier pull requests are merged by a person.
- Nothing here names a private repository.
