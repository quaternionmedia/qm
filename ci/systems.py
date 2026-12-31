"""Every system the org has and what passes between them: the one map every view draws.

    uv run qm systems                # the map, as JSON on stdout
    uv run qm systems --out FILE     # or into a file

`read` joins the files that already state it, and states nothing itself:

    status/inventory.yaml       every repository on the host, and what was measured of it
    ci/workspace.yaml           the roster: family, phase, attention, a note
    the family record's section 3   the families, and which sits within which
    ci/interop-registry.yaml    who publishes a contract, and who pins a version of it
    ci/credits-registry.yaml    the tools the work stands on, and what passes between two systems
    ci/family-demo.yaml         who is to join the performing family, and what each still needs

The dashboard's Map, the Space panel's families (`ci/scene.py`) and the page
`docs/catalogue/systems-map.md` are drawn from it, and so is any other view: a
link is declared in one of those files and nowhere else. `panels` draws the
dashboard's Map, Inventory, System and Tools. A private repository is its reference, as in every committed file, so
nothing here can print its name.

What this cannot see: a link nobody declared, or whether a declared one holds.
A repository's activity is as old as the inventory, whose date the page prints.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import documents  # noqa: E402
import families  # noqa: E402
import inventory  # noqa: E402
import palette  # noqa: E402
import roster  # noqa: E402
from dock import Panel  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
INVENTORY = HERE / "status" / "inventory.yaml"
ROSTER = HERE / "ci" / "workspace.yaml"
CONTRACTS = HERE / "ci" / "interop-registry.yaml"
TOOLS = HERE / "ci" / "credits-registry.yaml"
FAMILY = HERE / "ci" / "family-demo.yaml"
RECORD = HERE / families.RECORD
SOURCES = (INVENTORY, ROSTER, CONTRACTS, TOOLS, FAMILY, RECORD)

# What a reader that keeps the map watches: a hue is code, and changes it too.
READ_FROM = [path.relative_to(HERE).as_posix() for path in (*SOURCES, HERE / "ci" / "palette.py")]
SCHEMA = "systems/1"
NO_FAMILY, OUTSIDE = "in no family", "made elsewhere"
_KEPT: dict = {}


# --- what the files say


def _repository(label: str, row: dict | None, claim: dict | None, org: str) -> dict:
    row, said = row or {}, claim or {}
    private = bool(row.get("private") or said.get("ref"))
    on_host = bool(row)
    return {
        "id": label, "private": private, "on_host": on_host, "rostered": claim is not None,
        "family": roster.families_of(said),
        # A private repository's own description is withheld with its name.
        "what": (row.get("description") or "") if not private else "",
        "note": " ".join(str(said.get("note") or "").split()),
        "phase": said.get("phase"), "phase_source": said.get("phase_source"),
        "role": said.get("role"), "attention": inventory.attention_of(claim),
        "recency": row.get("recency") or "unknown", "language": row.get("language"),
        "last_commit": (row.get("default_branch_commit_at") or "")[:10] or None,
        "fork": bool(row.get("fork")), "archived": bool(row.get("archived")),
        "url": f"https://github.com/{org}/{label}" if on_host and not private else None,
    }


def to_settle(systems: list[dict]) -> list[dict]:
    """Where two files disagree about a repository, or neither answers. Each is
    a person's to close, and none is corrected here: `how` is what closes it."""
    found = []
    for one in systems:
        said = inventory.disagrees(one) if one["on_host"] else None
        if one["rostered"] and not one["on_host"]:
            title, how = "on the roster and not on the host", (
                "Create it on the host, or delete its entry in `ci/workspace.yaml`.")
        elif said and not one["rostered"]:
            title, how = "in use and not on the roster", "Add it to `ci/workspace.yaml`."
        elif said:
            title, how = f"marked {one['attention']}, and measured {one['recency']}", (
                "Correct its `attention` in `ci/workspace.yaml`, or pick the work up again.")
        elif one["rostered"] and not one["family"]:
            title, how = "in no family", "Give its entry a `family` in `ci/workspace.yaml`."
        else:
            continue
        found.append({"id": one["id"], "title": title, "how": how})
    return found


