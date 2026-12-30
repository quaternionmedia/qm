#!/usr/bin/env python3
"""A graph, as a scene: what is in what, where each thing is in space, and
what is tied to what.

    uv run qm scene                              # every scene there is
    uv run qm scene project/rad/code             # one, as JSON on stdout
    uv run qm scene project/rad/code --out FILE  # or into a file
    uv run qm scene --check FILE                 # is a file a sound scene?

A scene is one JSON document, `scene/1`, that every view in three dimensions
reads and none changes. The splash page's Space panel is one.
`docs/ref/scenes.md` states the fields and the rules.

**A scene is made when it is asked for, and none is committed.** The families
come from what a person wrote: the roster, the family record and the two
registries. A repository's code is read out of its clone by codecartographer's
own command. While codecartographer is serving, what it can draw of the harness
and the languages is offered beside them, under `live/`.

**A node can stand for a whole graph.** What a node holds is inside it, to any
depth, and `opens` names another scene that is the same thing in more detail.

What this cannot see: whether a claim or an edge is true, which is its source's
to say; what a clone has not fetched; and what kind an edge is where its graph
leaves the kind out. An edge with no kind, from a node drawn shallower than the
one it reaches, is read as holding it.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import families  # noqa: E402
import instances  # noqa: E402
import inventory  # noqa: E402
import palette  # noqa: E402
import systems  # noqa: E402
from dock import Panel  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
SCHEMA = "scene/1"
WEB = dashboard.BY_NAME["web"]

# The edge kinds that say one thing holds another, beside any that starts `has_`.
HOLDS = ("contains", "field_of")
_READING = threading.Lock()      # one repository is read at a time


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


# --- the families, from what a person wrote


def estate(document: dict, only: str | None = None) -> dict:
    """The graph of every family and what is in it, or of one family, from the
    join `ci/systems.py` makes of the roster, the family record and the two
    registries. A repository two families claim is in neither, with a link to
    each. One family's graph also has whatever its members are linked to."""
    parents = {f["name"]: f["within"] for f in document["families"]}
    drives = {f["name"]: f["drives"] for f in document["families"]}

    def reaches(name: str | None) -> bool:
        while name and name != only:
            name = parents.get(name)
        return only is None or name == only

    inside = {name for name in parents if reaches(name)}
    rows = {s["id"]: s for s in document["systems"]}
    home = {name for name, s in rows.items() if only is None or inside & set(s["family"])}
    links = [k for k in document["links"] if k["from"] in home or k["to"] in home]
    drawn = home | {end for k in links for end in (k["from"], k["to"])}

    nodes, edges = {}, []
    for name in parents:
        if name in inside:
            nodes[f"family:{name}"] = {"label": name, "kind": "family", "hover": drives[name],
                                       "color": palette.hue(name, palette.DARK), "family": name}
            if parents[name] in inside:
                edges.append((f"family:{parents[name]}", f"family:{name}", "contains"))
    for name, one in rows.items():
        if name not in drawn:
            continue
        mine = [f for f in one["family"] if f in inside]
        first = one["family"][0] if one["family"] else ""
        said = [one["phase"], one["note"]] if not one["private"] else []
        nodes[name] = {"label": name, "hover": ". ".join(str(w) for w in said if w),
                       "kind": "private repository" if one["private"] else "repository",
                       "color": palette.hue(first, palette.DARK),
                       **({} if one["private"] else {"repository": name})}
        edges += [(f"family:{f}", name, "contains" if len(one["family"]) == 1 else "claims")
                  for f in mine]
    for one in document["outside"]:
        if one["id"] in drawn:
            nodes[one["id"]] = {"label": one["name"], "kind": "made elsewhere"}
    return {"nodes": nodes, "edges": [
        {"source": a, "target": b, "kind": kind} for a, b, kind in edges] + [
        {"source": k["from"], "target": k["to"], "kind": k["what"],
         **({"style": "dashed"} if k.get("planned") else {}),
         "color": palette.NEUTRAL["accent"][palette.DARK]} for k in links]}


# --- a repository's code, from its clone

# What a code graph has that a scene leaves out: an import is a node of its own
# there beside the link it makes, and a module from elsewhere is in nothing here.
ASIDE = ("import", "external_module")
SECONDS = 240


def _git(clone: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(clone), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=30, check=True)
    return done.stdout.strip()


@lru_cache(maxsize=1)
def beside() -> Path:
    """The folder the clones are in, from a worktree of this one too."""
    try:
        return Path(_git(HERE, "rev-parse", "--path-format=absolute",
                         "--git-common-dir")).parent.parent
    except (OSError, subprocess.SubprocessError):
        return HERE.parent


def cartographer() -> list[str]:
    """codecartographer's own command, in the environment its clone keeps."""
    found = beside() / WEB.repo / ".venv"
    return next(([str(p)] for p in (found / "Scripts" / "codecarto.exe",
                                    found / "bin" / "codecarto") if p.is_file()), [])


def cloned(names) -> list[str]:
    return [name for name in names if (beside() / name / ".git").exists()]


