# A job that outlives the host, and a page that finds its work again: a plan

*A plan, dated. Built: nothing of it. Decided: nothing yet. What the owner chooses is
under [Open](#open), each with its cost. It was read against the tree this commit
stands on, and each file and function it names was found there.*

## What this plans

A print or a cut is sent a line at a time by the server, from the computer the machines
are plugged into. That computer is also a desktop. It draws the page, runs the tests and
holds the family's services. When the desktop stops, the server stops, and the job stops
with it.

The stops this plans for come from under the application: the kernel, a graphics driver,
the browser. On 2026-12-17 the bench's host stopped on a kernel fault in its graphics
driver and started again two minutes later. No job was running. Nothing in this
repository can prevent a stop of that kind, so the plan is about what a stop costs.

It plans two things:

- **A page that finds its work again.** A reload, or a browser that started again, shows
  the Machines that were open, the file that was chosen and the work that is running.
- **A job held where a stop of the desktop does not reach it.** That is the machine's own
  controller, or a second computer at the bench that draws nothing.

## What is there to build on

- **The server holds every job.** `apothecary/jobs.py` writes a job to the state
  folder's `jobs/` when it begins and when it ends. Between the two the job is read from
  the machine's own thread, `PrintJob` in `apothecary/firmware/devices.py`. The page
  watches a job and does not hold it.
- **Arming is the server's.** The latch is kept per port, and the page asks for it again
  every two seconds.
- **A deploy waits for the bench.** `GET /firmware/busy` says a job, a bed reading or an
  armed port, and the serving loop does not restart the server while it says one.
- **A job cut off is ended honestly.** A job kept as running that no thread holds reads
  as failed. When its port is next opened, `_end_orphans` makes the machine safe and
  says what it sent. A printer printing from its card is left alone, and so is a router
  that is not idle.
- **A printer's card is already driven.** The control pad starts, pauses and ends a
  print from the card (`M23`, `M24`, `M25`, `M524`), and each poll reads how far it has
  come (`M27`).
- **Tasks can be asked for again.** `GET /firmware/tasks` and `GET /slicer/tasks` list
  what runs, and a task's log is read from any line (`?since=N`).
- **Most windows are kept over a reload**, in this browser's local storage
  ([viewer.md](../../../../docs/viewer.md), *What a reload keeps*; [walkthrough
  33](../../../../walkthrough/33-windows-kept-over-a-reload.md)).

## What a stop takes

| What stops | What is lost |
|---|---|
| The page: a reload, or the browser | Every Machine but the one the address names, with its sections and the pad. The file chosen in Print or Cut. The view's snap, detail, outlines and wall choice. An adapter derived between two ends. The shapes found in a picture. |
| The page, while a slice runs | The slice ends on the server and its file is kept. The page follows firmware tasks again as it opens (`widgets/tasks.js`) and does not ask for slicer tasks, so the slice's log and its file are not shown until asked for. This was read, not run. |
| The server | A running job, which ends as failed. A bed reading or a tuning run in progress. The temperatures kept for the graph, the task logs and the ring's instruction rows, which are held in memory. |
| The host | All of the above at once. The deploy's wait on `/firmware/busy` does not apply, since nothing asked. |

## Where a job can be held

| Where | What it outlives | What it costs |
|---|---|---|
| The server, as now | A reload | Nothing |
| A second process on the same host | A restart of the server, and a deploy | The ports, the threads and the arming in `firmware/devices.py` and `firmware/gcode.py` move behind a new seam. A stop of the host takes both processes |
| A second computer at the bench, with no desktop | Every stop of the desktop. Not its own | See [A second computer](#a-second-computer) |
| The machine's controller, from its card | Every stop of the host | See [From the card](#from-the-card) |

A second process on the same host does not outlive the stops this plan is about. It is
listed so that it is not proposed again for them.

## The page finds its work again

This part is needed whichever way a job is held, and it uses the server that exists.

1. **Running work is asked for as a window opens.** Print and Cut ask `/slicer/tasks`
   as they ask `/firmware/tasks`, and follow a slice that is running. The file a slice
   made while no page watched is chosen when the window opens.
2. **The page's state of the moment is kept by the server.** The Machines open beside
   the one in front, the file chosen for each, and the view's options are kept in the
   state folder and read as the page opens.
3. **What is kept for a tab stays the tab's.** The end kept for an adapter is the tab's
   today (sessionStorage). Each thing kept says whether it is this tab's, this
   browser's or every browser's.

A Machine reopened by a reload opens disarmed unless the server's latch is still down.
Nothing kept by the page arms anything.

## From the card

The controller runs the file and the host watches. A stop of the host leaves the print
going.

- **The file reaches the card.** No route writes a file to a printer's card today, and
  the firmware seam's allowed commands do not include `M28`. Writing a card over the
  serial line is slow for a large file. Carrying the card by hand is the other way.
- **The job is found again.** A job kept as running whose printer says it prints from
  its card is followed again when the port opens, in place of being ended as failed.
- **What the stream does is written into the file.** A streamed print is paused between
  lines, and the levelling and first-layer offset kept for a slice are sent beside it.
  How much of that a card print can carry in its own G-code is not yet read.
- **The router.** [cnc.md](../../../../docs/cnc.md) says its controller's card and web page are not
  used. Whether the bench's board holds a card, and what its firmware answers about one,
  has not been asked of it.

A card print can be paused and ended from the page while the host is up. While the host
is down the machine has no stop but its own switch, as it has none today when the host
stops under a streamed job that the controller has buffered.

## A second computer

A small computer at the bench runs `apothecary serve` with the printer, the router and
the Stream Deck on its USB. The desktop shows the page.

- **Reach.** `require_loopback` in `apothecary/stays_local.py` refuses a host that is
  not this machine. A forwarded port keeps both ends on loopback and changes no code.
- **The rule on the device.** [project/todo.md](../todo.md) says *Personal data stays on the
  device* counts one machine as the device, and that more than one is an amendment of
  its own. This way waits on that.
- **Cameras.** The page takes a camera's pictures in the browser
  (`apothecary/static/pictures.js`), so a camera is plugged into the computer that shows
  the page.
- **The family.** Each member is joined over loopback on the same machine
  ([family.md](../../../../docs/family.md)). They move with the server or are forwarded with it.
- **Tests and the deploy.** The whole test is too heavy for a small computer. The gate
  stays on the desktop, and a green tree crosses by git.

## Slices

1. **Print and Cut follow a slice again.** A browser test reloads the page under a
   running slice and reads the slice's log and its file.
2. **Open Machines and the chosen file are kept.** A browser test reloads with two
   Machines open and a file chosen in each.
3. **The view's options are kept**, as depth and layers are.
4. **A card print is followed again.** A unit test stops the server under a simulated
   printer that prints from its card, starts it, and reads the job as running.
5. **A file is written to the card**, or the plan says the card is carried.
6. **A print is started from the card by the page**, with what the stream did written
   into its file.
7. **The router**, after its controller has been asked.

Slices 1 to 3 touch the page's template and `apothecary/static/panels.js`. Slices 4 to 6
touch the firmware seam and nothing on the page until 6.

## Open

Each is the owner's, and none has been answered.

- **Which way a job is held.** From the card protects a print against every stop of the
  host, and costs slices 4 to 6. A second computer protects everything against the
  desktop, and costs a computer, the amendment and the move. Both can be done.
- **How a file reaches the card.** Written over serial costs minutes for each file and
  a new allowed command. Carried by hand costs a walk and nothing built.
- **Whose the page's state is.** Kept for every browser, a second browser opens the
  same Machines. Kept for one browser, a browser that lost its storage starts bare.
- **Whether a second computer falls under the rule on the device.** It is a question
  for the record, not for this plan.
- **The graphics driver.** The fault of 2026-12-17 is the host's and outside this
  repository. A browser that draws without the graphics card, or another driver, may
  end that fault. Neither has been tried, and neither ends other stops.
