# The trio demo and the surfaces

`uv run qm demo` runs one topology through every window that draws one and
checks that they agree. It follows `protocols/local-demo.md`: the demo is a
file in the repository, a test runs it, it prints what it established, and it
says what it could not.

```sh
uv run qm demo                               # subprocess mode, archive or fixture
uv run qm demo --over-http --side-by-side    # the deployed processes, in columns
uv run qm demo --fixture --window dossier    # one window: refused as agreement
uv run qm demo --subject dossier --json      # one verdict, machine-readable
```

The source is `ci/trio_demo.py` and its tests are `ci/tests/test_trio_demo.py`.

## What it shows

`qmcp` decides what a topology is and emits it as a document. `dossier` draws
that document as text in a terminal and `codecartographer` draws it as a graph.
The demo then checks that the windows agree about what they drew: the same
boxes, the same arrows, and the same edges classified as unmeasured.

Agreement is not likeness: a terminal and a graph must look different.
Agreement is not correctness either: if `qmcp` emitted a wrong picture, both
windows would draw it faithfully. The demo checks the [seam](../../ref/glossary.md#seam){ .glossary-term }, not the truth on
either side of it.

## Two modes, two claims

| Mode | How each window runs | What a pass shows |
|---|---|---|
| Subprocess (default) | Under its own project's interpreter, with JSON on a pipe | The renderers agree about a document |
| `--over-http` | The running [harness](../../ref/glossary.md#harness){ .glossary-term } serves the topology; the running web front end says what it drew | The same, of the deployed processes |

The repositories do not depend on each other, so the subprocess mode never
imports all three into one environment: each window runs under the interpreter
that has its own project's dependencies, never the demo's own, and the demo
resolves and installs nothing (it does not use `uv run`). A contract can be
sound and unreachable; only the HTTP mode tests reachability, and it asks the
server's `/topology/data` route rather than importing the renderer. When a
process is not answering, the demo names it and the command that starts it.

Both modes share one comparison. A single window drawing alone is one window
agreeing with itself, and the demo exits 1 and says so.

## The figures

Each edge is printed as its measurement in percent, the unit both windows use.
An unmeasured edge prints `unmeasured`, never `0%`: a measured zero is a
finding, and an absent measurement is a different one.

`--side-by-side` puts the windows in equal columns aligned by row, so the same
edge sits on the same line in both. A line longer than its column overflows
into the gutter rather than being cut, so the layout never edits what a window
drew.

## The three acts

1. **The topology**, drawn by the windows and held to agreement about the
   picture.
2. **One thread, three readers.** One thread from the harness goes to `qmcp`,
   `looksatwords` and `dossier`, each under its own interpreter. The readers
   draw nothing, so they agree about the seam instead: every reader reports
   the same thread length and the same count of turns that carry prose, the
   two figures a truncation would change separately. `looksatwords` emits no
   decision and no delta, which is the border its adoption [record](../../ref/glossary.md#record){ .glossary-term } draws. The
   stated fixture carries an empty turn so the two counts can differ.
3. **The estate.** Each core member reads `families.json` at its pinned path
   in its own runtime and reports family names, member counts and a sorted
   list of every placement. Agreement is judged on the placements.

Each act runs only after the one before it agrees, so a disagreement about the
topology is never buried under a later act, and all three share the exit status
and the one `agreed` field of `--json`. `--skip-readers` and `--skip-estate`
leave an act out and say so in the output.

## Data and siblings

With a thread archive on the machine, the relations come from it and carry the
weights `qmcp.threads.consolidate` measured. Without one, or with `--fixture`,
the demo runs on a stated fixture and prints which.

The other repositories are looked for beside this clone and one level up.
`QM_SIBLINGS`, a path-separated list of directories, replaces that search when
set, which is how a git worktree names where its siblings are. It replaces
rather than extends, so the repositories a demo may read have one source. A
window or a reader must be a Python project; a derive target need only be a
git repository. A missing sibling is reported, never skipped in silence.

## What it cannot establish

- That the topology, the topics or the placements are right: every act checks
  agreement across a seam.
- Anything about the services in subprocess mode: every window there ran under
  a local interpreter.
- Its own mutation score through `uv run qm mutate`: the mutator runs the suite
  against a copy in a temporary directory, from which no sibling resolves, so
  the baseline is red. The mutations named in the tests are applied by hand.

## The surfaces

`uv run qm dashboard` reports which of the estate's surfaces are up and how to
bring up the rest. The source is `ci/dashboard.py`.

```sh
uv run qm dashboard                  # what is listening, and what to run
uv run qm dashboard --start harness  # detach the harness into its own process
uv run qm dashboard --start web
uv run qm dashboard --stop harness   # stop what --start launched, by its pid
uv run qm dashboard --start-registered  # every surface this machine registered, not yet up
uv run qm dashboard --start web --from web=PATH  # the web front end, from the checkout at PATH
uv run qm journey-pictures          # the journeys' pictures, from the surfaces that are up
```

`qmcp` holds the work and answers over HTTP. `codecartographer` is its front end
on the web and `dossier` its front end in a terminal. Neither front end owns
anything: both read the same harness, and a figure that differs between them is
a defect rather than a point of view, which is why there are two. `looksatwords`
reads the conversations the harness archived and reports their topics; it is
listed because it is one more server on the same workstation, and a port
collision between any two surfaces is what the table prevents. `apothecary`'s
viewer is listed for the same reason, started as its demo, which touches no
real board. So are `alfred`, a video editor in the browser, and `joe`, the
speech engine it hears its captions with.

Beneath the surfaces the report lists each family's show: whether its hub
answers, every page of it, and the one command that starts it. The performing
family's is Loopback, which hearth runs. Its pages are GO, the script, the
hub's audit, joe's stand, which a player reads from, and each member's own
page; a page that does not answer while the hub does is marked. A show keeps
its repository's ports, so it is no surface and this command starts and stops
none of it. `hearth/docs/demo.md` says what each cue shows, and
[develop a family member](../../usage/develop-a-family-member.md) where the
member checkouts come from.

- **Reporting is the default.** Nothing starts unless `--start` names it.
- **Servers detach; the terminal front end does not.** `--start` backs a server
  off into its own process under its repository's own environment and records
  its pid. `dossier dashboard` draws in the terminal it is run from, so the
  dashboard prints that command rather than launching it into a pipe.
- **Started means the port answered.** `--start` waits, up to `--wait`
  seconds (60 by default), for the server's port. A server that exits first is
  reported as not running, with the end of its log, and its record and
  run-file are dropped. One still silent at the deadline is reported, and kept
  so `--stop` can end it.
- **A fresh clone is refused, with what to run in it.** `--start` runs a
  server with `uv run --no-sync`, so a repository with no environment yet is
  not started, and the report names the command it needs once, such as
  `uv sync`, then in `web/`, `npm install && npm run build` for the web
  front end.
- **The report says where to look.** For each surface that is up it names
  the place in the application that answers "is my set up": the web front
  end's Estate tab, the prose reader's Harness tab. The terminal front end
  opens no port, so its row says that rather than "nothing listening".
- **alfred's editor is one stack that everyone here shares**, as
  [running several repositories](https://github.com/quaternionmedia/qm/blob/main/handbook/running-several-repositories.md)
  says, so `--start editor` leaves one that is up as it is. It runs
  `./al family up`, the containers, where Docker answers, and `./al host up`
  where it does not: see [Without Docker](#without-docker). Its Stop runs the
  stack's own command, and only where the dashboard started it.
- **joe opens on its page.** Its API stays on 1059, the twelfth root of two,
  where alfred, vox and otto look for it. A joe that alfred started alone has no
  page, and the dashboard says to stop that one first.
- **`--stop` acts on the recorded pid, never the port**, so it never stops a
  process it did not start. It also refuses a pid that has since been handed
  to another process: it records each process's start time and compares it.
  After the stop it withdraws every run-file naming the freed port whose
  process is gone. That includes qmcp's own, which a process ended outright
  cannot withdraw.
- **`--start-registered` starts what this machine is registered to run**
  (`uv run qm instances register`), the harness first, skipping a surface whose
  port already answers. For alfred's stack it prints the command, and starts
  nothing.
- **`--from NAME=PATH` runs a surface from another checkout**: a worktree
  holding a branch, in place of the clone beside the corpus, under that
  checkout's own environment. It applies to `--start` and
  `--start-registered`, and is refused for a name that is no surface or a path
  that holds no `pyproject.toml`. The report names the checkout beside the
  pid, so a table that says the web front end is up also says which tree it
  serves.
- **"Started here" is said of a live process only.** The report and `--json`
  say it while the recorded pid is still the process `--start` launched. A
  record whose process was ended any other way says nothing, whatever now
  holds its port.
- **A busy port is "something is listening"**, not "the harness is up": any
  process may hold a port, and the ordinary cause of a surprise is a stale
  process from an earlier session.
- **The ports are defaults, each overridable**, chosen as a memory aid: pi
  (3141) for the harness, e (2718) for the web front end, phi for the terminal
  one, root two for the prose reader, tau for apothecary's viewer, root three
  (1732) for alfred's editor, the cube root of two (1259), a major third,
  for joe, and root five (2236) for the splash page. Each is its constant's first four digits, and no two surfaces share
  one. A repository that joins the table takes a constant nobody holds; vox, a
  client of joe's, and otto, a library, serve nothing and hold none.

## The splash page

`uv run qm splash` serves the dashboard: one page with every repository and every
demo, the state each is in on this machine, and the buttons that act on it. The
source is `ci/splash.py`, the acts are `ci/manage.py`, and its window is
[the standard one](dock.md).

```sh
uv run qm splash                     # http://127.0.0.1:2236/, until Ctrl+C
uv run qm splash --open              # and open it in the browser
uv run qm splash --json              # what the page says, once
uv run qm dashboard --start splash   # in its own process, with the other surfaces
```

**Home** is where a person starts, and `ci/welcome.py` draws it. On a first run
it is in front and says what Quaternion Media makes, in the words of this site's
front page; gives each family that stands in no other as a press that opens it
under Families; gives three first steps, each with its press, link or command;
and lists what runs on this machine. **I have looked round** ends the first run,
and **Show me round again** brings it back. After that Home says what is
this person's: the reviews asked of them, the open pull
requests they opened, the clones with work no other machine holds.

The panels are grouped by what a person came to do, and `GROUPS` in
`ci/splash.py` names each group and its panels. Each group is a stack, headed
by its name; the Panels menu and the narrow page list the panels under the same
names.

| Group | Its panels |
|---|---|
| Start here | Home |
| What needs you | To do, Pull requests, Decided, Triage |
| What is running | Show, Families, Applications, Monitor, Also running, Machines, Run in a terminal |
| What changed | Progress |
| The estate | the map, the inventory and the system panels, Repositories, Not on this machine |

Home shares the stack of what needs a person and is in front of it, on a first
run and after Reset layout. An arrangement a person kept stays as they left it.

| Kept | Where | What it holds |
|---|---|---|
| That a person has looked round | `welcome.json`, beside what the dashboard keeps | one date |

The header states no figure. Its first line names each group To do holds for
this person, and its second each application that runs here; either says so
where there is none. A line names three at most, and a press for the rest.
Each name is a press: a group opens To do at its step, and
an application opens Home at the list of what runs. A port nothing has
identified is a group of To do, with the command that names the program
holding it.

While Triage's agent lacks something, Home and the Triage panel both show its
set-up path: qmcp with the press that clones, installs or starts it, then the
model service with the press or the command its row under Applications has.
The path goes once the service holds the model an act runs on.

Home cannot tell that a step was taken, and it compares nothing with an earlier
visit.

**To do** holds what needs a person: each step, what to
do about it, and the press or the command that does it. `ci/todo.py` decides
what is there and in what order. A computer that GitHub cannot be read from has
that as its first step, with the command that signs it in. What the roster and
the host disagree about is upkeep of the organisation's list and not of this
computer: it is folded under **Keeping the roster**, and the header does not
name it.

| It lists | Its way out |
|---|---|
| A request in the harness that waits for an answer | the command that answers it |
| A pull request on GitHub that asks for your review | a link to it |
| A clone git cannot read, or one with work no other machine holds | its folder |
| A clone that is out of date, with nothing in the way | **Update**, or **Update all** |
| A clone nothing has been fetched to for a week | **Fetch every clone** |
| A port an application needs, held by something unknown | the command that names the holder |
| An entry the roster and the host disagree about | the file and the field to correct |
| A repository with draft pull requests | a link to them |
| A decision that was [proposed](../../ref/glossary.md#proposed){ .glossary-term } and is still open | the act it names, then **Done** |

The pull requests are the host's own list, for whoever `gh` is signed in as, read
again every few minutes behind the page by `ci/pulls.py`. A row leaves by itself
once its pull request is reviewed, closed, merged or marked ready. Where GitHub
can no longer be read, the panel says so and gives the time of the last reading.

**Pull requests**, the tab beside To do, sorts every open pull request in the
organisation by what happens to it next, so that a long list reads as a short
one. `ci/overview.py` puts each pull request in exactly one group:

| Group | What a line is | The act |
|---|---|---|
| Waiting for your review | one pull request | read it on GitHub |
| Ready to merge | one pull request with no conflict and no failing check | `uv run qm merge` |
| In a stack | one stack, with what its bottom waits for | settle the bottom |
| Unable to merge as they stand | one pull request in conflict or failing a check | repair its branch, or close it |
| Still being checked | one pull request | wait for the next reading |
| Decision records to read | one pull request on an `adr/` branch or into `project/<name>` | read the record |
| Dependency updates from a bot | one repository's updates | merge what passes, close the rest |
| Drafts gone quiet, or under way | one repository's drafts | finish, or close |
| Opened by somebody else | one repository's | nothing |

Whose move it is comes first: a review asked of the reader, a bot's and another
person's are sorted before a stack is looked for. A line opens into its pull
requests, each a link. Below the groups the same pull requests are listed by
family and by repository, with the title of the last one each repository
changed.

The tab states no count. How much a line holds is seen by opening it, and a
stack that holds most of a repository's open pull requests says so in words.
How long ago is said the same way, in words such as *months ago*, and the last
seven days as whether more were opened than were merged or closed. `/status.json`
carries the figures under `overview`.

The panel reads the host once a quarter of an hour: the open pull requests a
page at a time, then the merge state and the checks of those whose group depends
on them. It says when that was. It merges and closes nothing, and it reads less
than `uv run qm merge` does: a required review or a [gate](../../ref/glossary.md#gate){ .glossary-term } that never ran is that
command's to find.

**Progress**, the tab beside Pull requests, draws what has landed over a span a
person picks: the days of a week, the weeks of a quarter, the months of a year,
or every year the organisation has had. Each bar sets what was opened beside
what was merged, a colour to each family, with what was closed unmerged on top,
so its shape says where the work went and whether more is opened than settled.
Whose pull requests are drawn is a choice too: the organisation's, a family's,
a repository's, or those of the account that is signed in. Earlier and Later
move the span. The tallest bar of the span fills the drawing, or, at a press,
the tallest bar of any span of that kind does: the busiest day of any week, the
busiest week of any quarter, the busiest month of any year. Held that way, a
quiet span is drawn low, and two spans stepped between can be compared by eye.
Until the host has answered for the first time the panel says that it is
reading, and the page asks again each second until it has.

Beneath the bars the same span is said in words: what landed, by family and
named by each pull request's title; what was opened before the span and merged
or closed in it; what has been open since before the span and not changed
since; and the retrospectives the corpus holds that are dated in it, from
`perspectives/` and `docs/projects/`. No count is shown. A bot's dependency
updates are in none of it.

`ci/progress.py` reads every pull request the organisation has had, once in the
life of the page's server, by a search cut into spans of dates that the host
will list whole, and then asks only for what has changed. It keeps the answer
in that process and writes nothing. `progress.view` answers for any span and
any of those scopes, for another panel to draw its own way. It does not see a
commit that reached a default branch with no pull request.

The decisions are `~/.qm/qm-decisions.json`, beside the dashboard's own record.
The list is this machine's alone, because it may name private repositories.
`ci/decisions.py` gives its form, and takes one off the list once it is done or
its repository is archived.

**Triage**, beside each thing, opens a talk about it in a panel of its own. It
sends qmcp an instruction with what this machine and the host know of the thing.
qmcp asks whether its local model may read the files; the panel shows that
question and sends the answer pressed. The model reads, says what the thing is
and what it suggests, and takes further questions. `ci/triage.py` holds the talk.

**A repository that is on GitHub and not on this computer is answered without
a model.** qmcp's `repository_triage` tool computes what is asked of it: whether
it is empty, which like-named repository holds work, and which files of this
clone name it. The answer comes in seconds and nobody is asked first. Under it
the panel names the act: a link to the repository's settings and the command
that archives it. The page makes neither; archiving is a person's press, and
**Done** beside the thing takes it off the list. A qmcp that lacks the tool is
asked as above.

**A message typed after that answer is put to a model that holds those tools
and nothing else.** qmcp gives the model on this computer the tools named
`repository_...`, which only read. It reads no file and cannot act, so nobody
is asked first. Under its answer the panel names the model, how long it took
and each tool it called. Where qmcp marks the question as more than that
model could answer from its tools, **Ask the agent that reads files** hands it
on, and qmcp asks first as it does for any triage. A qmcp without the route
is sent the message as an instruction for that agent, with the facts.

**Note**, beside each thing, opens the same panel and asks nothing. What is
typed there is kept with **Keep as a note**, or Ctrl with Enter: qmcp records it
as an instruction for the thing's project and acts on nothing, so no question
is asked and no model reads. A note can be kept at any time, while an answer is
awaited too, and qmcp hands a project's notes to a later act.

The bar at the panel's foot takes a question at any time. Enter asks, and Shift
with Enter starts a line. What is typed is kept until it is sent, for each thing
apart and across a reload. A message sent while qmcp is still on the last one
waits in the bar.

When something stops a talk the panel says the press or the command that gets
past it: **Start** beside qmcp under Applications or `uv run qm dashboard
--start harness` when qmcp is down, and **Start** or **Download** beside the
model service under Applications, or its own command, when that is what is
missing. A talk qmcp no longer holds says so and offers **Start again**. While a
question waits or the model works, the panel says how long its last answers
took. **Back to it in To do** returns to the thing the talk is about.

**Check this answer**, under an answer, has qmcp put it to three readers, each on
its own. qmcp asks first, as before. The panel then says how many agree, and
gives each one's reason and the file it names.

- **A check can take many minutes**, longer while the computer is busy.
- **A reader that names no file it read is not counted**, for or against.
- **Read the reasons, and not the count alone.** All three are the same small
  model, and one can vote against an answer for a reason that supports it.
- **An older qmcp cannot check**, and the panel says to update it.

What holds for a triage:

- **It changes nothing.** Its tools only read, and what it suggests is done with
  the presses already on the page.
- **It reads the clone the thing is about**, or this one where that is not here.
- **It needs qmcp up**, and a model on this machine: the one chosen for that
  project, or qmcp's own, or one chosen for another project standing in. The
  question names it. One is answered at a time, and the panel says when it is another's turn.
- **It can be wrong.** It is a small model that has read a few files.

**The page is drawn at once**, with what has been read. A panel that waits for the
ports or the clones says that it is reading them and gives no figure until then, and
the page asks again each second until all of it is there. What was read long ago
is shown with its time while it is read again. `/status.json` waits for the whole
reading. `ci/kept.py` keeps each one.

A panel shows what a person can act on and what they came to look up. What is in
order is a count to open, and how a thing is known is on this page and not on
that one.

**Decided** reads back what has been decided and what waits on a person, and
`ci/readback.py` draws it. Its first half is the notes kept with Note, under the
project each was kept for and the day it was kept, the newest first. qmcp's
`GET /v1/notes` lists them. A note kept from this dashboard shows the words as
they were typed and a press that goes back to its entry in To do while To do
holds that entry. **Settled** on a note records its settling in qmcp, as an
instruction for the same project; the note then sits folded under Settled notes,
and nothing here undoes that. Where qmcp is not running, or is one without the
route, the panel says so and what to press.

Its second half is what sessions left for a person: the close-out records in the
folder `QM_CLOSEOUTS` names, or `.int/notes/closeout` beside the clone, and of
each the sections whose heading holds the first name git commits under on this
machine. The panel changes none of those files, and a line leaves it when its
file no longer holds it. On a machine with no such folder that half is not
drawn. Neither half is written anywhere: the reading is kept in the page's
process, and `/status.json` has it under `decided`.

**Monitor** is the work under way, added up: the agents open on this machine and
whether each is working, every pull request that changed in the last week with
its size, its checks and what it follows, the worktrees holding work that is on
no remote, and what merged in the last two days. `ci/underway.py` reads it again
each minute behind the page. The map has a count on each system with changes
under way, and that system's own page lists them.

- **A size is counted from the pull request's own base**, so a stack adds up to
  what it changes. Dependabot's are left out.
- **It says what the host says of the checks**, and forms no verdict on merging.
  `uv run qm merge` does.
- **An agent is a session a coding assistant keeps a record of here**: its name,
  its state, and since when. Nothing else in the record is read, and nothing
  says which agent wrote which change.
- **It does not see** an agent on another machine, or a branch that was pushed
  and has no pull request.

These panels say what the org has. `ci/systems.py` reads them from committed
files and states nothing of its own; Space is [`ci/scene.py`'s](../scenes.md):

| Panel | It shows | It reads |
|---|---|---|
| Map | Every rostered repository by family, a curve for each declared link, and a dashed one for each that is planned, with a count of the changes under way | what `uv run qm systems` prints |
| Space | The families, a repository's code, and what codecartographer can draw, in three dimensions beside a list of the same nodes: what is in what, and what is tied to what | the same map, the clones here, and codecartographer |
| Inventory | Every repository on the host, to search and narrow | `status/inventory.yaml` |
| System | The one chosen: its clone and what may be pressed on it, what runs here, and what passes to and from it | all of them |
| Tools | What the work stands on that is not open source, then the rest | `ci/credits-registry.yaml` |

- **There is one map.** `uv run qm systems` prints it as JSON, joined from the
  roster, the family record and the registries. Map, Space and the
  [systems map](../../catalogue/systems-map.md) are drawn from it, and any
  other view reads it too.
- **A link is one somebody declared**: a pinned contract in
  `ci/interop-registry.yaml`, or an entry under `links:` in
  `ci/credits-registry.yaml`. A missing curve is a missing declaration, and not
  evidence that nothing passes.
- **A planned link** runs from hearth to each member of `ci/family-demo.yaml`
  that does not run yet. The System panel says what it still needs. It becomes
  a link once somebody declares one.
- **By keyboard**: Tab reaches the map, the arrows move along it, Enter opens a
  system, and Escape goes back.
- **The address names the system chosen**, so the browser's Back returns to the
  one before, and a link to one can be kept.

**Show** lists each family's show, from the table `ci/dashboard.py` keeps.
While a show's hub answers, each page of it is a link: for Loopback, GO, the
script, the hub's audit, joe's stand and each member's own page. A page whose
port does not answer is named without a link and says so. While the hub does
not answer, the panel gives the command that starts the show and, where the
Play Loopback setup offers it, that setup's Start. No press on the panel fires
a cue: GO is pressed on the show's own page.

**Families** opens each family's repositories. For the performing family it also
starts the ways to bring it up, from the checkouts
[develop a family member](../../usage/develop-a-family-member.md) says to make:

| Setup | It runs | Then |
|---|---|---|
| Play Loopback | hearth's `demo/loopback.py` | press GO on the hub's page |
| Work on the family | `qm family-demo --dev` | open the family's own dashboard, or restart one application |
| Check each application | `qm family-demo` | open its report |
| Check the show | `qm family-demo --stage` | open its report |

While one is up, each application links to its page and says what became of the
last cue sent to it. **Check the contract** asks hearth whether the hub keeps
it. The source is `ci/setups.py`.

- **It fires no cue.** GO is pressed on the hub's page or the family's own
  dashboard, by a person.
- **Three of the four share ports**, so one of those runs at a time.
- **Stop ends what this page started**, and every application under it. One
  started from a terminal is shown and is stopped there.
- **The checks are the ones that go with the members.** Where the checkouts'
  folder holds this repository too, as `qm`, its `family-demo` is run.
- **Loopback starts empty each time**: its state is under the checkouts' own
  folder, in `loopback`.

**Machines** lists each machine that `uv run qm orchestrator --expect` has named,
whether it is connected now, and the one command that opens it or connects it.
Where there is none it gives the two steps that add one. What each role needs
in full is `uv run qm orchestrator --requirements` and
[machines that come and go](../../journeys/machines-that-come-and-go.md).

**Repositories** holds every clone here, and folds away those in order: what is
left has uncommitted changes, commits no remote holds, or a branch behind its
remote copy. **Not on this
machine** holds the rest, the roster's first. Between them they list every
repository in `status/inventory.yaml`, every roster entry, and every clone
beside this one that neither names. A row that offers nothing says why.

| Press | It does | It is offered |
|---|---|---|
| Clone | Clones the repository beside this one, with `gh` | where it is on the host and not here |
| Fetch | Reads its remote's branches again | on any clone with a remote; **Fetch every clone** does all |
| Update | Moves the current branch forward to its remote copy, forward only | with nothing uncommitted and no commits of its own; **Update all** does each of those |
| Open folder | Shows it in the file manager | on any clone |
| Install what it needs | Runs its own install, which downloads what its lock files name | where that was never run, or a lock file has moved since |
| Start | Starts its application, as `qm dashboard --start` does; alfred's in containers, or without Docker | where nothing holds its port |
| Stop | Stops its application | only where `qm dashboard --start` or this page started it |

**The model service** has a row under Applications, after qmcp, though it is no
repository: Triage's agent runs on a model it serves. `ci/modelservice.py`
reads qmcp's `GET /v1/model-ready`, which says which model an act runs on and
whether the service holds it, and finds the service's program on this computer.

| The row says | It means | It offers |
|---|---|---|
| not installed | No program for it is on this computer | the command that installs it |
| installed and stopped | The program is here and nothing answers on its port | **Start**, and the command that does the same |
| running without the model | It answers and does not hold the model | **Download**, named with the model and its size, and the command that does the same |
| ready | It holds the model, at the digest qmcp holds it to | nothing |
| running | It answers, and no qmcp here says what it holds | the way to a qmcp that says |

- **Nothing is downloaded on a reading.** Download is one press, its label
  states the size, and where qmcp names no size the row gives the command and
  no press.
- **A press names nothing but itself.** The program, the model and the size are
  read again on this computer when it arrives.
- **It does not stop the service**, and it does not install it.
- **The row answers for a project nobody chose a model for.** A project with a
  model of its own is told at the question, by qmcp.

- **It does nothing that could lose work.** It never commits, pushes, merges a
  pull request, switches a branch or deletes. The state is read again before an
  update, so work done since the page was drawn is safe.
- **It asks the host nothing until pressed.** Behind and only here are as of a
  clone's last fetch, whose time is on its row.
- **Only the page can press.** The server refuses a press whose `Origin` is not
  its own, so another site open in the same browser cannot send one.
- **It sees the clone, not its worktrees.** The commits only here are counted
  over every branch, a worktree's included; uncommitted changes are the clone's
  own folder's alone.
- **A private repository is called by its reference**, as in `qm estate`. Its
  link and its folder carry its name.

It also lists the surfaces above, any other server a run-file declares, and the demos that run in a terminal,
with the command for each entry that is not up. An open page reads the machine
again every ten seconds, and says so when its server stops answering.

- **`up` needs more than a held port.** A surface is up when a run-file for its
  own repository names the process that answers. Any other
  listener reads `unidentified`.
- **Loopback only.** It binds `127.0.0.1` and answers a request only when it is
  addressed to loopback by name.
- **It claims no state for a demo that opens no port.** The terminal front end
  and the terminal demos read `in a terminal`, running or not.
- **A demo on a port it does not name is not listed**, unless a run-file
  declares it: `uv run qm instances run` does that for any command. The
  performing family is looked for on its declared ports and with
  `--port-offset 100`, and Loopback on its default ports.

## The way in

`uv run qm app` opens the splash page as an application: full screen, in an
openly licensed browser, on Windows, macOS and Linux. The source is
`ci/app.py`.

```sh
uv run qm app                              # open it, until its window is closed
uv run qm app --list                       # the browsers it knows, and which are here
uv run qm app --browser firefox            # in one of the others
uv run qm app --browser firefox --at PATH  # one kept somewhere it does not look
uv run qm app --walk                       # open each one here, walk the page, say what held
uv run qm app --panels                     # walk the panels in a Chromium, with no window
```

It takes the first of LibreWolf, ungoogled-chromium and Firefox that is on the
machine. It looks in `~/.qm/browsers/<name>`, then on the path, then where the
browser's installer puts it.

| To | Press |
|---|---|
| Close it | Alt+F4, or Cmd+Q on macOS |
| Come back from a link | [Right-click](service.md#the-window) in Chromium, Alt+Left in the others |
| Leave full screen and keep the window | F11, in ungoogled-chromium |

- **It installs nothing.** Where none is found it names the three and where each
  comes from, and the one command that installs one where this machine has
  winget, Chocolatey or Homebrew and that carries one `find` would then find.
  Unpacking one into its folder under `~/.qm/browsers` is enough.
- **It has a profile of its own**, in `~/.qm/browsers/profiles`, so it shares no
  history or sign-in with a person's browser. LibreWolf empties a site's storage
  when it closes; this profile does not, or the arrangement would be lost.
- **It uses the splash page that is up**, known by its run-file and its health
  answer. Where none is, it serves one for as long as the window is open. A port
  something else holds is refused, and `--port` names another.
- **It can be kept up.** [The standing service](service.md) starts the page at
  sign-in and gives it a shortcut.
- **One window to a browser.** A second is refused while the first is open.
- **`--walk` is the check a person or a session runs.** It needs a screen, and
  takes over that screen while it runs. It fetches Playwright at the family
  demo's pin.
- **`--panels` needs no screen.** It runs `ci/panel_walk.py` in a Chromium on
  the machine, under a throwaway profile, at the same pin. The test suite runs
  the same walk against a page of its own where that Chromium and that
  Playwright are already here, and skips it, saying which is missing, where
  they are not.
- **It cannot keep a browser up to date.** One unpacked by hand has no updater,
  so replace it when its publisher releases a new one.

## Without Docker

Every surface the dashboard lists runs on a machine with no Docker. All but
alfred's editor are processes whether or not Docker is there, and so are the
members of the performing family and of Loopback.

alfred's own command for it is `./al host up`: the api, a render worker and the
site as processes on this machine, with joe beside them.

```sh
ALFRED_DEV_SKIP_AUTH=1 ./al host up   # serve it, with no login asked
./al host                             # what answers, and what `up` started
./al host down                        # stop what `up` started
```

- **It needs what the containers brought.** A MongoDB this machine can reach,
  at `mongodb://127.0.0.1:27018` unless `ALFRED_HOST_DB` names another; the
  api's and the site's own installs; and a signing key. alfred's
  page on running on the host gives each, and `up` refuses, naming the reason, where
  an install or the database is missing. Without ImageMagick, text templates
  do not draw.
- **The dashboard and the splash page choose the command.** They ask whether a
  Docker engine answers, since the `docker` command stays installed while its
  engine is stopped, and run or print the one that works here. Where the clone's
  branch does not have that command, a worktree of it that does is used, and
  where none has, the page says so and runs nothing.
- **What stays in Docker is no surface.** alfred's `./al test` and
  `./al pytest` bring up stacks of their own; its browser suite also runs
  against `./al host up`. qmcp's cookbook
  flows run in Docker, because Metaflow does not import on Windows, and the
  harness serves without them. A `Dockerfile` in carlos, codecartographer or
  leo makes an image to deploy, and none of them needs it to run.

## Which server is which

`uv run qm instances` reports every server this machine declares, and whether
each is the server its declaration names. The source is `ci/instances.py`; the
procedure, for a person and for several sessions at once, is
[handbook/running-several-repositories.md](https://github.com/quaternionmedia/qm/blob/main/handbook/running-several-repositories.md).

```sh
uv run qm instances                       # every declared server, and its state
uv run qm instances --port 8000           # also look at a port nothing declares
uv run qm instances run --repo dossier --session mine -- uv run dossier serve --port {port}
uv run qm instances prune                 # run-files whose process is gone; --yes removes them
uv run qm instances register --family core            # this machine runs the core family
uv run qm instances register --repo qmcp --repo apothecary --name bench
uv run qm instances register              # what is registered; --clear registers nothing
```

- **A server is found by its run-file, never by its port.** qmcp writes its
  own; `qm dashboard --start` writes one for every other surface it starts;
  `qm instances run` writes one for any command and withdraws it when the
  server exits.
- **Only the declared health path is requested.** A read of qmcp's queue can
  write to it, so nothing else is in reach.
- **A server that states no pid is `answering`, never `identified`.** Only
  qmcp says which process it is today.
- **A registration says what this machine should be running.** It is a family,
  whose members `families.json` resolves when it is read, or a selection named
  repository by repository, or both. It is kept in `~/.qm/registered.json` and
  never committed. Each registered repository then reads as `up`, `silent`,
  `missing` (nothing declares it, and this [corpus](../../ref/glossary.md#corpus){ .glossary-term } says how it starts) or
  `unjudged` (nothing in this corpus says how, as for `rad`).
  `--check` fails on `missing`.
