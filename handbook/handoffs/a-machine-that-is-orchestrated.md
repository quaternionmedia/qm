# Handoff — a machine that is orchestrated

**Stamped 2026-12-07.** `qm` `main` at `3cf6ef1`; `qmcp` `main` at `cefa0ac`.
Every reading here was true at those commits. No machine has been readied by
this page: §5 says what that leaves unknown.

An orchestrated machine is one another machine gives work to. It runs a
harness of its own, on its own loopback, with a queue a person at it reads;
the orchestrating machine asks that harness questions through a login the
orchestrated machine grants.
[`a-machine-that-orchestrates-others.md`](a-machine-that-orchestrates-others.md)
is the other side, and its §3 lists the same steps from there. This page is
read on the machine being readied, by the person at it and by a session
opened on it. Nothing in it is a decision; the decisions are in the records it
names.

## 1. What the machine needs before anything is run

| Needed | Why | Whose |
|---|---|---|
| `git`, and `uv` | every command here is `uv run` in a clone | a person: both are installs |
| A Python the harness accepts | `qmcp`'s `pyproject.toml` states it, and it is newer than the one `qm` asks; `uv` fetches one when none is installed | a person, since it is a download |
| Clones of `qm` and `qmcp`, side by side | `qm orchestrator` finds the harness's clone beside its own, or one directory above | the session, once a person has signed the host's client in |
| An environment in `qmcp` | `uv sync --all-extras` there, as its CI does; a plain `uv sync` leaves out the extras its runtimes import | the session |
| A secure shell server | the orchestrating machine's only way in | a person: §3 |
| A local model, if work is to be given to one | `uv run qmcp localmodel plan` in `qmcp` prints what to run | a person: a model service and a model are downloads |

A machine that only takes work for sessions a person opens on it needs no
local model. Its `model` row then reads `not ready`, and `--check` exits
non-zero for that row alone.

## 2. Readying it

In the `qm` clone:

```
uv run qm orchestrator --start
```

The same command readies both kinds of machine: it starts the harness if it
is down and prints a row for each thing the machine has. The other page's §1
says what each row means and who acts on one that is not ready. On an
orchestrated machine the rows that matter are `harness`, `tools`, `queue` and
`inbox`, because those are what the orchestrating machine's `peer` row and its
later questions read.

The harness stops when its process does. Nothing here starts it when the
machine starts; a machine that restarts answers nothing until the command is
run again, and the orchestrating machine's row says so.

## 3. Letting the orchestrating machine in

Every step in this section changes who can reach the machine, so a person
runs each. A session states the step and what it exposes, and waits.

1. **Enrol the machine on the private network the two share.** Which network
   is not decided (§3 of the other page).
2. **Run a secure shell server that answers on the private network's address
   and on no other**, and let the machine's firewall pass that port from that
   network alone.
3. **Authorise the orchestrating machine's public key**, for the account the
   clones belong to. Accept keys only; a password is never asked for from the
   other side, so allowing one admits nobody who should be let in.
4. **Tell the person at the orchestrating machine the address and the
   account.** The host entry there is theirs to write.

**What the login grants.** The harness asks for no account, and
`records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md` §2 keeps
it off every network for that reason. A login that can forward a port reaches
the harness whole: reading the queue and the inbox, calling a tool, and
posting an answer to a consent. The key in step 3 is therefore the whole of
the machine's protection for its harness. One key per orchestrating machine,
held by a person who would be trusted at this machine's keyboard, and removed
from the authorised list when that stops being true.

A server can narrow a key to forwarding one loopback port and running no
command. That narrowing is the server's configuration and a person's to
write; `qm orchestrator --peer` needs the forward and nothing else.

## 4. Taking work

- **Work arrives as an instruction on this machine's own harness.** Somebody
  with the login records it here: `uv run qmcp instruct "<text>" --project
  <name>` in `qmcp`. Recording runs nothing. Nothing relays an instruction or
  a consent from one machine's harness to another's.
- **The person at this machine approves what runs on it.** An act asks a
  consent on this machine's queue, and `uv run qmcp human list` and `respond`
  here are that person's commands. A session on either machine never answers
  one. The forward makes an answer from the other machine possible; that it
  is possible does not make it a session's to give.
- **A session opened here opens as `AGENTS.md` says**, reads this machine's
  clones and nobody else's, and follows the other page's §2 under the
  harness.
- **What a session reports to the orchestrating side is read from this
  machine's harness**: an instruction's state in the inbox, a branch pushed to
  the host, a pull request. A session's own account of its work is not the
  evidence.
- **Launching a further agent or session from here is a person's decision**,
  as on any machine.

## 5. Not established

- **This page has readied no machine.** Each step in §1 and §3 is written
  from what the commands and the harness's code say, and none has been run on
  a second machine.
- **Whether a secure shell server on the private network's address is
  reachable through each machine's firewall.**
  [`share-connection-test.md`](share-connection-test.md) leaves the same
  question open for the share, and records that one host's firewall classed
  the network's adapter as a public network.
- **Which operating systems an orchestrated machine may run.** The harness
  and `qm orchestrator` have been run on one.
- **Whether a key narrowed to one forward satisfies `--peer`.** The client
  is run with no command and one forward, which is what such a key allows; it
  has not been tried.
- **How a harness on this machine is kept up across a restart.**

## 6. Done, and what follows

Done is the orchestrating machine's `peer` row reading `ready` for this
machine, and one instruction recorded here from there, approved here by a
person, and acted on by a session here. Then §1 and §3 move to `handbook/` as
the method beside the other page's §3, and both pages are deleted.

The harness's port is read from the copy `ci/dashboard.py` holds, on this
machine as on the other.
`records/DRAFT-a-service-is-declared-in-its-own-repository.md` decides where
it will be declared.
