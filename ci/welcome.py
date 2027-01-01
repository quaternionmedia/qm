"""The dashboard's Home panel: a way round on a first run, and what is yours after it.

Until a person presses that they have looked round, the panel says what
Quaternion Media makes, opens each family, lists what runs on this machine now,
and gives three first steps. After that press it says what is theirs: the
reviews asked of them, the pull requests they opened, the work only this
computer holds. Both are drawn from what `ci/splash.py` has already read, and
every figure is counted as the page is drawn.

`welcome.json`, beside what the dashboard keeps, holds the one fact this adds:
when the press was made. It names nothing, and no tracked file is written.

The header's names lead here: `running` lists exactly what it names, and
says of each unidentified one what that means and what names it.

What this cannot do: know that a step was taken, or say what changed since a
person last looked. It keeps one date and compares nothing.
"""

from __future__ import annotations

import html
import json
import sys
import threading
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import dock  # noqa: E402
import systems  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEPT = dashboard.STATE.parent / "welcome.json"
PANEL, KEY = "home", "welcome"
TOURED, TOUR = "toured", "tour"
_LOCK = threading.Lock()

# The words of the site's front page, `docs/index.md`, which a test holds these to.
HEADLINE = "Software for a show."
MAKES = ("The video made before a performance and after it, the sound played during it, "
         "the room it runs in, and what a player reads while playing.")
EACH = "Each is a repository of its own, built in the open."

FIRST_FAMILY = "performing"
OPEN_ISSUES = "is:issue is:open"
MODEL_PORT = 11434      # where qmcp's `localmodel.ENDPOINT` expects a model service


# --- what is kept


def read(path: Path | None = None) -> dict:
    """When a person said they had looked round, or None."""
    try:
        said = json.loads((path or KEPT).read_text(encoding="utf-8"))
        return {TOURED: str(said[TOURED]) if said.get(TOURED) else None}
    except (OSError, ValueError, TypeError, AttributeError):
        return {TOURED: None}


def press(act: str, path: Path | None = None, now: datetime | None = None) -> tuple[int, str]:
    """`toured` ends the first run and `tour` begins it again: a status and a sentence."""
    if act not in (TOURED, TOUR):
        return 400, "that is not a press this panel has"
    path = path or KEPT
    stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    with _LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({TOURED: stamp if act == TOURED else None}), encoding="utf-8")
    return 200, ("Home now shows what is yours." if act == TOURED else "Home shows the way round again.")


def first(kept: dict | None) -> bool:
    """Whether this is still a first run."""
    return not (kept or {}).get(TOURED)


# --- what it says, as data


def site() -> str:
    """Where this corpus's site is published, as its own configuration says."""
    try:
        with (ROOT / "zensical.toml").open("rb") as file:
            return str(tomllib.load(file)["project"]["site_url"])
    except (OSError, ValueError, KeyError):
        return ""


def doors(joined: dict, rows: list[dict]) -> list[dict]:
    """Each family that stands in no other: what it drives, how many
    repositories claim it or a family within it, and how many are cloned here."""
    here = {r["id"] for r in rows if r.get("path")} | {r["name"] for r in rows if r.get("path")}
    found = []
    for family in joined["families"]:
        if family["within"]:
            continue
        names = {family["name"]} | {f["name"] for f in joined["families"] if f["within"] == family["name"]}
        members = [s["id"] for s in joined["systems"] if names & set(s["family"])]
        head, _, rest = family["drives"].partition(" \u2014 ")
        found.append({"name": family["name"], "drives": head, "more": rest,
                      "members": len(members), "here": sum(1 for m in members if m in here)})
    return found


def running(document: dict) -> list[dict]:
    """Everything the header names as running, and each unidentified port, once."""
    found = [{"name": e["repo"], "what": e["what"], "url": e["url"], "port": e["port"],
              "known": e["state"] == "up"} for e in document["surfaces"] if e["state"] in ("up", "held")]
    # What a run-file declares says how it was recognised, which is not what it is.
    found += [{"name": e["name"], "url": e["url"], "port": e["port"], "known": e["state"] == "up",
               "what": f'started by {e["session"]}' if e.get("session") else "a server that declared itself"}
              for e in document["others"] if e["state"] in ("up", "held")]
    found += [{"name": p["name"], "what": f'part of {one["name"]}', "url": p["url"], "port": None, "known": True}
              for one in document.get("setups") or [] for p in one["parts"] if p["up"]]
    return found