def planned(family: dict, links: list[dict]) -> list[dict]:
    """hearth to each member the family's plan names and does not run yet, with
    what that member still needs. A member that is linked already is left out."""
    runs = {phase["id"] for phase in family.get("phases") or [] if phase.get("runs")}
    have = {(link["from"], link["to"]) for link in links}
    return [{"from": "hearth", "to": one["name"], "planned": True,
             "what": "Planned: the contract by which one app cues another",
             "needs": [" ".join(str(need).split()) for need in one.get("needs") or []],
             "source": "ci/family-demo.yaml"}
            for one in family.get("members") or []
            if one["phase"] not in runs and ("hearth", one["name"]) not in have]


def build(host: dict, entries: list[dict], declared: dict[str, str],
          parents: dict[str, str | None], contracts: dict, tools: dict,
          family: dict | None = None) -> dict:
    """The join itself, from documents already read."""
    claims = {entry.get("ref") or entry["name"]: entry for entry in entries}
    org = (host.get("generator") or {}).get("org") or inventory.DEFAULT_ORG
    systems = []
    for row in host.get("repositories") or []:
        label = row.get("ref") or row["name"]
        systems.append(_repository(label, row, claims.pop(label, None), org))
    systems += [_repository(label, None, claim, org) for label, claim in claims.items()]
    systems.sort(key=lambda s: s["id"].lower())

    links = [{"from": link["from"], "to": link["to"], "what": link["crosses"].replace("`", ""),
              "source": "ci/credits-registry.yaml"} for link in tools.get("links") or []]
    links += [{"from": surface["publisher"]["repo"], "to": one["repo"],
               "what": f"The {surface['id']}, at a version it pins",
               "source": "ci/interop-registry.yaml"}
              for surface in contracts.get("surfaces") or []
              for one in surface.get("implementations") or []]
    links += planned(family or {}, links)
    known = {s["id"] for s in systems}
    listed = {t["id"]: t for t in tools.get("tools") or []}
    named = {o["name"]: o.get("url") for o in tools.get("outside") or []}
    ends = dict.fromkeys(end for link in links for end in (link["from"], link["to"]))
    outside = [{"id": end, "name": listed.get(end, {}).get("name", end),
                "url": listed.get(end, {}).get("url") or named.get(end)}
               for end in ends if end not in known]
    return {
        "schema": SCHEMA, "read_from": READ_FROM,
        "as_of": host.get("generated_at"), "org": org,
        "families": [{"name": name, "drives": drives.replace("**", "").strip(),
                      "within": parents.get(name), "colours": list(palette.FAMILY.get(name) or [])}
                     for name, drives in declared.items()],
        "systems": systems, "outside": outside, "links": links,
        "to_settle": to_settle(systems),
        "layers": tools.get("layers") or [],
        "tools": [{k: t.get(k) for k in ("id", "name", "url", "layer", "open", "licence",
                                         "basis", "note")} for t in tools.get("tools") or []],
    }


def read() -> dict:
    """The join, taken again only when one of the files has changed."""
    stamp = tuple(path.stat().st_mtime_ns for path in SOURCES)
    if _KEPT.get("stamp") != stamp:
        _KEPT.update(document=build(
            documents.load(INVENTORY), documents.load(ROSTER)["repositories"], families.declared(RECORD),
            families.within(RECORD), documents.load(CONTRACTS), documents.load(TOOLS),
            documents.load(FAMILY)),
            stamp=stamp)
    return _KEPT["document"]


def stated() -> dict:
    """The join of what people wrote alone, for a reader that must not lean on
    the inventory: that is a generated file, and only the host can renew it.
    What a repository is on the host is therefore unknown here."""
    return build({}, documents.load(ROSTER)["repositories"], families.declared(RECORD),
                 families.within(RECORD), documents.load(CONTRACTS), documents.load(TOOLS),
                 documents.load(FAMILY))


# --- the map: one band to a family, a chip to a repository, a curve to a link

WIDE, LABEL, PAD = 1040, 170, 10
CHIP, GAP, ROW = 26, 8, 40


def _slug(label: str) -> str:
    return re.sub(r"[^\w.-]+", "-", label)


def bands(document: dict) -> list[tuple[str, str, list[str]]]:
    """(family, the family it is within, who claims it), an inner family under its outer one.
    Only what the roster or a link names is drawn; the inventory lists the rest."""
    inside = {f["name"]: f["within"] for f in document["families"]}
    outer = [name for name, within in inside.items() if not within]
    order = [n for o in outer for n in (o, *[i for i, w in inside.items() if w == o])]
    ends = {end for link in document["links"] for end in (link["from"], link["to"])}
    found = [(name, inside[name] or "", [s["id"] for s in document["systems"]
                                         if name in s["family"]]) for name in order]
    found.append((NO_FAMILY, "", [s["id"] for s in document["systems"] if not s["family"]
                                 and (s["rostered"] or s["id"] in ends)]))
    found.append((OUTSIDE, "", [o["id"] for o in document["outside"]]))
    return [band for band in found if band[2]]


