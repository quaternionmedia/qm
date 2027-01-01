"""One page on this machine: every system and demo, what state each is in, and what to do about it.

    uv run qm splash                 # serve it at http://127.0.0.1:2236/ until Ctrl+C
    uv run qm splash --open          # and open it in the default browser
    uv run qm splash --port 9000     # on another port
    uv run qm splash --json          # what the page says, once, on stdout
    uv run qm dashboard --start splash   # in its own process, with the other surfaces

The page is a table of contents. A demo that is up links into it; one that is
not says what starts it. Every repository on the host, the roster or this disk
is listed with its state and the acts `ci/manage.py` offers on it. The page
reads itself again while it is open. Its window is the standard one,
`ci/dock.py`.

**Where a person starts.** `ci/welcome.py` is the Home panel: on a first run,
what Quaternion Media makes, its families, what runs here and three first
steps; after it, what is this person's. Each count in the header is a press
that opens what it counts.

**What it asks of a person.** `ci/todo.py` puts what needs somebody first, each
with the press or the command that settles it. Upkeep of the roster is folded
beneath it, and is not counted in the header. `ci/overview.py` sorts every open
pull request in the organisation by what happens to it next, and
`ci/progress.py` draws what has landed over a span a person picks.
`ci/readback.py` reads back the notes kept with Note and what sessions left
for a person.

**What it browses.** `ci/systems.py` joins the inventory, the roster, the
contracts and the tools into a map, a list to search and a page for each system.
`ci/scene.py` makes what its Space panel draws in three dimensions when it is
asked for, and nothing before that panel is opened.

**The families.** `ci/setups.py` starts, watches and stops the ways to bring the
performing family up, hearth's own demo among them. It fires no cue.

**The show.** The Show panel lists each show `ci/dashboard.py` names: whether
its hub answers, each page of it as a link where that page's port answers, and
the command that starts it while it is down. GO is pressed on the show's own
page, by a person.

**What it reads.** The surfaces `ci/dashboard.py` names; the run-files and
reserved ports `ci/instances.py` collects; the performing family's ports, from
`ci/family-demo.yaml`; and Loopback's. It requests the health path a run-file
declares and, of a family hub that is up, `GET /family/`, which
says what became of each cue. It dials the port a model service is given,
and asks it nothing. Of a harness that is up it
reads the list of requests that wait for a person, and never one of them, and
whether the model service holds the model an act runs on (`ci/modelservice.py`). Of a
machine that dials in it reads the health path. It requests nothing else.

**What it does only when pressed.** Clone, fetch, move a branch forward, open a
folder, start or stop an application: `ci/manage.py` says exactly which, and
holds every refusal. `POST /act` is the one route that acts, and it takes a
press from this page alone: a browser states which page a request came from, and
any other is refused. It binds loopback only, and answers only a request
addressed to loopback by name, so a page elsewhere that points its own name at
this machine reads nothing.

**What it cannot see.** Whether a demo is right, only that it answers. A demo on
a port it does not name, unless a run-file declares it. A demo that runs in a
terminal and opens no port: the page gives its command and claims no state.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import platform
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import decisions  # noqa: E402
import dock  # noqa: E402
import documents  # noqa: E402
import instances  # noqa: E402
import kept  # noqa: E402
import manage  # noqa: E402
import modelservice  # noqa: E402
import overview  # noqa: E402
import progress  # noqa: E402
import pulls  # noqa: E402
import readback  # noqa: E402
import scene  # noqa: E402
import setups  # noqa: E402
import systems  # noqa: E402
import todo  # noqa: E402
import triage  # noqa: E402
import underway  # noqa: E402
import welcome  # noqa: E402

HOST = instances.HOST
SURFACE = dashboard.BY_NAME["splash"]

# How long one reading is served before the next is taken, and how often an
# open page asks. A reading dials every reserved port, so several open tabs
# share one.
FRESH = 3.0
REFRESH = 10

# How long the page waits for a reading before it is drawn without it, and how
# old the clones' may be before the page says that it is being taken again.
PATIENCE = 0.5
OLD = 2 * manage.FRESH

# The dev loop's second family: `--port-offset 100` in
# docs/usage/develop-a-family-member.md.
OFFSETS = (0, 100)

UP, HELD, DOWN = "up", "held", "down"
TERMINAL, ABSENT = "terminal", "absent"
WORDS = {UP: "up", HELD: "unidentified", DOWN: "not running",
         TERMINAL: "in a terminal", ABSENT: "not cloned"}

# Demos that run where they are typed. `needs` names the surfaces each asks.
COMMANDS = (
    {"name": "Three acts", "what": "shows one topology in every window, one thread to three readers "
     "and the families to each core member, and checks that they agree",
     "command": "uv run qm demo --side-by-side", "needs": ()},
    {"name": "The running front ends", "what": "the same check, on the servers that are up",
     "command": "uv run qm demo --over-http --side-by-side", "needs": ("harness", "web")},
    {"name": "This corpus's site", "what": "every page of the documentation, built here",
     "command": "uv run --extra docs zensical serve", "needs": ()},
)


# --- what the page says


def performing() -> dict[int, tuple[str, str]]:
    """port -> (demo, member) for every port the performing family is given."""
    found: dict[int, tuple[str, str]] = {}
    document = documents.load(instances.FAMILY_DEMO)
    for offset in OFFSETS:
        demo = "The performing family" + (f", ports +{offset}" if offset else "")
        for member in document["members"]:
            for port in (member.get("ports") or {}).values():
                found[int(port) + offset] = (demo, member["name"])
        found[int(document["stage"]["port"]) + offset] = (demo, "the stage")
    for member, port, _, answers in setups.LOOPBACK:
        found[port] = found[answers] = ("Loopback", member)
    return found


def surface_entry(surface: dashboard.Surface, live: dict[int, dict],
                  held: set[int]) -> dict:
    """One surface as an entry: its state, where it opens, what starts it."""
    base = f"http://{HOST}:{surface.port}"
    row = live.get(surface.port)
    repo = dashboard.repo_of(surface)
    ours = dashboard.running().get(surface.name) if surface.owner_starts else None
    entry = {"name": surface.name, "repo": surface.repo, "what": surface.role,
             "port": surface.port, "look": surface.look, "url": None, "links": [],
             "start": None, "where": None, "note": ""}
    if surface.detachable or surface.owner_starts:
        if row and row["state"] in ("identified", "answering") and row["repo"] == surface.repo:
            entry["state"] = UP
        elif surface.port in held and ours and ours.get("stop"):
            entry["state"] = UP                      # a stack has no run-file of its own
        elif row or surface.port in held:
            entry["state"] = HELD
            entry["note"] = (row["why"] if row else "something answers on this port "
                             "and no run-file says what it is")
        else:
            entry["state"] = DOWN if repo else ABSENT
    else:
        entry["state"] = TERMINAL if repo else ABSENT
    if entry["state"] in (UP, HELD):
        entry["url"] = base + (surface.dataview or "/")
        entry["links"] = [{"url": base + path, "what": what}
                          for path, what in surface.also.items()]
    elif entry["state"] == ABSENT:
        entry["note"] = f"{surface.repo} is not beside this clone"
    elif alone := [p for p in surface.own_ports if p in held or p in live]:
        entry["note"] = (f"{surface.own_ports[alone[0]].capitalize()} is up on {alone[0]} without its page. "
                         f"Stop that, then start it here")
    elif surface.owner_starts:
        entry["start"], entry["note"] = dashboard.bring_up(surface, repo)
        where = dashboard.runs_in(surface, repo, entry["start"] != " ".join(surface.without_docker))
        entry["where"] = instances.tilde(where) if where and where != repo else surface.repo
    elif dashboard.unprepared(repo):
        entry["note"] = f"a fresh clone runs this once first: {surface.prepare}"
        entry["where"] = surface.repo
    elif surface.detachable:
        entry["start"], entry["where"] = f"uv run qm dashboard --start {surface.name}", "qm"
    else:
        entry["start"] = "uv run " + " ".join(surface.command)
        entry["where"] = surface.repo
    return entry


def shows(answering: set[int]) -> list[dict]:
    """Each family's show as the Show panel draws it. A show is up when its
    hub's port answers, and a page of it answers when its own port does."""
    found = []
    for show in dashboard.SHOWS:
        found.append({
            "name": show.name, "family": show.family, "repo": show.repo, "port": show.port,
            "up": show.port in answering, "present": dashboard.show_repo(show) is not None,
            "command": " ".join(show.command), "note": show.note,
            "pages": [{"url": f"http://{HOST}:{place}", "what": what,
                       "answers": int(place.split("/")[0]) in answering}
                      for place, what in show.pages.items()]})
    return found


