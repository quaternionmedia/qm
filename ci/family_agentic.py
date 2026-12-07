#!/usr/bin/env python3
"""The agentic seam, one row per family: does a qmcp read this family's hub?

    uv run qm family-suite --hub irl=http://127.0.0.1:8000
    uv run qm family-suite --family performing --hub performing=http://127.0.0.1:18400
    uv run qm family-suite --family irl --start irl
    uv run qm family-suite --family irl --start irl=<a checkout of apothecary>

`qm family-suite` prints these rows after its tiers. A row is `reached` or
`not reached`, with what it would take, and never passing by default.

A family's hub is one that is already up (`--hub FAMILY=URL` names where it
answers) or the family's exemplar started for the run (`--start FAMILY`, for a
family `EXEMPLARS` names). Either way the row asks this:

  1. the hub answers `GET /family/identity`, for a family that is the row's or
     within it;
  2. a qmcp started for the run, on a port the machine picks, with a database
     and a run directory of its own and settings that name only this hub,
     publishes the family tools;
  3. `family_identity`, `family_deliveries` and `family_member` each answer
     through `POST /v1/tools/{name}`, and each call's row names its door;
  4. `hearth check --hub URL` conforms, run from the hearth clone.

`core` keeps no hub. Its row starts the same qmcp, makes one call and reads
the row's door; whether codecartographer's window lists that row is not asked
here, so the row is `not reached` and says so.

What no row asks: the doors that are not the HTTP route, `family_fire`, a turn
of the Agent Host Protocol, a turn on a local model, and a hub's push members'
own state. qmcp's suite holds the first three against its own hubs.

Every read is a GET to the hub. `hearth check --hub` without `--fire` and
without `--pull` asks nothing that changes it.

`--start FAMILY` runs the exemplar's own serve command from a checkout on this
disk: the sibling clone, or the one `--start FAMILY=CHECKOUT` names. The
exemplar gets a port the machine picks and a state directory of its own, and
is stopped with every process it started when the row is done. The row names
the checkout's commit. Nothing here creates a checkout, switches one or
installs into one: a checkout that does not carry the hub, or has no
environment, is `not reached` with what it would take.

Advisory, and local only, as `qm family-suite` is: it runs sibling clones.
"""

from __future__ import annotations

import contextlib
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parent.parent
SEARCH_ROOTS = (ROOT.parent, ROOT.parent.parent)

HUBLESS = ("core",)
"""The families whose row asks no hub."""


class Exemplar(NamedTuple):
    """How a family's exemplar is started for a run."""

    repo: str
    carries: str
    """A path the checkout holds when it serves the family's hub."""
    serve: tuple[str, ...]
    """The arguments after the checkout's interpreter; `{port}` is the port."""
    state: str
    """The environment variable that names where the exemplar keeps its state."""
    prefix: str
    """Every inherited variable that starts with this is dropped."""


EXEMPLARS = {
    "irl": Exemplar(
        repo="apothecary", carries="apothecary/family/hub.py",
        serve=("-m", "apothecary", "serve", "--simulated", "--port", "{port}"),
        state="APOTHECARY_CACHE_DIR", prefix="APOTHECARY_"),
}
"""The families whose exemplar this can start. apothecary runs with simulated
machines, so no serial port is opened and its state is the run's own."""

READS = ("family_identity", "family_deliveries", "family_member")
STARTS_WITHIN = 60.0  # seconds a qmcp has to answer after it is started
EXEMPLAR_STARTS_WITHIN = 120.0  # seconds an exemplar has to answer as a hub
ASK_SECONDS = 30.0

NOT_ASKED = ("not asked here: the MCP and toolset doors, family_fire, a protocol turn "
             "and a turn on a local model")


class NotReached(Exception):
    """A row could not be evaluated; the message is what it would take."""


def clone_of(name: str) -> Path | None:
    for root in SEARCH_ROOTS:
        candidate = root / name
        if (candidate / ".git").exists():
            return candidate
    return None


def python_of(clone: Path) -> Path | None:
    """The interpreter of a clone's own environment, or None when it has none."""
    for relative in ("Scripts/python.exe", "bin/python"):
        found = clone / ".venv" / relative
        if found.is_file():
            return found
    return None


def families_within(document: dict, family: str) -> set[str]:
    """`family`, and every family the record places within it, at any depth."""
    outer = {f["name"]: f.get("within") for f in document["families"]}
    found = {family}
    for name in outer:
        at: str | None = name
        while at is not None:
            if at == family:
                found.add(name)
                break
            at = outer.get(at)
    return found


