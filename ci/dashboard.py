#!/usr/bin/env python3
"""Bring the estate's surfaces up from nothing, and say what is already up.

    uv run qm dashboard
    uv run qm dashboard --start harness
    uv run qm dashboard --start web
    uv run qm dashboard --stop harness
    uv run qm dashboard --start-registered
    uv run qm dashboard --start web --from web=PATH

`--start-registered` starts every surface whose repository this machine has
registered (`uv run qm instances register`) and that is not already up.
`--from NAME=PATH` runs a surface from the checkout at PATH in place of the
clone beside this one: a worktree holding a branch, under that checkout's own
environment. The report names the checkout a surface was started from.

`qmcp` holds the work and answers over HTTP. `codecartographer` is its front end
on the web and `dossier` its front end in a terminal; neither owns anything,
and a figure that differs between them is a defect. `looksatwords` reads the
conversations the harness archived and reports their topics. `apothecary`
serves its parts and the bench that makes them, in the browser. `alfred` is a
video editor in the browser, and `joe` the speech engine it hears with.

Reporting is the default: nothing starts unless `--start` names it. `--start`
detaches a server into its own process, records its pid, and waits until its
port answers; a server that exits first, or does not answer within `--wait`
seconds, is reported as not started, with the end of its log. The terminal
front end draws where it is run, so for it this prints the command instead.
alfred's editor is a stack that one session starts and every other shares, so
for it this prints who starts it, and which command: its containers where
Docker answers, the same programs as processes on this machine where it does
not. Every other surface is a process already and needs no Docker. `--stop` ends only a pid this
command started, and only while that pid is still the process it started;
then it withdraws every run-file naming the port it freed whose process is
gone, the server's own among them.

The ports are defaults, each overridable: pi for the harness, e for the web
front end, phi for the terminal one, root two for the prose reader, tau for
apothecary's viewer, root three for alfred's editor, the twelfth root of
two, a semitone, for joe, and root five for the splash page that lists them
all. Each is its constant's first four digits.
`docs/ref/ci/demos.md` describes the surfaces.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import instances  # noqa: E402
import roster  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
SIBLINGS = roster.CLONE.parent

# Where a detached server's details go, so `--stop` acts on what `--start`
# actually launched rather than on whatever happens to hold the port. Killing by
# port would let this command stop a process it never started.
STATE = Path(os.environ.get("QM_DASHBOARD_STATE")
             or Path.home() / ".qm" / "dashboard.json")

# How long `--start` waits for a server's port to answer, and `--stop` for the
# process it ended to be gone. A first start under `uv run` resolves the
# environment before the server imports anything.
WAIT = 60.0
GONE = 15.0

# Every surface runs under its own repository's environment, because each has
# its own dependencies and this corpus's interpreter has none of them.
RUNNER = ("uv", "run", "--no-sync")


@dataclass(frozen=True)
class Surface:
    """One process among the surfaces, and how to bring it up."""

    name: str
    repo: str
    role: str
    port: int
    constant: str
    command: tuple[str, ...]
    detachable: bool
    """Whether starting it in the background produces something usable. False
    for a terminal front end, which draws where it was run and nowhere else."""

    dataview: str = ""
    """Where this surface shows what it is for, relative to its own root: the
    topology, for the harness and its front ends. **The point of running it.**
    A status table that said a server was up and left a reader to guess the
    path has reported a process rather than a place to look."""

    also: dict[str, str] = field(default_factory=dict)
    """Other places worth knowing, path -> what it is. The application is the
    answer to "show me"; these are the answers to "let me read the data" and
    "what does this server offer", which are different questions and should not
    be guessed at either."""

    look: str = ""
    """Where in the application a person looks first, in words: the tab or
    window that answers "is my set up", which an application opened cold does
    not point at."""

    prepare: str = "uv sync"
    """What a fresh clone of its repository runs once, in that repository,
    before this can start. `--start` runs it with `uv run --no-sync`, so it
    refuses a repository that has no environment yet rather than build one."""

    note: str = ""

    declares_itself: bool = False
    """Whether the server writes its own run-file (`ci/instances.py`). One that
    does is not declared again here, so `qm instances` reads one declaration of
    it rather than two."""

    health: str = "/health"
    """The path its health answer is on, the only one `qm instances` asks."""

    owner_starts: bool = False
    """Whether one session owns starting it: a stack in containers, brought up
    once and used by every other session, per
    `handbook/running-several-repositories.md`. This command starts and stops
    none of it, and `command` runs in its repository as written, not under
    `uv run`."""

    without_docker: tuple[str, ...] = ()
    """The command that brings the same thing up as processes on this machine,
    for a surface whose `command` needs Docker. Empty for one that is a process
    already."""

    without_docker_needs: str = ""
    """What that command wants of the machine that the containers brought."""

    without_docker_file: str = ""
    """The file in the repository that holds that command, so a checkout too
    old to have it is told so rather than told to run it."""


SURFACES: tuple[Surface, ...] = (
    Surface(
        name="harness", repo="qmcp", role="the work, and the only source of it",
        port=3141, constant="pi",
        command=("qmcp", "serve", "--port", "3141"), detachable=True,
        declares_itself=True,
        dataview="/v1/topology",
        also={"/v1/topology/relations/codecartographer":
              "what the archive says about one project",
              "/docs": "every route this harness serves"},
        note="both front ends read this. Start it first, or they have "
             "nothing to draw"),
    Surface(
        name="web", repo="codecartographer",
        role="front end on the web", port=2718, constant="e",
        command=("codecarto", "serve", "--port", "2718"), detachable=True,
        health="/docs",
        dataview="/app",
        also={"/topology/gjgf": "the same graph, as data",
              "/topology/available": "whether the harness answered, without "
                                     "drawing anything"},
        look="the Estate tab says which seams answered; + then Topology "
             "draws the harness's flows",
        prepare="uv sync, then in web/: npm install && npm run build",
        note="draws the harness's topology as a graph"),
    Surface(
        name="terminal", repo="dossier",
        role="front end in a terminal", port=1618, constant="phi",
        command=("dossier", "dashboard"), detachable=False,
        look="Seams, then Harness, says whether the harness answers",
        note="run this in the terminal you want to watch; in it, Seams then "
             "Harness says whether the harness answers. `dossier serve "
             "--port 1618` is its API, which is a different thing"),
    Surface(
        name="prose", repo="looksatwords",
        role="reads the archive's conversations", port=1414, constant="root two",
        command=("looksatwords", "serve", "--port", "1414"), detachable=True,
        dataview="/",
        also={"/api/harness/threads": "the harness's archive, as this window "
                                      "lists it",
              "/docs": "every route this reader serves"},
        look="the Harness tab at the foot of the page lists the archive",
        note="reads the harness's thread archive on loopback, so it has "
             "nothing to list until the harness is up"),
    Surface(
        name="parts", repo="apothecary",
        role="parts and the bench that makes them", port=6283, constant="tau",
        command=("apothecary", "serve", "--demo", "--port", "6283"),
        detachable=True,
        dataview="/viewer",
        also={"/docs": "its guides, and the walkthrough at /walkthrough",
              "/openapi.json": "every route this server serves"},
        note="the demo touches no real board; `apothecary serve` without "
             "--demo drives the boards plugged into this machine"),
    Surface(
        name="editor", repo="alfred",
        role="a video editor in the browser", port=1732, constant="root three",
        command=("./al", "family", "up"), detachable=False, owner_starts=True,
        health="/healthz",
        dataview="/",
        also={"/api": "every route its API serves"},
        note="a container stack, with joe beside it: the session that owns "
             "alfred starts it once and the others use it. Ask that session "
             "before starting a second",
        without_docker=("./al", "host", "up"),
        without_docker_needs="a MongoDB this machine can reach, and the "
                             "installs `docs/host-run.md` lists",
        without_docker_file="scripts/host.py"),
    Surface(
        name="speech", repo="joe",
        role="the speech engine alfred hears with", port=1059,
        constant="twelfth root of two",
        command=("uvicorn", "api:app", "--host", "127.0.0.1", "--port", "1059"),
        detachable=True,
        health="/api/health",
        dataview="/docs",
        also={"/api/health": "whether it is up"},
        note="alfred's editor reaches it for captions, and `./al family up` "
             "starts it beside the editor"),
    Surface(
        name="splash", repo="qm",
        role="one page with every repository and demo, its state and its controls",
        port=2236, constant="root five",
        command=("qm", "splash", "--port", "2236"), detachable=True,
        declares_itself=True,
        dataview="/",
        also={"/status.json": "the same, as data"},
        note="acts only on a press, and only as `ci/manage.py` allows"),
)

BY_NAME = {s.name: s for s in SURFACES}


def repo_of(surface: Surface) -> Path | None:
    """The repository beside this clone, or None; for this corpus, this
    clone, whatever its folder is called."""
    if surface.repo == "qm":
        return roster.CLONE
    for base in (SIBLINGS, SIBLINGS.parent):
        found = base / surface.repo
        if (found / "pyproject.toml").is_file():
            return found
    return None


def unprepared(repo: Path) -> bool:
    """Whether a repository has no environment of its own yet: a fresh clone
    that `uv sync` has not been run in."""
    return not (repo / ".venv").is_dir()


_DOCKER: dict[str, float | bool] = {}


def docker_answers(fresh_for: float = 30.0, wait: float = 5.0) -> bool:
    """Whether a Docker engine answers on this machine.

    The command alone is no evidence: it stays installed while the engine is
    stopped. The answer is kept for `fresh_for` seconds, because the splash
    page asks on every reading and a stopped engine can be slow to say so."""
    now = time.monotonic()
    if _DOCKER and now - _DOCKER["at"] < fresh_for:
        return bool(_DOCKER["up"])
    try:
        asked = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"],
                               capture_output=True, text=True, timeout=wait, check=False,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        up = asked.returncode == 0 and bool(asked.stdout.strip())
    except (OSError, subprocess.TimeoutExpired):
        up = False
    _DOCKER.update(at=time.monotonic(), up=up)
    return up


def bring_up(surface: Surface, repo: Path) -> tuple[str, str]:
    """The command that brings an owner's stack up on this machine now, and
    what to know first: its containers where Docker answers, and the same
    programs as local processes where it does not."""
    containers = " ".join(surface.command)
    if not surface.without_docker or docker_answers():
        return containers, surface.note
    local = " ".join(surface.without_docker)
    if surface.without_docker_file and not (repo / surface.without_docker_file).is_file():
        return containers, (f"Docker does not answer here, and this checkout of "
                            f"{surface.repo} has no `{local}`, which runs it "
                            f"without. Start Docker, or run `{local}` in a "
                            f"checkout whose branch has it")
    return local, (f"Docker does not answer here, so this runs it as processes "
                   f"on this machine. It needs {surface.without_docker_needs}. "
                   f"One session starts it and the others use it: ask before "
                   f"starting a second")


def listening(port: int, host: str = "127.0.0.1") -> bool:
    """Whether anything holds the port.

    This is not "is the right thing running": any process may hold a port, and
    this cannot tell the harness from something else on 3141, so it reports
    "something is listening". The ordinary cause of a surprise is a stale
    process from an earlier session.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.4)
        return probe.connect_ex((host, port)) == 0


