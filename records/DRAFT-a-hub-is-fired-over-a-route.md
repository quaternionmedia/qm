# QM-XXXX — A Family's Hub Is Fired over a Route, by a Caller on Its Own Machine

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-07 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `seams-on-standard-protocols` — seams on standard protocols; `interrupted-only-by-a-decision` — a person is interrupted only by a decision |

## Context

`family/1` is the contract a family's members keep with the hub that
coordinates them, and `hearth` publishes it with the vector set every
implementation replays
(`records/DRAFT-a-family-is-bordered-by-what-it-drives.md`,
`records/DRAFT-a-shared-tag-asserts-interoperability.md`). A hub delivers a
cue's family block to the members the block names. What fires is the hub's
exemplar's own: a programmer's GO, the downbeat of a bar, a hold of a site's
wiring.

Every route the contract gives a hub is a read, with one exception that is a
read in form only: a pull member's route, where the first read after a fire is
the member's delivery. So nothing outside an exemplar can fire its hub, and
nothing outside a pull member can see what that member is waiting for without
the hub taking the look as the delivery.

Agents reach a family through `qmcp`, whose tools read a hub. An agent that
can only read a show cannot run one, and each exemplar growing a route of its
own to be fired through would be as many seams as there are exemplars, none of
them checked by the vector set.

A hub runs on a machine in a room. It holds no accounts, and the contract
gives it none: its routes are open to any page so a browser member can read
them.

## Decision

**`family/1` gives a hub one route that fires, and the route answers a caller
on the hub's own machine and no other.**

### §1 — The route, and whose fire it is

`POST /family/fire` takes a cue and a family block and answers with the names
the block held. It calls the exemplar's own fire, the one the exemplar's
trigger calls, and an exemplar serves the route only by handing it that fire.
A hub whose exemplar hands it none answers that it has no such route.

The exemplar's fire may refuse a cue in its own words. The route does not
widen what an exemplar fires: it is one more way to ask for what the exemplar
would fire anyway.

### §2 — Who may call it

The route asks for no account. It answers a request whose connection comes
from the hub's own loopback, and refuses every other. It refuses a request
that carries a forwarding header as well, from loopback as from anywhere,
because such a request came through a proxy or says it did, and either way the
connection's address is not the caller's.

The body is JSON sent as JSON, which a page of another origin cannot send
unasked, and the route carries no cross-origin header.

So the rule a person can hold in their head is: **what runs on the hub's
machine can fire it.** A `qmcp` that fires a hub runs beside it.

### §3 — A person decides each fire an agent asks for

The route is the mechanism and not the permission. `qmcp` calls it through one
tool, and that tool sends nothing until a person has approved, on `qmcp`'s
human queue, a request that shows the hub, the cue and the block. An approval
fires once.

### §4 — What conforms

The vector set asks the route of a hub that serves it: what it refuses, and
one cue that hands an action to a name no table holds. A hub that takes that
cue answers the name and records the delivery, reaching nobody. A hub whose
exemplar refuses it records nothing. Either conforms, because §1 leaves the
choice of what fires with the exemplar.

### §5 — A delivery's record carries its action

Each delivery in the hub's record carries the action that was sent. What a
pull member is waiting for is read there, where a read is nobody's delivery,
and the member's own route stays the member's.

## Consequences

One seam serves every exemplar, and the vector set checks it. An agent can
ask to fire any family's hub through one tool, and the answer to *who let this
fire* is a row on a queue with a person's answer in it.

**Accepted costs.**

- **The rule is about a machine, not a person.** Any process on the hub's
  machine can fire it, with no approval, by calling the route itself. §3 binds
  `qmcp`'s tool and nothing else. This is accepted because the same process
  could already drive the exemplar's own trigger, and a hub holds no accounts
  to check a caller against.
- **A proxy that adds no forwarding header passes as loopback.** The route
  cannot tell. An exemplar served through such a proxy hands the route no
  fire, or has the proxy refuse the route. The contract's page says so; no
  check enforces it.
- **No vector asks from another machine.** The checker runs where it is run,
  so the refusal of a caller off loopback is held by the publisher's own
  tests and not by the vector set every implementation replays. An
  implementation in another language can pass the vectors and answer the
  world.
- **A hub is fired only from its own machine.** A `qmcp` on one machine cannot
  fire a hub on another. A show spread over several machines runs a `qmcp`
  beside each hub it fires, or fires through the exemplar's own trigger.
- **Every implementation moves its pin** when the vector set gains the route's
  cases and the action on a delivery's record, and the surface disagrees until
  each has (`uv run qm interop`).
- **An action is readable by whoever can read the hub's record.** That record
  is open to any page, as a pull member's route already is, so this exposes
  nothing a page could not read by taking the member's delivery.

## Alternatives considered

1. **Each exemplar keeps a route of its own to be fired through.** It needs
   no contract change. It lost because an agent's tool would then need one
   client per exemplar, and no shared check would say any of them behaves.
2. **A shared secret on every hub.** It closes the proxy case and would let a
   `qmcp` on another machine fire. It lost because it puts a secret in every
   hub's settings and every `qmcp`'s, for rooms where the hub and what fires it
   already share a machine, and a secret in a settings file is one more thing
   to leak (`records/DRAFT-what-is-not-the-organisation.md`).
3. **Accounts on the hub.** It lost for the same reason at greater cost: a hub
   is a small process beside a show, and identity is not its to keep.
4. **The route answers anyone who can reach the port.** It is the simplest,
   and on a closed show network it would do. It lost because a hub's port is
   reachable by every device on the room's network, and firing is the one
   thing a hub does that moves the room.
5. **The approval lives in the hub.** The hub would hold a request until a
   person approved it there. It lost because the person approving is already
   attending `qmcp`'s queue, and a second queue in every hub is a second place
   for a decision to wait unseen.
6. **Every hub that serves the route must take any cue.** It makes the route
   fully checkable. It lost because it would let any caller hand any member
   any action, past an exemplar that fires only its own cue list.
7. **A separate route that shows a pull member's waiting action.** It keeps
   the delivery's record as it was. It lost to §5 because the record already
   lists each delivery, and one more field there is less for every hub to
   serve than one more route.

## Revision triggers

- A hub needs firing from another machine, by something that cannot run
  beside it.
- An exemplar is served through a proxy on its own machine and must still be
  fired over the route.
- A second implementation of the contract's hub side appears, in any
  language, so that the refusal of a caller off loopback is no longer held by
  one publisher's tests.
- A fire reaches a hub that no person approved and no exemplar's trigger
  made.
- The contract's wire generation moves past `family/1`.

## Amendments

*None.*