def place(document: dict) -> tuple[list[dict], list[dict], int]:
    """Where each band and chip goes, and how tall that is."""
    names = {o["id"]: o["name"] for o in document["outside"]}
    drawn, chips, top = [], [], PAD
    for family, within, members in bands(document):
        x, y = LABEL, top + 7
        for member in members:
            text = names.get(member, member)
            width = round(len(text) * 7.6 + 30)
            if x + width > WIDE - PAD and x > LABEL:
                x, y = LABEL, y + ROW
            chips.append({"id": member, "text": text, "family": family,
                          "x": x, "y": y, "width": width})
            x += width + GAP
        drawn.append({"family": family, "within": within, "y": top, "height": y + ROW - 7 - top})
        top = y + ROW
    return drawn, chips, top + PAD


def _curve(a: dict, b: dict) -> str:
    """From one chip to another, leaving and arriving across their near edges."""
    ax, bx = a["x"] + a["width"] / 2, b["x"] + b["width"] / 2
    if a["y"] == b["y"]:
        lift = a["y"] - 14
        return f"M{ax:.0f} {a['y']}C{ax:.0f} {lift} {bx:.0f} {lift} {bx:.0f} {b['y'] - 2}"
    down = a["y"] < b["y"]
    ay, by = (a["y"] + CHIP, b["y"] - 2) if down else (a["y"], b["y"] + CHIP + 2)
    half = (ay + by) / 2
    return f"M{ax:.0f} {ay}C{ax:.0f} {half:.0f} {bx:.0f} {half:.0f} {bx:.0f} {by}"


def draw(document: dict, state: dict[str, str], work: dict[str, int] | None = None) -> str:
    """The map as SVG. `state` is what each application here is doing now, and
    `work` how many changes to each system are under way."""
    e = html.escape
    drawn, chips, tall = place(document)
    at: dict[str, list[dict]] = {}
    for chip in chips:
        at.setdefault(chip["id"], []).append(chip)
    out = [f'<svg class="map" viewBox="0 0 {WIDE} {tall}" role="group" '
           'aria-label="Every rostered repository by family, and what passes between them">'
           '<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" '
           'markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L8 4L0 8z"></path></marker></defs>']
    for band in drawn:
        out.append(f'<g class="band" data-family="{e(band["family"])}"><rect x="0" '
                   f'y="{band["y"]}" width="{WIDE}" height="{band["height"]}" rx="3"></rect>'
                   f'<text x="{30 if band["within"] else 14}" y="{band["y"] + 25}">'
                   f'{e(band["family"])}</text></g>')
    for link in document["links"]:
        a, b = min(((a, b) for a in at[link["from"]] for b in at[link["to"]]),
                   key=lambda pair: (abs(pair[0]["y"] - pair[1]["y"]),
                                     abs(pair[0]["x"] - pair[1]["x"])))
        out.append(f'<path class="link{" planned" if link.get("planned") else ""}" data-from="{e(link["from"])}" data-to="{e(link["to"])}" '
                   f'd="{_curve(a, b)}" marker-end="url(#tip)"></path>')
    for chip in chips:
        said = state.get(chip["id"], "")
        many = (work or {}).get(chip["id"], 0)
        name = f'{chip["text"]}, {chip["family"]}' + (f", {said}" if said else "") + (
            f", {many} under way" if many else "")
        out.append(
            f'<a class="chip" href="#system-{e(_slug(chip["id"]))}" data-system="{e(chip["id"])}" '
            f'data-hold="map {e(chip["family"])} {e(chip["id"])}" data-family="{e(chip["family"])}"'
            f' aria-label="{e(name)}"><rect x="{chip["x"]}" y="{chip["y"]}" '
            f'width="{chip["width"]}" height="{CHIP}" rx="3"></rect>'
            + (f'<circle class="{e(_slug(said))}" cx="{chip["x"] + 10}" cy="{chip["y"] + 13}" '
               'r="4"></circle>' if said else "")
            + f'<text x="{chip["x"] + chip["width"] / 2 + (7 if said else 0):g}" '
              f'y="{chip["y"] + 18}">{e(chip["text"])}</text>'
            + (f'<g class="work"><circle cx="{chip["x"] + chip["width"] - 2}" cy="{chip["y"] + 1}" r="8"></circle>'
               f'<text x="{chip["x"] + chip["width"] - 2}" y="{chip["y"] + 5}">{min(many, 99)}</text></g>' if many else "")
            + "</a>")
    return "".join(out) + "</svg>"