def running() -> dict[str, dict]:
    """What this command started earlier, as it recorded it."""
    if not STATE.is_file():
        return {}
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:                              # noqa: BLE001
        return {}


def still_ours(record: dict) -> bool:
    """Whether the pid this command recorded is still the process it started.

    A record outlives a process ended by anything but `--stop`, and its pid may
    since name another process."""
    pid = int(record.get("pid") or 0)
    if not instances.alive(pid):
        return False
    return record.get("created") is None or instances.created(pid) == record["created"]


def checkouts(pairs: list[str] | None) -> dict[str, Path]:
    """`NAME=PATH` pairs as surface name -> checkout.

    Raises ValueError for a pair that names no surface, or whose path is not a
    project: the command would otherwise run in whatever directory it was
    handed."""
    found: dict[str, Path] = {}
    for pair in pairs or []:
        name, _, where = pair.partition("=")
        if name not in BY_NAME:
            raise ValueError(f"--from {pair}: {name or 'nothing'} is not a surface; "
                             f"the surfaces are {', '.join(BY_NAME)}")
        checkout = Path(where).expanduser()
        if not where or not (checkout / "pyproject.toml").is_file():
            raise ValueError(f"--from {pair}: {where or 'no path'} holds no "
                             f"pyproject.toml, so it is not a checkout of "
                             f"{BY_NAME[name].repo}")
        found[name] = checkout.resolve()
    return found


