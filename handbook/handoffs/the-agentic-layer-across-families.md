# Handoff — one agentic layer across the families

**Stamped 2026-12-06.** `qm` `main` at `91b9285`; `hearth` `main` at
`2f00292`; `qmcp` `main` at `9c3218d`; `apothecary` `main` at `d4f8d965`;
ShowRunner `feat/family-dispatch` at `32a3097`. Every figure here was true at
those commits and nowhere else. Re-derive each with `gh` and the tree before
acting on it.

The aim is an agent reaching every family the same way. `hearth` holds
`family/1`, the contract a family's members and hubs answer, and the
coordinator a family's hub runs. `qmcp` is the harness an agent acts through:
its tool API, its MCP server `qmcp_mcp.py`, and the Agent Host Protocol at
`/v1/ahp`. This page is the plan for the integration tests that hold the two
together in `irl`, `performing` and `core`: one vocabulary for every hub, one
answer through every door, and one consent for every write.

## 1. State

The state at the stamp. A phase marked **Done** in §3 says what it changed.

### hearth's coordinator, by family

| Family | Hub | How it runs the coordinator | Held to `family/1` by |
|---|---|---|---|
| `irl` | apothecary | imports `qm-hearth`, pinned to a hearth commit, in `apothecary/family/hub.py` on `main` | `tests/test_family_hub.py`, its pin registered under `family-contract` in `ci/interop-registry.yaml` |
| `performing`, through `show-control` | ShowRunner | hearth's `docs/coordinator.md` and `demo/loopback.py` name a copy at `src/showrunner/plugins/family/coordinator.py`, and no branch on ShowRunner's host carries that path. `ci/family-demo.yaml` runs `feat/family-dispatch`, whose `plugins/family.py` delivers on the same routes with code of its own | nothing registered |
| `instruments`, within `performing` | the looper in hearth's `tests/test_coordinator.py` | imports | hearth's own suite |
| `core` | none | none | none |

`core` drives the corpus and its tooling, and
`records/DRAFT-a-family-is-bordered-by-what-it-drives.md` §3 gives it no hub.
`qmcp` is one of its members.

A hub serves `family/1`'s reads alone: its identity, its members with each
delivery's outcome, and a pull member's last action. **Firing is the
exemplar's own**: ShowRunner's programmer, apothecary's hold of a site's
wiring, the looper's `POST /beat`. Nothing in the contract fires a cue.

### qmcp's doors

| Door | What it reaches |
|---|---|
| `GET` and `POST /v1/tools` | every tool `qmcp.tools.published_registry` imports: the built-in tools, alfred's and apothecary's |
| `qmcp_mcp.py`, an MCP server on stdio | the server's tools through `list_server_tools` and `invoke_server_tool`, beside the repository's own tools: flows, the human queue read-only, tests |
| `QMCPToolset` | the same tools, for a pydantic-ai agent, each call an invocation qmcp records |
| `/v1/ahp` | a turn, recorded as an instruction and acted on by one of qmcp's runtimes behind consent for one run |

The three tool doors meet, because each call is an invocation row. **The
protocol door does not meet them.** An act's runtime is handed none of qmcp's
tools: nothing under `qmcp/integrations/agents/` imports the registry or the
toolset. A turn over `/v1/ahp` cannot read a hub through qmcp.

### What reaches a family

- **apothecary.** `apothecary_*` read apothecary's own HTTP API, not its
  `family/1` routes. They are tested against `httpx.MockTransport` with
  recorded answers, and a running apothecary is checked by hand (qmcp's
  `docs/integrations/apothecary.md`). apothecary#197, open, sends a query from
  its ring to qmcp as an instruction.
- **alfred.** `alfred_*` are tested on a socket against a stand-in
  (`tests/test_integration_alfred_on_a_socket.py`).
- **ShowRunner and its members.** No qmcp tool reaches them. In
  `ci/family-demo.yaml` joe's `qmcp` port is reserved and `unbound`: the demo
  runs with no harness, and its check expects none.
- **No tool speaks `family/1`.** Nothing in qmcp names hearth, and hearth
  names qmcp only as the port its demo reserves for joe.

### The baseline

