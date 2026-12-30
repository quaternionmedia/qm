<p class="qm-eyebrow">journeys · several machines</p>

# Machines that come and go

Give work to machines that join and leave. One machine listens on a private network; each of the others dials in to it and hands over its own [harness](../ref/glossary.md#harness){ .glossary-term } for as long as it stays. Every recipe on this page is one command in the `qm` clone.
{ .qm-lede }

The machine that listens is the **orchestrating** machine. A machine that dials in is an **arriving** machine. Each runs a harness of its own, on its own loopback; no harness answers on a network.

## The recipes

| You want to | Where | Run |
|---|---|---|
| see the whole thing work, with no second machine | either | `uv run qm orchestrator --cookbook` |
| know whether this machine is ready | either | `uv run qm orchestrator --start` |
| read what each machine needs, and what nothing checks | either | `uv run qm orchestrator --requirements` |
| say where machines dial in, and get the plan | orchestrating | `uv run qm orchestrator --listen ADDRESS/PREFIX` |
| expect a machine | orchestrating | `uv run qm orchestrator --expect NAME` |
| see who arrives and who leaves | orchestrating | `uv run qm orchestrator --watch` |
| read a machine's interactions as they happen | orchestrating | `uv run qm orchestrator --window NAME` |
| arrive | arriving | `uv run qm orchestrator --start --join ACCOUNT@ADDRESS --as PORT` |
| leave | arriving | stop that command |

## 1. Walk it first, on one machine

This walks a machine being expected, arriving, restarting its harness and leaving. A stand-in on loopback plays the arriving machine's harness, and the file of expected machines is made for the run. It dials nothing and needs no server.

```sh
uv run qm orchestrator --cookbook
```

```text
A MACHINE THAT COMES AND GOES, AGAINST A STAND-IN
================================================================
  step 1: expected, and not yet dialled in
  [ok]   away stand-in port 63431 here
  step 2: its harness answers on its port here
  [ok]   2026-12-08T01:30:25+00:00 arrived stand-in, its harness started the first start
  step 3: its harness answers with another start time
  [ok]   2026-12-08T01:30:25+00:00 restarted stand-in, its harness started the second start
  step 4: nothing answers on its port here
  [ok]   2026-12-08T01:30:28+00:00 left stand-in
```

The port and the times differ on every run. A step whose line is not the one it calls for reads `[NOT OK]`, and the command exits non-zero.

## 2. Make the orchestrating machine listen

Name the address the machine holds on the private network, with the network's prefix:

```sh
uv run qm orchestrator --listen 10.1.2.3/24
```

It keeps the address and prints the plan: the lines that install a secure shell server on that address and no other, pass its port from that network alone, and make the list of authorised keys. **It runs none of them.** Each changes who can reach the machine, so a person runs each, in an elevated shell, in the order printed. A plan is written for Windows; on another platform the command says what a plan has to achieve.

Then ask whether it worked:

```sh
uv run qm orchestrator --check
```

The `listener` row is `ready` when a secure shell server answers on that address and none answers on loopback. A server that also answers on loopback listens on more than the one address.

## 3. Expect a machine

```sh
uv run qm orchestrator --expect stage-left
```

It gives `stage-left` a loopback port on this machine and prints two things:

- **The options that go before that machine's public key** in the list of authorised keys. They confine the key to its own port. Without them the key is a login to this machine. A person adds the line, and authorises the machine on the private network.
- **The command that machine runs**, with this machine's account and address filled in.

A name keeps the port it was first given, so expecting a machine twice changes nothing.

## 4. Arrive, and leave

On the arriving machine, once: make a key for this purpose, give its public half to the person at the orchestrating machine, and connect to that machine once by hand to accept its host key. Then, each time:

```sh
uv run qm orchestrator --start --join ACCOUNT@ADDRESS --as PORT
```

It starts the harness if it is down and holds the connection until it is stopped. Stopping it is leaving. Nothing redials: after a connection ends, run it again.

While it is held, the arriving machine's harness answers on the orchestrating machine's loopback, to anything running there. Dial in only to a machine whose every account is somebody who would be trusted at this one's keyboard.

## 5. Watch

```sh
uv run qm orchestrator --watch
```

It lists every expected machine as `here` or `away`, then asks each every ten seconds and prints a line when one arrives, leaves, or answers with a harness started at another time. `--every SECONDS` changes the interval. The ordinary report, with no `--watch`, carries the same list once.

Work is then given on the arriving machine's own harness, and approved by the person at that machine: an instruction recorded there, a consent answered there. Nothing relays either from one harness to another.

## 6. Read a machine's interactions as they happen

```sh
uv run qm orchestrator --window stage-left
```

It starts the web front end, `codecartographer`, on a port the machine picks, reading `stage-left`'s harness through its port here, and prints the address to open. Each machine watched gets a window of its own, so no window mixes two harnesses; the window on this machine's own harness is `uv run qm dashboard --start web`.

In the window, the **Estate** panel says which harness answered. The **Interactions** panel lists each instruction, the question it raised and who answered, names the harness it read by its process, port and start time, and reads again every few seconds while it is open. **Draw as a graph** puts the rows on the canvas, and with *follow the harness* ticked the graph is drawn again when the rows change. So an instruction recorded on that machine arrives in the window without a reload.

The window is handed the log of section 8, the one this command writes. A front end that reads it lists the machine under **Machines** in the Interactions panel, with where its newest line leaves it, and draws it on the graph: the machine at the left, in one look while it is here and another once it is away, and to its right each of its newest lines, oldest at the top, named by its kind and time. An instruction that names nobody is a node of its own while it is among the newest, so the graph alone shows a machine expected, arriving, instructed, asked, answered and leaving. A new line draws the graph again as a new row does.

The Interactions panel, and its reading of the log, are on `codecartographer`'s open pull requests and not on its default branch. `--from PATH` runs the window from a checkout that carries it:

```sh
uv run qm orchestrator --window stage-left --from ../codecartographer.worktrees/<checkout>
```

`uv run qm orchestrator --close stage-left` stops the window. A window opened on a machine that is away says the harness does not answer, and reads it once the machine arrives.

What the window cannot show: that a machine is reachable now. Where a machine stands is its newest line in the log, and a watch that is not running writes none. Nothing on the graph joins a machine to an instruction: no row of a harness names the machine it runs on.

## 7. What each machine needs

```sh
uv run qm orchestrator --requirements
```

The requirements the command holds are written down in [`ci/orchestration.yaml`](https://github.com/quaternionmedia/qm/blob/main/ci/orchestration.yaml) under one version. Each says which machine needs it, whether a person or a session supplies it, which row of the report checks it, and what it rests on: a file that says so, something it follows from, a measurement, or nothing yet. The command checks the file and prints the tally, with the requirements nothing checks and the measurements nobody has taken listed by name.

The set is sealed. A requirement changed without a new version and seal is a finding, and the command prints the seal the changed set would carry.

## 8. The log of interactions

Every interaction is appended to `~/.qm/orchestrator-events.jsonl` as one line of JSON; `--events PATH` writes another file. A line looks like this:

```json
{"at": "2026-12-08T12:40:57+00:00", "by": "cookbook", "detail": {"stand_in": true, "started_at": "the first start"}, "kind": "arrived", "machine": "stand-in", "version": "0.0.1"}
```

| Field | Holds |
|---|---|
| `at` | when, in UTC |
| `version` | the requirements' version the interaction was held to |
| `by` | the option that wrote it: `report`, `listen`, `expect`, `watch`, `join`, `window` or `cookbook` |
| `kind` | `ready` and `not-ready` for a report's rows; `listening`; `expected`; `here` and `away` when a watch starts; `arrived`, `left` and `restarted`; `joining`, `not-joined`, `left-by-hand` and `connection-ended` on an arriving machine; `opened`, `not-opened`, `closed` and `not-closed` for a window; `walked` when a cookbook ends |
| `machine` | the expected machine's name, where the event has one |
| `detail` | what that kind adds; a cookbook's lines carry `stand_in` |

The command only appends to the log. A window that shows the interactions reads it.

## When a step does not work

| What you see | What it means | What to do |
|---|---|---|
| `no plan: … is not an address with its network's prefix` | the address was given alone | add the prefix, as in `10.1.2.3/24` |
| `no plan is written for this platform` | the plan's lines are Windows's | do what the message lists, by that platform's own means |
| `not ready  listener  nothing answers at …` | no server listens on that address | run the plan `--listen` prints |
| `not ready  listener  … listens on more than …` | the server answers on loopback too | confine its listen address, then start it again |
| `nothing answers on port … here, so there is no harness to hand over` | `--join` was run with the harness down | add `--start` |
| `The connection ended (255)` straight away | the client was refused: an unknown host key, a key not authorised, or a port something else holds | connect once by hand and read what the client says |
| `FINDING  the requirements do not match their seal` | a requirement was changed under the same version | give the file a new `version` and the `seal` the finding prints |
| `the event log is not written` | the log's folder cannot be written | pass `--events` a path that can |
| `not opened: … is not an expected machine` | a window is opened on a name in the file of expected machines | `--expect` it first |
| the window has no Interactions panel | the front end's checkout predates it | `--from` a checkout that carries it |
| the window lists no machine | the checkout predates the reading of the log, or no line of the log names one | `--from` a checkout that carries it; `--expect` and `--watch` write the lines |
| a machine stays `away` after it joined | what answers on its port is not a harness of the declared port | read `uv run qm orchestrator` on that machine |

## What this has not been run against

No machine has dialled in to another. `--join` has dialled no server, and no server has read the plan's lines or the key options. The two handoff pages carry that state and the steps that close it: [for the orchestrating machine](https://github.com/quaternionmedia/qm/blob/main/handbook/handoffs/a-machine-that-orchestrates-others.md) and [for an arriving one](https://github.com/quaternionmedia/qm/blob/main/handbook/handoffs/a-machine-that-is-orchestrated.md).