def started_from(record: dict, surface: Surface) -> str:
    """The checkout a started surface runs from, where it is not the clone
    beside this one; otherwise nothing."""
    beside = repo_of(surface)
    ran = Path(record.get("repo") or "")
    if beside is not None and ran.resolve() == beside.resolve():
        return ""
    return instances.tilde(ran) or ""


def _remember(found: dict[str, dict]) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(found, indent=2), encoding="utf-8")


def await_port(child: subprocess.Popen, port: int, wait: float,
               poll: float = 0.25) -> str:
    """"listening", "exited" or "timeout": whichever comes first.

    Exit is asked before the port, so a server that died while something else
    took its port is not reported as up."""
    deadline = time.monotonic() + wait
    while True:
        if child.poll() is not None:
            return "exited"
        if listening(port):
            return "listening"
        if time.monotonic() >= deadline:
            return "timeout"
        time.sleep(poll)


def tail(log: Path, offset: int, lines: int = 6) -> str:
    """The last lines this start wrote to its log, indented."""
    try:
        with log.open("rb") as handle:
            handle.seek(offset)
            text = handle.read().decode("utf-8", errors="replace")
    except OSError:
        return "    (the log could not be read)"
    kept = [line for line in text.splitlines() if line.strip()][-lines:]
    return "\n".join(f"    {line}" for line in kept) or "    (it wrote nothing)"