def machines(ask=None) -> list[dict]:
    """Every other machine expected here, and whether it is connected now.
    `ci/orchestrator.py` keeps the file and knows what an answer is."""
    import orchestrator
    try:
        known = orchestrator.expected(orchestrator.PEERS)
    except orchestrator.NotReady:
        return []
    ask = ask or (lambda port: instances.listening(port)
                  and orchestrator.here(port, orchestrator.HARNESS.port))
    return [{"name": name, "here": bool(ask(port))} for name, port in sorted(known.items())]


def waiting(surfaces: list[dict], fetch) -> int:
    """How many requests in the harness wait for a person. The list is read and
    never one of them, because reading one expires it."""
    for entry in surfaces:
        if entry["name"] == "harness" and entry["state"] == UP:
            _, said = fetch(f"http://{HOST}:{entry['port']}/v1/human/requests?status=pending")
            asked = said.get("requests") if isinstance(said, dict) else None
            return len(asked) if isinstance(asked, list) else 0
    return 0


def read(collected: dict | None = None, fetch=instances.fetch,
         own_port: int = SURFACE.port, listening=instances.listening,
         program=None) -> dict:
    """What is on this machine now, as the page and `--json` both give it."""
    named = performing()
    if collected is None:
        reserved = instances.reserved_ports()
        for port, (demo, member) in named.items():
            reserved[port] = f"{demo}: {member}"
        collected = instances.collect(reserved=reserved)
    rows = [r for r in collected["instances"] if r["state"] != "stale"]
    live = {int(r["port"] or 0): r for r in rows}
    held = {item["port"] for item in collected["undeclared"]}
    answering = held | {p for p, r in live.items()
                        if r["state"] in ("identified", "answering", "mismatch")}
    surfaces = [surface_entry(s, live, held) for s in dashboard.SURFACES
                if s.name != SURFACE.name]
    state = {e["name"]: e["state"] for e in surfaces}
    placed = {p for s in dashboard.SURFACES for p in (s.port, *s.own_ports)} | setups.ports() | {own_port}
    others = [{"name": r["repo"] or "?", "port": r["port"], "what": r["why"],
               "session": r.get("session"),
               "state": UP if r["state"] in ("identified", "answering") else HELD,
               "url": f"http://{HOST}:{r['port']}/"}
              for r in rows if int(r["port"] or 0) not in placed]
    others += [{"name": f"port {item['port']}", "port": item["port"],
                "what": f"reserved for {item['reserved_for']}; no run-file says what it is",
                "session": None, "state": HELD, "url": f"http://{HOST}:{item['port']}/"}
               for item in collected["undeclared"] if item["port"] not in placed]
    commands = [{**c, "needs": list(c["needs"]),
                 "waiting": [n for n in c["needs"] if state.get(n) != UP]}
                for c in COMMANDS]
    counted = [e["state"] for e in [*surfaces, *others]]
    return {
        "schema": 1, "generated_at": collected["generated_at"],
        "scope": "this machine, at generated_at; never committed",
        "up": counted.count(UP), "unidentified": counted.count(HELD),
        "waiting": waiting(surfaces, fetch), "machines": machines(),
        "model": modelservice.read(state.get("harness") == UP,
                                   modelservice.ask if fetch is instances.fetch else fetch, listening, program),
        "surfaces": surfaces, "others": others, "commands": commands,
        "shows": shows(answering),
        "stale": sum(1 for r in collected["instances"] if r["state"] == "stale"),
    }


# --- the page

# How the panels start: what there is on the left, and what is on this machine
# on the right. `ci/dock.py` draws it, and a browser keeps its own changes.
# What a person came to do, and the panels that serve it, in the order the
# Panels menu and the narrow page give them.
GROUPS = (
    ("Start here", (welcome.PANEL,)),
    ("What needs you", ("todo", "overview", "decided", "triage")),
    ("What is running", ("show", "families", "applications", "monitor", "others", "machines", "terminal")),
    ("What changed", ("progress",)),
    ("The estate", ("map", "inventory", "system", "tools", "space", "repositories", "elsewhere")),
)
GROUP = {panel: group for group, some in GROUPS for panel in some}


def layout() -> dict:
    """A stack to each group, and Home in front of what needs a person, whose
    stack it shares. The estate is in the wider column, which its map needs."""
    by = dict(GROUPS)
    return dock.row(dock.column(dock.stack(*by["Start here"], *by["What needs you"], size="52%"),
                                dock.stack(*by["The estate"]), size="56%"),
                    dock.column(dock.stack(*by["What is running"], size="56%"), dock.stack(*by["What changed"])))


