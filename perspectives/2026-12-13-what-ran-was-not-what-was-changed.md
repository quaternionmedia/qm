# What ran was not what was changed: fixing alfred's walk on a running stack

| | |
|---|---|
| **Author** | Peter Kagstrom |
| **Date** | 2026-12-13 |
| **Standing** | Perspective — attributed, dated, non-binding |
| **Tools** | Claude Fable 5.2, then Claude Opus 5.5, driving the session under review, wrote this page. No second reading was made of it |

One session, from 2026-12-10 to 2026-12-13, took alfred's editor through a
walk by one persona per kind of user, triaged what they met into
`handbook/handoffs/alfred-user-walk.md` (qm#423), and fixed findings on
alfred's `fix/the-walks-findings`, a branch kept in one clone by the owner's
instruction. Each open question was put to the owner one at a time, built,
tested against a development stack and recorded as a decision in the
handoff's §3. Figures here are of `qm` at `ff53d42`, qm#423 at `fd7f799`,
`alfred` `feat/sharing-the-family` at `784eedb2` and `fix/the-walks-findings`
at `fb379710`.

Each belief below is marked **established**, with how, or **inference**.

## The stack started from a worktree ran the main clone's library

**Established**: `./al host up`, run from the worktree that holds
`fix/the-walks-findings`, started an api and a worker that died on
`ImportError: cannot import name 'scenes' from 'otto.media'`. The virtual
environment the host run uses is the main clone's, and its editable install
of `otto` points at the main clone's older copy. Started again with the
worktree's `alfred/otto` and `alfred/vox` on `PYTHONPATH`, as the test runs
already set them, the stack served the branch's routes.

The belief was that a stack is the code of the directory it is started from.
For alfred's own package it is; for the packages it vendors as editable
installs it is whatever the environment was installed against. Here the
older library failed loudly. A library that had changed in behaviour without
changing a name would have run quietly, and every browser check against that
stack would have measured a mix of two trees.

The check that would have caught it is the host run naming, at start, the
directory each vendored package was imported from, and refusing one outside
the tree it was started from. No such check exists in alfred. That is the
next piece of work there.

## A real run measured a worker still holding the code from before the change

**Established**: after each title was made to count on its own, the unit
suite passed and a scripted run of the chapters recipe, twice, through the
running stack, still printed numbers that skipped (`Engine 3`, `Engine 4`,
then `Engine 7`, `Engine 8`). The api reloads on a change to its source; the
worker does not, and it had loaded the drafts module before the edit. After
a restart the same script printed each title counted from one.

The belief was that a running development stack follows the tree. Part of it
does, and that the worker never reloads was already known to the session and
not applied before the run. The report said what the output showed, that the
worker did not pick up the edit, because the names the change should give
had been written down in the question put to the owner before the run.
Without them, the same output could have been read as the new code's.

The check that would have caught it is a job that records the commit its
worker was started at, so that a result can be compared with the tree it is
claimed for. No job in alfred records it.

## A test held the gap as the right answer

**Established**: the first numbering a later run used was the draft's place
in the run plus the highest number its title already had. Its unit tests
passed, and alfred's existing test of titled drafts expected
`the show – Rules 1` and `the show – Tower 2`, so the test asserted the gap
as the behaviour. A real run over a recording with two titles showed
`Engine 3` as the first `Engine`, and the owner chose that each title counts
on its own.

The belief was that a draft's number is its own business once names are
distinct. Distinct was the decision taken; what a reader of the drafts list
expects was not asked until the real run put the names side by side. The
fixture had one recipe label and the titled test had one run, so nothing in
the suite exercised two titles over two runs.

The check now exists: the titled test expects `Tower 1`, and numbering by
place in the run turns it red (recorded beside the assertion). A test of two
titles over two runs, without gaps, does not exist; the real run checked it
once.

## The handoff's summary was written from the brief, not the returns

**Established**: walking the handoff with the owner, §1's persona table named
four journeys for the phone and three for the keyboard, where their own files
report six and four, and their findings name When something goes wrong,
Saving and Your own footage besides. §2 said the line under the rail named
the right next step for every persona; four of the five returns say so and
the captioner's never mentions the line.

The belief was that a page summarising five returns had been written from
them. **Inference**: the table lists the journeys each persona was sent to
walk, and the personas walked more and said so; the briefs were not kept, so
this is not established. The sentence in §2 generalised from the returns that
mentioned the line to all of them.

The check that would have caught the table is a test that the page's persona
table names the journeys its JSON findings name, which the returns make
mechanical. It does not exist. The §2 sentence is the kind no check reads;
the section-by-section walk with a person caught it, and is the check.

## A page test could not make what it needed to see

**Established**: a client cannot create a draft through alfred's api, since
`source` is cleared on create, so a browser test cannot set up a dropped draft
by itself. The page's Dropped list and Make again were looked at once with a
scratch spec that stood in for the drafts routes, then deleted; the committed
test rides the slow test that runs the real worker.

The belief was that every page state a test needs can be reached through the
api the page uses. For drafts it cannot, by design: only the worker makes
them. The consequence is that the fast browser suite does not cover the
drafts panel's dropped state, and the slow test that does runs only where a
worker runs.

## What the runs showed, and what was not run

**Established** on one development stack started from the branch's clone:
the unit suite, red only in three tests whose base is red there; the database
suite; the browser specs for autosave, projects and sculpt, red only in the
two tests whose base is red there; each fix's test broken by a recorded
mutation, seen red and restored; and the real worker run above.

**Not run**: alfred's CI on `fix/the-walks-findings`, which has no pull
request; the whole browser suite at the branch's tip. **Inference**: that the
drag fault in the transcript (§2 of the handoff) is the cause of the one
browser test that fails on a development machine and passes on the host; the
fix is on the branch, and that test has not been run against it on both.