def start(surface: Surface, repo: Path, wait: float = WAIT) -> tuple[bool, str]:
    """Back one server off into its own process, and wait for its port.

    The command runs under the repository's own environment via `uv run`,
    because each has its own dependencies and this corpus's interpreter has
    none of them. Started is said only of a server whose port answers: a pid
    alone is a process that may already have exited.
    """
    if surface.owner_starts:
        command, note = bring_up(surface, repo)
        return False, (f"{surface.name} is {surface.repo}'s stack, which the "
                       f"session that owns it starts once for everyone. Ask "
                       f"it; if none has, run `{command}` "
                       f"in {surface.repo} yourself ({note})")
    if not surface.detachable:
        return False, (f"{surface.name} draws in the terminal it is run from. "
                       f"Run `{' '.join(surface.command)}` there yourself")
    if listening(surface.port):
        return False, (f"something is already listening on {surface.port}. "
                       f"Stop it, or it is already what you wanted")
    if RUNNER and unprepared(repo):
        return False, (f"{surface.repo} has no environment yet, so nothing "
                       f"was started. Run `{surface.prepare}` once in {repo}, "
                       f"then start {surface.name} again")

    log = STATE.parent / f"{surface.name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        offset = handle.tell()
        child = subprocess.Popen(
            [*RUNNER, *surface.command],
            cwd=repo, stdout=handle, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            # Detached, so closing this terminal does not take the server with
            # it, and with no window of its own where there is no terminal.
            creationflags=(getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                           | getattr(subprocess, "CREATE_NO_WINDOW", 0)),
            start_new_session=sys.platform != "win32",
        )
    found = running()
    found[surface.name] = {"pid": child.pid, "port": surface.port,
                           "repo": str(repo), "log": str(log),
                           "created": instances.created(child.pid)}
    _remember(found)
    if not surface.declares_itself:
        # So `qm instances` finds it by its declaration, not by its port.
        instances.declare(surface.repo, child.pid, surface.port,
                          [*RUNNER, *surface.command],
                          session="dashboard", health=surface.health,
                          checkout=repo)

    outcome = await_port(child, surface.port, wait)
    if outcome == "listening":
        return True, (f"pid {child.pid} answers on {surface.port}; "
                      f"output goes to {log}")
    if outcome == "exited":
        forget(surface.name, found[surface.name])
        return False, (f"exited with status {child.returncode} before "
                       f"{surface.port} answered, so it is not running. "
                       f"The end of {log}:\n{tail(log, offset)}")
    return False, (f"pid {child.pid} is running and {surface.port} did not "
                   f"answer within {wait:g}s. Read {log}, or stop it with "
                   f"`uv run qm dashboard --stop {surface.name}`")


