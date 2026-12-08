#!/usr/bin/env python3
"""Is this machine ready to orchestrate sessions, agents and other machines?

    uv run qm orchestrator                  # report, and change nothing
    uv run qm orchestrator --start          # start the harness first, if it is down
    uv run qm orchestrator --peer NAME      # also ask another machine's harness; repeatable
    uv run qm orchestrator --check          # exit non-zero when a row is not ready
    uv run qm orchestrator --expect NAME    # give a machine that will dial in a port here
    uv run qm orchestrator --watch          # say when an expected machine arrives or leaves
    uv run qm orchestrator --join DEST --as PORT   # on that machine: dial in, until stopped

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

A machine that comes and goes dials in. `--expect NAME` writes NAME and a
loopback port on this machine into the file of expected machines
(`~/.qm/peers.json`, or `--peers PATH`), and prints the command that machine
runs and the options a person puts before its key. `--join DEST --as PORT`,
run on that machine, holds a secure shell connection to DEST that hands its
harness's loopback port back to PORT on DEST's loopback, until it is stopped
or the connection ends. The report then lists every expected machine as
`here` or `away`, and `--watch` repeats the question every `--every` seconds
and prints a line when one arrives, leaves, or answers with a harness started
at another time. An expected machine that is away is not a row and `--check`
does not count it. This machine needs a secure shell server for any of it,
and running one is a person's.

Local and advisory. It reads this machine and the peers named, so it says
different things on two machines.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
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
PEERS = Path.home() / ".qm" / "peers.json"
ANSWERS_WITHIN = 3.0  # seconds a machine that dialled in has to answer one question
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


def expected(path: Path) -> dict[str, int]:
    """The machines expected to dial in, name -> the loopback port here each
    was given. No file is no machines."""
    if not path.is_file():
        return {}
    try:
        said = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise NotReady(f"{path} is not JSON") from None
    if not isinstance(said, dict) or not all(
            isinstance(port, int) and not isinstance(port, bool) for port in said.values()):
        raise NotReady(f"{path} does not hold names against ports")
    return said


def expect(name: str, path: Path, *, pick: Callable[[], int] = free_port) -> int:
    """The port NAME dials in to, written to the file when NAME is new. A name
    already in the file keeps its port, because a person has put that port
    beside the machine's key."""
    known = expected(path)
    if name not in known:
        port = pick()
        while port in known.values():
            port = pick()
        known[name] = port
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(known, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return known[name]


def here(port_here: int, port: int) -> str | None:
    """When the harness behind a dialled-in port says it started, or None when
    no harness of that port answers there."""
    try:
        said = fetch(f"http://127.0.0.1:{port_here}/health", timeout=ANSWERS_WITHIN)
    except NotReady:
        return None
    if not isinstance(said, dict) or said.get("status") != "healthy":
        return None
    if said.get("port") not in (None, port):
        return None
    return str(said.get("started_at", "at a time it does not say"))


def present(known: dict[str, int], port: int, *,
            ask: Callable[[int, int], str | None] = here) -> dict[str, str]:
    """The expected machines that answer now, name -> when its harness started."""
    found = {name: ask(port_here, port) for name, port_here in known.items()}
    return {name: started for name, started in found.items() if started is not None}


def changes(before: dict[str, str], now: dict[str, str]) -> list[str]:
    """One line for each machine that arrived, left, or answers with a harness
    started at another time."""
    said = [f"arrived    {name}, its harness started {now[name]}"
            for name in sorted(now.keys() - before.keys())]
    said += [f"left       {name}" for name in sorted(before.keys() - now.keys())]
    said += [f"restarted  {name}, its harness started {now[name]}"
             for name in sorted(now.keys() & before.keys()) if now[name] != before[name]]
    return said


def standing(known: dict[str, int], now: dict[str, str]) -> list[str]:
    return [f"  {'here' if name in now else 'away'}  {name:14} port {known[name]} here"
            + (f", its harness started {now[name]}" if name in now else "")
            for name in sorted(known)]


def watch(path: Path, port: int, every: float, *, passes: int | None = None,
          sleep: Callable[[float], None] = time.sleep, say: Callable[[str], None] = print,
          ask: Callable[[int, int], str | None] = here) -> None:
    """Ask every expected machine each `every` seconds, and say what changed.
    The file is read on every pass, so a machine expected while this runs is
    asked from the next one."""
    before: dict[str, str] | None = None
    done = 0
    while passes is None or done < passes:
        try:
            known = expected(path)
        except NotReady as why:
            say(f"not asked: {why}")
            known = {}
        now = present(known, port, ask=ask)
        if before is None:
            for line in standing(known, now) or ["  no machine is expected: `--expect NAME`"]:
                say(line)
        else:
            stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
            for line in changes(before, now):
                say(f"{stamp}  {line}")
        before, done = now, done + 1
        if passes is None or done < passes:
            sleep(every)


def join(dest: str, port_here: int, port: int, *, client: str | None = None,
         run: Callable[[list[str]], int] = subprocess.call) -> int:
    """Hold a connection to DEST that hands this machine's harness port back to
    `port_here` on DEST's loopback. Returns the client's exit status when the
    connection ends."""
    client = client or shutil.which("ssh")
    if client is None:
        raise NotReady("no secure shell client is on this machine's path")
    return run([client, "-N", "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes",
                "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=3",
                "-R", f"127.0.0.1:{port_here}:127.0.0.1:{port}", dest])


def invitation(name: str, port_here: int) -> list[str]:
    """What a person and the arriving machine each need, with the port filled in."""
    return [
        f"{name} dials in to port {port_here} on this machine's loopback.",
        "",
        "Before its public key, in this machine's list of authorised keys, a person puts:",
        f'  restrict,port-forwarding,permitlisten="127.0.0.1:{port_here}",'
        f'permitopen="127.0.0.1:{port_here}",command="exit"',
        "",
        f"On {name}, in its qm clone, with this machine's account and private address:",
        f"  uv run qm orchestrator --start --join ACCOUNT@ADDRESS --as {port_here}",
    ]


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
    parser.add_argument("--expect", metavar="NAME",
                        help="give a machine that will dial in a port here, and print what it runs")
    parser.add_argument("--watch", action="store_true",
                        help="keep asking the expected machines and say who arrives and leaves")
    parser.add_argument("--every", type=float, default=10.0, metavar="SECONDS",
                        help="how often --watch asks (default 10)")
    parser.add_argument("--join", metavar="DEST",
                        help="on a machine that dials in: the orchestrating machine, as its "
                             "secure shell client names it")
    parser.add_argument("--as", dest="port_there", type=int, metavar="PORT",
                        help="with --join: the port --expect gave this machine")
    parser.add_argument("--peers", type=Path, default=PEERS, metavar="PATH",
                        help="the file of expected machines (default ~/.qm/peers.json)")
    args = parser.parse_args(argv)
    if bool(args.join) != (args.port_there is not None):
        parser.error("--join and --as are given together")

    if args.expect:
        try:
            given = expect(args.expect, args.peers)
        except NotReady as why:
            print(f"not written: {why}", file=sys.stderr)
            return 1
        print("\n".join(invitation(args.expect, given)))
        return 0

    url = f"http://127.0.0.1:{HARNESS.port}"
    if args.start and not dashboard.listening(HARNESS.port):
        dashboard.main(["--start", "harness"])
    if args.join:
        if not dashboard.listening(HARNESS.port):
            print(f"nothing answers on port {HARNESS.port} here, so there is no harness to hand "
                  "over; add --start", file=sys.stderr)
            return 1
        print(f"Dialling in to {args.join}; this machine's harness is port {args.port_there} "
              "there until this is stopped.")
        try:
            ended = join(args.join, args.port_there, HARNESS.port)
        except NotReady as why:
            print(f"not joined: {why}", file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            print("Left.")
            return 0
        print(f"The connection ended ({ended}).")
        return ended
    if args.watch:
        print("MACHINES EXPECTED TO DIAL IN")
        print("=" * 64)
        try:
            watch(args.peers, HARNESS.port, args.every)
        except KeyboardInterrupt:
            pass
        return 0
    found = rows(url, HARNESS.port, dashboard.repo_of(HARNESS), args.peer)
    print("THIS MACHINE, AS AN ORCHESTRATOR")
    print("=" * 64)
    for line in render(found):
        print(line)
    try:
        known = expected(args.peers)
        listed = standing(known, present(known, HARNESS.port))
    except NotReady as why:
        listed = [f"  not asked: {why}"]
    if listed:
        print("\nMACHINES EXPECTED TO DIAL IN")
        print("\n".join(listed))
    elif not args.peer:
        print("\nNo machine is expected and no peer was named, so no other machine was asked. "
              "`handbook/handoffs/a-machine-that-orchestrates-others.md` says what one needs.")
    return 1 if (args.check and not all(row["ready"] for row in found)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
