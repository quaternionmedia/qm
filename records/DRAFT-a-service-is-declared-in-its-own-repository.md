# QM-XXXX — A Service Is Declared in Its Own Repository

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-07 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `minimal-legible-deliverables` — minimal, legible deliverables; `systems-over-heroics` — systems over heroics; `a-check-is-evidence-after-it-fails` — a check is evidence only after it has been seen to fail |

## Context

A service is something a person or a program can start or call: a server, a
command that does work, a model's runtime, a page. The estate's services call
each other across repositories, and a question about the estate is usually a
question about a path through several of them: what a machine needs to analyse
a recording with nothing reachable but itself, or which processes a room must
run to watch a stage.

No file answers such a question. What a service needs is spread over its
manifest, its container file, its pages and constants in its code. Hardware is
the thinnest part: a repository states the interpreter it runs on and the
binaries it calls, and almost none states a processor, a memory or a graphics
memory figure for anything it serves.

What the estate does hold about its services, it holds in copies. The corpus's
window table (`ci/dashboard.py`) carries a start command, a port and a health
route for each server it starts. The family demonstration
(`ci/family-demo.yaml`) carries an install step, an entry and ports for each
member. Each repository's own command line carries its own default. The copies
disagree: one service has a port in its own command line, another in the
window table and a third on a page that tells a caller where to find it.

A tool that rolled requirements up over a path would have to pick one copy, or
read a branch nobody runs. For some services the path the estate uses is not
on the default branch at all, so a tool that reads the default branch
describes a product that is not the one being run.

`handbook/config-standard.md` already splits what a human claims from what a
generator measured, and `records/DRAFT-monitoring-seam-and-instance-identity.md`
already says how a monitor finds an instance it did not start. This record
uses both.

## Decision

**Each repository declares the services it offers, in one file of its own, and
every tool in the corpus reads that file and holds no copy.**

### §1 — The declaration

A repository that offers a service carries `ci/services.yaml`. It lists each
service the repository offers and, for each: what kind of thing it is, the
command that starts it, the port its standing instance answers on (§4), how it
reports itself (`records/DRAFT-a-service-reports-itself-in-one-shape.md`), the other services it reaches, and what it needs (§3). A
service that behaves differently by mode, such as with a stand-in for a model
or with simulated devices, lists each mode with what that mode needs.

The file is a claim, written by hand, as every file under `ci/` is. The
corpus's tools read it from the repository: the window table, the family
demonstration and any roll-up take a service's start command, port and health
route from the declaration. A corpus file that names a service adds only what
is the corpus's own to say about it, such as which family it belongs to.

A service's own command line starts it as its declaration says. A default in
code that differs from the declaration is a defect in the repository.

### §2 — Which commit speaks

A repository's declaration is read from its default branch. Where the roster
(`ci/workspace.yaml`) names another ref for a repository, it is read from that
ref instead, and every tool that reads it prints the ref beside what it read.

A tool never reads the declaration from whatever a clone has checked out. A
service whose declaration is on neither ref is `not declared`, and the tool
says which ref it looked on.

### §3 — What a requirement rests on

Each value a service says it needs carries one of four kinds, and what that
kind requires:

| Kind | Means | Carries |
|---|---|---|
| `stated` | a file in the repository says so | the path and line |
| `derived` | it follows from a dependency the repository names | what it follows from |
| `measured` | someone ran it and read the figure | the command, the commit, and the class of machine: its processor, cores, memory and graphics memory |
| `unknown` | nothing establishes it | the measurement that would |

A value with no kind, or a kind without what it carries, fails the
declaration's check. An empty value is `unknown` and nothing else.

The declaration holds claims. A figure a generator measured is written to
`status/services.yaml` in the same repository, and the declaration points at
it. A machine is described by its class and never by a name, an address or a
path (`records/DRAFT-what-is-not-the-organisation.md`).

A roll-up over a path adds what runs together and takes the greatest of what
are alternatives. Its answer is no stronger than its weakest link: where any
link is `unknown` or `not declared`, the answer is *at least* the figure, with
those links named in the same sentence.

### §4 — Ports

Each service has one default port, held in its declaration and unique across
the estate. It is where the service's standing instance answers: the one a
person types and a page is configured with. A check in the corpus fails when
two declarations hold the same port.

Every other instance takes a port the machine picks: one a session starts for
itself, one a test starts, one a tool starts for a run. Standing or not, an
instance writes the run-file
`records/DRAFT-monitoring-seam-and-instance-identity.md` §4 describes, so a
monitor finds either the same way and never by its port.

Whoever starts a service may hand it another port for a run, and the tool that
does says so.

## Consequences

A question about a path has one place to be answered from, and the answer says
what it rests on. The first answers are mostly `unknown`, each with the
measurement that would settle it, which is a list of work and not a failure.

**Accepted costs.**

- **Every repository that offers a service gains a file to keep.** A
  repository without one is `not declared`, and its services drop out of every
  roll-up until it has one.
- **The corpus's tables lose their copies.** The window table and the family
  demonstration read the declarations, so they read sibling clones for facts
  they hold in themselves today, and say less on a machine that lacks a clone.
- **Services move port.** Several services start on one common port today.
  Each but one changes its default in its own repository, and every page and
  setting that names the old one changes with it.
- **A roster-named ref can stay the product.** §2 lets a long-lived branch
  speak for a repository so that an answer is available now. Nothing forces
  that branch onto the default one; the ref printed beside every answer is the
  only pressure.
- **`stated` is checked for existence, not truth.** A check can confirm that
  the path and line exist. It cannot confirm that the line says what the
  value says.
- **A measurement describes one class of machine.** It is a point, not a
  floor. A minimum is a claim somebody makes from several measurements, and
  the declaration keeps the claim and the measurements apart.
- **A declaration and the code can still disagree.** §1 calls that a defect;
  only a check that starts the service and asks it would find it.

## Alternatives considered

1. **One registry in the corpus for the whole estate.** One place to read, as
   the interoperability and capability registries are. It lost because a
   service's port or requirement would change in a different repository from
   its code, and a project that reads the corpus only through its submodule
   would not see its own services.
2. **The repository declares and the corpus overrides.** Two layers, the
   override always named. It lost because the override is the copy this
   record removes; a run that needs another port is handed one for that run.
3. **The default branch and nothing else.** A service would exist for the
   estate only once its path is on the default branch. It is the cleaner rule,
   and it lost because the paths in use today live on other branches, so every
   answer about them would be `not declared` until that work lands.
4. **Whatever the clone has checked out.** It needs nothing. It lost because
   it says different things on two machines, and between two sessions on one.
5. **Only measured figures count.** Stricter, and every answer would stay
   `unknown` until someone measured. It lost because an interpreter range or a
   required binary is a fact a file states, and discarding it leaves a worse
   answer.
6. **A number and a sentence saying where it came from.** Quick to fill in.
   It lost because nothing can check a sentence.
7. **No default ports: every instance takes what the machine picks.** Nothing
   can collide. It lost because a person cannot remember, and a page cannot be
   configured with, an address that exists only after the service starts.
8. **A port range for each family, allocated in the corpus.** It is central
   and free of collisions. It lost because the port would live away from the
   service, against §1.

## Revision triggers

- A service must run on a machine that holds no clone of its repository, so
  nothing there can read its declaration.
- Two services need the same port for a reason outside the estate, such as a
  protocol that fixes it.
- A roster-named ref has spoken for a repository through a version tag of
  that repository.
- A roll-up's answer is acted on and a link it called `stated` turns out not
  to say what the value said.
- A measured figure is needed for a machine nobody in the organisation can
  run on.

## Amendments

*None.*