def grouped(panels: list[dock.Panel]) -> list[dock.Panel]:
    """The panels in the order of their groups, each naming its own."""
    order = list(GROUP)
    return [p._replace(group=GROUP[p.id]) for p in sorted(panels, key=lambda p: order.index(p.id))]


LAYOUT = layout()
OWN = Path(__file__).resolve().parent / "assets"
SETUP = "setup/"     # what a press on one of the family's setups begins with
DECIDE = "decide/"   # and one on a decision that has been made
LONGEST = 4096      # bytes of a press; a repository and an act are far fewer

LABELS = {"clone": "Clone", "fetch": "Fetch", "update": "Update", "open": "Open folder",
          "install": "Install what it needs", "settle": "Done",
          welcome.TOURED: "I have looked round", welcome.TOUR: "Show me round again",
          "start": "Start", "stop": "Stop", "restart": "Restart",
          "check": "Check the contract", "report": "Open the report"}
DOING = {"clone": "cloning", "fetch": "fetching", "update": "updating", "open": "opening",
         "install": "downloading and installing", "start": "starting", "stop": "stopping", "restart": "restarting",
         "check": "checking", "report": "opening"}


def _run(command: str | None, where: str | None) -> str:
    if not command:
        return ""
    return (f'<p class="run"><code>{html.escape(command)}</code> '
            f'<span class="where">in {html.escape(where or "qm")}</span></p>')


def _button(repository: str, act: str, label: str = "", place: str = "", name: str = "") -> str:
    """One press. Its name says what it acts on, for a reader that hears the
    buttons without the row around them, and `place` which panel it is on, so
    a reading gives the focus back to the same one."""
    e = html.escape
    label = label or LABELS[act]
    about = "" if repository == "*" else f' aria-label="{e(label)}: {e(name or repository)}"'
    return (f'<button type="button" data-act="{e(act)}" data-repository="{e(repository)}"'
            f' data-hold="{e(place)} {e(act)} {e(repository)}"{about}>{e(label)}</button>')


def _setup(one: dict) -> str:
    """One way to bring the family up: what it is doing, and what to press."""
    e, key, job = html.escape, f'{SETUP}{one["id"]}', one["job"]
    parts = "".join(
        f'<li><span class="name">' + (f'<a href="{e(p["url"])}">{e(p["name"])}</a>' if p["up"]
                                      else e(p["name"])) + "</span>"
        + (f'<span class="note">{e(p["last"])}</span>' if p["last"] else "")
        + ("" if p["up"] else '<span class="state">not up yet</span>')
        + (f'<div class="acts">{_button(key + "/" + p["name"], "restart", name=p["name"])}</div>'
           if one["restart"] else "") + "</li>" for p in one["parts"])
    links = "".join(f'<li><a href="{e(link["url"])}">{e(link["what"])}</a></li>' for link in one["links"])
    said = ""
    if job:
        said = (f'<p class="job" data-running>{DOING[job["act"]]}</p>' if job["state"] == "running" else
                f'<p class="job {e(job["state"])}" data-name="{e(one["name"])}" data-said="{e(SETUP + job["of"])}">'
                f'{e(job["said"])}</p>')
    buttons = "".join(_button(key, act, place="setup", name=one["name"]) for act in one["acts"])
    mood = {"up": UP, "passed": UP, "failed": HELD, "held": HELD}.get(one["state"], "")
    return (f'<li><div class="line"><span class="name">{e(one["name"])}</span>'
            f'<span class="lead"></span><span class="state {mood}">{e(one["words"])}</span></div>'
            f'<p>{e(one["what"])}</p>'
            + (f'<p>{e(one["next"])}</p>' if one["next"] else "")
            + (f'<ul class="links">{links}</ul>' if links else "")
            + (f'<p class="note">{systems.code(one["why"])}</p>' if one["why"] else "")
            + (f'<div class="acts">{buttons}</div>' if buttons else "") + said
            + (f'<ul class="brief">{parts}</ul>' if parts else "")
            + (_fold(f'printed {one["id"]}', "What it printed",
                     f'<pre>{e(chr(10).join(one["printed"]))}</pre>') if one["printed"] else "") + "</li>")


def _show(show: dict, setup: dict | None = None) -> str:
    """One show: its pages as links while it is up, and how to start it while
    it is down. `setup` is the Families panel's row that starts the same show,
    where there is one; its Start is the one press offered here."""
    e, up = html.escape, show["up"]
    pages = "".join(
        (f'<li><a href="{e(page["url"])}">{e(page["what"])}</a></li>' if page["answers"] and up
         else f'<li>{e(page["what"])}'
              + (' <span class="state held">does not answer</span>' if up else "") + "</li>")
        for page in show["pages"])
    state = (f'<span class="state {UP}">up on {show["port"]}</span>' if up
             else '<span class="state">not running</span>')
    if up:
        how = ("<p>Open GO to run the show, and press it there. "
               "No press on this dashboard fires a cue.</p>")
    elif not show["present"]:
        how = (f'<p>{e(show["repo"])} is not cloned beside this clone, so this machine '
               "cannot start the show.</p>")
    else:
        key, job = SETUP + (setup["id"] if setup else ""), (setup or {}).get("job")
        press = ""
        if job and job["state"] == "running":
            press = f'<p class="job" data-running>{DOING[job["act"]]}</p>'
        elif setup and "start" in setup["acts"]:
            press = ("<p>Or press Start, and the dashboard runs it with the checkouts it finds.</p>"
                     f'<div class="acts">{_button(key, "start", place="show", name=show["name"])}</div>')
        elif setup and setup["why"]:
            press = f'<p class="note">{systems.code(setup["why"])}</p>'
        how = ("<p>One command starts the hub and every member:</p>"
               + _run(show["command"], show["repo"])
               + (f'<p class="note">{e(show["note"])}.</p>' if show["note"] else "") + press
               + "<p>Once it is up, each of these opens from here:</p>")
    return (f'<li><div class="line"><span class="name">{e(show["name"])}</span>'
            f'<span class="lead"></span>{state}</div>'
            f'<p>The {e(show["family"])} family\'s show.</p>{how}'
            # Links sit side by side; names that open nowhere yet are a line each.
            f'<ul class="{"links" if up else "names"}">{pages}</ul></li>')


def _shows(some: list[dict], setups_now: list[dict]) -> str:
    """The Show panel. A show and the setup that starts it share a name."""
    by_id = {one["id"]: one for one in setups_now}
    return _list([_show(show, by_id.get(show["name"].lower())) for show in some],
                 "No show is listed for this machine.")


