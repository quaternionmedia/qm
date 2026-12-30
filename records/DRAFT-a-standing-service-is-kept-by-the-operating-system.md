# QM-XXXX — A Standing Service Is Kept by the Operating System

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-30 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `systems-over-heroics` — systems over heroics; `minimal-legible-deliverables` — minimal, legible deliverables |

## Context

`records/DRAFT-a-service-is-declared-in-its-own-repository.md` §4 gives each
service one standing instance, on the port a person types, and says nothing of
who keeps it standing. In practice a session starts it, and it lasts until that
session's application updates or the machine restarts. Nothing says it has
gone, and the page that would show what is up is among what went.

What a session starts also runs from whatever that session has checked out. A
branch switched under a running server changes the files it serves, and a
branch that does not start leaves nothing up.

Each operating system the organisation uses already starts a program at
sign-in, brings it back when it ends, and shows a person what it holds.

## Decision

**A service a person wants always up is registered with the operating system,
by one command that says what it writes and can take all of it away.**

1. **The keeper is the operating system's own**: Task Scheduler on Windows,
   launchd on macOS, a systemd user unit on Linux, and cron on a Linux that has
   none. A distribution in WSL is kept by the Windows that holds it. It is
   registered for one person, runs with that person's ordinary rights, starts at
   sign-in or with the machine, and brings back an instance that ended. What
   differs between systems is one module with one interface, so a further system
   is an addition to it and a change to nothing else.
2. **It runs from a copy at one commit**, with an environment of its own,
   outside every clone. Only an update a person asks for moves it, and an
   update that does not come up goes back to the commit before.
3. **It answers this machine only**, on the default port its declaration holds,
   and writes the same run-file as any instance
   (`records/DRAFT-monitoring-seam-and-instance-identity.md` §4).
4. **Standing is the exception.** A service stands when other things are
   reached through it. It starts no other server, asks no other host for
   anything, and spends nothing until a person presses
   (`records/DRAFT-no-unattended-spending.md`). What it logs has a greatest
   length.
5. **A person reaches it as they reach any application**: a shortcut in the
   system's own menu, under a short exact name its search puts first, opening a
   window of its own in an openly licensed browser
   (`records/DRAFT-open-license-exclusion-and-upstream-remediation.md` §1). A
   key for that shortcut is the person's to choose, and nothing sets one. A
   window with no toolbar carries its own way back from every page a link opens.
   A machine with no browser is given the service and no shortcut.
6. **Installing is a person's act on their own machine.** A dry run lists every
   file and registration first. What another program holds under the same name
   is left alone and said. Uninstalling removes everything installing wrote.
   Nothing of it is committed: it is a fact about one workstation
   (`records/DRAFT-what-is-not-the-organisation.md`).

**The reference is `ci/service.py`**, which keeps the splash page, and
`ci/keepers.py`, which holds the systems. It is the
one service that stands on a workstation today.

**Enforcement.** `ci/tests/test_service.py` holds the reference to §1, §2, §5
and §6 as far as files and commands go. No test registers anything with an
operating system, so coming back after an end, and starting at sign-in, are
checked by hand as `docs/ref/ci/service.md` says.

## Consequences

- After a restart the page is there, and every other server is a press away.
- The page a person sees is behind the corpus until they update it.
- A sign-in starts one more program, and the copy takes disk space of its own.
- A change to the page is not seen by restarting the service, which surprises
  whoever makes the change. They serve their own on a free port.

## Alternatives considered

1. **A shortcut in the Startup folder.** It starts a program and never brings
   it back, and only Windows has one.
2. **A service of the whole machine.** It needs an administrator, runs with no
   one signed in, and cannot open a folder or a window for the person using it.
3. **A container that restarts itself.** It needs an engine that is itself a
   standing service, and it cannot reach the clones and processes the page is
   there to show.
4. **A supervisor of QM's own.** It would need something to keep it up.
5. **Run from the clone a person works in.** It needs no copy and is never out
   of date. It lost because every branch switched in that clone would change or
   end what is standing.
6. **Ask every machine for systemd.** One keeper would do for all of Linux. It
   lost because small systems leave it out, and a small machine is where a
   standing page costs least and is wanted most.
7. **Open each link in a window of its own.** QM would never be left. It lost
   because windows pile up, and a page that opens inside one strands a person as
   before.
8. **Keep every surface up.** Nothing would need a press. It lost because each
   holds memory and a port all day for a person who may want none of them.

## Revision triggers

- A second service needs to stand, and `ci/service.py` keeps one.
- A standing page has to answer another machine without a tunnel.
- The browser that opens the window goes unmaintained or changes its license.

## Amendments

*None.*