Phase 0's readings, taken on 2026-12-06 with `qm` at `d2d1c1e`. apothecary
and `qmcp` were read from a checkout of each one's host `main`, not from the
sibling clone.

| What ran | At | Reading |
|---|---|---|
| hearth, `uv run pytest -q` | `main` `2f00292` | exit 0, 129 passed |
| apothecary, `uv run pytest tests/test_family_hub.py -q -s` | `main` `d4f8d965` | exit 0, 9 passed; `family/1 conformance: 9 applicable, all passing; 14 not applicable` |
| qmcp, `tests/test_agents_host.py` and `tests/test_agents_host_published_client.py` | `main` `9c3218d` | exit 0, 95 passed, after `npm ci --ignore-scripts --prefix tests/published_client`; without it two of the published client's tests skip |
| `uv run qm family-demo --plan` | `d2d1c1e` | exit 0; the `core` phase's members run, joe's `qmcp` port among its three, and every other phase is `later` |
| `uv run qm interop` | `d2d1c1e` | exit 0; under `family-contract`, hearth `0.0.1` and apothecary `unknown` |
| `uv run qm family-suite --family irl --family performing --family core` | `d2d1c1e` | exit 0; `shape` established by `qm`, dossier and codecartographer, all in `core`; `cover` and `contract` not reached |

No reading is a defect in a repository under test. Two say something about
the tools Phase 5 and Phase 6 build on.

- **`qm interop` reads the sibling clone's checkout**, and reports a file the
  checkout lacks as a version nobody claims. The apothecary clone it read was
  on a branch without `tests/test_family_hub.py`; at `main` that file pins
  `0.0.1`. An environment difference, and a message that names the wrong
  cause.
- **`qm family-suite` starts three members' suites**, the ones its `SUITES`
  table names, and every one is in `core`. No member of `irl` or `performing`
  reports, `qmcp` and apothecary included, so Phase 5's rows begin by giving
  the command a way to start them.

A fresh checkout of `qmcp` syncs only after
`git submodule update --init vendor/vox`.

## 2. The invariants the tests hold

1. **One vocabulary for every hub.** qmcp reads a hub through `family/1`
   alone, and no tool names a family. A hub is named by URL in qmcp's
   settings, as apothecary is.
2. **One answer through every door.** A call made over `/v1/tools`, over
   `qmcp_mcp.py`, through `QMCPToolset` and from an act a `/v1/ahp` turn
   starts returns the same result, and leaves one invocation row naming the
   door it came through.
3. **One consent for every write.** Firing a cue is an act with a budget. It
   asks consent on qmcp's human queue whichever door it came through, and
   nothing reaches the hub until a person approves it. A held or expired
   request leaves the hub's audit as it was.
4. **One refusal for every failure.** A hub that is down, slow, or answers
   422 or 503 is reported in the hub's own words through every door, as the
   apothecary tools report apothecary's `detail`.
5. **One version.** qmcp pins the hearth vector-set version its tests replay,
   and `uv run qm interop` compares it with hearth's.

## 3. The phases, in order

Each phase is one pull request in the repository it names, merged before the
next begins.

### Phase 0 — the baseline, in qm

Run what exists and record each exit with its commit: hearth's suite;
`uv run pytest tests/test_family_hub.py -q -s` in apothecary; qmcp's
`tests/test_agents_host.py` and `tests/test_agents_host_published_client.py`,
the second with Node and the package it pins;
`uv run qm family-suite --family irl --family performing --family core`;
`uv run qm family-demo --plan`; `uv run qm interop`. Done is the readings
added to §1 of this page, each red named as a defect or an environment
difference. **Done**: §1's baseline holds them.

### Phase 1 — a family inside a test, in qmcp

qmcp's test extra takes `qm-hearth` pinned to a hearth commit, as apothecary
does. A fixture stands up a hub and its members on loopback sockets from
hearth's own pieces, `coordinator.router`, `hearth.Member` and
`hearth.testing`, in each shape a hub takes: members hosted in the hub, as
irl's are; push and pull members beside it, as show-control's are; a hub
fired on a beat, as instruments' is. It needs no sibling clone and runs in
qmcp's CI. Done is the fixture, and `hearth.conformance.check_hub` passing
against each shape. **Done**: `tests/family_hubs.py` in `qmcp` is the fixture,
and `standing(shape)` serves each shape; `pyproject.toml` there names the
hearth commit.

