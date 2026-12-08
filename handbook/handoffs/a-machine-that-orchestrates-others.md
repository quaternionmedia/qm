# Handoff — a machine that orchestrates sessions, agents and other machines

**Stamped 2026-12-07.** `qm` `main` at `75aee4d`; `qmcp` `main` at `cefa0ac`;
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

Beneath the rows the report lists every machine expected to dial in, `here`
or `away`. One that is away is not a row, and `--check` does not count it.

On the machine this was written on, at the stamp, every row was ready, and
no machine was expected or named because that machine knew of none.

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
never calls another's harness across a network, and each machine runs its
own. The private network is ZeroTier, which the share uses. Machines come and
go, so each dials in: the orchestrating machine runs the one secure shell
server, on its private address, and an arriving machine holds a connection to
it that hands its own harness's loopback port back to a loopback port on the
orchestrating machine. The arriving machine needs a client and a key, and
runs no server.

**Not decided**: which of the networks the orchestrating machine is enrolled
on carries this. A person's.

### Once, on the orchestrating machine

`uv run qm orchestrator --listen ADDRESS/PREFIX` keeps the address and prints
the lines for all three, and runs none. Each changes who can reach the
machine, so a person runs each. Afterwards the report's `listener` row says
whether a server answers on that address and on no other.
`docs/journeys/machines-that-come-and-go.md` is the recipes, one command
each, and `--cookbook` walks them against a stand-in.

1. **A secure shell server**, listening on the machine's address on that
   network and on no other.
2. **The firewall passing the server's port from that network's addresses
   alone.** [`share-connection-test.md`](share-connection-test.md) records a
   host whose firewall classed the network's adapter as a public network.
3. **Keys only.** No password is accepted, and none is ever offered by the
   other side.

### For each machine expected

1. **The session's**: `uv run qm orchestrator --expect NAME`. It gives NAME a
   loopback port on this machine, keeps it in the file of expected machines,
   and prints the two things the next steps need.
2. **A person's**: the machine is enrolled on the network. Authorising a
   member reads a token only an administrator can read; a session never reads
   it.
3. **A person's**: the machine's public key goes in the server's list of
   authorised keys, behind the options the command printed. They confine the
   key to listening on its own port, keep it from opening any other port on
   this machine, this machine's own harness included, and end any session it
   asks for. A key without them is a login to the orchestrating machine.
   Where a server reads an account's keys is its own documentation's to say,
   and for an administrator's account on Windows it is not the account's own
   folder.
4. **On that machine**: the `--join` command the first step printed.
   [`a-machine-that-is-orchestrated.md`](a-machine-that-is-orchestrated.md)
   is the page read there.
5. **The session's**: `uv run qm orchestrator --watch`. It asks every expected
   machine on an interval and prints a line when one arrives, leaves, or
   answers with a harness started at another time. The `arrived` line is the
   evidence.

A machine that has dialled in is asked on its port on this machine's
loopback, which the report lists. Giving a session there work is that
machine's own harness's business: an instruction recorded there, approved on
the queue there by the person at it. Nothing here relays an instruction or a
consent from one machine's harness to another's.

`--peer NAME` is the other direction, for a machine that runs a server of its
own and that this machine's client already knows by NAME.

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

`ci/orchestration.yaml` holds what each machine needs under one version, and
`uv run qm orchestrator --requirements` names the ones nothing checks and the
measurements nobody has taken. What follows is what this page's own steps
leave open.

- **No machine has dialled in.** `--join` has been run against no server,
  and the options `--expect` prints and the lines `--listen` prints have
  been read by no server. `--watch`
  and the list of expected machines have been run against stand-ins and
  against this machine's own harness. `--peer` has been run against a name
  the client did not know and a stand-in client.
- **No instruction was carried to an act on a standing harness** in readying
  this one, because that puts a consent on a person's real queue. `qmcp`'s
  suite holds that path against a harness of its own.
- **Whether the orchestrating machine's secure shell server is reachable over
  the private network at all**, through its firewall, is the same question
  `share-connection-test.md` leaves open for the share.
- **The model row asks the model nothing.** A service that lists a model and
  stalls on a request reads `ready`.

## 5. Done, and what follows

Done is a second machine that dialled in and was reported `arrived`, and one
instruction recorded, approved and acted on at that machine by a session this
one started. Then this page's §3 moves to `handbook/` as the method, and the
page is deleted.

The services an orchestrating machine starts are declared nowhere yet.
`records/DRAFT-a-service-is-declared-in-its-own-repository.md` and
`records/DRAFT-a-service-reports-itself-in-one-shape.md` decide how they will
be; until a repository carries its declaration, `ci/dashboard.py` holds the
copy this command reads the harness's port from.