def _families(some: list[dict], joined: dict) -> str:
    """The performing family and how to bring it up, then every other family."""
    e, names = html.escape, {o["id"]: o["name"] for o in joined["outside"]}
    later = [link for link in joined["links"] if link.get("planned")]
    out = ['<h3 id="family-performing" tabindex="-1">performing</h3>', _list([_setup(one) for one in some])]
    if later:
        out.append(_fold("planned", f"Planned to join: {len(later)}", '<ul class="toc">' + "".join(
            f'<li>{systems.to_page(k["to"], names)}<p class="note">It still needs '
            f'{e("; ".join(k["needs"]))}.</p></li>' for k in later) + "</ul>"))
    for family, within, members in systems.bands(joined):
        if family not in (systems.NO_FAMILY, systems.OUTSIDE):
            title = "Its repositories" if family == "performing" else family
            level = "h4" if within or family == "performing" else "h3"
            place = "" if family == "performing" else f' id="family-{e(family)}" tabindex="-1"'
            out.append(f"<{level}{place}>{e(title)}</{level}>"
                       + '<ul class="links">' + "".join(
                           f"<li>{systems.to_page(one, names)}</li>" for one in members) + "</ul>")
    return "".join(out)


def _controls(row: dict | None, only: tuple[str, ...] = tuple(LABELS), place: str = "",
              more: str = "") -> str:
    """What may be pressed on a repository, and how the last press ended."""
    if not row:
        return f'<div class="acts">{more}</div>' if more else ""
    job, buttons = row["job"], [_button(row["id"], a, place=place) for a in row["acts"] if a in only]
    buttons += [more] if more else []
    said = ""
    if job and job["act"] in only:
        if job["state"] == "running":
            said = f'<p class="job" data-running>{DOING[job["act"]]}</p>'
        else:
            said = (f'<p class="job {html.escape(job["state"])}" data-said="'
                    f'{html.escape(row["id"])}">{html.escape(job["said"])}</p>')
    return (f'<div class="acts">{"".join(buttons)}</div>' if buttons else "") + said


def _many(n: int, one: str, more: str) -> str:
    return f"{n} {one if n == 1 else more}"


def _count(words: str, panel: str, at: str = "") -> str:
    """A name in the header, as a press that opens what it names."""
    e = html.escape
    return (f'<button type="button" data-show="{e(panel)}"' + (f' data-at="{e(at)}"' if at else "")
            + f">{e(words)}</button>")


SEP = " \u00b7 "
NAMED = 3
"""How many names a line of the header holds before a press for the rest."""
MORE = "and more"


def _tally(some: list[dict], steps: list[dict] | None) -> str:
    """The header's line of what runs here: applications by name, each once,
    then an unidentified port where To do has no step for it, then a press for
    the applications the line has no room to name."""
    names = list(dict.fromkeys(o["name"] for o in some if o["known"]))
    asked = any(s["key"].startswith("port-") for s in steps or [])
    port = not asked and any(not o["known"] for o in some)
    room = NAMED - port
    found = [_count(name, welcome.PANEL, "home-running") for name in names[:room]]
    if port:
        found.append(_count("a port to identify", welcome.PANEL, "home-unidentified"))
    if names[room:]:
        found.append(_count(MORE, welcome.PANEL, "home-running"))
    return "Running: " + SEP.join(found) if found else "Nothing running"


def concerns(row: dict) -> list[str]:
    """What about a clone a person would want to know, in the order it could
    cost them something."""
    if row["state"] == manage.UNREADABLE:
        return ["unreadable"]
    return [*todo.unsaved(row), *([f'{row["behind"]} behind'] if row["behind"] else [])]


SHOWN = 6       # of a step's repositories, before the rest are folded away


def _fold(key: str, summary: str, body: str) -> str:
    """Closed until it is opened, and a reading leaves it as it was."""
    return f'<details data-fold="{html.escape(key)}"><summary>{summary}</summary>{body}</details>'


def _triage(key: str, name: str) -> str:
    """The press that opens a talk about one entry, in the Triage panel."""
    e = html.escape
    return (f'<button type="button" data-triage="{e(key)}" data-hold="triage {e(key)}"'
            f' aria-label="Triage: {e(name)}">Triage</button>'
            f'<button type="button" data-triage="{e(key)}" data-note data-hold="note {e(key)}"'
            f' aria-label="Note: {e(name)}">Note</button>')


TRIAGE = (
    '<div data-triage-pane><p data-empty>Press Triage beside a repository or a pull request in To do. It says what is '
    'known of it and what it would do, from facts where there are facts and from an '
    'agent on this computer otherwise. Press Note to keep a decision or a meeting note about '
    'it, which asks no model. Neither changes it.</p><div data-needs></div>'
    '<div data-talk hidden><h3 tabindex="-1"></h3>'
    '<p class="note"><button type="button" data-back hidden>Back to it in To do</button>'
    '<span data-where></span></p>'
    '<ol class="talk"></ol><p class="heard" data-news role="status"></p><p class="job failed" data-why role="status"></p></div>'
    '<form><label for="triage-say">Message</label>'
    f'<textarea id="triage-say" rows="1" maxlength="{triage.LONGEST}" disabled'
    ' aria-describedby="triage-keys"></textarea><button aria-disabled="true">Ask</button>'
    '<button type="button" data-note aria-disabled="true">Keep as a note</button>'
    '<p class="note"><span id="triage-keys">Enter asks the agent. Ctrl and Enter keeps it as a '
    'note, with no model. Shift and Enter starts a line.</span>'
    '<span data-left></span></p></form></div>')


def _links(one: dict) -> str:
    """The pages an entry is on, each by what it is called."""
    links = "".join(f'<a href="{html.escape(x["url"])}">{html.escape(x["said"])}</a>' for x in one.get("links") or [])
    return f'<span class="links">{links}</span>' if links else ""


def _host(found: dict) -> str:
    """What to know of the pull requests listed, where they are not what the
    host says now. Nothing waits for them, so the page is not asked again sooner.
    A host never read is a step of its own in To do."""
    if found["why"] and not found["as_of"]:
        return ""
    if found["why"]:
        taken = f"{datetime.fromisoformat(found['as_of']).astimezone():%d %B, %H:%M}"
        return (f'<p class="note">GitHub could not be read, so its pull requests are from {taken}. '
                f'<code>gh auth status</code> says whether you are signed in. It said: {html.escape(found["why"])}</p>')
    return "" if found["as_of"] else '<p class="note">Reading the pull requests on GitHub. They are listed when it answers.</p>'