### Phase 2 — the family tools, in qmcp

`family_identity`, `family_deliveries` (`GET /family/`) and `family_member`,
a member's state or a pull member's last action. Reads only, against a hub
named in settings, with a reference page beside `docs/integrations/apothecary.md`
carrying the error table invariant 4 asks for. Done is each tool tested
against each Phase 1 shape and against a hub that refuses, and
`qmcp tools list` naming them. **Done**: `qmcp/tools/family.py` holds them and
`docs/integrations/family.md` in `qmcp` is their reference. `QMCP_FAMILY_HUBS`
names each hub, as a JSON object of name to address, and a tool's `hub` input
takes one of those names; one `qmcp` reads every family's hub. `family_member`
reads a push member's state from the member, at the address the hub holds for
it, and returns none for a member hosted in the hub, which the contract gives
no route.

### Phase 3 — the doors agree, in qmcp

An invocation row carries no caller at the stamp, so the row gains the door
it came through, as an instruction already carries its way in. It names a
door and nothing of who or where, which [`qm-queue.md`](qm-queue.md) §3
holds open. One parametrised test calls each family tool over `/v1/tools`,
over `qmcp_mcp.py` spawned on stdio with an MCP client, and through
`QMCPToolset`, and asserts one result and one row per call naming its door.
Then the protocol door. An act's runtime is handed qmcp's tools, the local
model's first (§4). qmcp's scripted runtime gains a script of tool calls, so
the path from a turn to a tool runs in CI with no model: a turn over
`/v1/ahp`, approved on the queue, reads a Phase 1 hub through a family tool
and completes with the tool's answer, from the protocol's published
TypeScript client as well as from qmcp's own. The local model's runtime makes
the same call where a model runs, in Phase 5. Done is that test green, and
qmcp's `docs/integrations/agent-host-protocol.md` saying what a turn reaches.
**Done**: an invocation row carries `door`, one of `http`, `mcp`, `toolset` and
`protocol`, as the caller says it; `tests/test_tool_doors.py` in `qmcp` holds
the three doors to one answer and one row each. An act hands its runtime
qmcp's address as `Brief.tools`, and the scripted runtime follows the
`call <tool> <JSON>` lines of its instruction; `tests/test_turn_reaches_a_tool.py`
carries an approved turn to `family_identity` from a client of its own and
from the published one. The local model's runtime offers its model the
family read tools the server publishes and makes each call the model asks
for; `tests/test_local_runtime_asks_qmcp.py` in `qmcp` holds what it offers,
the row a call leaves and what it refuses. Every other runtime is handed the
same address and does nothing with it.

### Phase 4 — firing behind consent, in hearth then qmcp

hearth gains a hub route that fires a cue and its family block through the
exemplar's own fire, with vectors and a new conformance version (§4);
apothecary, the looper and ShowRunner's hub on the branch
`ci/family-demo.yaml` names each serve it. qmcp gains `family_fire`, the one
write, and asks consent on its human queue before the route is called. Done
is a test per door that a held, an approved and an expired request each leave
the hub's audit as invariant 3 says, and each hub's pin moved to the new
version. **Done in hearth and qmcp**: `coordinator.router(fire=...)` serves
`POST /family/fire`, the vector set is at `0.0.3` with hub cases that need
`fire`, and `hearth check --hub URL --fire` asks them. `family_fire` in `qmcp`
is two calls with a person between them, an ask and a fire on its
`request_id`, and `tests/test_family_fire.py` there holds the three cases
through the HTTP route, `qmcp_mcp.py` and `QMCPToolset`. **Not done**: no
exemplar gives the route its fire. apothecary, and ShowRunner's hub on the
branch `ci/family-demo.yaml` names, serve no fire route and pin `0.0.1`, so
`uv run qm interop` reports the surface as disagreeing until each moves.

### Phase 5 — the real hubs, per family, in qm