def to_see(document: dict, rows: dict[str, dict]) -> dict | None:
    """The one application to open first: a show that is up, then an
    application that is up, then one a press here starts, installs or clones.
    One that says what to look for comes before one that does not."""
    for one in document.get("setups") or []:
        if one["state"] == "up" and one["links"]:
            return {"name": one["name"], "what": one["what"], "look": one["next"], "links": one["links"]}
    entries = sorted(document["surfaces"], key=lambda e: not e["look"])
    for entry in entries:
        if entry["state"] == "up" and entry["url"]:
            return {"name": entry["repo"], "what": entry["what"], "look": entry["look"],
                    "links": [{"what": f'Open {entry["repo"]}', "url": entry["url"]}]}
    for act in ("start", "install", "clone"):
        for entry in entries:
            row = rows.get(entry["repo"])
            if row and act in row["acts"]:
                return {"name": entry["repo"], "what": entry["what"], "look": "", "links": [],
                        "row": row, "act": act}
    return None


def needs(document: dict, rows: dict[str, dict]) -> list[dict]:
    """What Triage's agent needs that is not here yet, in the order to get it:
    qmcp running, then a model service on this computer. Empty once both are."""
    harness = next((e for e in document["surfaces"] if e["name"] == "harness"), None)
    if not harness:
        return []
    up, model = harness["state"] == "up", bool(document.get("model"))
    if up and model:
        return []
    row = rows.get(harness["repo"])
    return [
        {"what": "qmcp", "met": up, "row": None if up else row,
         "state": "running" if up else "not running" if row and row.get("path") else "not cloned",
         "said": "It is running." if up else
                 "Triage sends what it is asked to qmcp, which keeps the talk."
                 + ("" if row and row["acts"] else f' {harness.get("note") or ""}'.rstrip()),
         "command": None if up or (row and row["acts"]) else harness.get("start"),
         "where": harness.get("where")},
        {"what": "A model on this computer", "met": model, "row": None,
         "state": "a service answers" if model else "no service answers",
         "said": (f"Something answers on {MODEL_PORT}, where a model service does. "
                  "This says whether it holds the model:") if model else
                 (f"Nothing answers on {MODEL_PORT}, where a model service does. "
                  "This prints the commands that install one, and runs none:"),
         "command": f"uv run qmcp localmodel {'check' if model else 'plan'}", "where": "qmcp"},
    ]


def yours(document: dict) -> dict:
    """What is this person's: who the host says they are, and each count.
    `asked` is whether this page asks the host at all."""
    asked, rows = document.get("pulls") is not None, document.get("repositories") or []
    pulls = document.get("pulls") or {}
    return {"login": pulls.get("login") or "", "read": bool(pulls.get("as_of")), "why": pulls.get("why") or "",
            "asked": asked,
            "reviews": sum(len(r["links"]) for r in pulls.get("reviews") or []),
            "own": pulls.get("own") or 0,
            "unsaved": sum(1 for r in rows if r.get("only_here") or r.get("dirty")),
            "clones": sum(1 for r in rows if r.get("path"))}


# --- the panel


def _show(words: str, panel: str, at: str = "", hold: str = "") -> str:
    """A press that brings a panel forward, and a place in it where one is named."""
    e = html.escape
    return (f'<button type="button" class="go" data-show="{e(panel)}"'
            + (f' data-at="{e(at)}"' if at else "")
            + f' data-hold="show {e(hold or panel + " " + at)}">{e(words)}</button>')


def _host(org: str, search: str) -> str:
    return f"https://github.com/search?q={quote(f'org:{org} {search}')}&type=issues"


