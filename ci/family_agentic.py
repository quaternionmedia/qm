#!/usr/bin/env python3
"""The agentic seam, one row per family: does a qmcp read this family's hub?

    uv run qm family-suite --hub irl=http://127.0.0.1:8000
    uv run qm family-suite --family performing --hub performing=http://127.0.0.1:18400

`qm family-suite` prints these rows after its tiers. A row is `reached` or
`not reached`, with what it would take, and never passing by default.

A family with a hub (`--hub FAMILY=URL` names where it answers) is asked this:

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
without `--pull` asks nothing that changes it. Nothing here starts a hub.

Advisory, and local only, as `qm family-suite` is: it runs sibling clones.
"""

from __future__ import annotations

import contextlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SEARCH_ROOTS = (ROOT.parent, ROOT.parent.parent)

HUBLESS = ("core",)
"""The families whose row asks no hub."""

READS = ("family_identity", "family_deliveries", "family_member")
STARTS_WITHIN = 60.0  # seconds a qmcp has to answer after it is started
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
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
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
                         f"--hub {family}=<its URL>")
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


def rows(document: dict, wanted: set[str], hubs: dict[str, str], *,
         families: tuple[str, ...] = ("irl", "performing", "core"),
         hub: Callable[..., str] = hub_row,
         hubless: Callable[..., str] = hubless_row) -> list[dict]:
    """One row per family of `families` the batch wanted."""
    found = []
    for family in families:
        if family not in wanted:
            continue
        try:
            verdict = (hubless(family) if family in HUBLESS
                       else hub(family, document, hubs.get(family)))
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


def render(found: list[dict]) -> list[str]:
    return [f"  {'reached    ' if row['reached'] else 'not reached'}  {row['family']:11} "
            f"{row['verdict']}" for row in found]


if __name__ == "__main__":
    sys.exit("run this as `uv run qm family-suite`; it prints these rows after its tiers")