`qm family-suite` gains a row per family in its *contract + seam* tier for
the agentic seam, local and advisory as the command already is.

- **irl.** apothecary's `main` served on a reserved port; a qmcp started for
  the run with its own database, naming apothecary and its hub; Phase 3's
  calls replayed against it; `hearth check --hub` on the hub.
- **performing.** A `qm family-demo` wave in which joe's `qmcp` port is bound
  by a qmcp started for the run. joe's page reaches it, and the family tools
  read the hub `ci/family-demo.yaml` names, judged by `hearth check --hub`
  like any other.
- **core.** The trio as `qm dashboard` brings it up, qmcp, codecartographer's
  window and dossier, with Phase 3's calls made against it, and the window's
  interactions view listing each call's row with its door.

Where a local model runs, each row also starts a turn over `/v1/ahp` on the
local model's runtime that reads its family's hub through a family tool.

Done is `uv run qm family-suite --family irl --family performing --family core`
reporting the row reached for each family, or `not reached` with what it
would take. **Done for a hub that is up, and for `irl`'s started**:
`ci/family_agentic.py` holds the rows, `--hub FAMILY=URL` names a hub that is
already up, and `--start irl` runs apothecary with simulated machines for the
row, from a checkout that carries its hub, and stops it after. A row starts a
qmcp for the run from its clone, reads the hub through the three read tools,
reads each call's door, and has the hearth clone judge the hub. **Not done**:
nothing starts a demo wave or the trio for the run;
joe's `qmcp` port is not bound; `core`'s row stays `not reached` until
something asks whether codecartographer's window lists a call's row; no row
calls through a door other than the HTTP route, fires, or starts a turn.

### Phase 6 — the version on the surface, in qm

`ci/interop-registry.yaml` names qmcp under `family-contract`, reading the pin
its Phase 1 tests replay, with a `covers` row saying it is a client, neither a
hub nor a member, and printing the coverage line the surface asks for. Done
is `uv run qm interop` comparing qmcp's pin with hearth's.

## 4. Decisions

Each phase rests on these. The decisions made after them, and where each is
built, follow.

- **An act's runtime is handed qmcp's tools**, the local model's runtime
  first and the other runtimes after it. The local model is the one
  `plans/the-shop-assistant.md` puts the workshop's tools in the hands of.
- **The local model's runtime calls qmcp's tools over HTTP, from its own
  tool loop.** Its adapter is not rebuilt as a PydanticAI agent and does not
  use `QMCPToolset`: a tool of qmcp is one more line of the protocol its
  prompt states, and a call is a request to `POST /v1/tools/{name}` naming
  the door the act was handed.
- **`family/1` gains a hub route that fires a cue**, a contract change in
  hearth with vectors and a new conformance version. Each hub fires through
  its exemplar's own fire, and qmcp calls the route only through
  `family_fire`, once a person approves the request on qmcp's human queue.
- **A hub fires for a caller on its own loopback only.** `POST /family/fire`
  asks for no account and refuses any other caller 403, so a hub is fired by
  what runs on its machine. The qmcp that fires a hub runs beside it.
- **The performing row tests the ShowRunner branch `ci/family-demo.yaml`
  names**, `feat/family-dispatch` at the stamp, whose `plugins/family.py`
  delivers on `family/1`'s routes with code of its own. The row follows that
  file, so it reaches the copy hearth's pages describe when the file names a
  branch that carries it.
- **`core`'s row tests the trio** `qm dashboard` brings up: qmcp,
  codecartographer's window and dossier. `core` keeps no hub, as
  `records/DRAFT-a-family-is-bordered-by-what-it-drives.md` §3 gives it none.
- **One `qmcp` reads every family's hub.** Its settings hold each hub under
  a name, and every family tool takes that name; no family needs a `qmcp` of
  its own.
- **A call's door is the caller's word.** Every door ends at one route, so
  the caller names its door and qmcp records it unverified; a call that names
  none is recorded as `http`.

### Decided, and where each is built

Each is decided. What follows the dash is where it is built, and what is not.

