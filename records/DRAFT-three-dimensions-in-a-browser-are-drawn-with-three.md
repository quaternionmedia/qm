# QM-XXXX — Three Dimensions in a Browser Are Drawn with three.js

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-29 |
| **Pends on** | Nothing — ready for ratification |
| **Principle** | `one-house-stack` — one stack, deeply known; `build-the-seam-buy-the-engines` — custom code concentrates where sovereignty matters |

## Context

Some of what QM shows a person has depth. apothecary shows the parts a person
is about to make. The splash page shows graphs in which a node can hold a whole
graph, where nesting is easier to read as one thing inside another than as a
line between two.

A browser draws in three dimensions through WebGL, which takes shaders, matrices
and buffers and knows nothing of a camera or a sphere. Everything above that is
engine work. three.js is the MIT-licensed library that does it, it is published
as one module that needs no build step, and apothecary already carries it.

The house stack names vendored libraries for a visualization and lists none that
draws in three dimensions. Its second clause asks a record of any addition, and
its revision trigger asks a decision when a second project reaches for the same
thing. Both have happened.

## Decision

**A QM page that draws in three dimensions draws with three.js.**

1. **It is vendored**: the published module, unmodified, served by the page's
   own server, with its version and its licence declared beside it. It is never
   loaded from another host.
2. **What is drawn is worked out somewhere else.** The library places, lights and
   projects. Which things there are, where they sit and what is in sight come from
   code that does not import it, so another engine can draw the same.
3. **Everything the drawing says is on the page without it**, in a list or a
   table that opens, closes and chooses with the drawing. That is the way through
   by keyboard and by screen reader, and the whole page where WebGL is refused.
4. **It keeps still when asked to.** A move of the camera is a jump where the
   system asks for less motion.
5. **What it does not cover.** A game or a desktop application built in an engine
   of its own, which the house stack's engines carve-out governs, and a drawing
   that is flat.

**Enforcement.** `ci/tests/test_scene.py` refuses a Space panel that loads
anything from another host, and holds what is in sight to answers written without
the library. §3 and §4 are behaviour in a browser: `uv run qm app --walk` goes
through §3 by keyboard on this corpus's page, and §4 is checked by hand. Nothing
reads another repository's page for them.

## Consequences

- One library to learn, and a repair to how something is drawn can be carried
  from one repository to another.
- The corpus carries a copy of more than half a megabyte, fetched only when the
  Space panel is first in sight. It is replaced by hand, and
  `docs/ref/scenes.md` says how.
- A page owes a list as well as a drawing. That is work, and it is accepted: a
  drawing nobody can reach without a pointer is not a deliverable.
- three.js changes its interface between versions without a long notice, so two
  repositories on different versions may not share code as it stands.

## Alternatives considered

1. **WebGL with nothing over it.** It adds no dependency, and spends a page's
   worth of matrix and shader code on what a maintained library does better.
2. **Babylon.js.** Complete, openly licensed and well kept. It is several times
   the size, built for games, and no QM repository carries it.
3. **A graph library that draws in three dimensions**, such as 3d-force-graph. It
   stands on three.js itself, and it decides where things go by simulation: the
   same graph lands differently each time, and a node cannot hold others.
4. **The Godot engine's own web export.** One scene for a page and a desktop, at
   the cost of a page that carries a whole engine and has no document a screen
   reader can enter.
5. **A flat drawing only.** codecartographer draws the same graphs flat and stays
   the place to read one closely. Nesting several levels deep does not fit on a
   plane without hiding most of it.

## Revision triggers

- three.js changes its licence, or goes without a maintainer.
- WebGL is withdrawn from a browser QM names, or WebGPU makes the choice of
  library a different one.
- A page needs two engines at once.

## Amendments

*None.*
