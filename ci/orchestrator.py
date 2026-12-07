#!/usr/bin/env python3
"""Is this machine ready to orchestrate sessions, agents and other machines?

    uv run qm orchestrator                  # report, and change nothing
    uv run qm orchestrator --start          # start the harness first, if it is down
    uv run qm orchestrator --peer NAME      # also ask another machine's harness; repeatable
    uv run qm orchestrator --check          # exit non-zero when a row is not ready

It prints one row for each thing an orchestrating machine needs, `ready` or
`not ready` with what it would take:

  harness   the harness answers its health route on its declared port, on
            this machine's loopback, and says it is that port's
  tools     it publishes tools, and marks the ones that only read
  queue     its human queue can be read; the row says how many requests wait
  inbox     its instruction inbox can be read; the row says how many have
            not ended
  model     the harness's own check finds a local model served
  peer      one row per `--peer`: that machine's harness, asked over a secure
            shell connection that forwards its loopback port for the call

Every request is a read. The queue is read as a list and never one request at
a time, because reading one expires it
(`records/DRAFT-monitoring-seam-and-instance-identity.md`). No instruction is
recorded and no model is asked anything.

`--start` runs `qm dashboard --start harness` and nothing else. This starts no
model, installs nothing, joins no network, makes no key and changes no
setting: a row that needs one of those says so and leaves it to a person.

A peer is the name a secure shell client on this machine already knows. The
harness answers its own loopback only and asks for no account, so it is never
reached across a network directly
(`records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md` §2): the
connection carries the login, and the forward lasts as long as the question.

Local and advisory. It reads this machine and the peers named, so it says
different things on two machines.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dashboard  # noqa: E402

HARNESS = next(s for s in dashboard.SURFACES if s.name == "harness")
ASK_SECONDS = 10.0
CONNECTS_WITHIN = 20.0  # seconds a forwarded connection has to carry an answer
ENDED = ("refused", "unanswered", "done", "failed")
"""The states an instruction ends in. Any other is still open."""


class NotReady(Exception):
    """A row is not ready; the message is what it would take."""


def fetch(url: str, timeout: float = ASK_SECONDS) -> Any:
    """The JSON a URL answers. Raises `NotReady` naming the URL otherwise."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as refused:
        raise NotReady(f"{url} answered {refused.code}") from None
    except (OSError, ValueError) as exc:
        raise NotReady(f"nothing usable answers at {url} ({type(exc).__name__})") from None


def harness_row(url: str, port: int) -> str:
    try:
        said = fetch(f"{url}/health")
    except NotReady as why:
        raise NotReady(f"{why}; run `uv run qm orchestrator --start`") from None
    if not isinstance(said, dict) or said.get("status") != "healthy":
        raise NotReady(f"{url}/health answered {said!r}, which is not a healthy harness")
    if said.get("port") not in (None, port):
        raise NotReady(f"what answers at {url} says it serves port {said.get('port')}, "
                       f"so it is another instance's answer")
    return f"answers at {url}, started {said.get('started_at', 'at a time it does not say')}"


def tools_row(url: str) -> str:
    tools = fetch(f"{url}/v1/tools").get("tools") or []
    if not tools:
        raise NotReady("the harness publishes no tools")
    marked = [tool for tool in tools if tool.get("reads_only") is True]
    if not any("reads_only" in tool for tool in tools):
        raise NotReady(f"{len(tools)} tools are published and none says whether it only "
                       "reads; the harness's checkout predates that mark")
    return f"{len(tools)} published, {len(marked)} marked as only reading"


def queue_row(url: str) -> str:
    waiting = fetch(f"{url}/v1/human/requests?status=pending").get("requests")
    if not isinstance(waiting, list):
        raise NotReady("the human queue did not answer a list")
    return ("nobody is waiting on a person" if not waiting
            else f"{len(waiting)} request(s) wait on a person: `uv run qmcp human` in qmcp")


def inbox_row(url: str) -> str:
    rows = fetch(f"{url}/v1/instructions").get("instructions")
    if not isinstance(rows, list):
        raise NotReady("the instruction inbox did not answer a list")
    still = [row for row in rows if row.get("status") not in ENDED]
    return f"{len(rows)} recorded, {len(still)} still open"


