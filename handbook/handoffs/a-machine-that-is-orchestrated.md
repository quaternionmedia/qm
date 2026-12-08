# Handoff — a machine that is orchestrated

**Stamped 2026-12-07.** `qm` `main` at `75aee4d`; `qmcp` `main` at `cefa0ac`.
Every reading here was true at those commits. No machine has been readied by
this page: §5 says what that leaves unknown.

An orchestrated machine is one another machine gives work to. It runs a
harness of its own, on its own loopback, with a queue a person at it reads;
it dials in to the orchestrating machine over ZeroTier and hands its
harness's loopback port over for as long as it stays.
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
| A secure shell client and a key pair | it dials in with them, and runs no server | a person: §3 |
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
`inbox`, because those are what the orchestrating machine reads once this one
has dialled in.

The harness stops when its process does. Nothing here starts it when the
machine starts; a machine that restarts answers nothing until the command is
run again, and the orchestrating machine reports it as having left.

## 3. Dialling in

A person's, once:

1. **Enrol the machine on the ZeroTier network the orchestrating machine
   names.** Joining is run here; a member is let in at the other end.
2. **Make a key pair for this purpose and no other.** The client is never
   asked anything while it dials in, so the key is one an agent holds or one
   with no passphrase. Which is a person's choice, and the second is a file
   that is the whole credential.
3. **Give the person at the orchestrating machine this machine's name and its
   public key**, and take back the account, the private address and the port
   this machine was given.
4. **Connect once by hand and accept the orchestrating machine's host key**,
   after checking it with that person. A client that is asked nothing refuses
   a host it has not seen.

Then, each time the machine arrives, in the `qm` clone:

```
uv run qm orchestrator --start --join ACCOUNT@ADDRESS --as PORT
```

The orchestrating machine's `--expect` prints that line with all three
filled in. It starts the harness if it is down and holds the connection
until it is stopped or the connection ends, and says which. Stopping it is how a machine
leaves. Nothing redials: a connection that ends is dialled again by running
the command again.

**What dialling in grants.** The harness asks for no account, and
`records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md` §2 keeps
it off every network for that reason. While the connection is held, this
machine's harness answers on the orchestrating machine's loopback, whole, to
anything running there: reading the queue and the inbox, calling a tool, and
posting an answer to a consent. So a machine dials in only to an
orchestrating machine whose every account is held by somebody who would be
trusted at this machine's keyboard, and stops the command when that is in
doubt. Stopping withdraws all of it.

**What it does not grant.** The key is confined at the other end to that one
port, so this machine reaches nothing on the orchestrating machine, its
harness included. That confinement is written by the person there and is not
something this machine can check.

## 4. Taking work

- **Work arrives as an instruction on this machine's own harness.** Somebody
  at either machine records it here: `uv run qmcp instruct "<text>" --project
  <name>` in `qmcp`. Recording runs nothing. Nothing relays an instruction or
  a consent from one machine's harness to another's.
- **The person at this machine approves what runs on it.** An act asks a
  consent on this machine's queue, and `uv run qmcp human list` and `respond`
  here are that person's commands. A session on either machine never answers
  one. The connection makes an answer from the other machine possible; that
  it is possible does not make it a session's to give.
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
  a second machine. `--join` has dialled no server.
- **Whether the orchestrating machine's server is reachable over the private
  network through its firewall.**
  [`share-connection-test.md`](share-connection-test.md) leaves the same
  question open for the share.
- **Which operating systems an orchestrated machine may run.** The harness
  and `qm orchestrator` have been run on one.
- **How a harness on this machine is kept up across a restart.**

## 6. Done, and what follows

Done is the orchestrating machine reporting this machine `arrived`, and one
instruction recorded here from there, approved here by a
person, and acted on by a session here. Then §1 and §3 move to `handbook/` as
the method beside the other page's §3, and both pages are deleted.

The harness's port is read from the copy `ci/dashboard.py` holds, on this
machine as on the other.
`records/DRAFT-a-service-is-declared-in-its-own-repository.md` decides where
it will be declared.