def forget(name: str, record: dict) -> int:
    """Drop what this command recorded of one server, and withdraw the
    run-files it leaves: its own declaration, and every run-file naming the
    port it held whose process is gone. A process ended outright runs no
    cleanup, so qmcp's own run-file survives the stop that ended it.

    Returns how many run-files went."""
    found = running()
    found.pop(name, None)
    _remember(found)
    own = instances.run_dirs()[0] / (
        f"{BY_NAME[name].repo if name in BY_NAME else name}-{record['pid']}.json")
    gone = int(own.is_file())
    own.unlink(missing_ok=True)
    for declared in instances.read_run_files(instances.run_dirs()):
        if (int(declared.get("port") or 0) == record.get("port")
                and not instances.alive(int(declared.get("pid") or 0))):
            Path(declared["run_file"]).unlink(missing_ok=True)
            gone += 1
    return gone


def stop(name: str, wait: float = GONE) -> tuple[bool, str]:
    """Stop what this command started, by the pid it recorded.

    By recorded pid, never by port, so this never stops a process it did not
    start; and only while that pid is still the process it started, because a
    pid recorded before a restart may since have been handed to another.
    """
    found = running()
    if name not in found:
        return False, f"this command did not start {name}, so it will not stop it"
    record = found[name]
    pid = record["pid"]
    if not instances.alive(pid):
        gone = forget(name, record)
        return True, (f"pid {pid} had already exited, so nothing was stopped; "
                      f"{gone} run-file(s) withdrawn")
    if record.get("created") is not None and instances.created(pid) != record["created"]:
        forget(name, record)
        return False, (f"pid {pid} is now another process, started after this "
                       f"command's had gone. Nothing was stopped, and the record "
                       f"of {name} is dropped")
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                           capture_output=True, check=False,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        else:
            os.kill(pid, 15)
    except Exception as error:                     # noqa: BLE001
        return False, f"could not stop pid {pid}: {error}"
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline and (
            instances.alive(pid) or listening(record.get("port") or 0)):
        time.sleep(0.25)
    if instances.alive(pid):
        return False, (f"pid {pid} is still running {wait:g}s after it was "
                       f"told to stop; its record is kept")
    gone = forget(name, record)
    return True, f"stopped pid {pid}; {gone} run-file(s) withdrawn"


def registered() -> set[str]:
    """The repositories this machine is registered to run, or none."""
    document = instances.read_registration()
    if not document:
        return set()
    try:
        known = instances.families()
    except (OSError, ValueError, KeyError):
        known = {}
    return set(instances.expected(document, known)[0])