def fetch(url: str, body: dict | None = None, timeout: float = ASK_SECONDS) -> Any:
    """The JSON a URL answers, with `body` posted as JSON when there is one.

    Raises `NotReached` naming the URL when nothing usable answers.
    """
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as refused:
        raise NotReached(f"{url} answered {refused.code}") from None
    except (OSError, ValueError) as exc:
        raise NotReached(f"nothing usable answers at {url} ({type(exc).__name__})") from None


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def stop(process: subprocess.Popen) -> None:
    """Stop a process this started and every process it started in turn."""
    if process.poll() is None and os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)],
                       capture_output=True, check=False, timeout=30)
    elif process.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=15)


def commit_of(checkout: Path) -> str:
    """The short name of the commit a checkout is at, or `an unknown commit`."""
    done = subprocess.run(["git", "-C", str(checkout), "rev-parse", "--short", "HEAD"],
                          capture_output=True, encoding="utf-8", errors="replace",
                          timeout=30, check=False)
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() \
        else "an unknown commit"


@contextlib.contextmanager
def serving_exemplar(family: str, checkout: Path | None = None, *,
                     exemplars: dict[str, Exemplar] | None = None,
                     clones: Callable[[str], Path | None] = clone_of,
                     interpreter: Callable[[Path], Path | None] = python_of,
                     within: float = EXEMPLAR_STARTS_WITHIN) -> Iterator[tuple[str, str]]:
    """`family`'s exemplar, serving for the run from `checkout` or from its
    sibling clone: a port the machine picks, a state directory of its own.
    Yields the hub's URL and what was started, as `<repository> at <commit>`.
    The process and every process it started are stopped on the way out.

    Raises `NotReached` when nothing here names the family's exemplar, the
    checkout does not carry the hub or has no environment, or nothing answers
    `GET /family/identity` in time.
    """
    exemplar = (EXEMPLARS if exemplars is None else exemplars).get(family)
    if exemplar is None:
        raise NotReached(f"nothing here starts a hub for {family}; start it and pass "
                         f"--hub {family}=<its URL>")
    checkout = checkout or clones(exemplar.repo)
    if checkout is None:
        raise NotReached(f"{exemplar.repo} is not on this disk")
    if not checkout.is_dir():
        raise NotReached(f"{checkout} is not a directory")
    name = f"{exemplar.repo} at {commit_of(checkout)}"
    if not (checkout / exemplar.carries).is_file():
        raise NotReached(f"{name} holds no {exemplar.carries}, so it serves no hub; pass "
                         f"--start {family}=<a checkout that does>")
    python = interpreter(checkout)
    if python is None:
        raise NotReached(f"{name} has no environment; run `uv sync` in that checkout")
    port = free_port()
    with tempfile.TemporaryDirectory(prefix="qm-exemplar-", ignore_cleanup_errors=True) as work:
        state = Path(work)
        environment = {key: value for key, value in os.environ.items()
                       if not key.startswith(exemplar.prefix)}
        environment[exemplar.state] = str(state / "state")
        log_at = state / "exemplar.log"
        log = log_at.open("w", encoding="utf-8")
        process = subprocess.Popen(
            [str(python), *(part.format(port=port) for part in exemplar.serve)],
            cwd=str(checkout), env=environment, stdout=log, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, **_OWN_GROUP)
        url = f"http://127.0.0.1:{port}"
        try:
            deadline = time.monotonic() + within
            while True:
                if process.poll() is not None:
                    log.flush()
                    said = log_at.read_text(encoding="utf-8", errors="replace").strip()
                    last = said.splitlines()[-1][:200] if said else "and said nothing"
                    raise NotReached(f"{name} exited {process.returncode} before it "
                                     f"answered as a hub: {last}")
                try:
                    fetch(f"{url}/family/identity", timeout=2.0)
                    break
                except NotReached:
                    if time.monotonic() > deadline:
                        raise NotReached(f"{name} did not answer /family/identity in "
                                         f"{within:g} s") from None
                    time.sleep(0.5)
            yield url, name
        finally:
            stop(process)
            log.close()


_OWN_GROUP: dict[str, Any] = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                              if os.name == "nt" else {"start_new_session": True})
"""What gives a started exemplar a process group of its own, so stopping it
stops what it started and nothing else."""


