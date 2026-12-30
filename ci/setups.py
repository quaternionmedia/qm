"""The ways to bring a family up on this machine, and what each is doing now.

The dashboard's Family panel. Each setup is a command that exists without it:
hearth's `demo/loopback.py`, and `uv run qm family-demo` in the forms
`docs/usage/develop-a-family-member.md` gives. This starts one, reads what it
prints and what its applications answer, and stops it.

**What it does only when pressed.** Start, stop, restart one member, ask hearth
whether the hub keeps the contract, open a finished run's report. It fires no
cue: GO is pressed on the hub's own page, by a person.

**What it needs.** A folder beside the clones holding a checkout of each core
member on its family branch, as that page says to make: `<work>/dev`. Where that
folder holds this repository too, its `family-demo` is the one run. A setup
that lacks one, or whose ports are held, is not offered and says why.

**What it cannot see.** Whether a show looks right. An application is up here
once it answers with its own name; what a person sees on it is theirs to judge.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import documents  # noqa: E402
import instances  # noqa: E402
import manage  # noqa: E402

HOST = instances.HOST
KEPT = dashboard.STATE.parent / "setups.json"
MEMBERS = ("ShowRunner", "ShowStopper", "carlos", "joe", "leo")
PLAN = Path("ci") / "family-demo.yaml"
OFFSET = 100        # beside an integration family: docs/usage/develop-a-family-member.md
COLOUR = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HELD_UP = "holding every member up"     # what `qm family-demo` prints once it is a person's
LINES = 12          # of what a setup prints, on the page

# hearth's demo/loopback.py: the hub on 18700 and each member ten above the
# last. (member, its port, the page a person opens, the port it answers on)
LOOPBACK = (("ShowRunner", 18700, "/programmer", 18700), ("ShowStopper", 18710, "/", 18710),
            ("carlos", 18720, "/rack", 18720), ("joe", 18730, "/joe/", 18731),
            ("leo", 18740, "/", 18740))


def beside(root: Path | None = None) -> tuple[Path | None, list[str]]:
    """The folder of checkouts, and which members the best one there lacks."""
    root = root or manage.BESIDE
    best: tuple[Path | None, list[str]] = (None, list(MEMBERS))
    for found in [*([root] if root.name == "dev" else []), *sorted(root.glob("*/dev"))]:
        lacks = [m for m in MEMBERS if not (found / m / ".git").exists()]
        if len(lacks) < len(best[1]):
            best = found, lacks
    return best


def corpus(dev: Path | None) -> Path:
    """The checkout of this repository that goes with the members': one kept
    among them, whose checks are written for their branches, or this one."""
    among = dev / "qm" if dev else None
    return among if among and (among / PLAN).is_file() else manage.HERE


def plan_parts(where: Path) -> list[tuple[str, int, str, int]]:
    """The same of the family as `ci/family-demo.yaml` places it, moved by OFFSET."""
    plan = documents.load(where / PLAN)
    found = []
    for member in plan["members"]:
        if member["name"] in MEMBERS and member.get("serves"):
            port = member["ports"][member["serves"]] + OFFSET
            found.append((member["name"], port,
                          "/" + str(member.get("url") or "").split("}/", 1)[-1], port))
    return found


def stage_port(where: Path) -> int:
    return documents.load(where / PLAN)["stage"]["port"] + OFFSET


def catalogue(dev: Path | None) -> list[dict]:
    """Every setup. `ends` is said of one that finishes by itself, with a report."""
    work = dev.parent if dev else Path("WORK")
    hearth = manage.BESIDE / "hearth"
    demo = ["qm", "family-demo"]
    sources = [part for m in MEMBERS for part in ("--src", f"{m}={(dev or Path('DEV')) / m}")]
    gate = ["--work", str(work / "g"), "--port-offset", str(OFFSET)]
    where = corpus(dev)
    parts, stage = plan_parts(where), stage_port(where)
    return [
        {"id": "loopback", "name": "Play Loopback", "ends": False, "where": hearth,
         "what": "One show on all five applications. Each cue shows one thing hearth does.",
         "next": "Press GO on the hub's page, and read the cue's note for what to look for.",
         "links": (("GO", 18700, "/programmer"), ("The script", 18700, "/script")),
         "hub": 18700, "stage": None, "parts": LOOPBACK, "extra": (18732,),
         "command": ["python", "demo/loopback.py", "--dev", str(dev or "DEV"),
                     "--work", str(work / "loopback")]},
        {"id": "family", "name": "Work on the family", "ends": False, "where": where,
         "what": "All five applications on one page, from your checkouts. A saved change shows by itself.",
         "next": "Open the family's own dashboard: its GO plays the show, and each application is on it.",
         "links": (("The family's dashboard", stage, "/"),),
         "hub": next((p[1] for p in parts if p[0] == "ShowRunner"), None), "stage": stage,
         "parts": parts, "extra": (stage,),
         "command": [*demo, "--dev", str(dev or "DEV"), "--work", str(work),
                     "--port-offset", str(OFFSET)]},
        {"id": "check", "name": "Check each application", "ends": True, "where": where,
         "what": "Starts each one alone and then all together, and runs its own check.",
         "next": "", "links": (), "hub": None, "stage": None, "parts": parts, "extra": (stage,),
         "command": [*demo, *sources, *gate]},
        {"id": "check-show", "name": "Check the show", "ends": True, "where": where,
         "what": "Plays a show through the hub, and checks what each application did on each cue.",
         "next": "", "links": (), "hub": None, "stage": None, "parts": parts, "extra": (stage,),
         "command": [*demo, "--stage", *sources, *gate]},
    ]


def _ports(setup: dict) -> set[int]:
    return {n for part in setup["parts"] for n in (part[1], part[3])} | set(setup["extra"])


def ports() -> set[int]:
    """Every port a setup uses, up or not."""
    return {port for one in catalogue(None) for port in _ports(one)}


def _load() -> dict[str, dict]:
    try:
        said = json.loads(KEPT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return said if isinstance(said, dict) else {}


def alive(record: dict | None) -> bool:
    """Whether the process a record names is still the one that was started."""
    return bool(record and record.get("pid") and record.get("ended") is None
                and instances.alive(record["pid"])
                and instances.created(record["pid"]) == record.get("created"))


def printed(record: dict | None, lines: int = LINES) -> list[str]:
    """The last lines a setup printed."""
    try:
        with open(record["log"], "rb") as handle:            # type: ignore[index]
            handle.seek(0, os.SEEK_END)
            handle.seek(max(0, handle.tell() - 16384))
            text = handle.read().decode("utf-8", errors="replace")
    except (OSError, TypeError, KeyError):
        return []
    return [line.rstrip()[:300] for line in COLOUR.sub("", text).splitlines() if line.strip()][-lines:]


def verdict(record: dict) -> tuple[str, str, str | None]:
    """(state, words, report) of a setup that ends by itself, once it has."""
    said = "\n".join(printed(record, 400))
    overall = re.search(r"(?m)^overall (\w+)", said)
    page = re.search(r"(?m)^page +file://(\S+)", said)
    report = page and page[1].replace("%20", " ")
    if report and re.match(r"/[A-Za-z]:", report):
        report = report[1:]
    if record.get("stopped"):
        return "ended", "stopped", None
    if overall:
        return {"pass": ("passed", "passed", report), "fail": ("failed", "failed", report)}.get(
            overall[1], ("failed", "could not say", report))
    return "failed", "ended early", report


def deliveries(hub: int, fetch) -> dict[str, str]:
    """What became of the last cue sent to each member, as the hub tells it."""
    _, body = fetch(f"http://{HOST}:{hub}/family/")
    found = {}
    for row in (body.get("last") or [] if isinstance(body, dict) else []):
        cue = (row.get("cue") or {}).get("number")
        how = (row["error"] if row.get("error") else "waiting" if not row.get("done")
               else f'done in {row["ms"]:.0f} ms' if row.get("ms") is not None else "done")
        found[str(row.get("member", "")).lower()] = f"cue {cue}: {how}"
    return found


class Setups:
    """Every setup as it is now, and what has been pressed."""

    def __init__(self, dev=beside, start=subprocess.Popen, listening=None, fetch=instances.fetch) -> None:
        self.dev, self.popen, self.fetch = dev, start, fetch
        self.listening = listening or instances.listening
        self.lock = threading.RLock()
        self.jobs: dict[str, dict] = {}
        self.workers = ThreadPoolExecutor(2, thread_name_prefix="setup")

    def now(self) -> list[dict]:
        dev, lacks = self.dev()
        known, rows = _load(), []
        setups = catalogue(dev)
        wanted = ports()
        with ThreadPoolExecutor(32) as readers:
            held = {p for p, up in zip(wanted, readers.map(self.listening, wanted)) if up}
        active = {one["id"] for one in setups if alive(known.get(one["id"]))}
        for one in setups:
            rows.append(self._row(one, known.get(one["id"]), one["id"] in active, held, lacks,
                                  [o for o in setups if o["id"] in active and o is not one]))
        return rows

    def _row(self, one: dict, record: dict | None, running: bool, held: set[int],
             lacks: list[str], others: list[dict]) -> dict:
        mine = _ports(one) & held
        rival = next((o for o in others if _ports(o) & _ports(one)), None)
        by_hand = bool(mine) and not running and rival is None
        told = deliveries(one["hub"], self.fetch) if one["hub"] in held and not rival else {}
        parts = []
        for name, port, path, answers in one["parts"]:
            up = answers in held and port in held and not rival
            parts.append({"name": name, "up": up, "url": f"http://{HOST}:{port}{path}" if up else None,
                          "last": told.get(name.lower(), "")})
        ready = all(p["up"] for p in parts) and all(p in held for _, p, _ in one["links"])
        if ready and one["stage"]:          # its own dashboard listens before it can be used
            ready = self.fetch(f"http://{HOST}:{one['stage']}/healthz")[0] == 200
        # It plays the show through once by itself first, and restarts nobody until it has.
        trying = (ready and bool(one["stage"]) and running
                  and not any(line.startswith(HELD_UP) for line in printed(record, 400)))
        ready = ready and not trying
        state, words, report, acts, why = "down", "not running", None, [], ""
        if running and one["ends"]:
            state, words, acts = "starting", "checking", ["stop"]
        elif running or by_hand:
            state = "up" if ready else "starting"
            words = "up" if ready else "playing the show once" if trying else f'{sum(p["up"] for p in parts)} of {len(parts)} up'
            acts = ["stop"] if running else []
            why = "" if running else "It was started somewhere else, so it is stopped there."
            if by_hand and (one["ends"] or not told and not ready):
                state, words, why = "held", "ports in use", (
                    f'Something else holds {", ".join(map(str, sorted(mine)))}. '
                    "`uv run qm instances` names it.")
        else:
            if record and one["ends"]:
                state, words, report = verdict(record)
            elif record and not record.get("stopped"):
                state, words = "failed", "ended by itself"
            if lacks:
                why = (f'It needs a checkout of {", ".join(lacks)}. '
                       "`docs/usage/develop-a-family-member.md` says how to make them.")
            elif not one["where"].is_dir():
                why = f'It needs `{one["where"].name}`, which is not cloned here.'
            elif dashboard.unprepared(one["where"]):
                why = f'Run `uv sync` once in `{one["where"].name}` first.'
            elif rival:
                why = f'It uses the same ports as "{rival["name"]}". Stop that first.'
            else:
                acts = ["start"]
        if state == "up" and one["hub"] and not dashboard.unprepared(manage.BESIDE / "hearth"):
            acts.append("check")
        if report:
            acts.append("report")
        job = self.jobs.get(one["id"])
        if job and job["state"] == "done" and job["act"] == "start" and state != "starting":
            job = None                      # the row says it: up, or stopped
        if job and job["state"] == "running":
            acts = []
        return {"id": one["id"], "name": one["name"], "what": one["what"], "state": state,
                "words": words, "why": why, "acts": acts, "report": report,
                "next": one["next"] if state == "up" else "",
                "links": [{"what": w, "url": f"http://{HOST}:{p}{path}"}
                          for w, p, path in one["links"]] if state == "up" else [],
                "parts": parts if state in ("up", "starting") and not one["ends"] else [],
                "restart": bool(one["stage"]) and state == "up" and not (job and job["state"] == "running"),
                "printed": printed(record) if record and state != "up" and not by_hand else [],
                "job": {k: job[k] for k in ("act", "of", "state", "said")} if job else None}

    def press(self, name: str, act: str) -> tuple[int, str]:
        """An HTTP status and a sentence. `name` is a setup, or a setup and one
        of its members; the request supplies no command and no path."""
        setup, _, member = name.partition("/")
        with self.lock:
            row = next((r for r in self.now() if r["id"] == setup), None)
            if row is None or member and member not in MEMBERS:
                return 404, "no setup by that name is listed here"
            if (self.jobs.get(setup) or {}).get("state") == "running":
                return 409, "something is already under way on it"
            if not (act == "restart" and member and row["restart"]
                    or not member and act in row["acts"]):
                return 409, "that is not offered for it as it stands"
            self.jobs[setup] = {"act": act, "of": name, "state": "running", "said": ""}
        self.workers.submit(self._carry_out, setup, member, act, row)
        return 202, "started"

    def _carry_out(self, setup: str, member: str, act: str, row: dict) -> None:
        try:
            if act == "restart":
                ok, said = self.restart(member)
            elif act == "report":
                ok, said = open_report(Path(row["report"]))
            else:
                ok, said = {"start": self.start, "stop": self.stop, "check": self.check}[act](setup)
        except Exception as error:                         # noqa: BLE001
            ok, said = False, f"it failed: {error}"
        with self.lock:
            self.jobs[setup] = {"act": act, "of": f"{setup}/{member}".rstrip("/"),
                                "state": "done" if ok else "failed", "said": said}

    def _keep(self, setup: str, **said) -> None:
        with self.lock:
            known = _load()
            known[setup] = {**known.get(setup, {}), **said}
            KEPT.parent.mkdir(parents=True, exist_ok=True)
            KEPT.write_text(json.dumps(known, indent=2) + "\n", encoding="utf-8")

    def start(self, setup: str) -> tuple[bool, str]:
        one = next(o for o in catalogue(self.dev()[0]) if o["id"] == setup)
        log = KEPT.parent / f"setup-{setup}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        env = {k: v for k, v in os.environ.items()
               if k not in ("VIRTUAL_ENV", "PYTHONPATH", "UV_PROJECT_ENVIRONMENT")}
        with log.open("wb") as handle:
            child = self.popen(
                [*dashboard.RUNNER, *one["command"]], cwd=one["where"], stdout=handle,
                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                env={**env, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1", "NO_COLOR": "1"},
                creationflags=(getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                               | getattr(subprocess, "CREATE_NO_WINDOW", 0)),
                start_new_session=sys.platform != "win32")
        with self.lock:
            known = _load()
            known.pop(setup, None)
            KEPT.write_text(json.dumps(known, indent=2) + "\n", encoding="utf-8")
            self._keep(setup, pid=child.pid, created=instances.created(child.pid), log=str(log),
                       ended=None, stopped=False)

        def wait() -> None:
            status = child.wait()
            if _load().get(setup, {}).get("pid") == child.pid:
                self._keep(setup, ended=status)
        threading.Thread(target=wait, daemon=True).start()
        time.sleep(1.5)                                     # what fails at once says so here
        if child.poll() is not None:
            return False, "\n".join(printed(_load()[setup], 4)) or "it ended at once and said nothing"
        return True, "starting; this can take a minute or two"

    def stop(self, setup: str) -> tuple[bool, str]:
        record = _load().get(setup)
        if not alive(record):
            return False, "it has already ended"
        self._keep(setup, stopped=True)
        if not end(record["pid"]):
            self._keep(setup, stopped=False)
            return False, "it did not stop; press Stop again"
        one = next(o for o in catalogue(self.dev()[0]) if o["id"] == setup)
        until = time.monotonic() + 10
        while (left := [p for p in sorted(_ports(one)) if self.listening(p)]) and time.monotonic() < until:
            time.sleep(0.5)
        if left:
            return False, (f"stopped, and something still holds {', '.join(map(str, left))}. "
                           "`uv run qm instances` names it")
        return True, "stopped, with every application it started"

    def restart(self, member: str) -> tuple[bool, str]:
        """The family's own dashboard restarts one member and says how it came back."""
        status, said = post(f"http://{HOST}:{stage_port(corpus(self.dev()[0]))}/restart/{member}", wait=300)
        return status == 200, (f"{member} is back" if status == 200
                               else f"{member} did not come back: {said or status}")

    def check(self, setup: str) -> tuple[bool, str]:
        """hearth's own check of a hub that is up. It reads, and fires nothing."""
        one = next(o for o in catalogue(self.dev()[0]) if o["id"] == setup)
        status, out, error = manage.run(
            [*dashboard.RUNNER, "--project", str(manage.BESIDE / "hearth"), "hearth", "check", "--hub",
             f"http://{HOST}:{one['hub']}"], 120)
        lines = [line for line in COLOUR.sub("", out or error).splitlines() if line.strip()]
        missed = [line.strip().removeprefix("fail").strip()[:200] for line in lines
                  if line.lstrip().startswith("fail")]
        if status == 0:
            return True, "the hub keeps the contract"
        return False, ("The hub does not keep the contract. What failed:\n" + "\n".join(missed)
                       if missed else "\n".join(lines[-4:]) or f"exit {status}")


def post(url: str, wait: float) -> tuple[int, str]:
    """(status, what it said). Status 0 when nothing answered."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=b"", method="POST"),
                                    timeout=wait) as answer:
            return answer.status, ""
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        try:
            return error.code, str(json.loads(body).get("detail") or "")
        except (ValueError, AttributeError):
            return error.code, ""
    except OSError as error:
        return 0, str(error)


def end(pid: int, wait: float = 20) -> bool:
    """End a process this started and everything it started. Asked first where
    the system lets it be asked."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, check=False,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    else:
        import signal
        for sign in (signal.SIGINT, signal.SIGKILL):
            try:
                os.killpg(pid, sign)
            except ProcessLookupError:
                return True
            until = time.monotonic() + wait
            while instances.alive(pid) and time.monotonic() < until:
                time.sleep(0.2)
    until = time.monotonic() + wait
    while instances.alive(pid) and time.monotonic() < until:
        time.sleep(0.2)
    return not instances.alive(pid)


def open_report(path: Path) -> tuple[bool, str]:
    if not path.is_file():
        return False, "its report is gone"
    return manage.show(path)
