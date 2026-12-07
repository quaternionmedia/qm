# QM-XXXX — A Service Reports Itself in One Shape

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-07 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `seams-on-standard-protocols` — seams on standard protocols; `a-check-is-evidence-after-it-fails` — a check is evidence only after it has been seen to fail |

## Context

A service's declaration says what it is meant to be
(`records/DRAFT-a-service-is-declared-in-its-own-repository.md`). Whether the
process answering on a port is that service, at which commit, and whether what
it depends on is there, is a question only the running service can answer.

Each service answers it in a way of its own. One has a health route that says
it is up. One lists the formats it can decode, which is empty when a binary it
needs is missing. A family's hub answers its identity under `family/1`. A
library with a command line has a command that looks over its own
installation. So a tool that starts a path of services, or a person reading
why a path fails, needs one client for each, and nothing checks that any of
them says what it should.

The gap that costs most is the one between a service being up and a service
being usable. A server answers its health route while the binary it shells out
to is absent, or while the engine it forwards to is not running, and the
first sign is a failed request several links away.

`hearth` publishes `family/1` with the vector set every implementation
replays and the checker that asks a running one
(`records/DRAFT-a-shared-tag-asserts-interoperability.md`). A hub's identity
under that contract already carries most of what a report needs: a name, the
contract and the version it keeps, its own version, and an instance.

A read of a running service is not always harmless:
`records/DRAFT-monitoring-seam-and-instance-identity.md` records one that
changes what it reads.

## Decision

**Every service answers one report, in one shape, and `hearth` publishes the
shape as a contract with vectors.**

### §1 — The report

A service's report says:

- what it is: the name its declaration gives it and the repository it comes
  from;
- which build: its version and the commit it runs from, or that it cannot
  tell;
- which instance: an identifier that lasts as long as the process does;
- the contract and the version of it the service keeps;
- each thing it needs to do its work, by the name its declaration gives it,
  and whether that thing is there: a service it reaches, a binary it calls, a
  model it loads, a device it opens. Each is `present`, `absent` with a
  reason, or `unknown`;
- whether it is ready, which is no more than every needed thing being
  `present`.

A service never reports `present` for something it did not look for.
`unknown` is an answer; a guess is not.

### §2 — How it is asked

A server answers the report at one route, the same on every service. A
service with no server answers it from one command that prints the same
document. A page reports through the server that serves it.

Asking changes nothing. The report opens no device, loads no model and starts
nothing in order to answer: it says whether the thing is there to be opened,
loaded or started. Asking another service whether it is there is asking that
service's own report and nothing else.

The route asks for no account and answers any caller that can reach the
service, as a hub's reads do. The report therefore carries nothing that is not
the organisation's to show: no path on the machine, no address beyond the
loopback, no setting's value
(`records/DRAFT-what-is-not-the-organisation.md`).

### §3 — Who publishes it

`hearth` publishes the report as a contract of its own, beside `family/1`,
with its own name and version, a vector set, and a checker that asks a running
service. A service keeps it whether or not it belongs to a family. A hub keeps
both, and its identity under `family/1` stays as that contract has it.

Each service pins the version it replays in its own suite, and the corpus's
interoperability registry says where each pin is read, as it does for
`family/1`.

### §4 — What the declaration says about it

A service's entry in `ci/services.yaml` says whether it reports over the route
or the command. It names no route of the service's own for readiness. A
route a service keeps for another purpose is that service's business.

A tool in the corpus that starts a service waits for its report to say ready,
and prints what is absent when it does not.

## Consequences

One client reads every service. A path that fails says which link is missing
what, from the links' own mouths, before a request is sent down it. A roll-up
of declared requirements can be set beside what each running service found.

**Accepted costs.**

- **Every service changes.** Each gains the route or the command, replays the
  vectors and pins a version, in its own repository. Until one does, tools
  read it as not reporting, and the surface disagrees
  (`uv run qm interop`).
- **`hearth` publishes for services outside any family.** A service that
  coordinates nothing takes a dependency on, or a copy of, the publisher of a
  family contract.
- **Ready is the service's own word.** The vectors check the shape and that
  the answers hang together. They cannot check that a binary reported
  `present` runs.
- **Looking without touching is weaker than trying.** A device that is listed
  and cannot be opened reports `present`. The report says a thing is there,
  not that it works.
- **A report is readable by whoever can reach the port.** §2 keeps the
  machine's facts out of it; a version and a commit are in it.
- **A service's older routes stay.** A health route or a capabilities route a
  caller already uses is not removed by this record, so for a time a service
  answers the question in two places.

## Alternatives considered

1. **The declaration names each service's own route or command.** No service
   changes, and a tool asks only whether the route answers. It lost because up
   and usable stay indistinguishable, and each new service adds one more
   shape.
2. **Leave readiness out of the declaration.** It lost because a tool that
   starts a path must know when each link is ready, and would keep its own
   table to know it.
3. **The corpus publishes the shape, with a checker in its seed.** No new
   dependency for a service. It lost because the corpus publishes decisions
   and checks on repositories, not a contract a running process keeps, and
   `hearth` already carries the vectors, the checker and the pinning that
   such a contract needs.
4. **`qmcp` publishes it.** `qmcp` is what an agent reaches every other
   service through. It lost because a service with no `qmcp` beside it must
   still report, and the report is not the agentic layer's.
5. **Widen a hub's identity under `family/1`.** Most of the shape is there.
   It lost because a service outside any family would have to claim a family
   contract to report itself.
6. **Try each needed thing, and report what happened.** It finds the device
   that is listed and cannot be opened. It lost because a report that opens a
   device or loads a model is no longer safe to ask, and a monitor asks
   often.

## Revision triggers

- A service reports ready and a request down its path fails for want of
  something the report called `present`.
- A needed thing cannot be looked for without touching it.
- A report has to be read from a machine the organisation does not run, so
  that what it shows needs an account.
- A second publisher of a runtime contract appears in the estate.
- The contract's version moves past its first generation.

## Amendments

*None.*
