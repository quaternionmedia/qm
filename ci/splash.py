"""One page on this machine that lists every demo, says which are up, and links to each.

    uv run qm splash                 # serve it at http://127.0.0.1:2236/ until Ctrl+C
    uv run qm splash --open          # and open it in the default browser
    uv run qm splash --port 9000     # on another port
    uv run qm splash --json          # what the page says, once, on stdout
    uv run qm dashboard --start splash   # in its own process, with the other surfaces

The page is a table of contents. An entry that is up links into the demo; one
that is not says what starts it. It reads itself again while it is open. Its
window is the standard one, `ci/dock.py`.

**What it reads.** The surfaces `ci/dashboard.py` names; the run-files and
reserved ports `ci/instances.py` collects; the performing family's ports, from
`ci/family-demo.yaml`, as declared and with the dev loop's `--port-offset 100`;
and Loopback's, hearth's own demo. It requests the health path a run-file
declares and, of a listener on a performing port, `GET /family/identity`, which
is how `family/1` has an application say what it is. It requests nothing else.

**What it never does.** It starts and stops nothing, writes nothing but its own
run-file, and offers no button that would. It binds loopback only, and answers
only a request addressed to loopback by name, so a page elsewhere that points
its own name at this machine reads nothing.

**What it cannot see.** Whether a demo is right, only that it answers. A demo on
a port it does not name, unless a run-file declares it. A demo that runs in a
terminal and opens no port: the page gives its command and claims no state.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import dock  # noqa: E402
import instances  # noqa: E402

HOST = instances.HOST
SURFACE = dashboard.BY_NAME["splash"]

# How long one reading is served before the next is taken, and how often an
# open page asks. A reading dials every reserved port, so several open tabs
# share one.
FRESH = 3.0
REFRESH = 10

# The dev loop's second family: `--port-offset 100` in
# docs/usage/develop-a-family-member.md.
OFFSETS = (0, 100)

# hearth's demo/loopback.py: the hub on 18700 and each member ten above the
# last. The path is the page a person opens.
LOOPBACK = {18700: ("ShowRunner, where GO is", "/programmer"),
            18710: ("ShowStopper", "/"), 18720: ("carlos", "/rack"),
            18730: ("joe", "/joe/"), 18740: ("leo", "/")}
# Ports a performing demo answers on that no person opens a page at.
LOOPBACK_BEHIND = (18731, 18732)

UP, HELD, DOWN = "up", "held", "down"
TERMINAL, ABSENT = "terminal", "absent"
WORDS = {UP: "up", HELD: "unidentified", DOWN: "not running",
         TERMINAL: "in a terminal", ABSENT: "not cloned"}

# Demos that run where they are typed. `needs` names the surfaces each asks.
COMMANDS = (
    {"name": "Three acts", "what": "one topology, one thread and the whole estate, "
     "each read by several repositories that must agree",
     "command": "uv run qm demo --side-by-side", "needs": ()},
    {"name": "The running front ends", "what": "the same agreement, asked of the servers "
     "that are up",
     "command": "uv run qm demo --over-http --side-by-side", "needs": ("harness", "web")},
    {"name": "This corpus's site", "what": "every page of the documentation, built here",
     "command": "uv run --extra docs zensical serve", "needs": ()},
)


# --- what the page says


def performing() -> dict[int, tuple[str, str, str]]:
    """port -> (demo, member, path) for every page a performing demo serves,
    and an empty path for a port that is no page."""
    found: dict[int, tuple[str, str, str]] = {}
    document = yaml.safe_load(instances.FAMILY_DEMO.read_text(encoding="utf-8"))
    for offset in OFFSETS:
        demo = "The performing family" + (f", ports +{offset}" if offset else "")
        for member in document["members"]:
            for label, port in (member.get("ports") or {}).items():
                path = ""
                if label == member.get("serves"):
                    path = "/" + str(member.get("url") or "").split("}/", 1)[-1]
                found[int(port) + offset] = (demo, member["name"], path)
        found[int(document["stage"]["port"]) + offset] = (demo, "the stage", "/")
    for port, (member, path) in LOOPBACK.items():
        found[port] = ("Loopback", member, path)
    for port in LOOPBACK_BEHIND:
        found[port] = ("Loopback", "joe", "")
    return found


def surface_entry(surface: dashboard.Surface, live: dict[int, dict],
                  held: set[int]) -> dict:
    """One surface as an entry: its state, where it opens, what starts it."""
    base = f"http://{HOST}:{surface.port}"
    row = live.get(surface.port)
    repo = dashboard.repo_of(surface)
    entry = {"name": surface.name, "repo": surface.repo, "what": surface.role,
             "port": surface.port, "look": surface.look, "url": None, "links": [],
             "start": None, "where": None, "note": ""}
    if surface.detachable or surface.owner_starts:
        if row and row["state"] in ("identified", "answering") and row["repo"] == surface.repo:
            entry["state"] = UP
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
    elif surface.owner_starts:
        entry["start"], entry["where"] = " ".join(surface.command), surface.repo
        entry["note"] = surface.note
    elif dashboard.unprepared(repo):
        entry["note"] = f"a fresh clone runs this once first: {surface.prepare}"
        entry["where"] = surface.repo
    elif surface.detachable:
        entry["start"], entry["where"] = f"uv run qm dashboard --start {surface.name}", "qm"
    else:
        entry["start"] = "uv run " + " ".join(surface.command)
        entry["where"] = surface.repo
    return entry


def performing_entries(answering: set[int], fetch) -> list[dict]:
    """One entry per performing demo. Up is said only where an application on
    one of its ports says what it is; a listener that does not is held."""
    demos: dict[str, dict] = {}
    for port, (demo, member, path) in performing().items():
        entry = demos.setdefault(demo, {"name": demo, "state": DOWN, "links": [],
                                        "url": None, "note": "", "said": 0})
        if port not in answering:
            continue
        entry["state"] = UP if entry["state"] == UP else HELD
        status, body = fetch(f"http://{HOST}:{port}/family/identity")
        if status == 200 and isinstance(body, dict) and (body.get("member") or body.get("hub")):
            entry["state"] = UP
            entry["said"] += 1
        if path:
            entry["links"].append({"url": f"http://{HOST}:{port}{path}", "what": member})
    for name, entry in demos.items():
        entry["url"] = entry["links"][0]["url"] if entry["links"] else None
        if entry["state"] == HELD:
            entry["note"] = "its ports are held, and nothing on them says what it is"
        if name == "Loopback":
            entry["what"] = "one show played across five applications, a cue at a time"
            entry["start"], entry["where"] = "uv run python demo/loopback.py --dev DEV", "hearth"
            if entry["state"] == DOWN:
                entry["note"] = ("DEV is the folder holding ShowRunner, ShowStopper, carlos, "
                                 "joe and leo, each on its family branch")
        else:
            entry["what"] = "every core member up at once, each on its own ports"
            entry["start"] = "uv run qm family-demo" + (
                " --port-offset 100" if "+100" in name else "")
            entry["where"] = "qm"
        if entry["state"] != DOWN:
            entry["start"] = entry["where"] = None
        del entry["said"]
    # The offset family is the dev loop's; it is an entry only while it runs.
    return [e for n, e in demos.items() if e["state"] != DOWN or "+" not in n]


def read(collected: dict | None = None, fetch=instances.fetch,
         own_port: int = SURFACE.port) -> dict:
    """What is on this machine now, as the page and `--json` both give it."""
    named = performing()
    if collected is None:
        reserved = instances.reserved_ports()
        for port, (demo, member, _) in named.items():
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
    placed = {s.port for s in dashboard.SURFACES} | set(named) | {own_port}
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
    shows = performing_entries(answering, fetch)
    counted = [e["state"] for e in [*surfaces, *shows, *others]]
    return {
        "schema": 1, "generated_at": collected["generated_at"],
        "scope": "this machine, at generated_at; never committed",
        "up": counted.count(UP), "unidentified": counted.count(HELD),
        "surfaces": surfaces, "shows": shows, "others": others, "commands": commands,
        "stale": sum(1 for r in collected["instances"] if r["state"] == "stale"),
    }


# --- the page

# How the panels start: the applications beside the shows, with what is run by
# hand under them. `ci/dock.py` draws it, and a browser keeps its own changes.
LAYOUT = dock.row(dock.stack("applications", size="56%"),
                  dock.column(dock.stack("shows", "others", size="48%"),
                              dock.stack("terminal")))
OWN_STYLES = Path(__file__).resolve().parent / "assets" / "splash.css"


def _run(command: str | None, where: str | None) -> str:
    if not command:
        return ""
    return (f'<p class="run"><code>{html.escape(command)}</code> '
            f'<span class="where">in {html.escape(where or "qm")}</span></p>')


def _entry(entry: dict) -> str:
    e = html.escape
    name = e(entry.get("repo") or entry["name"])
    if entry.get("url"):
        name = f'<a href="{e(entry["url"])}">{name}</a>'
    state = entry["state"]
    words = WORDS[state] + (f' on {entry["port"]}' if entry.get("port")
                            and state in (UP, HELD) else "")
    links = "".join(f'<li><a href="{e(link["url"])}">{e(link["what"])}</a></li>'
                    for link in entry.get("links") or [])
    what = e(entry["what"])
    if entry.get("session"):
        what += f' (started by {e(entry["session"])})'
    look = entry.get("look") if state in (UP, TERMINAL) else ""
    return (f'<li><div class="line"><span class="name">{name}</span>'
            f'<span class="lead"></span><span class="state {state}">{words}</span></div>'
            f'<p>{what}</p>'
            + (f'<p class="note">{e(look)}</p>' if look else "")
            + (f'<p class="note">{e(entry["note"])}</p>' if entry.get("note") else "")
            + (f'<ul class="links">{links}</ul>' if links else "")
            + _run(entry.get("start"), entry.get("where")) + "</li>")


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


def page(document: dict) -> str:
    """The whole page. Every value read from the machine is escaped."""
    up, unidentified = document["up"], document["unidentified"]
    tally = ("Nothing is running." if not up and not unidentified else
             f"{up} running" + (f", {unidentified} unidentified" if unidentified else ""))
    taken = datetime.fromisoformat(document["generated_at"].replace("Z", "+00:00"))
    stale = document["stale"]
    swept = (f'<p class="note">{stale} run-file{"s" if stale != 1 else ""} outlived '
             f'the server that wrote {"them" if stale != 1 else "it"}. '
             f'<code>uv run qm instances prune</code> lists them.</p>' if stale else "")
    return dock.page(
        "splash", "Demos",
        f'<p>{tally}</p><p class="checked">as of <time datetime='
        f'"{html.escape(document["generated_at"])}">{taken.astimezone():%H:%M:%S}</time></p>',
        [dock.Panel("applications", "Applications",
                    _list([_entry(e) for e in in_order(document["surfaces"])])),
         dock.Panel("shows", "Shows", _list([_entry(e) for e in in_order(document["shows"])])),
         dock.Panel("others", "Also running", _list(
             [_entry(e) for e in document["others"]],
             "No other server has declared itself on this machine.") + swept),
         dock.Panel("terminal", "Run in a terminal",
                    _list([_command(e) for e in document["commands"]]))],
        LAYOUT, refresh=REFRESH, styles="/splash.css",
        lost="This page has stopped hearing from its server, so what it shows may be old. "
             "Start it again with <code>uv run qm dashboard --start splash</code>")


# --- serving it


class Reading:
    """The last reading, taken again once it is older than `FRESH`."""

    def __init__(self, take=read) -> None:
        self.take, self.lock = take, threading.Lock()
        self.at, self.document = 0.0, None

    def now(self) -> dict:
        with self.lock:
            if self.document is None or time.monotonic() - self.at > FRESH:
                self.document = self.take()
                self.at = time.monotonic()
            return self.document


def handler(reading: Reading, health: dict) -> type[BaseHTTPRequestHandler]:
    files = {**dock.assets(), "/splash.css": ("text/css; charset=utf-8", OWN_STYLES.read_bytes())}

    class Splash(BaseHTTPRequestHandler):
        def do_GET(self) -> None:                    # noqa: N802
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host not in ("127.0.0.1", "localhost"):
                return self.answer(421, "text/plain", "this page answers loopback only\n")
            path = self.path.split("?", 1)[0]
            if path == "/health":
                return self.answer(200, "application/json", json.dumps(health))
            if path in files:
                return self.send(200, *files[path])
            if path in ("/", "/status.json"):
                try:
                    document = reading.now()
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
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args) -> None:
            """Quiet: an open page asks every few seconds."""

    return Splash


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows, address reuse lets a second server share a held port.
    allow_reuse_address = sys.platform != "win32"


def serve(port: int, open_it: bool = False) -> int:
    health: dict = {}
    try:
        server = Server((HOST, port), handler(
            Reading(lambda: read(own_port=server.server_port)), health))
    except OSError as error:
        print(f"splash: {port} cannot be bound ({error.strerror}). It may already be "
              f"serving: http://{HOST}:{port}/", file=sys.stderr)
        return 1
    port, pid = server.server_port, os.getpid()
    declared = instances.declare("qm", pid, port, ["qm", "splash", "--port", str(port)],
                                 session="splash", checkout=instances.ROOT)
    health.update({"status": "ok", "pid": pid, "port": port, "started_at":
                   json.loads(declared.read_text(encoding="utf-8"))["started_at"]})
    url = f"http://{HOST}:{port}/"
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
        print(json.dumps(read(), indent=2))
        return 0
    return serve(args.port, args.open_it)


if __name__ == "__main__":
    sys.exit(main())