def start_registered(wait: float = WAIT,
                     sources: dict[str, Path] | None = None) -> int:
    """Start every registered surface that is not up, the harness first, each
    from the checkout `sources` names for it or the clone beside this one."""
    sources = sources or {}
    if instances.read_registration() is None:
        print("start-registered: nothing is registered on this machine. "
              "`uv run qm instances register --family NAME` or `--repo NAME` "
              "says what it should be running")
        return 1
    wanted = registered()
    status = 0
    for surface in SURFACES:
        if surface.repo not in wanted:
            continue
        repo = sources.get(surface.name) or repo_of(surface)
        if repo is None:
            print(f"{surface.name}: {surface.repo} is not beside this clone")
            status = 1
        elif not surface.detachable and not surface.owner_starts:
            print(f"{surface.name}: draws in a terminal; run "
                  f"`cd {surface.repo} && uv run {' '.join(surface.command)}` "
                  f"where you will watch it")
        elif listening(surface.port):
            print(f"{surface.name}: {surface.port} already answers; left as it is")
        elif surface.owner_starts:
            command, note = bring_up(surface, repo)
            print(f"{surface.name}: cd {surface.repo} && {command}")
            print(f"{'':<{len(surface.name) + 2}}({note})")
        else:
            ok, detail = start(surface, repo, wait)
            print(f"{surface.name}: {detail}")
            status = status or (0 if ok else 1)
    others = sorted(wanted - {s.repo for s in SURFACES})
    if others:
        print(f"Registered and not a surface here: {', '.join(others)}. "
              f"`uv run qm instances` says which of them is up")
    return status