def _todo(steps: list[dict], rows: dict[str, dict], known: set[str]) -> str:
    """Each step: what, how, and the press or the command that does it."""
    e, out = html.escape, []
    rows = {**{r["name"]: r for r in rows.values() if r.get("name")}, **rows}
    for step in steps:
        items = []
        for one in step["items"]:
            row, name = rows.get(one["id"]), e(one["id"])
            if one["id"] in known:
                name = f'<a href="#system-{e(systems._slug(one["id"]))}">{name}</a>'
            elif row and row.get("url"):
                name = f'<a href="{e(row["url"])}">{name}</a>'
            presses = (_button(DECIDE + one["id"], "settle", place="todo", name=one["id"])
                       if step["decide"] else "") + _triage(f'{step["key"]}/{one["id"]}', one["id"])
            items.append(f'<li><span class="name">{name}</span>{_links(one)}<span class="note">{e(one["said"])}</span>'
                         + _controls(row if step["act"] else None, (step["act"],), "todo", presses) + "</li>")
        body = f'<ul class="brief">{"".join(items[:SHOWN])}</ul>' if items else ""
        if items[SHOWN:]:
            body += _fold(step["how"], f"{len(items) - SHOWN} more",
                          f'<ul class="brief">{"".join(items[SHOWN:])}</ul>')
        every = (f'<div class="acts">{_button("*", step["act"], step["every"], "todo")}</div>'
                 if step["every"] else "")
        if not step["items"]:
            every += f'<div class="acts">{_triage(step["key"], step["title"])}</div>'
        out.append(f'<li><h3 id="todo-{e(step["key"])}" tabindex="-1">{e(step["title"])}</h3><p>{systems.code(step["how"])}</p>'
                   + every + _run(step["command"], step["where"]) + body + "</li>")
    yours = "".join(o for o, step in zip(out, steps) if step["whose"] == todo.YOURS)
    roster = [o for o, step in zip(out, steps) if step["whose"] == todo.ROSTER]
    return ((f'<ol class="steps">{yours}</ol>' if yours else
             "<h3>Nothing needs you</h3><p>Everything here is saved, up to date and settled.</p>")
            + (_fold("roster", f"Keeping the roster: {len(roster)}",
                     "<p>The organisation's list of repositories says something the host or the clock does not. "
                     "Each is settled by a pull request in qm.</p>"
                     f'<ol class="steps">{"".join(roster)}</ol>') if roster else ""))


CONNECT = (
    ("Give this machine an address others can dial. It prints what to run, and runs none of it.",
     "uv run qm orchestrator --listen ADDRESS/PREFIX"),
    ("Name the other machine. It prints the one command to run there.",
     "uv run qm orchestrator --expect NAME"))


def _machines(others: list[dict], here: str) -> str:
    """This machine in a line, the others and what each needs, and how to add one."""
    rows = []
    for one in others:
        name = html.escape(one["name"])
        state, words, how, command = (
            ("up", "connected", "See its work in a window here:", "--window") if one["here"] else
            ("held", "not connected", "This prints the command that connects it, to run there:", "--expect"))
        rows.append(f'<li><div class="line"><span class="name">{name}</span><span class="lead"></span>'
                    f'<span class="state {state}">{words}</span></div><p>{how}</p>'
                    + _run(f"uv run qm orchestrator {command} {one['name']}", "qm") + "</li>")
    add = '<ol class="how">' + "".join(
        f"<li><p>{e}</p>{_run(command, 'qm')}</li>" for e, command in CONNECT) + "</ol>"
    title = "Connect another" if others else "Connect another machine"
    why = "<p>It can then take work from this one, and this page says when it is there.</p>"
    return (f'<p>{here}</p>' + (f'<ul class="toc">{"".join(rows)}</ul>' + _fold("connect", title, why + add)
                                if others else f"<h3>{title}</h3>{why}{add}"))


def _repository(row: dict) -> str:
    e = html.escape
    name = e(row["id"])
    if row["url"]:
        name = f'<a href="{e(row["url"])}">{name}</a>'
    here = row["state"] != manage.ABSENT
    found = concerns(row) if here else []
    chip = (f'<span class="state{" held" if found else " up" if here else ""}">'
            f'{e(", ".join(found) or ("in order" if here else "archived" if row["archived"] else "not cloned"))}'
            f'</span>')
    line = f'<p>{e(row["what"])}</p>' if row["what"] else ""
    if here and row["state"] == manage.CLONED:
        read = ""
        if row["fetched"]:
            when = datetime.fromisoformat(row["fetched"].replace("Z", "+00:00")).astimezone()
            read = f', fetched <time datetime="{e(row["fetched"])}">{when:%Y-%m-%d %H:%M}</time>'
        line += f'<p class="note">on <span class="branch">{e(row["branch"])}</span>{read}</p>'
    why = row.get("why") or row["why_none"]
    links = (f'<a href="{e(row["url"])}/pulls">Pull requests</a>' if row["url"] and here else "")
    return (f'<li><div class="line"><span class="name">{name}</span><span class="lead"></span>'
            f'{chip}</div>{line}'
            + (f'<p class="note">{links}</p>' if links else "")
            + (f'<p class="note">{e(why)}</p>' if why else "") + _controls(row, place="row") + "</li>")


def _clone(row: dict) -> str:
    """The same of one system, on its own page."""
    if row["state"] == manage.ABSENT and not row["acts"]:
        return ""
    here = row["state"] != manage.ABSENT
    said = (", ".join(concerns(row)) or "in order") if here else "not cloned"
    on = f', on <span class="branch">{html.escape(row["branch"])}</span>' if row.get("branch") else ""
    return f"<h4>On this machine</h4><p>{html.escape(said)}{on}</p>" + _controls(row, place="system")


def _repositories(rows: list[dict]) -> tuple[str, str]:
    """The clones here, what needs a person first, and everything else."""
    here = [r for r in rows if r["state"] != manage.ABSENT]
    look, fine = [r for r in here if concerns(r)], [r for r in here if not concerns(r)]
    away = sorted((r for r in rows if r["state"] == manage.ABSENT),
                  key=lambda r: (not r["rostered"], r["archived"], r["id"].lower()))

    def some(rows: list[dict]) -> str:
        return _list([_repository(r) for r in rows]) if rows else ""
    by_name = lambda some: sorted(some, key=lambda r: r["id"].lower())    # noqa: E731
    top = f'<div class="acts top">{_button("*", "fetch", "Fetch every clone", "row")}</div>' if here else ""
    listed, rest = [r for r in away if r["rostered"]], [r for r in away if not r["rostered"]]
    return (top + some(by_name(look))
            + (_fold("in order", f"{len(fine)} in order", some(by_name(fine))) if fine and look
               else some(by_name(fine)))
            or '<p class="note">No repository is cloned beside this one.</p>',
            some(listed) + (_fold("not on the roster", f"{len(rest)} not on the roster", some(rest))
                            if rest else "")
            or '<p class="note">Every repository listed is on this machine.</p>')