1. **A runtime's call inside an act that no protocol turn started is recorded
   under the door `act`**, so `http` names a direct call to the route alone.
   — Built in `qmcp`: `tools_for` in `qmcp/instructions/act.py` hands the
   door, and `tests/test_turn_reaches_a_tool.py` holds it.
2. **The local model is offered every tool of qmcp that only reads.** A tool's
   published definition says whether it only reads, and the local runtime
   offers each that does. — Built in `qmcp`: a registration's `reads_only`
   is published on the definition, and `tests/test_local_runtime_asks_qmcp.py`
   holds what is offered. Nothing checks a handler against its mark. Whether
   a model picks the tool that answers a question, or asks again after a
   refusal, is held by no test. In a run by hand on 2026-12-07 the workshop's
   local model, asked how a hub's members are reached, called `family_member`
   with the hub's name, was refused, and answered without calling another
   tool; each tool offered adds a line to the prompt.
3. **A fire that carries a forwarding header is refused**, 403 from loopback
   as from anywhere: `Forwarded`, `X-Forwarded-For` or `X-Real-IP`. A proxy on
   the hub's machine that strips them still passes as loopback. — Built in
   hearth's `coordinator.router`, with the hub case `fire-forwarded-refused`.
4. **A hub that refuses the checker's cue conforms.** `hearth check --fire`
   takes either answer to the cue that names nobody: 200 with the name and a
   delivery recorded that reaches nobody, or 422 with a detail and nothing
   recorded. — Built in hearth's checker and its vectors.
5. **A delivery's row at `GET /family/` carries the action that was sent**,
   under conformance version `0.0.3`, so what a pull member is waiting for is
   read without the read being its delivery. — Built in hearth, with the hub
   case `audit-deliveries-carry-their-action`; `qmcp` pins `0.0.3` and
   `family_deliveries` answers the action. No exemplar outside hearth serves
   that version.
6. **A consent survives a fire the hub refused, and no other.** A refusal
   fired nothing, so the approval can be fired on again; a fire the hub did
   not answer, or answered with a server error, may have fired, and spends
   it. — Built in `family_fire`; `tests/test_family_fire.py` in `qmcp` holds
   each case.
7. **A scripted act's approval covers the fires its script spells out.** A
   runtime that chooses its own calls still asks a consent for each fire. The
   act hands the tool proof of its approval; the door, which is the caller's
   word, is not that proof. — Built in `qmcp`: the scripted runtime names its
   instruction in each call, and `family_fire` fires without asking only when
   the server's record of that instruction bears the call out, one fire to a
   line of the script. `tests/test_scripted_fire.py` holds it. Two calls
   reaching one unused line at the same moment are held by no test.
8. **The suite starts each family's real exemplar for the run**, on a flag,
   and stops it after: apothecary, then ShowRunner's hub on the branch
   `ci/family-demo.yaml` names, then the trio with a check of
   codecartographer's window, one pull request for each. A hub already up is
   still named with `--hub`. — Built for `irl`: `--start irl` runs apothecary
   with simulated machines from a checkout that carries its hub.
   `performing` and `core` are not built: nothing starts ShowRunner's hub or
   the trio, and `core`'s row is never reached.
9. **The fire route has a draft record in `records/` here**, an org-level
   decision that hearth's contract page links to: the route, its callers,
   what it refuses and what conforms. — Drafted as
   `records/DRAFT-a-hub-is-fired-over-a-route.md`, which hearth's
   `docs/contract.md` names. It is not ratified.

## 5. Standing constraints

- Every server a test starts binds loopback on a reserved port with state of
  its own, and touches no person's queue and no default port:
  `qmcp.testing.throwaway_server` in qmcp, the `ports` block in
  `ci/family-demo.yaml` here.
- Phases 1 to 4 need no sibling clone and run in their repository's CI.
  Phase 5 and Phase 6 read sibling clones, so they stay local and advisory,
  as `qm family-suite` and `qm interop` are.
- A test that drives a write is seen red once, by a mutation written beside
  it (`AGENTS.md` item 13).
- A turn on the local model caps what the model may write and how long the
  turn may wait, and a turn that reaches either cap fails rather than hangs.
- hearth is rostered at `qm/hearth`, where `qm estate` and the family
  commands look for it.