def model_row(repo: Path | None,
              run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> str:
    """Whether the harness's own check finds a local model served. The check
    is the harness's, so what counts as a model service is its to say."""
    if repo is None:
        raise NotReady("the harness's clone is not on this disk")
    try:
        done = run(["uv", "run", "qmcp", "localmodel", "check"], cwd=str(repo),
                   capture_output=True, encoding="utf-8", errors="replace", timeout=180)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise NotReady(f"`qmcp localmodel check` did not finish ({type(exc).__name__})") from None
    served = [line.split(":", 1)[1].strip() for line in (done.stdout or "").splitlines()
              if line.strip().startswith("served:")]
    if done.returncode != 0 or not served or served[0].lower().startswith(("no", "nothing")):
        raise NotReady("no local model is served; `uv run qmcp localmodel plan` in qmcp "
                       "prints what a person would run")
    return f"served: {served[0]}; it was asked nothing"


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@contextlib.contextmanager
def forwarded(peer: str, port: int, *, client: str | None = None,
              within: float = CONNECTS_WITHIN) -> Iterator[str]:
    """A peer's loopback `port`, on a loopback port here for as long as the
    block runs. The client never asks for a password: a peer that would need
    one typed is `not ready`.

    Raises `NotReady` when there is no client, or the connection ends or
    carries nothing in time.
    """
    client = client or shutil.which("ssh")
    if client is None:
        raise NotReady("no secure shell client is on this machine's path")
    here = free_port()
    process = subprocess.Popen(
        [client, "-N", "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes",
         "-o", f"ConnectTimeout={int(within)}",
         "-L", f"127.0.0.1:{here}:127.0.0.1:{port}", peer],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + within
        while True:
            if process.poll() is not None:
                said = (process.stderr.read() or b"").decode("utf-8", "replace").strip()
                last = said.splitlines()[-1][:160] if said else "and said nothing"
                raise NotReady(f"the connection to {peer} ended ({process.returncode}): {last}")
            with socket.socket() as probe:
                probe.settimeout(0.5)
                if probe.connect_ex(("127.0.0.1", here)) == 0:
                    break
            if time.monotonic() > deadline:
                raise NotReady(f"the connection to {peer} carried nothing in {within:g} s")
            time.sleep(0.3)
        yield f"http://127.0.0.1:{here}"
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
        if process.stderr:
            process.stderr.close()


def peer_row(peer: str, port: int, *, forwarding: Callable[..., Any] = forwarded) -> str:
    """Another machine's harness, asked through a forward of its loopback."""
    with forwarding(peer, port) as url:
        try:
            said = fetch(f"{url}/health")
        except NotReady:
            raise NotReady(f"{peer} was reached and nothing answers on its loopback port "
                           f"{port}; start its harness there") from None
        if not isinstance(said, dict) or said.get("status") != "healthy":
            raise NotReady(f"{peer}'s port {port} answered {said!r}")
        waiting = fetch(f"{url}/v1/human/requests?status=pending").get("requests") or []
    return (f"its harness answers, started {said.get('started_at', 'at a time it does not say')}; "
            f"{len(waiting)} request(s) wait on a person there")


def rows(url: str, port: int, repo: Path | None, peers: list[str], *,
         model: Callable[..., str] = model_row,
         peer: Callable[..., str] = peer_row) -> list[dict]:
    """Every row, evaluated. A row after a harness that does not answer is not
    asked, and says so, apart from the model and the peers, which need none."""
    asked: list[tuple[str, Callable[[], str]]] = [
        ("harness", lambda: harness_row(url, port)),
        ("tools", lambda: tools_row(url)),
        ("queue", lambda: queue_row(url)),
        ("inbox", lambda: inbox_row(url)),
        ("model", lambda: model(repo)),
    ]
    asked += [(f"peer {name}", lambda name=name: peer(name, port)) for name in peers]
    found, down = [], False
    for name, ask in asked:
        if down and name in ("tools", "queue", "inbox"):
            found.append({"row": name, "ready": False,
                          "verdict": "not asked: the harness does not answer"})
            continue
        try:
            found.append({"row": name, "ready": True, "verdict": ask()})
        except NotReady as why:
            found.append({"row": name, "ready": False, "verdict": str(why)})
            down = down or name == "harness"
    return found


def render(found: list[dict]) -> list[str]:
    return [f"  {'ready    ' if row['ready'] else 'not ready'}  {row['row']:14} {row['verdict']}"
            for row in found]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", action="store_true",
                        help="start the harness first, if it does not answer")
    parser.add_argument("--peer", action="append", default=[], metavar="NAME",
                        help="a machine this one's secure shell client knows; repeatable")
    parser.add_argument("--check", action="store_true",
                        help="exit non-zero when a row is not ready")
    args = parser.parse_args(argv)

    url = f"http://127.0.0.1:{HARNESS.port}"
    if args.start and not dashboard.listening(HARNESS.port):
        dashboard.main(["--start", "harness"])
    found = rows(url, HARNESS.port, dashboard.repo_of(HARNESS), args.peer)
    print("THIS MACHINE, AS AN ORCHESTRATOR")
    print("=" * 64)
    for line in render(found):
        print(line)
    if not args.peer:
        print("\nNo peer was named, so no other machine was asked. "
              "`handbook/handoffs/a-machine-that-orchestrates-others.md` says what a peer needs.")
    return 1 if (args.check and not all(row["ready"] for row in found)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