@contextlib.contextmanager
def serving_qmcp(clone: Path, hubs: dict[str, str]) -> Iterator[str]:
    """A qmcp from `clone`, serving for the run: a port the machine picks, a
    database and a run directory in a directory of its own, and settings that
    name `hubs` and nothing else. Yields its URL; the process is stopped on
    the way out.

    Raises `NotReached` when the clone has no environment or the server does
    not answer in time.
    """
    python = python_of(clone)
    if python is None:
        raise NotReached(f"{clone.name} has no environment; run `uv sync --all-extras` in it")
    port = free_port()
    with tempfile.TemporaryDirectory(prefix="qm-agentic-", ignore_cleanup_errors=True) as work:
        state = Path(work)
        environment = {name: value for name, value in os.environ.items()
                       if not name.startswith("QMCP_")}
        environment.update({
            "QMCP_HOST": "127.0.0.1", "QMCP_PORT": str(port),
            "QMCP_DATABASE_URL": f"sqlite+aiosqlite:///{(state / 'qmcp.db').as_posix()}",
            "QMCP_RUN_DIR": str(state / "run"),
            "QMCP_FAMILY_HUBS": json.dumps(hubs),
        })
        log = (state / "qmcp.log").open("w", encoding="utf-8")
        process = subprocess.Popen(
            [str(python), "-m", "qmcp", "serve", "--host", "127.0.0.1", "--port", str(port)],
            cwd=str(state), env=environment, stdout=log, stderr=subprocess.STDOUT)
        url = f"http://127.0.0.1:{port}"
        try:
            deadline = time.monotonic() + STARTS_WITHIN
            while True:
                if process.poll() is not None:
                    raise NotReached(f"the qmcp started from {clone.name} exited "
                                     f"{process.returncode} before it answered")
                try:
                    fetch(f"{url}/health", timeout=2.0)
                    break
                except NotReached:
                    if time.monotonic() > deadline:
                        raise NotReached(f"the qmcp started from {clone.name} did not answer "
                                         f"in {STARTS_WITHIN:g} s") from None
                    time.sleep(0.5)
            yield url
        finally:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=15)
            log.close()


def hearth_check(clone: Path, url: str) -> tuple[int, str]:
    """`hearth check --hub URL` from the hearth clone: its exit status and last line."""
    python = python_of(clone)
    if python is None:
        raise NotReached(f"{clone.name} has no environment; run `uv sync` in it")
    done = subprocess.run([str(python), "-m", "hearth.conformance", "check", "--hub", url],
                          capture_output=True, encoding="utf-8", errors="replace",
                          timeout=120, cwd=str(clone))
    lines = [line for line in (done.stdout or "").splitlines() if line.strip()]
    return done.returncode, (lines[-1] if lines else (done.stderr or "").strip()[-160:])


def call(qmcp: str, tool: str, params: dict) -> Any:
    """One tool's result through a qmcp's HTTP route. Raises `NotReached` with
    the tool's error when it has one."""
    answered = fetch(f"{qmcp}/v1/tools/{tool}", {"input": params})
    if answered.get("error"):
        raise NotReached(f"{tool} answered: {answered['error']}")
    return answered.get("result")


def doors_of(qmcp: str) -> list[tuple[str, Any]]:
    """Each call the qmcp recorded, oldest first: the tool and the door its row names."""
    rows = fetch(f"{qmcp}/v1/invocations?limit=500")["invocations"]
    return [(row.get("tool_name"), row.get("door")) for row in reversed(rows)]


def hub_row(family: str, document: dict, hub_url: str | None, *,
            clones: Callable[[str], Path | None] = clone_of,
            serving: Callable[[Path, dict[str, str]], Any] = serving_qmcp,
            check: Callable[[Path, str], tuple[int, str]] = hearth_check) -> str:
    """A hub family's row, evaluated: the verdict when every step held.

    Raises `NotReached` with what it would take at the first step that did not.
    """
    if not hub_url:
        raise NotReached(f"no hub was named; start the family's hub and pass "
                         f"--hub {family}=<its URL>"
                         + (f", or pass --start {family}" if family in EXEMPLARS else ""))
    hub_url = hub_url.rstrip("/")
    said = fetch(f"{hub_url}/family/identity")
    belongs = families_within(document, family)
    if not isinstance(said, dict):
        raise NotReached(f"the hub at {hub_url} answered its identity with {said!r}")
    if said.get("family") not in belongs:
        raise NotReached(f"the hub at {hub_url} says it coordinates {said.get('family')}, "
                         f"which the record does not place in {family}")
    qmcp_clone, hearth_clone = clones("qmcp"), clones("hearth")
    if qmcp_clone is None:
        raise NotReached("qmcp is not on this disk")
    if hearth_clone is None:
        raise NotReached("hearth is not on this disk, so nothing judges the hub")
    with serving(qmcp_clone, {family: hub_url}) as qmcp:
        published = {tool.get("name") for tool in fetch(f"{qmcp}/v1/tools")["tools"]}
        absent = [tool for tool in READS if tool not in published]
        if absent:
            raise NotReached(f"the qmcp clone's checkout publishes no {', '.join(absent)}; "
                             "check out a commit that carries the family tools")
        identity = call(qmcp, "family_identity", {"hub": family})
        if identity.get("hub") != said.get("hub") or identity.get("family") != said.get("family"):
            raise NotReached(f"family_identity answered {identity}, and the hub says {said}")
        listed = call(qmcp, "family_deliveries", {"hub": family})
        members = sorted(listed.get("members") or {})
        for member in members:
            call(qmcp, "family_member", {"hub": family, "name": member})
        doors = doors_of(qmcp)
    expected = 2 + len(members)
    if len(doors) != expected or any(door != "http" for _, door in doors):
        raise NotReached(f"{expected} calls were made through the HTTP route, and the rows "
                         f"name: {doors}; the qmcp clone's checkout may not record a door")
    status, last = check(hearth_clone, hub_url)
    if status != 0:
        raise NotReached(f"hearth check --hub {hub_url} exited {status}: {last}")
    return (f"{said.get('hub')} ({said.get('family')}) read through a qmcp started for the "
            f"run: its identity, its deliveries and {len(members)} member(s); each call's row "
            f"names its door; hearth check --hub conforms. {NOT_ASKED[0].upper()}{NOT_ASKED[1:]}")


