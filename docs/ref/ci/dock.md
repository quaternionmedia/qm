# The standard window

A page with more than one panel is drawn in one dock: tabs that drag, gaps that
resize, a Panels menu, and the palette every other QM page uses.
`records/DRAFT-a-persons-window-is-one-dock.md` says what a window owes a person
and why. This page says how to make one here.

The source is `ci/dock.py`, its files are in `ci/assets/dock/`, and its tests are
`ci/tests/test_dock.py`. The [splash page](demos.md#the-splash-page) is made
with it.

## Make a page

```python
import dock

page = dock.page(
    "example", "Example", "<p>2 running</p>",
    [dock.Panel("left", "Applications", "<p>...</p>"),
     dock.Panel("top", "Shows", "<p>...</p>"),
     dock.Panel("behind", "Also running", "<p>...</p>")],
    dock.row(dock.stack("left", size="56%"), dock.stack("top", "behind")))
```

- **The first argument names the arrangement** a browser keeps, so two pages on
  one port need two names.
- **A panel's body is HTML, already escaped.** `dock.page` escapes titles and ids
  and nothing inside a body.
- **The arrangement** is `row`, `column` and `stack`; a stack's first panel is in
  front. A panel the arrangement leaves out starts closed, in the menu.
- **`group`** on a panel names what its panels are for. Where panels carry one,
  a stack is headed by the group of its panels, the Panels menu lists them
  under it, and the narrow page heads each group once. The panels of a group
  are given together, since the heading goes on the first of each.
- **`refresh=10`** reads the page again every ten seconds and replaces what is in
  each panel, keeping the arrangement, the scroll and the focus. It waits for one
  reading to end before it asks for the next. `lost` is what
  the page says when its server stops answering.
- **`styles`** is the path of the page's own stylesheet, for what is inside its
  panels, or a tuple of several. It names colours as tokens: `var(--qm-ok)`, never a value.
- **`script`** is the path of the page's own module, for a panel with controls.
  It sends `main` a `dock:again` event to have the page read again now, and a
  control with a `data-hold` of its own keeps the focus across a reading. A tuple
  names several.
- **`dock:show`**, sent to `main` with a panel's id as its `detail`, brings that
  panel forward, opening it if it was closed. `main` sends `dock:read` after each
  reading, for a script to put back what it had marked.
- **`still=True`** on a panel leaves it as it stands while the server says the
  same of it, so a table somebody has searched is not redrawn under them.

The server answers every path in `dock.assets()` and sends `dock.CSP`, which
refuses anything from another host, inline styles and inline scripts included.

## What a person can do

| To | Do |
|---|---|
| Move a panel, or stack it with another | Drag its tab |
| Resize | Drag the gap |
| Fill the window with one stack, and put it back | The square at the right of its tabs |
| Close a panel | ✕, or Delete on its tab |
| Bring one back | Panels, then its name |
| Start over | Panels, then Reset layout |
| Change between dark and light | Panels, then the last entry |

Below 768 pixels, and without scripts, the panels are one page. Its bar is the
title and, beneath it, one line of what the page says, which is moved sideways
where it is longer than the window.

A browser keeps the arrangement a person made, and beside it the panels it has
been shown in the dock. A panel a page gains after that is in neither, so the
dock opens it once, behind the tab in front, and a line under the bar names
each new panel as a press that brings it forward. The Panels menu says `new`
beside each until the line is hidden. Closing one lasts, because the list then
names it. An arrangement kept with no such list is taken to have been shown
the panels it names, so every other panel opens once.

## Replace the engine

`golden-layout.js` and `golden-layout.css` are Golden Layout 2.6.0: its module
bundled into one file, and its structural stylesheet as published. Its own
themes are left out, since `dock.css` draws everything they would. To replace
them, from a directory where the new version is installed:

```sh
esbuild node_modules/golden-layout/dist/esm/index.js --bundle --format=esm \
  --minify --target=es2020 --outfile=golden-layout.js
```

`goldenlayout-base.css` is in the same package, under `dist/css/`. Then open the
splash page and walk the table above. `uv run qm app --walk` walks part of it in
each browser on the machine, and `uv run qm app --panels` walks the panels with
no window: `ci/panel_walk.py`, which `ci/tests/test_panel_walk.py` also runs
where a Chromium and the pinned Playwright are already on the machine.