def _entry(entry: dict, row: dict | None = None) -> str:
    e = html.escape
    name = e(entry.get("repo") or entry["name"])
    if entry.get("url"):
        name = f'<a href="{e(entry["url"])}">{name}</a>'
    state = entry["state"]
    words = WORDS[state] + (f' on {entry["port"]}' if entry.get("port")
                            and state in (UP, HELD) else "")
    links = "".join(f'<li><a href="{e(link["url"])}">{e(link["what"])}</a></li>'
                    for link in entry.get("links") or [])
    what = e(entry["what"][:1].upper() + entry["what"][1:])
    if entry.get("session"):
        what += f' (started by {e(entry["session"])})'
    look = entry.get("look") if state in (UP, TERMINAL) else ""
    return (f'<li><div class="line"><span class="name">{name}</span>'
            f'<span class="lead"></span><span class="state {state}">{words}</span></div>'
            f'<p>{what}</p>'
            + (f'<p class="note">{systems.code(look)}</p>' if look else "")
            + (f'<p class="note">{e(entry["note"])}</p>' if entry.get("note") else "")
            + (f'<ul class="links">{links}</ul>' if links else "")
            + ("" if row and "start" in row["acts"] else _run(entry.get("start"), entry.get("where")))
            + (_controls(row, ("install", "start", "stop"), "application") if row else "") + "</li>")


def _applications(document: dict, by_name: dict[str, dict]) -> list[str]:
    """Every application's line, what runs first, and the model service after
    qmcp, which asks it."""
    found = []
    for entry in in_order(document["surfaces"]):
        found.append(_entry(entry, by_name.get(entry["repo"])))
        if entry["name"] == "harness" and document.get("model"):
            found.append(modelservice.row(document["model"], document.get("model_job"), _button, _run))
    return found


def _command(entry: dict) -> str:
    waiting = entry["waiting"]
    state = (f'<span class="state">needs {html.escape(" and ".join(waiting))}</span>'
             if waiting else '<span class="state up">ready to run</span>'
             if entry["needs"] else '<span class="state">in a terminal</span>')
    return (f'<li><div class="line"><span class="name">{html.escape(entry["name"])}</span>'
            f'<span class="lead"></span>{state}</div><p>{html.escape(entry["what"])}</p>'
            + _run(entry["command"], "qm") + "</li>")


def in_order(entries: list[dict]) -> list[dict]:
    """What is running first; otherwise in the order they are declared."""
    return sorted(entries, key=lambda e: e["state"] not in (UP, HELD))


def _list(items: list[str], empty: str = "") -> str:
    return (f'<ul class="toc">{"".join(items)}</ul>' if items
            else f'<p class="note">{empty}</p>')


def running(document: dict) -> dict[str, list[dict]]:
    """repository -> each application of its the page lists, and its state."""
    found: dict[str, list[dict]] = {}
    for entry in document["surfaces"]:
        found.setdefault(entry["repo"], []).append(
            {"name": entry["name"], "what": entry["what"], "port": entry["port"],
             "url": entry["url"], "state": entry["state"], "words": WORDS[entry["state"]]})
    return found


def to_do(document: dict, joined: dict) -> list[dict]:
    unknown, rows = [e["port"] for e in document["others"] if e["state"] == HELD], document["repositories"]
    return todo.steps(rows, document["waiting"], unknown, joined["to_settle"],
                      proposed=decisions.still_open(rows), pulls=document.get("pulls"))


# What the page is drawn from until this machine has been read.
UNREAD = {"generated_at": None, "up": 0, "unidentified": 0, "waiting": 0, "machines": [],
          "surfaces": [], "others": [], "commands": [], "shows": [], "stale": 0}


def _reading(what: str) -> str:
    """In place of what is still being read. `splash.js` asks again each second
    while one of these is on the page."""
    return f'<p class="note" data-running>Reading {html.escape(what)}...</p>'