def _doors(some: list[dict]) -> str:
    e = html.escape
    return '<ul class="doors">' + "".join(
        f'<li data-family="{e(one["name"])}">{_show(one["name"], "families", "family-" + one["name"], "door " + one["name"])}'
        f'<p>{e(one["drives"][:1].upper() + one["drives"][1:])}</p>'
        f'<p class="note">{one["members"]} {"repository" if one["members"] == 1 else "repositories"}'
        f', {one["here"]} on this machine</p></li>' for one in some) + "</ul>"


def _running(some: list[dict], run) -> str:
    """What runs here now. Its headings are where the header's names lead."""
    e = html.escape
    known, unknown = [o for o in some if o["known"]], [o for o in some if not o["known"]]

    def line(one: dict) -> str:
        name = f'<a href="{e(one["url"])}">{e(one["name"])}</a>' if one["url"] else e(one["name"])
        port = f' on {one["port"]}' if one["port"] else ""
        return f'<li><span class="name">{name}</span><span class="note">{e(one["what"])}{port}</span></li>'
    out = ['<h3 id="home-running" tabindex="-1">Running on this machine</h3>']
    out.append(f'<ul class="brief">{"".join(line(o) for o in known)}</ul>' if known else
               '<p class="note">Nothing is running. Applications starts one.</p>')
    if unknown:
        out.append('<h4 id="home-unidentified" tabindex="-1">Unidentified</h4>'
                   "<p>Something answers on a port an application here is given, and nothing says what it is. "
                   "This names the program:</p>"
                   + "".join(run(f'uv run qm instances --port {o["port"]}', "qm") for o in unknown)
                   + f'<ul class="brief">{"".join(line(o) for o in unknown)}</ul>')
    return "".join(out)


def _steps(document: dict, rows: dict[str, dict], joined: dict, controls, run) -> str:
    """Three first steps, each with its press, its link or its command."""
    e, mine, address = html.escape, yours(document), site()
    see = to_see(document, rows)
    if not see:
        one = "<p>No application is on this machine yet. Not on this machine lists what can be cloned.</p>"
    else:
        links = "".join(f'<a href="{e(x["url"])}">{e(x["what"])}</a>' for x in see["links"])
        one = (f'<p><span class="name">{e(see["name"])}</span> {e(see["what"])}</p>'
               + (f'<p class="links">{links}</p>' if links else "")
               + (f'<p class="note">{systems.code(see["look"])}</p>' if see["look"] else "")
               + (controls(see["row"], (see["act"],), PANEL) if see.get("row") else ""))
    family = next((f for f in joined["families"] if f["name"] == FIRST_FAMILY), None)
    two = ((f'<p>{e(FIRST_FAMILY)} drives {e(family["drives"])}.</p>' if family else "")
           + '<p class="links">'
           + (f'<a href="{e(address)}families/{e(FIRST_FAMILY)}/">Its page on the site</a>' if address else "")
           + _show("Its repositories here", "families", "family-" + FIRST_FAMILY, "step family") + "</p>")
    issues = f'<a href="{e(_host(joined["org"], OPEN_ISSUES))}">Open issues to take one from</a>'
    if mine["read"]:
        waits = (_show(f'{mine["reviews"]} wait for your review', "todo", hold="step reviews") if mine["reviews"] else "")
        opened = (f'<a href="{e(_host(joined["org"], "is:pr is:open author:@me"))}">'
                  f'{mine["own"]} you opened</a>' if mine["own"] else "")
        three = (f'<p class="links">{waits}{opened}{issues}</p>' if waits or opened else
                 f'<p>Nothing waits for {e(mine["login"])} yet.</p><p class="links">{issues}</p>')
    elif mine["why"]:
        three = ("<p>This computer is not signed in to GitHub, so what waits for you is not listed.</p>"
                 + run("gh auth login", "a terminal") + f'<p class="links">{issues}</p>')
    elif mine["asked"]:
        three = '<p class="note" data-running>Reading the pull requests on GitHub...</p>'
    else:
        three = f'<p class="links">{issues}</p>'
    return ('<h3>Your first hour</h3><ol class="first">'
            f"<li><h4>See one application work</h4>{one}</li>"
            f"<li><h4>Read one family</h4>{two}</li>"
            f"<li><h4>Find a pull request that is yours, or take a first one</h4>{three}</li></ol>")


