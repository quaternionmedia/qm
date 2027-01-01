"""The standard window, for a page this corpus serves: panels in one dock.

A caller gives a title, a status line, its panels and how they start arranged,
and gets a whole page. It serves `ASSETS` beside it and writes no layout,
colour or menu of its own:

    page = dock.page("splash", "Demos", status, [
        dock.Panel("apps", "Applications", "<ul>...</ul>"),
        dock.Panel("shows", "Shows", "<ul>...</ul>"),
    ], dock.row(dock.stack("apps", size="55%"), dock.stack("shows")))

`records/DRAFT-a-persons-window-is-one-dock.md` is what the window owes a
person. `ci/assets/dock/` holds the look and the behaviour, with Golden Layout
beside them, and `ci/palette.py` the colours. The page loads nothing from
another host: `CSP` refuses it.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import icon  # noqa: E402
import palette  # noqa: E402

HERE = Path(__file__).resolve().parent
FILES = HERE / "assets" / "dock"
FONT_FILES = HERE.parent / "docs" / "assets" / "fonts"

FONTS = (("Big Shoulders Display", 800, "big-shoulders-display-latin-800-normal.woff2"),
         ("IBM Plex Sans", 400, "ibm-plex-sans-latin-400-normal.woff2"),
         ("IBM Plex Sans", 600, "ibm-plex-sans-latin-600-normal.woff2"),
         ("IBM Plex Mono", 400, "ibm-plex-mono-latin-400-normal.woff2"))

# What a server sends with a page made here.
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; "
       "connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


class Panel(NamedTuple):
    """One panel. `body` is HTML, already escaped by whoever wrote it. A
    `still` panel is left as it stands by a reading that says the same of it,
    so what a person typed or opened in it lasts. `group` names what a person
    came to do that the panel serves: the dock writes it over a stack whose
    tabs share it, the Panels menu lists under it, and the narrow page heads
    each group's first panel with it."""

    id: str
    title: str
    body: str
    still: bool = False
    group: str = ""


def _node(kind: str, children: tuple, size: str | None) -> dict:
    return {kind: list(children), **({"size": size} if size else {})}


def row(*children: dict, size: str | None = None) -> dict:
    """Side by side."""
    return _node("row", children, size)


def column(*children: dict, size: str | None = None) -> dict:
    """One above another."""
    return _node("column", children, size)


def stack(*ids: str, size: str | None = None) -> dict:
    """Panels sharing one place, as tabs; the first is in front."""
    return _node("stack", ids, size)


def ids_in(layout: dict) -> list[str]:
    """Every panel id an arrangement names, in order."""
    if "stack" in layout:
        return list(layout["stack"])
    return [i for child in layout.get("row") or layout["column"] for i in ids_in(child)]


def tokens() -> str:
    """The palette and the fonts. Dark is the default; light is a choice."""
    def block(selector: str, name: str, scheme: int) -> str:
        values = ";".join(f"{k}:{v}" for k, v in palette.variables(scheme).items())
        return f"{selector}{{color-scheme:{name};{values}}}\n"
    faces = "".join(
        f"@font-face{{font-family:'{family}';font-weight:{weight};font-display:swap;"
        f"src:url('fonts/{file}') format('woff2')}}\n" for family, weight, file in FONTS)
    return (faces + block(":root", "dark", palette.DARK)
            + block(':root[data-scheme="light"]', "light", palette.LIGHT))


def assets() -> dict[str, tuple[str, bytes]]:
    """path -> (content type, body) for everything a page here asks for."""
    kinds = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}
    found = {f"/dock/{path.name}": (kinds[path.suffix], path.read_bytes())
             for path in sorted(FILES.iterdir()) if path.suffix in kinds}
    found["/dock/tokens.css"] = (kinds[".css"], tokens().encode("utf-8"))
    found["/dock/icon.png"] = ("image/png", icon.png(128))
    for _, _, file in FONTS:
        found[f"/dock/fonts/{file}"] = ("font/woff2", (FONT_FILES / file).read_bytes())
    return found


def page(name: str, title: str, status: str, panels: list[Panel], layout: dict, *,
         refresh: int | None = None, lost: str = "",
         styles: str | tuple[str, ...] = "",
         script: str | tuple[str, ...] = "", window: str | None = None) -> str:
    """The whole page. `name` keys the arrangement a browser keeps; `status`
    and `lost` are HTML; `refresh` is seconds between readings; `styles` is the
    path of the caller's own stylesheet, or stylesheets, for what is inside its
    panels, and `script` of its own module, or modules; `window` names the
    window where that is not the title. One asks for a new reading by
    sending `main` a `dock:again` event, brings a panel forward with a
    `dock:show` event whose detail is the panel's id, and hears `dock:read`
    after a reading. A control in a panel keeps the focus across a reading
    by a `data-hold` of its own."""
    declared, placed = [p.id for p in panels], ids_in(layout)
    if len(set(declared)) != len(declared) or len(set(placed)) != len(placed):
        raise ValueError("a panel is named twice")
    if not placed or not set(placed) <= set(declared):
        raise ValueError(f"the arrangement places {placed}, and the panels are {declared}")
    e = html.escape
    firsts = {group: next(p.id for p in panels if p.group == group) for group in {p.group for p in panels} - {""}}
    sections = "\n".join(
        f'<section data-panel="{e(p.id)}" data-title="{e(p.title)}"'
        f'{" data-still" if p.still else ""}'
        + (f' data-group="{e(p.group)}"' if p.group else "")
        + (" data-group-first" if firsts.get(p.group) == p.id else "")
        + f'><h2>{e(p.title)}</h2>{p.body}</section>' for p in panels)
    sheets = "".join(f'<link rel="stylesheet" href="{e(path)}">' for path in (
        "/dock/tokens.css", "/dock/golden-layout.css", "/dock/dock.css",
        *((styles,) if isinstance(styles, str) else styles)) if path)
    own = "".join(f'<script type="module" src="{e(path)}"></script>'
                  for path in ((script,) if isinstance(script, str) else script) if path)
    every = f' data-refresh="{refresh}"' if refresh else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(window or title)}</title><link rel="icon" type="image/png" href="/dock/icon.png"><script src="/dock/theme.js"></script>{sheets}</head>
<body><header class="bar"><h1>{e(title)}</h1><div id="status">{status}</div>
<div class="panels"><button id="panels-button" type="button" aria-haspopup="menu"
aria-expanded="false" aria-controls="panels-menu" hidden>Panels</button>
<ul id="panels-menu" role="menu" aria-labelledby="panels-button" hidden></ul></div></header>
<p id="lost" role="status" hidden>{lost}</p>
<p id="fresh" role="status" hidden></p>
<main data-dock="{e(name)}" data-layout="{e(json.dumps(layout))}"{every}>
{sections}
</main><script type="module" src="/dock/dock.js"></script>{own}</body></html>
"""