def page(document: dict) -> str:
    """The whole page. Every value read from the machine is escaped. A document
    with no `generated_at`, or whose `repositories` is None, has not been read
    yet: its panels say so, and none of them states a figure."""
    up, unidentified = document["up"], document["unidentified"]
    up += sum(p["up"] for one in document.get("setups") or [] for p in one["parts"])
    read_yet, cloned_yet = document["generated_at"] is not None, document["repositories"] is not None
    stale, rows = document["stale"], document["repositories"] or []
    distro = os.environ.get("WSL_DISTRO_NAME")      # its window stands beside Windows' own
    here, elsewhere = _repositories(rows) if cloned_yet else (_reading("the clones here"),) * 2
    if document.get("rereading"):
        here = _reading("the clones here again; this is what the last reading found") + here
    by_name = {r["name"]: r for r in rows if r["name"]}
    by_id, work = {r["id"]: r for r in rows}, document.get("work")
    joined = systems.read()
    steps = to_do(document, joined) if read_yet and cloned_yet else None
    tally = _tally(welcome.running(document), steps)
    clones = sum(1 for r in rows if r["state"] != manage.ABSENT)
    machine = (f'This one runs {html.escape(platform.system())} {html.escape(platform.release())}, with '
               f'{_many(clones, "clone", "clones")} and {_many(up, "application", "applications")} up.')
    swept = (f'<p class="note">{_many(stale, "server has", "servers have")} ended without saying so. '
             "<code>uv run qm instances prune --yes</code> clears the list.</p>" if stale else "")
    machine = machine if read_yet and cloned_yet else _reading("this machine")
    as_of = _reading("this machine")
    if read_yet:
        taken = datetime.fromisoformat(document["generated_at"].replace("Z", "+00:00"))
        as_of = (f'<p>{tally}</p><p class="checked">as of <time datetime="{html.escape(document["generated_at"])}">'
                 f'{taken.astimezone():%H:%M:%S}</time>'
                 + (", <span data-running>reading again</span>" if document.get("late") else "") + "</p>")
    if steps is not None:
        mine = todo.groups(steps)
        as_of = ("<p>" + ("To do: " + SEP.join([*(_count(g["name"], "todo", f'todo-{g["key"]}') for g in mine[:NAMED]),
                                               *([_count(MORE, "todo")] if mine[NAMED:] else [])])
                          if mine else "Nothing to do") + "</p>" + as_of)
    waits = _reading("the applications here")
    home = welcome.panel(document, joined, _controls, _run, _button, _reading)
    return dock.page(
        # The first argument names the arrangement a browser keeps.
        "dashboard", "Dashboard", as_of,
        grouped([home,
         dock.Panel("todo", "To do", _reading("what there is to do") if steps is None else
                    _todo(steps, {r["id"]: r for r in rows}, {one["id"] for one in joined["systems"]})
                    + (_host(document["pulls"]) if document.get("pulls") else "")),
         dock.Panel("overview", "Pull requests", overview.panel(
             document.get("overview"), {s["id"]: s["family"][0] for s in joined["systems"] if s["family"]},
             [f["name"] for f in joined["families"]]), still=True),
         dock.Panel("progress", "Progress", progress.panel(
             document.get("progress"), progress.Places.from_systems(joined)), still=True),
         dock.Panel("decided", "Decided", readback.panel(
             document.get("decided"), set(todo.things(steps)) if steps else None)),
         dock.Panel("show", "Show", _shows(document.get("shows") or [], document.get("setups") or [])
                    if read_yet else waits),
         dock.Panel("families", "Families", _families(document.get("setups") or [], joined)),
         dock.Panel("monitor", "Monitor", underway.panel(work)),
         *systems.panels(joined, running(document), {
             s["id"]: (_clone(by_id[s["id"]]) if s["id"] in by_id else "") + underway.of_system(work, s["id"])
             for s in joined["systems"]}, (work or {}).get("count")),
         scene.panel(),
         dock.Panel("repositories", "Repositories", here),
         dock.Panel("elsewhere", "Not on this machine", elsewhere),
         dock.Panel("triage", "Triage", TRIAGE, still=True),
         dock.Panel("applications", "Applications", _list(_applications(document, by_name)) if read_yet else waits),
         dock.Panel("machines", "Machines", _machines(document["machines"], machine)),
         dock.Panel("others", "Also running", _list(
             [_entry(e) for e in document["others"]],
             "No other server has declared itself on this machine.") + swept if read_yet else waits),
         dock.Panel("terminal", "Run in a terminal",
                    _list([_command(e) for e in document["commands"]]) if read_yet else waits)]),
        LAYOUT, refresh=REFRESH, styles=("/splash.css", "/space/space.css"),
        script=("/splash.js", "/progress.js", "/triage.js", "/systems.js", "/space/space.js"),
        window=f"QM ({distro})" if distro else "QM",
        lost="This page has stopped hearing from its server, so what it shows may be old. "
             "Start it again with <code>uv run qm dashboard --start splash</code>")


# --- serving it


class Reading(kept.Kept):
    """The last reading, taken again once it is older than `FRESH`."""

    def __init__(self, take=read) -> None:
        super().__init__(take, lambda: FRESH)


def at_once(reading: Reading, estate: manage.Estate, some: setups.Setups | None,
            host: pulls.Pulls | None = None, work: underway.Work | None = None,
            every: overview.Overview | None = None, back: readback.Readback | None = None,
            service: modelservice.Service | None = None, past: progress.Progress | None = None) -> dict:
    """What the page is drawn from now: whatever has been read, and for the rest
    that it is being read. `/status.json` waits for all of it instead."""
    rows = estate.now(wait=0)               # begun first, so the two are read side by side
    document = reading.now(wait=PATIENCE) or UNREAD
    if service and document.get("model"):
        document = {**document, "model": service.latest(document["model"])}
    return {**document, "repositories": rows, "setups": some.now() if some else [],
            "pulls": host.now() if host else None, "work": work.now() if work else None,
            "overview": every.now() if every else None, "welcome": welcome.read(),
            "progress": past.view() if past else None,
            "decided": back.now() if back else None,
            "model_job": service.now() if service else None,
            "late": (reading.age() or 0) > FRESH + PATIENCE,
            "rereading": rows is not None and (estate.age() or 0) > OLD}