def _needs(some: list[dict], controls, run) -> str:
    """Triage's set-up path, while something on it is missing. `splash.js`
    shows the same in the Triage panel."""
    if not some:
        return ""
    e = html.escape
    return ('<div data-triage-needs><h3>Set up Triage</h3>'
            "<p>Triage asks an agent on this computer about a To do entry. Note needs none of this.</p>"
            '<ol class="how">' + "".join(
                f'<li><p><span class="name">{e(one["what"])}</span> '
                f'<span class="state {"up" if one["met"] else ""}">{e(one["state"])}</span></p>'
                f'<p>{e(one["said"])}</p>'
                + (controls(one["row"], ("clone", "install", "start"), "needs") if one["row"] else "")
                + (run(one["command"], one["where"]) if one["command"] else "") + "</li>"
                for one in some) + "</ol></div>")


def _yours(mine: dict, org: str, run) -> str:
    e = html.escape
    figures = [("wait for your review", mine["reviews"]), ("open, that you opened", mine["own"])] if mine["read"] else []
    figures += [("with work only this computer holds", mine["unsaved"]), ("cloned here", mine["clones"])]
    who = (f'<p class="note">GitHub knows this computer as {e(mine["login"])}.</p>' if mine["read"] else
           "<p>This computer is not signed in to GitHub, so pull requests are not counted.</p>"
           + run("gh auth login", "a terminal") if mine["why"] else
           '<p class="note" data-running>Reading the pull requests on GitHub...</p>' if mine["asked"] else "")
    links = ('<p class="links">' + _show("To do", "todo", hold="yours todo")
             + (f'<a href="{e(_host(org, "is:pr is:open author:@me"))}">Yours on GitHub</a>' if mine["read"] else "")
             + _show("Every pull request", "overview", hold="yours overview") + "</p>")
    return ('<h3>Yours</h3><dl class="sum">'
            + "".join(f"<div><dt>{e(words)}</dt><dd>{n}</dd></div>" for words, n in figures)
            + "</dl>" + who + links)


def panel(document: dict, joined: dict, controls, run, button, reading) -> dock.Panel:
    """The Home panel. `controls`, `run`, `button` and `reading` are the page's
    own ways of drawing a repository's presses, a command, one press and a wait."""
    kept, rows = document.get("welcome"), document.get("repositories")
    read_yet = document.get("generated_at") is not None and rows is not None
    by_name = {**{r["id"]: r for r in rows or []}, **{r["name"]: r for r in rows or [] if r.get("name")}}
    some = doors(joined, rows or [])
    now = (_running(running(document), run) if read_yet else
           '<h3 id="home-running" tabindex="-1">Running on this machine</h3>' + reading("this machine"))
    wants = _needs(needs(document, by_name), controls, run) if read_yet else ""
    if first(kept):
        body = (f'<div data-first-run><p class="eyebrow">Welcome to Quaternion Media</p>'
                f'<h3 class="hero">{html.escape(HEADLINE)}</h3>'
                f"<p>{html.escape(MAKES)} {html.escape(EACH)} A family is a group of repositories that work together to accomplish a job.</p></div>"
                + _doors(some)
                + (_steps(document, by_name, joined, controls, run) if read_yet else "")
                + now + wants
                + "<h3>When you have looked round</h3>"
                  "<p>Home then shows what is yours: reviews asked of you, what you opened, work only this computer holds.</p>"
                + f'<div class="acts">{button(KEY, TOURED, place=PANEL, name="Home")}</div>')
    else:
        body = ((_yours(yours(document), joined["org"], run) if read_yet else "<h3>Yours</h3>" + reading("what is yours"))
                + now + wants + "<h3>Families</h3>" + _doors(some)
                + f'<div class="acts">{button(KEY, TOUR, place=PANEL, name="Home")}</div>')
    return dock.Panel(PANEL, "Home", body)