# --- the panels


def code(text: str) -> str:
    """Escaped, with what is between backticks set as code."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def to_page(one: str, names: dict[str, str]) -> str:
    return (f'<a href="#system-{html.escape(_slug(one))}">'
            f'{html.escape(names.get(one, one))}</a>')


def _facts(pairs: list[tuple[str, str]]) -> str:
    return "<dl>" + "".join(f"<div><dt>{html.escape(k)}</dt><dd>{v}</dd></div>"
                            for k, v in pairs if v) + "</dl>"


def _passes(document: dict, one: str, names: dict[str, str]) -> str:
    """What reaches this system and what it reaches, then what is planned, and
    what that waits for."""
    out = []
    for title, later in (("What passes", False), ("Planned", True)):
        rows = []
        for link in document["links"]:
            if one not in (link["from"], link["to"]) or bool(link.get("planned")) != later:
                continue
            what = (f'It still needs {"; ".join(link["needs"])}.' if link.get("needs")
                    else f'{link["what"]}.')
            rows.append(f'<li>{to_page(link["from"], names)} to {to_page(link["to"], names)}'
                        f'<p class="note">{html.escape(what)}</p></li>')
        if rows:
            out.append(f'<h4>{title}</h4><ul>{"".join(rows)}</ul>')
    return "".join(out)


def _article(one: str, title: str, body: str) -> str:
    slug = html.escape(_slug(one))
    return (f'<article id="system-{slug}" data-system="{html.escape(one)}">'
            f'<h3 tabindex="-1" data-hold="system {slug}">{html.escape(title)}</h3>{body}</article>')


def _system(one: dict, document: dict, names: dict[str, str], runs: list[dict], here: str) -> str:
    """What it is, what to do about it, what it touches, and then the facts."""
    e = html.escape
    kind = [w for w, so in (("fork", one["fork"]), ("archived", one["archived"]),
                            ("private", one["private"])) if so]
    facts = [("Family", e(", ".join(one["family"]))),
             ("Phase", e(one["phase"] or "") if one["phase"] != "n/a" else ""),
             ("Attention", e(one["attention"]) if one["attention"] not in ("unstated", "unrostered") else ""),
             ("Last commit", e(one["last_commit"] or "")), ("Language", e(one["language"] or "")),
             ("Kind", ", ".join(kind))]
    apps = "".join(
        '<li><div class="line"><span class="name">'
        + (f'<a href="{e(run["url"])}">{e(run["name"])}</a>' if run.get("url") else e(run["name"]))
        + f'</span><span class="lead"></span><span class="state {e(run["state"])}">'
          f'{e(run["words"])}</span></div><p class="note">{e(run["what"])}</p></li>' for run in runs)
    settle = [s for s in document["to_settle"] if s["id"] == one["id"]]
    return _article(one["id"], one["id"], (
        (f'<p>{e(one["what"])}</p>' if one["what"] else "")
        + (f'<p class="note">{e(one["note"])}</p>' if one["note"] else "")
        + "".join(f'<p class="settle">{e(s["title"][0].upper() + s["title"][1:])}. {code(s["how"])}</p>'
                  for s in settle)
        + here
        + (f'<h4>Runs here as</h4><ul class="toc">{apps}</ul>' if apps else "")
        + _passes(document, one["id"], names) + _facts(facts)
        + (f'<p><a href="{e(one["url"])}">On the host</a></p>' if one["url"] else "")))


def _choice(name: str, label: str, values: list[str]) -> str:
    options = "".join(f"<option>{html.escape(v)}</option>" for v in values)
    return (f'<label>{label} <select data-filter="{name}" data-hold="filter {name}">'
            f'<option value="">any</option>{options}</select></label>')


def _inventory(document: dict, names: dict[str, str]) -> str:
    e = html.escape
    systems = document["systems"]
    rows = "".join(
        f'<tr data-row data-family="{e(" ".join(s["family"]) or "none")}" '
        f'data-activity="{e(s["recency"] if s["on_host"] else "not on the host")}" '
        f'data-roster="{"yes" if s["rostered"] else "no"}">'
        f'<th scope="row">{to_page(s["id"], names)}</th>'
        f'<td>{e(", ".join(s["family"]))}</td><td>{e(s["attention"])}</td>'
        f'<td>{e(s["recency"] if s["on_host"] else "not on the host")}</td>'
        f'<td>{e(s["last_commit"] or "")}</td><td>{e(s["language"] or "")}</td></tr>'
        for s in systems)
    activity = list(dict.fromkeys(["live", "quiet", "cold", "archived", "unknown",
                                   *("not on the host" for s in systems if not s["on_host"])]))
    return (
        '<div class="filters" role="search"><label>Find <input type="search" data-filter="text" '
          'data-hold="filter text" autocomplete="off"></label>'
        + _choice("family", "Family", [f["name"] for f in document["families"]] + ["none"])
        + _choice("activity", "Activity", activity) + _choice("roster", "Rostered", ["yes", "no"])
        + f'</div><p class="note"><span role="status" data-count>{len(systems)} of {len(systems)}'
          f'</span>, read from the host on {e((document["as_of"] or "never")[:10])}</p>'
          '<table><thead><tr><th scope="col">Repository</th><th scope="col">Family</th>'
          '<th scope="col">Attention</th><th scope="col">Activity</th>'
          '<th scope="col">Last commit</th><th scope="col">Language</th></tr></thead>'
          f"<tbody>{rows}</tbody></table>")


def _tools(document: dict) -> str:
    """What is not open source, since that is what there is to decide; the rest
    is a list to look a name up in."""
    e = html.escape

    def name(tool: dict) -> str:
        return f'<a href="{e(tool["url"])}">{e(tool["name"])}</a>' if tool["url"] else e(tool["name"])
    out = []
    for kept, title in (("no", "Not open source"), ("partly", "Partly open source")):
        rows = [f'<li><div class="line"><span class="name">{name(t)}</span><span class="lead"></span>'
                f'<span class="state">{e(t["layer"])}</span></div>'
                + (f'<p class="note">{e(t["note"][0].upper() + t["note"][1:])}.</p>' if t["note"] else "")
                + "</li>" for t in document["tools"] if t["open"] == kept]
        if rows:
            out.append(f'<h3>{title}</h3><ul class="toc">{"".join(rows)}</ul>')
    free = [t for t in document["tools"] if t["open"] == "yes"]
    layers = "".join(f'<dt>{e(layer)}</dt><dd>{", ".join(map(name, some))}</dd>'
                     for layer in document["layers"]
                     if (some := [t for t in free if t["layer"] == layer]))
    return ('<p class="note">Each of the first is a choice to keep or to replace. Replace one, change its '
            "line in <code>ci/credits-registry.yaml</code>, and this follows.</p>" + "".join(out)
            + (f'<details data-fold="open source"><summary>Open source: {len(free)}</summary>'
               f'<dl class="stacked">{layers}</dl></details>' if free else ""))


def panels(document: dict, runs: dict[str, list[dict]], here: dict[str, str],
           work: dict[str, int] | None = None) -> list[Panel]:
    """The four panels. `runs` is repository -> its applications on this machine,
    and `here` is repository -> its clone's state and buttons, as HTML."""
    names = {o["id"]: o["name"] for o in document["outside"]}
    state = {repo: next((r["words"] for r in some if r["state"] == "up"), "")
             for repo, some in runs.items()}
    articles = [_system(s, document, names, runs.get(s["id"], []), here.get(s["id"], "")) for s in document["systems"]]
    articles += [_article(o["id"], o["name"],
                          '<p class="note">Made elsewhere.</p>'
                          + _passes(document, o["id"], names)
                          + (f'<p><a href="{html.escape(o["url"])}">Its own page</a></p>'
                             if o["url"] else "")) for o in document["outside"]]
    return [
        Panel("map", "Map", draw(document, state, work)
              + '<p class="note">Choose a system to open it. A curve points to what uses it. '
                'A dashed one is planned. A dot is running here. '
                'A number is how many changes are under way; Monitor lists them.</p>',
              still=True),
        Panel("inventory", "Inventory", _inventory(document, names), still=True),
        Panel("system", "System",
              '<p class="note" data-none hidden>Choose a system on the map or in the inventory.</p>'
              + "".join(articles), still=True),
        Panel("tools", "Tools", _tools(document), still=True),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qm systems", description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, help="write it here instead of on stdout")
    args = parser.parse_args(argv)
    text = json.dumps(read(), indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.buffer.write(text.encode("utf-8"))   # whatever the console is set to
    return 0


if __name__ == "__main__":
    sys.exit(main())