def handler(reading: Reading, health: dict, estate: manage.Estate,
            some: setups.Setups | None = None, talks: triage.Triage | None = None,
            host: pulls.Pulls | None = None, work: underway.Work | None = None,
            every: overview.Overview | None = None,
            back: readback.Readback | None = None,
            service: modelservice.Service | None = None,
            past: progress.Progress | None = None) -> type[BaseHTTPRequestHandler]:
    files = {**dock.assets(), **scene.assets(),
             "/splash.css": ("text/css; charset=utf-8", (OWN / "splash.css").read_bytes()),
             "/progress.js": ("text/javascript; charset=utf-8", (OWN / "progress.js").read_bytes()),
             "/splash.js": ("text/javascript; charset=utf-8", (OWN / "splash.js").read_bytes()),
             "/triage.js": ("text/javascript; charset=utf-8", (OWN / "triage.js").read_bytes()),
             "/systems.js": ("text/javascript; charset=utf-8", (OWN / "systems.js").read_bytes())}

    class Splash(BaseHTTPRequestHandler):
        timeout = 20        # a request that never finishes holds no thread
        protocol_version = "HTTP/1.1"       # one connection brings many files

        def to_loopback(self) -> bool:
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            return host in ("127.0.0.1", "localhost")

        def do_POST(self) -> None:                   # noqa: N802
            """One press. `Origin` is written by the browser and no page can
            set it, so one that is not this page's own is another site's."""
            self.close_connection = True
            # Read before any answer: closing on what is unread resets the
            # connection, and the refusal never arrives.
            length = self.headers.get("Content-Length") or ""
            body = self.rfile.read(min(int(length), 16 * LONGEST) if length.isdecimal() else 0)
            if not self.to_loopback():
                return self.answer(421, "text/plain", "this page answers loopback only\n")
            if self.headers.get("Origin") != f'http://{self.headers.get("Host")}':
                return self.answer(403, "text/plain", "only this page may press its buttons\n")
            if self.path == "/triage":
                return self.triage(body)
            if self.path != "/act":
                return self.answer(404, "text/plain", "not here; a press is sent to /act\n")
            try:
                asked = json.loads(body) if len(body) <= LONGEST else None
                repository, act = asked["repository"], asked["act"]
                if not (isinstance(repository, str) and isinstance(act, str)):
                    raise TypeError
            except (ValueError, TypeError, KeyError):
                return self.answer(400, "text/plain", "a press names a repository and an act\n")
            if repository == welcome.KEY:
                status, said = welcome.press(act)
                return self.answer(status, "application/json", json.dumps({"said": said, "ended": True}))
            if service and repository == modelservice.KEY:
                status, said = service.press(act)
                return self.answer(status, "application/json", json.dumps({"said": said}))
            if back and repository.startswith(readback.SETTLE) and act == "settle":
                status, said = back.settle(repository[len(readback.SETTLE):])
                return self.answer(status, "application/json", json.dumps({"said": said, "ended": True}))
            if repository.startswith(DECIDE) and act == "settle":
                status, said = decisions.settle(repository[len(DECIDE):])
                return self.answer(status, "application/json", json.dumps({"said": said, "ended": True}))
            if some and repository.startswith(SETUP):
                status, said = some.press(repository[len(SETUP):], act)
            else:
                status, said = estate.press(repository, act)
            return self.answer(status, "application/json", json.dumps({"said": said}))

        def triage(self, body: bytes) -> None:
            """A press or a message in a talk. What it is about comes from
            this machine's own list; the page names it by key."""
            try:
                asked = json.loads(body) if len(body) <= 4 * triage.LONGEST else None
                key, act, text = asked["key"], asked["act"], asked.get("text") or ""
                if not all(isinstance(x, str) for x in (key, act, text)):
                    raise TypeError
            except (ValueError, TypeError, KeyError, AttributeError):
                return self.answer(400, "text/plain", "a press names what it is about and an act\n")
            if not talks:
                return self.answer(404, "text/plain", "no talk is kept here\n")
            rows = estate.now()
            document = {**reading.now(), "repositories": rows, "pulls": host.now() if host else None}
            item = todo.things(to_do(document, systems.read())).get(key)
            name = item["id"] if item else ""
            row = next((r for r in rows if name and name in (r["id"], r["name"])), None)
            status, said = talks.press(key, act, text, item, row)
            return self.answer(status, "application/json", json.dumps({"said": said}))

        def do_GET(self) -> None:                    # noqa: N802
            if not self.to_loopback():
                return self.answer(421, "text/plain", "this page answers loopback only\n")
            path, _, query = self.path.partition("?")
            if path == "/health":
                return self.answer(200, "application/json", json.dumps(health))
            if path in files:
                return self.send(200, *files[path])
            if path == "/triage.json" and talks:
                return self.answer(200, "application/json", json.dumps(
                    talks.read((parse_qs(query).get("of") or [""])[0])))
            if path == progress.ROUTE and past:
                return self.answer(200, "text/html", past.drawn(parse_qs(query)))
            if path == "/scenes.json":
                return self.answer(200, "application/json", json.dumps({"scenes": scene.listed()}))
            if path == "/scene.json":
                found = scene.read((parse_qs(query).get("of") or [""])[0])
                if isinstance(found, str):
                    return self.answer(404, "application/json", json.dumps({"said": found}))
                return self.answer(200, "application/json", json.dumps(found))
            if path in ("/", "/status.json"):
                try:
                    document = (at_once(reading, estate, some, host, work, every, back, service, past) if path == "/" else
                                {**reading.now(), "repositories": estate.now(),
                                 "setups": some.now() if some else [],
                                 "pulls": host.now(None) if host else None,
                                 "work": work.now(None) if work else None,
                                 "overview": every.now(None) if every else None,
                                 "decided": back.now(None) if back else None,
                                 "progress": past.view(wait=None) if past else None,
                                 "welcome": welcome.read(),
                                 "model_job": service.now() if service else None})
                except Exception as error:           # noqa: BLE001
                    return self.answer(500, "text/plain", f"could not read this machine: {error}\n")
                if path == "/":
                    return self.answer(200, "text/html", page(document))
                return self.answer(200, "application/json", json.dumps(document, indent=2))
            return self.answer(404, "text/plain", "not here; the page is at /\n")

        def answer(self, status: int, kind: str, text: str) -> None:
            self.send(status, f"{kind}; charset=utf-8", text.encode("utf-8"))

        def send(self, status: int, kind: str, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", dock.CSP)
            if self.close_connection:
                self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args) -> None:
            """Quiet: an open page asks every few seconds."""

    return Splash


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows, address reuse lets a second server share a held port.
    allow_reuse_address = sys.platform != "win32"


def start(port: int, session: str = "splash") -> tuple[Server, Path]:
    """The page's server, bound and declared, and the run-file that declares it.
    Whoever asked runs it, closes it and removes the run-file. Raises `OSError`
    where the port cannot be bound."""
    health: dict = {}
    reading, estate = Reading(lambda: read(own_port=server.server_port)), manage.Estate()
    host, work, every = pulls.Pulls(), underway.Work(estate.now), overview.Overview()
    talks = triage.Triage()
    back = readback.Readback(talks)
    past = progress.Progress(places=lambda: progress.Places.from_systems(systems.read()))
    server = Server((HOST, port), handler(reading, health, estate, setups.Setups(), talks, host, work, every, back,
                                         modelservice.Service(), past))
    port, pid = server.server_port, os.getpid()
    declared = instances.declare("qm", pid, port, ["qm", "splash", "--port", str(port)],
                                 session=session, checkout=instances.ROOT)
    health.update({"status": "ok", "pid": pid, "port": port, "started_at":
                   json.loads(declared.read_text(encoding="utf-8"))["started_at"]})
    for one in (reading, estate, host, work, every, back, past.asked):   # begun now, so the first page finds it under way
        one.now(wait=0)
    return server, declared


def serve(port: int, open_it: bool = False) -> int:
    try:
        server, declared = start(port)
    except OSError as error:
        print(f"splash: {port} cannot be bound ({error.strerror}). It may already be "
              f"serving: http://{HOST}:{port}/", file=sys.stderr)
        return 1
    url = f"http://{HOST}:{server.server_port}/"
    print(f"splash: {url} (Ctrl+C stops it)", flush=True)
    if open_it:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        declared.unlink(missing_ok=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="qm splash", description=__doc__.split("\n")[0])
    parser.add_argument("--port", type=int, default=SURFACE.port,
                        help=f"the port to serve on (default {SURFACE.port}, "
                             f"{SURFACE.constant}); 0 takes a free one")
    parser.add_argument("--open", action="store_true", dest="open_it",
                        help="open the page in the default browser")
    parser.add_argument("--json", action="store_true", dest="as_json",
                        help="print what the page says, once, and serve nothing")
    args = parser.parse_args(argv)
    if args.as_json:
        print(json.dumps({**read(), "repositories": manage.Estate().now()}, indent=2))
        return 0
    return serve(args.port, args.open_it)


if __name__ == "__main__":
    sys.exit(main())
