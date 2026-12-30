#!/usr/bin/env python3
"""A graph codecartographer drew, as a scene: what is in what, where each thing
is in space, and what is tied to what.

    uv run qm scene                              # every scene there is
    uv run qm scene project/rad/code             # one, as JSON on stdout
    uv run qm scene project/rad/code --out FILE  # or into a file
    uv run qm scene --check FILE                 # is a file a sound scene?

A scene is one JSON document, `scene/1`, that every view in three dimensions
reads and none changes. The splash page's Space panel is one.
`docs/ref/scenes.md` states the fields and the rules.

**Where the graphs come from.** `docs/show/` holds the graphs codecartographer
exported, and those are read as committed. While codecartographer is serving,
the graphs it can draw of the harness, the registry and the languages are
offered beside them, under `live/`. Nothing is parsed or drawn here.

**A node can stand for a whole graph.** What a node holds is inside it, to any
depth, and `opens` names another scene that is the same thing in more detail.

What this cannot see: whether an edge is true, which is the graph's to say in
`says`; and what kind an edge is where the export left its kind out. An edge
with no kind, from a node drawn shallower than the one it reaches, is read as
holding it, which is how codecartographer joins a file to its symbols.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import instances  # noqa: E402
from dock import Panel  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
SHOWS = HERE / "docs" / "show"
SCHEMA = "scene/1"
WEB = dashboard.BY_NAME["web"]

# The edge kinds that say one thing holds another, beside any that starts `has_`.
HOLDS = ("contains", "field_of")
VIEWS = {("index", "estate"): "Every family and its repositories",
         ("family", "estate"): "{}, the family", ("project", "estate"): "{} and what is said of it",
         ("project", "code"): "{}, its code"}


# --- the measure and the places

LEAF, GAP = 1.0, 1.15       # a thing with nothing in it, and the room between two
TURN = math.pi * (3 - math.sqrt(5))
# The least distance between any two of n points spread by TURN over a unit
# sphere is never under this over the root of n; two points are the tightest.
SPREAD = 2.68


def around(n: int, radius: float) -> list[tuple[float, float, float]]:
    """n places spread evenly over a sphere."""
    found = []
    for i in range(n):
        y = 1 - (2 * i + 1) / n
        ring = math.sqrt(max(0.0, 1 - y * y))
        found.append((math.cos(i * TURN) * ring * radius, y * radius,
                      math.sin(i * TURN) * ring * radius))
    return found


def pack(sizes: list[float]) -> tuple[list[tuple[float, float, float]], float]:
    """Where spheres of these sizes sit without touching, and the sphere that
    holds them all. A few are spread over one shell; otherwise the largest is
    in the middle and the rest are in shells round it, in the order given among
    equals. Whichever is smaller is used, so the same sizes always give the
    same places."""
    if len(sizes) < 2:
        return [(0.0, 0.0, 0.0)] * len(sizes), sum(sizes)
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i])
    largest = sizes[order[0]]
    hollow = 2 * largest * GAP * math.sqrt(len(sizes)) / SPREAD
    places: list = [(0.0, 0.0, 0.0)] * len(sizes)
    edge, rest = sizes[order[0]], order[1:]
    while rest:
        widest = sizes[rest[0]]
        radius = (edge + widest) * GAP
        room = max(1, int((SPREAD * radius / (2 * widest * GAP)) ** 2))
        shell, rest = rest[:room], rest[room:]
        for i, place in zip(shell, around(len(shell), radius)):
            places[i] = place
        edge = radius + widest
    if hollow + largest < edge:
        for i, place in zip(order, around(len(sizes), hollow)):
            places[i] = place
        return places, hollow + largest
    return places, edge


# --- a graph, as a scene


def _said(thing: dict) -> dict:
    """A node's or an edge's own fields and its metadata's, which a graph may
    carry either way."""
    return {**thing, **(thing.get("metadata") or {})}


def _kind(edge: dict) -> str:
    return str(edge.get("kind") or edge.get("relation") or edge.get("label") or "")


def _holders(nodes: dict[str, dict], edges: list[dict]) -> tuple[dict[str, str], list[dict]]:
    """(what holds each node, the edges that say something else). The first to
    hold a node keeps it, and nothing comes to be inside itself."""
    holder: dict[str, str] = {}
    ties = []
    for edge in edges:
        a, b, kind = edge["source"], edge["target"], _kind(edge)
        inferred = not kind and (nodes[a].get("depth") or 0) < (nodes[b].get("depth") or 0)
        if (kind in HOLDS or kind.startswith("has_") or inferred) and a != b and b not in holder:
            up = a
            while up is not None and up != b:
                up = holder.get(up)
            if up is None:
                holder[b] = a
                continue
        ties.append(edge)
    return holder, ties


def build(graph: dict, *, name: str, title: str, says: str = "", source: dict | None = None,
          opens=lambda node: None) -> dict:
    """The scene of a graph in codecartographer's own form. An edge to a node
    the graph lacks is left out, and counted in `left_out`."""
    nodes = {key: _said(node) for key, node in graph["nodes"].items()}
    edges = [_said(edge) for edge in graph["edges"]]
    whole = [e for e in edges if e["source"] in nodes and e["target"] in nodes]
    holder, ties = _holders(nodes, whole)
    inside: dict[str | None, list[str]] = {}
    for key in nodes:
        inside.setdefault(holder.get(key), []).append(key)

    # Outermost first, so a reader meets a holder before what it holds.
    order, waiting = [], list(reversed(inside.get(None, [])))
    while waiting:
        order.append(waiting.pop())
        waiting.extend(reversed(inside.get(order[-1], [])))

    within, levels, size, local = {}, {}, {}, {}
    for key in reversed(order):
        kids = inside.get(key, [])
        within[key] = sum(1 + within[k] for k in kids)
        levels[key] = 1 + max(levels[k] for k in kids) if kids else 0
        places, edge = pack([size[k] for k in kids])
        local.update(zip(kids, places))
        size[key] = edge * GAP if kids else LEAF
    places, edge = pack([size[k] for k in inside.get(None, [])])
    local.update(zip(inside.get(None, []), places))

    at: dict[str, tuple[float, ...]] = {}
    for key in order:
        base = at.get(holder.get(key), (0.0, 0.0, 0.0))
        at[key] = tuple(b + p for b, p in zip(base, local[key]))

    # A tie leaves every holder up to the one that has both its ends.
    crossing: Counter = Counter()
    for tie in ties:
        ups = []
        for end in (tie["source"], tie["target"]):
            up = [end]
            while up[-1] in holder:
                up.append(holder[up[-1]])
            ups.append(up)
        for one, other in (ups, ups[::-1]):
            crossing.update(set(one) - set(other))

    out = []
    for key in order:
        node = nodes[key]
        one = {"id": key, "label": str(node.get("label") or key),
               "kind": str(node.get("kind") or node.get("type") or "node"),
               "in": holder.get(key),
               "at": [round(c, 2) for c in at[key]], "size": round(size[key], 2),
               "parts": len(inside.get(key, [])), "within": within[key],
               "levels": levels[key], "ties": crossing[key]}
        more = {"colour": node.get("construct_color") or node.get("color"),
                "note": node.get("hover") or node.get("drives"), "opens": opens(node)}
        out.append({**one, **{k: v for k, v in more.items() if v}})
    return {
        "schema": SCHEMA, "id": name, "title": title, "says": says, "source": source or {},
        "size": round(edge, 2), "left_out": len(edges) - len(whole), "nodes": out,
        "links": [{"from": t["source"], "to": t["target"], "kind": _kind(t) or "unstated",
                   **({"dashed": True} if t.get("style") == "dashed" else {}),
                   **({"colour": t["color"]} if t.get("color") else {})} for t in ties],
    }


def problems(scene: dict) -> list[str]:
    """What stops a document being a sound scene, or nothing."""
    if not isinstance(scene, dict) or scene.get("schema") != SCHEMA:
        return [f"its schema is not {SCHEMA}"]
    found, seen, held = [], {}, Counter()
    for node in scene["nodes"]:
        key, up = node["id"], node["in"]
        if key in seen:
            found.append(f"{key} is there twice")
        if up is not None and up not in seen:
            found.append(f"{key} comes before {up}, which holds it")
        elif up is not None:
            held[up] += 1
            if math.dist(node["at"], seen[up]["at"]) + node["size"] > seen[up]["size"] + 0.05:
                found.append(f"{key} reaches outside {up}, which holds it")
        seen[key] = node
    found += [f'{n["id"]} says it has {n["parts"]} parts and has {held[n["id"]]}'
              for n in scene["nodes"] if n["parts"] != held[n["id"]]]
    found += [f'a link names {end}, which is not there' for link in scene["links"]
              for end in (link["from"], link["to"]) if end not in seen]
    return found


# --- which scenes there are


def _listed(path: Path, view: str) -> dict | None:
    kind, *rest = path.parent.relative_to(SHOWS).parts
    title = VIEWS.get((kind, view))
    if not title:
        return None
    return {"id": "/".join([kind, *rest, view]), "title": title.format("/".join(rest)),
            "group": {"index": "Everything", "family": "Families", "project": "Projects"}[kind]}


@lru_cache(maxsize=4)
def _document(path: Path, stamp: int) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _path(name: str) -> Path:
    return SHOWS.joinpath(*name.split("/")[:-1], "show.json")


@lru_cache(maxsize=1)
def _committed(stamps: tuple) -> tuple[dict, ...]:
    found = []
    for path, _ in stamps:
        views = json.loads(path.read_text(encoding="utf-8"))["views"]
        for view, held in views.items():
            one = _listed(path, view)
            if one and isinstance(held.get("graph"), dict):
                found.append(one)
    rank = {"Everything": 0, "Families": 1, "Projects": 2}
    return tuple(sorted(found, key=lambda s: (rank[s["group"]], s["id"].lower())))


def committed() -> list[dict]:
    """Every graph `docs/show/` holds, the whole corpus first."""
    return list(_committed(tuple((p, p.stat().st_mtime_ns)
                                 for p in sorted(SHOWS.rglob("show.json")))))


def _ask(path: str, fetch) -> dict | None:
    """What codecartographer answers, out of its envelope."""
    status, said = fetch(f"http://{instances.HOST}:{WEB.port}{path}")
    said = said.get("results", said) if status == 200 and isinstance(said, dict) else None
    return said if isinstance(said, dict) else None


def live(fetch=instances.fetch) -> dict[str, tuple[dict, str]]:
    """id -> (its row, the route that draws it), for a codecartographer that is
    serving. Nothing, where what answers does not list its languages."""
    languages = (_ask("/lexicon/", fetch) or {}).get("languages")
    if not isinstance(languages, list):
        return {}
    found = {"live/capabilities": ("What the estate can do, by rung", "/capabilities/gjgf")}
    for one in (_ask("/topology/available", fetch) or {}).get("topologies") or []:
        found[f'live/topology/{one["topology"]}'] = (
            f'{one["topology"]}: {one["caption"]}',
            f'/topology/gjgf?kind={quote(str(one["topology"]))}')
    for one in languages:
        found[f"live/lexicon/{one}"] = (f"The words of {one}", f"/lexicon/{quote(str(one))}/graph")
    return {name: ({"id": name, "title": title, "group": "Live from codecartographer"}, route)
            for name, (title, route) in found.items()}


def listed(fetch=instances.fetch) -> list[dict]:
    return committed() + [row for row, _ in live(fetch).values()]


def _opens(have: set[str], name: str):
    """What a node drawn for a family or a project is in more detail."""
    def of(node: dict) -> str | None:
        kind, _, one = str(node.get("show") or "").partition(":")
        views = (f"{kind}/{one}/code", f"{kind}/{one}/estate")
        return next((v for v in views if v in have and v != name), None)
    return of


def read(name: str, fetch=instances.fetch) -> dict | str:
    """The scene by this id, or why there is none."""
    rows = {row["id"]: row for row in committed()}
    if name in rows:
        path = _path(name)
        document = _document(path, path.stat().st_mtime_ns)
        view, came = document["views"][name.rsplit("/", 1)[1]], document["provenance"]
        of = came.get("source") or came.get("claims") or {}
        return build(view["graph"], name=name, title=rows[name]["title"],
                     says=(view.get("metadata") or {}).get("caveat") or "",
                     source={"document": path.relative_to(HERE).as_posix(),
                             "repo": of.get("repo"), "commit": of.get("commit"),
                             "drawn_by": (came.get("drawn_by") or {}).get("graph"),
                             "drawn_at": came.get("drawn_at")},
                     opens=_opens(set(rows), name))
    if not name.startswith("live/"):
        return f"there is no scene {name}; `uv run qm scene` lists them"
    row, route = live(fetch).get(name, (None, None))
    if not row:
        return (f"codecartographer is not serving {name}. "
                "`uv run qm dashboard --start web` starts it")
    said = _ask(route, fetch) or {}
    if not isinstance(said.get("graph"), dict):
        return said.get("problem") or "codecartographer answered, and not with a graph"
    return build(said["graph"], name=name, title=row["title"],
                 says=(said.get("metadata") or {}).get("caveat") or "",
                 source={"document": f"codecartographer, {route}"}, opens=_opens(set(rows), name))


# --- the panel that draws one

def panel() -> Panel:
    """The Space panel, empty: `ci/assets/space/space.js` fills it when it is
    first in sight. It says nothing of the machine, so a reading leaves it be."""
    return Panel("space", "Space", (
        '<div class="space-bar"><label>Graph <select data-space="pick" data-hold="space pick">'
        '</select></label><label><input type="checkbox" data-space="alone" '
        'data-hold="space alone"> List alone</label>'
        '<div class="space-acts" role="group" aria-label="The drawing">'
        '<button type="button" data-space="nearer" data-hold="space nearer">Nearer</button>'
        '<button type="button" data-space="farther" data-hold="space farther">Farther</button>'
        '<button type="button" data-space="whole" data-hold="space whole">All of it</button>'
        '</div></div>'
        '<p class="settle" data-space="refused" hidden>This browser is not drawing in three '
        'dimensions. If it asks about WebGL, allow it and load the page again. The list has '
        'all of it.</p>'
        '<div class="space-body"><div class="space-view" data-space="view">'
        '<canvas tabindex="0" role="application" data-hold="space canvas" aria-label="The graph '
        'in space. Arrows turn it, plus and minus move nearer and farther, Home shows all of it, '
        'Enter opens what is chosen, Escape goes to the list."></canvas>'
        '<div class="space-names" data-space="names" aria-hidden="true"></div></div>'
        '<div class="space-side"><nav class="space-trail" data-space="trail" '
        'aria-label="What holds it"></nav>'
        '<ul class="space-list" role="tree" data-space="list"></ul>'
        '<div class="space-about" data-space="about"></div></div></div>'
        '<p class="note" role="status" data-space="said"></p>'
        '<p class="note space-says" data-space="says"></p>'), still=True)


def assets() -> dict[str, tuple[str, bytes]]:
    """path -> (content type, body) for what the panel asks for."""
    kinds = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}
    return {f"/space/{path.name}": (kinds[path.suffix], path.read_bytes())
            for path in sorted((HERE / "ci" / "assets" / "space").iterdir())
            if path.suffix in kinds}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qm scene", description=__doc__.split("\n")[0])
    parser.add_argument("name", nargs="?", help="the scene to write; none lists them")
    parser.add_argument("--out", type=Path, metavar="FILE", help="write it here, not to stdout")
    parser.add_argument("--check", type=Path, metavar="FILE", help="say whether a file is a scene")
    args = parser.parse_args(argv)
    if args.check:
        try:
            found = problems(json.loads(args.check.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError) as error:
            found = [f"it cannot be read: {error!r}"]
        print("\n".join(found) or f"{args.check} is a sound scene")
        return 1 if found else 0
    if not args.name:
        for row in listed():
            print(f'{row["id"]:<40}{row["title"]}')
        return 0
    scene = read(args.name)
    if isinstance(scene, str):
        print(f"scene: {scene}", file=sys.stderr)
        return 1
    text = json.dumps(scene, ensure_ascii=False, indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f'{args.out}: {len(scene["nodes"])} nodes, {len(scene["links"])} links')
    else:
        sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
