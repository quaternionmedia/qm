# QM-XXXX — A Person's Window Is One Dock

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-28 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `one-house-stack` — one stack, deeply known; `build-the-seam-buy-the-engines` — custom code concentrates where sovereignty matters |

## Context

Several QM applications put more than one thing on the screen at once: a graph
beside the files it was read from, a viewer over a timeline, a world beside the
parts in it. codecartographer, alfred, joe and apothecary each reached the same
answer separately, Golden Layout, an MIT-licensed docking engine: every part of
the window is a tab, a tab drags to move it, and a gap drags to resize.

The engine is shared and what is around it is not. Each names its colours in its
own stylesheet, gives the way back to a closed panel its own name and place, and
solves again what the engine leaves out: its tabs carry no roles and take no
keys, and its own drawing of a tab runs the close mark under the header's
controls. A person who learns one window relearns the next, and a repair made in
one reaches none of the others.

The house stack names a frontend framework and says nothing about the window
that framework draws in. An engine four applications stand on is a choice the
organisation has made without writing it down.

## Decision

**A QM window that shows more than one panel at once is a Golden Layout dock,
drawn from the one palette, and it behaves the same in every application.**

1. **What it covers.** A browser page a person works in or watches, with more
   than one panel. A document, a generated report, a page with one thing on it,
   an application's surface for a performance, and a terminal application are
   not windows in this sense and are not docked.
2. **The engine is Golden Layout 2**, served by the application itself and never
   by another host.
3. **The colours, the fonts and the states are `ci/palette.py`'s.** Panels are
   the surface colour on a darker ground, rules are hairlines, and the accent
   marks one thing: what is current. A stylesheet names a token, never a colour.
   A window opens dark, and offers light. An application may offer schemes of
   its own beside these two; the one it opens in is the shared one.
4. **What every window owes a person:**
   - One bar across the top: the name, the state of things in a line, and a
     **Panels** button at the right.
   - The Panels menu lists every panel, says which are closed, and brings the
     chosen one forward, back beside the panels it started with. It also offers
     **Reset layout**. There is never a second copy of a panel unless the
     application is about copies.
   - The arrangement is kept in that browser. One that names a panel the
     application lacks is dropped for the built-in one, and never breaks the page.
     One kept before the application gained a panel shows that panel: it opens
     once, beside the panels it starts with, and the rest of the arrangement
     stays as the person left it.
   - The keyboard reaches all of it: arrows move along a stack's tabs, Enter or
     Space brings one forward, Delete closes it, and Escape closes the menu.
     Tabs, panels and controls carry the roles that say what they are.
   - In a narrow window the same panels are one page, one after another, and
     crossing that width loses nothing typed, scrolled or playing. The width is
     768 CSS pixels unless what a panel holds needs more, as a timeline does.
5. **The reference is `ci/dock.py` and `ci/assets/dock/`.** A page this corpus
   serves is made with it. An application with a build and a framework of its own
   keeps its own shell and meets §3 and §4; where the two differ, the
   application's repository says why.

**Enforcement.** `ci/tests/test_dock.py` holds the reference to §2 and §3: it
refuses a stylesheet that names a colour and an asset that names another host.
§4 is behaviour in a browser, which that suite does not open, so it is checked
by hand here. In an application it is that application's own browser suite that
can hold it. Nothing reads an application's window for it.

## Consequences

- A person who has learned one window knows the others.
- A new page with panels costs its panels: the bar, the menu, the keys, the
  narrow page and the colours arrive with the reference.
- An application whose window differs carries work it did not have. codecartographer
  changes its colours, its menu and what it keeps, with its terminal scheme
  still a choice. alfred changes its colours. joe changes its colours and where
  its menu is, and apothecary its colours, its menu's name and its tabs' keys.
  Each is that project's change to schedule, and none is urgent.
  `docs/ref/windows.md` says where every repository on the roster stands.
- The corpus carries a built copy of the engine. It has to be replaced by hand
  when the engine is updated, and `docs/ref/ci/dock.md` says how.

## Alternatives considered

1. **Publish the shell as a package every application installs.** The
   applications draw with different frameworks and builds, and what they share is
   a behaviour and a set of colours rather than a component. A package is worth
   its release line when two applications would delete code to take it.
2. **Adopt codecartographer's terminal look as the shared one.** It is the most
   distinctive of the four, and a single green cannot also carry the states: what
   is current, what is well and what is merely text all read alike.
3. **Say nothing, since all four chose the same engine unprompted.** They agree
   on the engine and on nothing a person sees or presses.
4. **A docking engine of QM's own, or the browser's own grid.** Dragging, tab
   overflow and nested resizing are engine work, and one that does it well exists.

## Revision triggers

- Golden Layout goes without a maintainer, or changes its licence.
- An application needs panels in more than one operating-system window, which the
  engine draws without their contents.
- Two applications ask for the same shell as code rather than as a description.

## Amendments

*None.*
