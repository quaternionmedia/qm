"""Every repository, its state on this machine, and the few acts the splash page offers on it.

`ci/splash.py` draws what this reads and sends here what a person presses. The
repositories are the whole host's, from `status/inventory.yaml`, with every
roster entry it lacks and every clone beside this one that neither names. None
is dropped: one that cannot be managed says why.

**What a press may do.**

    clone    a repository not on this disk, beside this clone
    fetch    read its remote's branches again
    update   move its current branch forward to its remote copy, and only
             forward: refused with uncommitted changes, or commits of its own
    open     show its folder
    install  what its application runs on, as its own lock files name it
    start    its application, as `qm dashboard --start` does; alfred's stack in
             its containers, or as processes here where Docker does not answer
    stop     its application, only where `qm dashboard --start` started it

**What it never does.** It commits, pushes, merges a pull request, switches a
branch, deletes and discards nothing; `COMMANDS` is every git command it can
run, and `git` refuses any other. Nothing runs that was not pressed, except the
reading, which asks no host: ahead and behind are as of the last fetch.

A private repository is called by its reference here, as `ci/estate.py` calls
it. Its name is read from `inventory-private.json`, where this machine has it,
to find its clone; without it the row says so.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import documents  # noqa: E402
import kept  # noqa: E402
import roster  # noqa: E402
from make_workspace import resolve  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
INVENTORY = HERE / "status" / "inventory.yaml"
PRIVATE = roster.CLONE / "inventory-private.json"
BESIDE = roster.CLONE.parent

# How long a reading of every clone stands before an open page has it taken
# again. It runs git several times for each, so it is not taken per request.
FRESH = 60.0
READERS = min(8, 2 * (os.cpu_count() or 1))     # clones read at once
WORKERS = 4     # acts under way at once
PATIENCE = {"clone": 1800, "fetch": 180, "update": 120}

# The whole of what git may be asked here, matched on how the command begins.
UNPUSHED = ("log", "--oneline", "--max-count=15", "--branches", "--not", "--remotes")
# Of one worktree: the commits no remote has, and when the last was made.
ONLY_HERE = ("rev-list", "--count", "HEAD", "--not", "--remotes")
LAST = ("log", "-1", "--format=%ct")
COMMANDS = (
    UNPUSHED, ONLY_HERE, LAST,
    ("worktree", "list", "--porcelain"),
    ("status", "--porcelain=v2", "--branch"),
    ("rev-list", "--count", "--branches", "--not", "--remotes"),
    ("remote", "get-url", "origin"),
    ("fetch", "origin"),
    ("merge", "--ff-only", "@{upstream}"),
)
CLONED, ABSENT, UNREADABLE = "cloned", "not cloned", "unreadable"


class Refused(RuntimeError):
    """A git command outside `COMMANDS`."""


def run(command: list[str], wait: float) -> tuple[int, str, str]:
    """One command with nobody at its prompt: it fails rather than asks."""
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL, timeout=wait,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never",
                 "GH_PROMPT_DISABLED": "1"})
    except subprocess.TimeoutExpired:
        return -1, "", f"gave no answer within {wait:g} seconds"
    except OSError as error:
        return -1, "", f"{command[0]} could not be run: {error.strerror}"
    return done.returncode, done.stdout, done.stderr


def git(path: Path, *args: str, wait: float = 30) -> tuple[int, str, str]:
    """`git -C path <args>`, refused unless `COMMANDS` holds it. It takes no
    optional lock, so a reading never holds up a session working there."""
    if args not in COMMANDS:
        raise Refused(f"git {' '.join(args)} is not one of the commands this may run")
    return run(["git", "--no-optional-locks", "-C", str(path), *args], wait)


# --- which repositories there are


def _private_names() -> dict[str, str]:
    try:
        return json.loads(PRIVATE.read_text(encoding="utf-8")).get("references") or {}
    except (OSError, ValueError):
        return {}


def listed(inventory: dict | None = None, entries: list[dict] | None = None,
           names: dict[str, str] | None = None, beside: Path | None = None) -> list[dict]:
    """Every repository once: its label, its name on the host where known, what
    is said of it, and the folder it is in here."""
    if inventory is None:
        inventory = documents.load(INVENTORY)
    entries = roster.load() if entries is None else entries
    names = _private_names() if names is None else names
    beside = beside or BESIDE
    claims = {e.get("ref") or roster.label(e): e for e in entries}
    org = inventory["generator"]["org"]
    found: list[dict] = []
    extra: list[Path] = []

    def add(label: str, name: str | None, claim: dict | None, on_host: bool, **said) -> None:
        # The clone beside this one is the one `qm dashboard` runs, so it is
        # the row; a second, where the roster also looks, is a row of its own.
        path = roster.CLONE if claim and claim.get("role") == "corpus" else None
        if path is None and name and (beside / name / ".git").exists():
            path = (beside / name).resolve()
        other = resolve(claim, [beside.parent]) if claim else None
        if other and path and other != path:
            extra.append(other)
        path = path or other
        found.append({
            "id": label, "name": name, "path": str(path) if path else None,
            "rostered": claim is not None, "on_host": on_host,
            "family": roster.families_of(claim or {}), "phase": (claim or {}).get("phase"),
            "url": f"https://github.com/{org}/{name}" if on_host and name else None,
            "org": org, "private": False, "archived": False, "what": "", **said})

    for row in inventory["repositories"]:
        label = row.get("ref") or row["name"]
        add(label, names.get(label) if row["private"] else row["name"],
            claims.pop(label, None), True, private=row["private"], archived=row["archived"],
            what=row.get("description") or "")
    for label, claim in claims.items():
        add(label, None if claim.get("ref") else label, claim, False)
    placed = {Path(r["path"]).resolve() for r in found if r["path"]}
    taken = {r["id"].lower() for r in found}
    for folder in [*extra, *sorted(beside.iterdir() if beside.is_dir() else [])]:
        if (folder / ".git").exists() and folder.resolve() not in placed:
            placed.add(folder.resolve())
            label = folder.name
            if label.lower() in taken:
                label = f"{label}, in {folder.parent.name}"
            add(label, None, None, False)
            found[-1]["path"] = str(folder.resolve())
    return found


# --- what state each is in


def state_of(path: Path) -> dict:
    """What git says of one clone, asking no host."""
    status, out, error = git(path, "status", "--porcelain=v2", "--branch")
    if status != 0:
        return {"state": UNREADABLE, "why": (error.strip().splitlines() or ["git said no"])[0]}
    head = dict(line[2:].split(" ", 1) for line in out.splitlines() if line.startswith("# "))
    ahead, behind = (abs(int(n)) for n in head.get("branch.ab", "+0 -0").split())
    status, only, _ = git(path, "rev-list", "--count", "--branches", "--not", "--remotes")
    fetched = path / ".git" / "FETCH_HEAD"
    return {
        "state": CLONED, "branch": head.get("branch.head", "(detached)"),
        "dirty": sum(1 for line in out.splitlines() if line and not line.startswith("# ")),
        "ahead": ahead, "behind": behind,
        # Set and absent when the remote's copy of the branch is gone.
        "upstream": "branch.upstream" in head and "branch.ab" in head,
        "only_here": int(only.strip() or 0) if status == 0 else None,
        "origin": git(path, "remote", "get-url", "origin")[0] == 0,
        "fetched": (datetime.fromtimestamp(fetched.stat().st_mtime, timezone.utc)
                    .strftime("%Y-%m-%dT%H:%M:%SZ") if fetched.is_file() else None)}


def surface_for(name: str | None) -> dashboard.Surface | None:
    """The application a repository runs as, the page itself left out: a page
    that stopped its own server could not say so."""
    return next((s for s in dashboard.SURFACES if s.repo == name and s.name != "splash"), None)


def acts(row: dict) -> list[str]:
    """What may be pressed on a repository in the state it was last read in."""
    if row["state"] == ABSENT:
        return ["clone"] if row["on_host"] and row["name"] else []
    offered = []
    if row.get("origin"):
        offered.append("fetch")
    if row.get("behind") and not row["dirty"] and not row["ahead"] and row["upstream"]:
        offered.append("update")
    offered.append("open")
    surface = surface_for(row["name"])
    if surface and row["state"] == CLONED:
        record = dashboard.running().get(surface.name)
        if record and dashboard.still_ours(record):
            offered.append("stop")
        elif not dashboard.listening(surface.port):
            path = Path(row["path"])
            if dashboard.needs_install(surface, path):
                offered.append("install")
            if surface.owner_starts or (surface.detachable and not dashboard.unprepared(path)):
                offered.append("start")
    return offered


def why_none(row: dict) -> str:
    """Why a repository that is not here has nothing to press."""
    if row["state"] != ABSENT or acts(row):
        return ""
    if not row["on_host"]:
        return "on the roster, and no repository by this name is on the host"
    return "its name is not known on this machine; `uv run qm inventory --write` reads it"


def read_one(row: dict) -> dict:
    return {**row, **(state_of(Path(row["path"])) if row["path"] else {"state": ABSENT})}


# --- the acts


def _said(status: int, out: str, error: str, well: str) -> tuple[bool, str]:
    if status == 0:
        return True, well
    lines = [line.strip() for line in (error or out).splitlines() if line.strip()]
    # git's own reason, not the hints after it or the progress before it.
    told = [x for x in lines if x.startswith(("fatal:", "error:", "ERROR:"))] or lines[-1:]
    return False, told[0] if told else f"it ended with status {status} and said nothing"


def clone(row: dict, beside: Path | None = None) -> tuple[bool, str]:
    target = (beside or BESIDE) / row["name"]
    if target.exists():
        return False, f"{target.name} is already a folder here, so nothing was cloned"
    return _said(*run(["gh", "repo", "clone", f"{row['org']}/{row['name']}", str(target)],
                      PATIENCE["clone"]), "cloned")


def fetch(row: dict) -> tuple[bool, str]:
    return _said(*git(Path(row["path"]), "fetch", "origin", wait=PATIENCE["fetch"]), "fetched")


def update(row: dict) -> tuple[bool, str]:
    """Forward only, on a clean tree, both asked again now: another session may
    have written there since the page was drawn."""
    path = Path(row["path"])
    now = state_of(path)
    if now["state"] != CLONED:
        return False, now["why"]
    if now["dirty"]:
        return False, "it has uncommitted changes, so it was left as it is"
    if now["ahead"] or not now["upstream"]:
        return False, "its branch has commits of its own, or no copy on the host; left as it is"
    behind = now["behind"]
    well = f"{now['branch']} moved forward {behind} commit{'s' if behind != 1 else ''}"
    if (path / ".gitmodules").is_file():
        well += "; its submodules were left where they were"
    return _said(*git(path, "merge", "--ff-only", "@{upstream}", wait=PATIENCE["update"]), well)


def show(path: str | Path) -> tuple[bool, str]:
    """Open a folder or a page with what this machine opens it with."""
    path = str(path)
    try:
        if sys.platform == "win32":
            os.startfile(path)                      # noqa: S606
        else:
            if os.environ.get("WSL_DISTRO_NAME"):          # it has no file manager of its own
                _, shown, _ = run(["wslpath", "-w", path], 10)
                command = ["explorer.exe", shown.strip()]
            else:
                command = ["open" if sys.platform == "darwin" else "xdg-open", path]
            subprocess.Popen(command)
    except OSError as error:
        return False, f"it could not be opened: {error.strerror}"
    return True, "opened"


def open_folder(row: dict) -> tuple[bool, str]:
    return show(row["path"])


def install(row: dict) -> tuple[bool, str]:
    return dashboard.install(surface_for(row["name"]), Path(row["path"]))


def start(row: dict) -> tuple[bool, str]:
    return dashboard.start(surface_for(row["name"]), Path(row["path"]))


def stop(row: dict) -> tuple[bool, str]:
    return dashboard.stop(surface_for(row["name"]).name)


ACTS = {"clone": clone, "fetch": fetch, "update": update, "open": open_folder,
        "install": install, "start": start, "stop": stop}


# What one press may do to every clone it is offered on. An update is forward
# only, on a clean tree, and is asked again of each.
EVERY = {"fetch": "fetching every clone", "update": "updating every clone that is behind"}


class Estate:
    """Every repository as last read, and what has been pressed since."""

    def __init__(self, take=listed, read=read_one, do=None) -> None:
        self.take, self.read, self.do = take, read, do or ACTS
        self.lock = threading.RLock()
        self.rows: dict[str, dict] = {}
        self.jobs: dict[str, dict] = {}
        self.clones = kept.Kept(self.refresh, lambda: FRESH)
        self.workers = ThreadPoolExecutor(WORKERS, thread_name_prefix="act")

    def refresh(self) -> None:
        """Read every clone again. A row pressed meanwhile keeps its newer reading."""
        began = time.monotonic()
        with ThreadPoolExecutor(READERS) as readers:
            fresh = list(readers.map(self.read, self.take()))
        with self.lock:
            self.rows = {r["id"]: r if self.jobs.get(r["id"], {}).get("ended", 0) < began
                         else self.rows.get(r["id"], r) for r in fresh}

    def now(self, wait: float | None = None) -> list[dict] | None:
        """The rows, with what may be pressed. The first reading is waited for,
        `wait` seconds at most where that is given, and None where it has not
        ended by then; a later one is taken behind the page."""
        self.clones.now(wait if self.clones.at is None else 0)
        if self.clones.at is None:
            return None
        with self.lock:
            rows = [dict(r) for r in self.rows.values()]
            jobs = {i: dict(j) for i, j in self.jobs.items()}
        for row in rows:
            job = jobs.get(row["id"])
            row["job"] = {k: job[k] for k in ("act", "state", "said")} if job else None
            row["acts"] = [] if job and job["state"] == "running" else acts(row)
            row["why_none"] = why_none(row)
        return rows

    def age(self) -> float | None:
        """Seconds since every clone was read, or None before the first time."""
        return self.clones.age()

    def press(self, repository: str, act: str) -> tuple[int, str]:
        """An HTTP status and a sentence. Only a repository in the list, and
        only what its row offers; the request supplies no path and no command."""
        if act in EVERY and repository == "*":
            for row in self.now():
                if act in row["acts"]:
                    self.press(row["id"], act)
            return 202, EVERY[act]
        with self.lock:
            row = self.rows.get(repository)
            if row is None:
                return 404, "no repository by that name is listed here"
            if self.jobs.get(repository, {}).get("state") == "running":
                return 409, "something is already under way on it"
            if act not in acts(row):
                return 409, "that is not offered for it as it stands"
            self.jobs[repository] = {"act": act, "state": "running", "said": "", "ended": 0}
        self.workers.submit(self._carry_out, dict(row), act)
        return 202, "started"

    def _carry_out(self, row: dict, act: str) -> None:
        try:
            ok, said = self.do[act](row)
        except Exception as error:                         # noqa: BLE001
            ok, said = False, f"it failed: {error}"
        try:
            if act == "clone" and ok:
                row = next((r for r in self.take() if r["id"] == row["id"]), row)
            row = self.read({k: row[k] for k in row if k != "why"})
        except Exception:                                  # noqa: BLE001
            pass                                           # the next reading says
        with self.lock:
            self.rows[row["id"]] = row
            self.jobs[row["id"]] = {"act": act, "state": "done" if ok else "failed",
                                    "said": said, "ended": time.monotonic()}
