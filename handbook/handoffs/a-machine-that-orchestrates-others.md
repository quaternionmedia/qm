# Handoff — a machine that orchestrates sessions, agents and other machines

**Stamped 2026-12-07.** `qm` `main` at `d38a8f3`; `qmcp` `main` at `cefa0ac`;
`hearth` `main` at `203b49d`. Every reading here was true at those commits, on
the day and the machine it was taken on, and nowhere else. Re-derive each
before acting on it: `uv run qm orchestrator` re-derives §1 in one command.

An orchestrating machine is one whose harness is up, whose human queue and
instruction inbox are read by a person, and from which other sessions, a
local model and other machines are given work. This page says how a machine
is made one, how a session works under one, and what is not yet established
about reaching another machine. Nothing in it is a decision; the decisions
are in the records it names.

## 1. Readying a machine

```
uv run qm orchestrator --start
```

It starts the harness if it is down, then prints one row for each thing the
machine needs, `ready` or `not ready` with what it would take. Every request
it makes is a read, and its docstring (`ci/orchestrator.py`) says what each
row asks.

| Row | Ready means | When it is not, who acts |
|---|---|---|
| `harness` | `qmcp` answers its health route on its declared port, on loopback | the command, with `--start`; a clone with no environment needs `uv sync --all-extras` in `qmcp` first |
| `tools` | tools are published, and the ones that only read are marked | the session: move the `qmcp` clone to a commit that carries the mark |
| `queue` | the human queue is readable | nobody, if the harness is up. A count above none is a person's to answer: `uv run qmcp human list` in `qmcp` |
| `inbox` | the instruction inbox is readable | nobody. A row still open is a person's to act on or leave |
| `model` | the harness's own check finds a local model served | **a person.** `uv run qmcp localmodel plan` prints the commands; installing a model service and pulling a model are downloads, and theirs to run |
| `peer NAME` | another machine's harness answers through a forwarded connection | **a person**, for everything in §3 |

On the machine this was written on, at the stamp, every row but a peer was
ready, and no peer was named because that machine knew of none.

`--start` starts the harness and nothing else. The front ends, a family's
members and a shared stack are started by `uv run qm dashboard`, which lists
each with the command that starts it.

## 2. Working under an orchestrating machine

A session opens as `AGENTS.md` says, and `handbook/async-contract.md` is the
contract for working beside other sessions. What the harness adds:

- **Work is given as an instruction.** `uv run qmcp instruct "<text>"
  --project <name>`, in the `qmcp` clone, records one. Recording runs
  nothing.
- **Nothing runs without a person's approval.** `uv run qmcp instructions
  act <id> --runtime <name> --budget 1` declares what it would run, asks a
  consent on the human queue, and runs only on approve. A session never
  answers a consent, its own included: `uv run qmcp human respond` is a
  person's command.
- **A fire needs its own approval**, apart from a fire an approved script
  spells out (`qmcp`'s `docs/integrations/family.md`).
- **The local model reads and does not write.** Its runtime is offered every
  tool the harness publishes as only reading, and no other
  (`qmcp`'s `docs/integrations/voice.md`). In runs by hand it has called a
  tool with the wrong argument and then answered without calling another, so
  what it reports about a hub is checked against the hub before it is
  repeated.
- **Launching an agent or a parallel session is a person's decision.** State
  what it is for, when it should end and when it will be stopped, and wait
  for the answer. One worker per pull request, each in a checkout of its own
  beside the clone, never in the clone another session is using.
- **A session reads the queue as a list.** Reading one request by its id
  expires it once its time has passed
  (`records/DRAFT-monitoring-seam-and-instance-identity.md`).

## 3. Another machine

**Decided.** A harness answers its own loopback and asks for no account, and
`records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md` §2 says a
member that asks no login is never reachable from a device. So one machine
never calls another's harness across a network. Each machine runs its own;
the orchestrating machine reaches another's through a connection that has a
login of its own, forwarding that machine's loopback port for as long as one
question takes. `uv run qm orchestrator --peer NAME` does that with the secure
shell client, for a `NAME` the client's own configuration already knows, and
never asks for a password.

**Not decided**: which machines, and which private network they share. Both
are a person's.

What a peer needs, in order, and whose each step is.
[`a-machine-that-is-orchestrated.md`](a-machine-that-is-orchestrated.md) is the page read
on the peer, with what the login in step 2 grants:

1. **A private network both machines are enrolled on** (§1 of the same
   record). Creating a network and enrolling a device are the operator's
   acts: each grants access, and on the network software the share uses,
   enrolling reads a token only an administrator can read. A session never
   reads it.
2. **A secure shell server on the peer**, answering on the private network's
   address, with the orchestrating machine's public key authorised. Making a
   key, installing a server and opening a port to the private network are
   changes to security settings: the session states the rule and what it
   exposes, and a person runs it.
3. **A host entry in the orchestrating machine's client configuration**,
   naming the peer's private address and the key. A person's, since it names
   a key.
4. **The peer's own harness, up on its loopback**: `uv run qm orchestrator
   --start` on the peer.
5. **Then the session's**: `uv run qm orchestrator --peer NAME --check`, and
   the row is the evidence.

Giving a session on the peer work is then the peer's own harness's business:
an instruction recorded there, approved on the queue there. Nothing here
relays an instruction or a consent from one machine's harness to another's.

### What earlier work on the private network left

Read these before step 1, and re-derive each.

- [`share-connection-test.md`](share-connection-test.md) is the open test of
  a device other than the host reaching a share over the private network: a
  second node in a container on the host, then a phone on mobile data. At its
  stamp no device other than the host had reached the share, and
  [`qm-queue.md`](qm-queue.md) §5 carries that as not verified. It says the
  host's firewall classed the network's adapter as a public network.
- alfred's `./al share`, with its `docs/share.md` and `docs/join.md`, creates
  and manages that network, with the controller on the host. It is on an open
  pull request against a branch that is not alfred's default.
- `perspectives/2026-11-25-sharing-a-dev-state.md` records that the network
  relays packets through servers the organisation does not hold when two
  devices cannot reach each other directly, encrypted, and that the record's
  first wording said otherwise.
- At the stamp, the machine this was written on ran that network software as
  a service with more than one of its adapters up. Which networks those are,
  and whether it is still a controller, was not read: reading it takes the
  administrator's token.

## 4. Not established

- **No peer has been asked.** `--peer` has been run against a name the
  client did not know, and against a stand-in client in its tests. A forward
  that carries an answer has been seen on no machine.
- **No instruction was carried to an act on a standing harness** in readying
  this one, because that puts a consent on a person's real queue. `qmcp`'s
  suite holds that path against a harness of its own.
- **Whether the peer's secure shell server is reachable over the private
  network at all**, through each machine's firewall, is the same question
  `share-connection-test.md` leaves open for the share.
- **The model row asks the model nothing.** A service that lists a model and
  stalls on a request reads `ready`.

## 5. Done, and what follows

Done is a second machine named as a peer, its row `ready`, and one
instruction recorded, approved and acted on at that machine by a session this
one started. Then this page's §3 moves to `handbook/` as the method, and the
page is deleted.

The services an orchestrating machine starts are declared nowhere yet.
`records/DRAFT-a-service-is-declared-in-its-own-repository.md` and
`records/DRAFT-a-service-reports-itself-in-one-shape.md` decide how they will
be; until a repository carries its declaration, `ci/dashboard.py` holds the
copy this command reads the harness's port from.