def _parsed(clone: Path, commit: str, program: list[str]) -> dict:
    """What codecartographer reads in one commit. It is given the files of that
    commit alone, so nothing uncommitted or untracked is in the graph."""
    archive = subprocess.run(["git", "-C", str(clone), "archive", "--format=tar", commit],
                             capture_output=True, timeout=60, check=True).stdout
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        root = Path(folder).resolve() / clone.name
        with tarfile.open(fileobj=io.BytesIO(archive)) as packed:
            files = [m for m in packed if m.isfile() or m.isdir()]
            packed.extractall(root, members=files, filter="data")
        kinds = sorted({Path(m.name).suffix for m in files if m.isfile()} - {""})
        said = subprocess.run(
            [*program, "repo", "graph", str(root), "-o", "json",
             *[part for kind in kinds for part in ("-e", kind)]],
            capture_output=True, text=True, encoding="utf-8", timeout=SECONDS, check=True,
            env={**os.environ, "PYTHONUTF8": "1"}).stdout
        # Where it was unpacked is this machine's, and no part of the graph.
        here = json.dumps(str(root.parent) + os.sep)[1:-1]
        return json.loads(said.replace(here, ""))


def _as_graph(parsed: dict) -> tuple[dict, int]:
    """(codecartographer's answer in the form `build` reads, how much of it is
    set aside)."""
    kept = {n["id"]: n for n in parsed["nodes"] if n.get("kind") not in ASIDE}
    for one in kept.values():
        place = str(one.get("file") or "").replace("\\", "/")
        one["hover"] = f'{place}, line {one["line"]}' if place and one.get("line") else place
    aside = {n["id"] for n in parsed["nodes"]} - set(kept)
    return {"nodes": kept, "edges": [e for e in parsed["edges"] if not
                                     {e["source"], e["target"]} & aside]}, len(aside)


@lru_cache(maxsize=4)
def _code(name: str, commit: str) -> dict:
    graph, aside = _as_graph(_parsed(beside() / name, commit, cartographer()))
    return {"graph": graph, "read_at": inventory.now(), "says":
            f"{aside} imports and modules from elsewhere are left out." if aside else ""}


def code(name: str) -> dict | str:
    """A repository's code at its default branch as its clone last fetched it,
    or why there is none. A commit is read once for as long as this runs."""
    if not cloned([name]):
        return f"{name} is not cloned here. The Repositories panel clones it"
    if not cartographer():
        return (f"its code is read by codecartographer's own command, and there is none in "
                f"{WEB.repo}'s clone. `uv sync` there makes it")
    clone = beside() / name
    try:
        commit = _git(clone, "rev-parse", "origin/HEAD")
        with _READING:
            return {**_code(name, commit), "commit": commit,
                    "committed_at": _git(clone, "show", "-s", "--format=%cI", commit)}
    except subprocess.TimeoutExpired:
        return f"{name} was not read in time"
    except (OSError, subprocess.CalledProcessError, ValueError, tarfile.TarError) as error:
        return f"{name} could not be read: {type(error).__name__}"


# --- which scenes there are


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


def here(document: dict | None = None) -> list[dict]:
    """What this corpus and the clones beside it can make, the whole corpus first."""
    document = document or systems.stated()
    public = [s["id"] for s in document["systems"] if not s["private"]]
    return [{"id": "index/estate", "title": "Every family and its repositories",
             "group": "Everything"}] + [
        {"id": f'family/{f["name"]}/estate', "title": f'{f["name"]}, the family',
         "group": "Families"} for f in document["families"]] + [
        {"id": f"project/{name}/code", "title": f"{name}, its code", "group": "Code"}
        for name in (cloned(public) if cartographer() else [])]


def listed(fetch=instances.fetch) -> list[dict]:
    return here() + [row for row, _ in live(fetch).values()]


def _opens(have: set[str], name: str):
    """What a node drawn for a family or a repository is in more detail. One
    live from codecartographer says so in `show`."""
    def of(node: dict) -> str | None:
        kind, _, one = str(node.get("show") or "").partition(":")
        family = node.get("family") if node.get("kind") == "family" else None
        views = (f'family/{family or (one if kind == "family" else "")}/estate',
                 f'project/{node.get("repository") or (one if kind == "project" else "")}/code')
        return next((v for v in views if v in have and v != name), None)
    return of


def read(name: str, fetch=instances.fetch) -> dict | str:
    """The scene by this id, made now, or why there is none."""
    document = systems.stated()
    rows = {row["id"]: row for row in here(document)}
    opens = _opens(set(rows), name)
    kind, *rest = name.split("/")
    if kind == "live":
        row, route = live(fetch).get(name, (None, None))
        if not row:
            return (f"codecartographer is not serving {name}. "
                    "`uv run qm dashboard --start web` starts it")
        said = _ask(route, fetch) or {}
        if not isinstance(said.get("graph"), dict):
            return said.get("problem") or "codecartographer answered, and not with a graph"
        return build(said["graph"], name=name, title=row["title"],
                     says=(said.get("metadata") or {}).get("caveat") or "", opens=opens,
                     source={"from": f"codecartographer, {route}", "read_at": inventory.now()})
    if kind == "project" and len(rest) == 2 and rest[1] == "code":
        public = {s["id"] for s in document["systems"] if not s["private"]}
        if rest[0] not in public:
            return f"no public repository on the roster is called {rest[0]}"
        said = code(rest[0])
        if isinstance(said, str):
            return said
        return build(said["graph"], name=name, title=f"{rest[0]}, its code", says=said["says"],
                     opens=opens, source={
                         "from": "its clone's default branch, as last fetched", "repo": rest[0],
                         **{k: said[k] for k in ("commit", "committed_at", "read_at")}})
    if name not in rows:
        return f"there is no scene {name}; `uv run qm scene` lists them"
    return build(estate(document, rest[0] if kind == "family" else None), name=name,
                 title=rows[name]["title"], opens=opens, source={
                     "from": "the roster, the family record and two registries",
                     "read_at": inventory.now()},
                 says="A family and a link are what a person stated. A missing link is a missing "
                      "statement, and not evidence that nothing passes. A repository two families "
                      "claim is outside both, with a link to each.")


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