def hubless_row(family: str, *, clones: Callable[[str], Path | None] = clone_of,
                serving: Callable[[Path, dict[str, str]], Any] = serving_qmcp) -> str:
    """A hubless family's row: qmcp's side is asked, and the row says what is
    not. Always raises `NotReached`, because the window's side is not asked."""
    qmcp_clone = clones("qmcp")
    if qmcp_clone is None:
        raise NotReached("qmcp is not on this disk")
    with serving(qmcp_clone, {}) as qmcp:
        call(qmcp, "echo", {"message": "the agentic seam"})
        doors = doors_of(qmcp)
    if doors != [("echo", "http")]:
        raise NotReached(f"one call was made through the HTTP route, and the rows name: "
                         f"{doors}; the qmcp clone's checkout may not record a door")
    raise NotReached(f"{family} keeps no hub. A qmcp started for the run records a call's "
                     "door; whether codecartographer's window lists that row with its door "
                     "is not asked by anything yet, and the trio was not brought up")


def started_row(family: str, document: dict, checkout: Path | None, *,
                hub: Callable[..., str] = hub_row,
                starting: Callable[..., Any] = serving_exemplar) -> str:
    """A hub family's row, with its exemplar started for the run and stopped
    after it. The verdict opens with what was started."""
    with starting(family, checkout) as (url, name):
        return f"{name}, started for the run with a state directory of its own: " \
               f"{hub(family, document, url)}"


def rows(document: dict, wanted: set[str], hubs: dict[str, str],
         starts: dict[str, Path | None] | None = None, *,
         families: tuple[str, ...] = ("irl", "performing", "core"),
         hub: Callable[..., str] = hub_row,
         hubless: Callable[..., str] = hubless_row,
         started: Callable[..., str] = started_row) -> list[dict]:
    """One row per family of `families` the batch wanted. A family in `starts`
    has its exemplar started for the row; any other hub family is read where
    `hubs` says it answers."""
    found = []
    starts = starts or {}
    for family in families:
        if family not in wanted:
            continue
        try:
            if family in HUBLESS:
                verdict = hubless(family)
            elif family in starts:
                verdict = started(family, document, starts[family])
            else:
                verdict = hub(family, document, hubs.get(family))
            found.append({"family": family, "reached": True, "verdict": verdict})
        except NotReached as why:
            found.append({"family": family, "reached": False, "verdict": str(why)})
    return found


def parse_hubs(given: list[str]) -> dict[str, str]:
    """`FAMILY=URL` arguments as a mapping. Raises `ValueError` for one that is not."""
    hubs = {}
    for item in given:
        family, _, url = item.partition("=")
        if not family or not url.startswith(("http://", "https://")):
            raise ValueError(f"--hub takes FAMILY=URL, not {item!r}")
        hubs[family] = url
    return hubs


def parse_starts(given: list[str], hubs: dict[str, str]) -> dict[str, Path | None]:
    """`FAMILY` and `FAMILY=CHECKOUT` arguments as a mapping from the family to
    the checkout named, or to None for the sibling clone. Raises `ValueError`
    for a family that `hubs` also names, since a row reads one hub."""
    starts: dict[str, Path | None] = {}
    for item in given:
        family, _, checkout = item.partition("=")
        if not family:
            raise ValueError(f"--start takes FAMILY or FAMILY=CHECKOUT, not {item!r}")
        if family in hubs:
            raise ValueError(f"{family} is named by --hub and by --start; a row reads one hub")
        starts[family] = Path(checkout) if checkout else None
    return starts


def render(found: list[dict]) -> list[str]:
    return [f"  {'reached    ' if row['reached'] else 'not reached'}  {row['family']:11} "
            f"{row['verdict']}" for row in found]


if __name__ == "__main__":
    sys.exit("run this as `uv run qm family-suite`; it prints these rows after its tiers")