def report() -> int:
    """The status table, and what to run for anything not up."""
    started = running()
    wanted = registered()
    print("THE SURFACES")
    print("=" * 74)
    print(f"{'':<10} {'repository':<20} {'port':<7} {'state'}")
    print("-" * 74)

    missing = []
    for surface in SURFACES:
        repo = repo_of(surface)
        if repo is None:
            state = "not beside this clone"
            missing.append(surface)
        elif not surface.detachable and not surface.owner_starts:
            # It draws in a terminal and opens no port; its port is its API's.
            state = "a terminal application; no port says whether it runs"
            missing.append(surface)
        elif listening(surface.port):
            state = "something is listening"
            record = started.get(surface.name)
            if record and still_ours(record):
                where = started_from(record, surface)
                state += (f" (started here, pid {record['pid']}"
                          f"{', from ' + where if where else ''})")
        else:
            state = "nothing listening"
            missing.append(surface)
        mark = "*" if surface.repo in wanted else ""
        print(f"{surface.name:<10} {surface.repo + mark:<20} "
              f"{surface.port:<7} {state}")

    if wanted:
        print()
        print(f"* registered on this machine ({instances.tilde(instances.registration_path())}).")
        if any(s.repo in wanted and s.detachable for s in missing):
            print("  uv run qm dashboard --start-registered   starts those not up")
    print()
    print("Each front end reads the harness. A figure that differs between them")
    print("is a defect, not a point of view -- which is why there are two.")

    live = [s for s in SURFACES
            if s.dataview and repo_of(s) is not None and listening(s.port)]
    if live:
        print()
        print("WHERE TO LOOK, IN EACH ONE THAT IS UP")
        print("-" * 74)
        for surface in live:
            print(f"  {surface.name:<10} http://127.0.0.1:{surface.port}"
                  f"{surface.dataview}")
            if surface.look:
                print(f"  {'':<10} ({surface.look})")
            for extra, what in surface.also.items():
                print(f"  {'':<10} http://127.0.0.1:{surface.port}{extra}"
                      f"  ({what})")
        print()
        print("  both at once, in this terminal:")
        print("    uv run qm demo --over-http --side-by-side")

    if missing:
        print()
        print("TO BRING UP WHAT IS NOT RUNNING")
        print("-" * 74)
        for surface in missing:
            repo = repo_of(surface)
            if repo is None:
                print(f"  {surface.name:<10} {surface.repo} is not beside this "
                      f"clone. Nothing here can start it")
                continue
            if surface.owner_starts:
                command, note = bring_up(surface, repo)
                print(f"  {surface.name:<10} cd {surface.repo} && {command}")
                print(f"  {'':<10} ({note})")
                continue
            if unprepared(repo):
                print(f"  {surface.name:<10} first, once, in {surface.repo}: "
                      f"{surface.prepare}")
            if surface.detachable:
                print(f"  {surface.name:<10} uv run qm dashboard --start "
                      f"{surface.name}")
                print(f"  {'':<10} or, in its own terminal: "
                      f"cd {surface.repo} && uv run {' '.join(surface.command)}")
            else:
                print(f"  {surface.name:<10} cd {surface.repo} && uv run "
                      f"{' '.join(surface.command)}")
                print(f"  {'':<10} ({surface.note})")

    print()
    print("Both front ends drawing one topology, in one terminal:")
    print("  uv run qm demo --side-by-side")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qm dashboard",
        description=("Say what of the surfaces is up, and start what is not. "
                     "qmcp holds the work; codecartographer is its front end "
                     "on the web and dossier its front end in a terminal."),
        epilog=("With no options this changes nothing -- it reports, and "
                "prints the command for anything that is not running."),
    )
    parser.add_argument(
        "--start", metavar="NAME", action="append", dest="to_start",
        choices=[s.name for s in SURFACES],
        help=("bring this surface up in its own process; repeatable. A "
              "terminal front end is refused, because a detached terminal "
              "draws where nobody is looking"))
    parser.add_argument(
        "--stop", metavar="NAME", action="append", dest="to_stop",
        choices=[s.name for s in SURFACES],
        help="stop a surface this command started, by the pid it recorded")
    parser.add_argument(
        "--start-registered", action="store_true",
        help=("start every surface whose repository this machine has "
              "registered (`qm instances register`) and is not already up"))
    parser.add_argument(
        "--from", metavar="NAME=PATH", action="append", dest="sources",
        help=("run this surface from the checkout at PATH, a worktree holding "
              "a branch, in place of the clone beside this one; repeatable. "
              "It applies to --start and --start-registered"))
    parser.add_argument(
        "--wait", type=float, default=WAIT, metavar="SECONDS",
        help=(f"how long a start waits for its port to answer before saying "
              f"it did not (default {WAIT:g})"))
    parser.add_argument(
        "--json", action="store_true", dest="as_json",
        help="the status table as one JSON document")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        sources = checkouts(args.sources)
    except ValueError as refused:
        parser.error(str(refused))

    if args.as_json:
        started = running()
        wanted = registered()
        print(json.dumps({
            s.name: {"repository": s.repo, "role": s.role, "port": s.port,
                     "constant": s.constant, "detachable": s.detachable,
                     "owner_starts": s.owner_starts,
                     "command": " ".join(s.command),
                     "without_docker": " ".join(s.without_docker) or None,
                     "health": s.health,
                     "present": repo_of(s) is not None,
                     "listening": listening(s.port),
                     "started_here": (s.name in started
                                      and still_ours(started[s.name])),
                     "started_from": (started[s.name].get("repo")
                                      if s.name in started
                                      and still_ours(started[s.name]) else None),
                     "registered": s.repo in wanted}
            for s in SURFACES}, indent=2))
        return 0

    status = 0
    for name in args.to_stop or []:
        ok, detail = stop(name)
        print(f"{name}: {detail}")
        status = status or (0 if ok else 1)

    for name in args.to_start or []:
        surface = BY_NAME[name]
        repo = sources.get(name) or repo_of(surface)
        if repo is None:
            print(f"{name}: {surface.repo} is not beside this clone")
            status = 1
            continue
        ok, detail = start(surface, repo, args.wait)
        print(f"{name}: {detail}")
        status = status or (0 if ok else 1)

    if args.start_registered:
        status = start_registered(args.wait, sources) or status

    if args.to_start or args.to_stop or args.start_registered:
        print()

    report()
    return status


if __name__ == "__main__":
    sys.exit(main())
