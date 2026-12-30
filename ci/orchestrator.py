#!/usr/bin/env python3
"""Is this machine ready to orchestrate sessions, agents and other machines?

    uv run qm orchestrator                  # report, and change nothing
    uv run qm orchestrator --start          # start the harness first, if it is down
    uv run qm orchestrator --peer NAME      # also ask another machine's harness; repeatable
    uv run qm orchestrator --check          # exit non-zero when a row is not ready
    uv run qm orchestrator --expect NAME    # give a machine that will dial in a port here
    uv run qm orchestrator --watch          # say when an expected machine arrives or leaves
    uv run qm orchestrator --join DEST --as PORT   # on that machine: dial in, until stopped
    uv run qm orchestrator --listen ADDRESS/PREFIX # say where machines dial in, and print the plan
    uv run qm orchestrator --cookbook       # walk a machine arriving and leaving, offline
    uv run qm orchestrator --requirements   # check the versioned requirements and tally them
    uv run qm orchestrator --window NAME    # open a web window on an expected machine's harness
    uv run qm orchestrator --close NAME     # stop that window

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
does not count it.

`--listen ADDRESS/PREFIX` names the private address machines dial in to, with
its network's prefix, keeps it with this account's name in `~/.qm/listener.json`
(or `--listener PATH`), and prints the plan: the lines that install a secure
shell server on that address and no other, pass its port from that network
alone, and make the list of authorised keys. It runs none of them; each
changes who can reach the machine and is a person's to run. A plan is written
for Windows and for no other platform. Once an address is kept, the report
gains a `listener` row: a secure shell server answers on that address, and
none answers on loopback, which one confined to the address would not.
`--expect` then prints the join command with the account and address filled.

`--cookbook` walks a machine being expected, arriving, restarting its harness
and leaving, against a stand-in harness on this machine's loopback and a file
of expected machines made for the run. It dials nothing, needs no server, and
checks each line the watch prints.

`--requirements` reads `ci/orchestration.yaml`, the requirements this command
holds, written down under one version. It checks that each rests on what its
kind calls for, that a name a `stated` one cites is in the file it cites, and
that the set matches its seal; then it prints the tally by role, by kind, by
whose each is and by what checks it. It exits non-zero on any finding.

`--window NAME` starts the web front end on a port the machine picks, reading
the harness of the expected machine NAME through its port here, and prints
where to look. The window on this machine's own harness is `qm dashboard
--start web`; this is one more beside it for each machine watched, so each
harness's interactions are read in a window of their own and never mixed.
`--from PATH` runs the front end from another checkout. `--close NAME` stops
it, by the pid recorded when it started. A window started for a machine that
is away says the harness does not answer, and reads it once it does. The
window is also handed the event log this command writes, `--events` or the
default, so a front end that reads it shows that machine expected, arriving
and leaving beside its harness's rows.

Every interaction is also written as one line of JSON to the event log
(`~/.qm/orchestrator-events.jsonl`, or `--events PATH`): a machine expected,
an address kept, a report, each machine a watch finds here or away, each
arrival, departure and restart, a join and its end, and each step of the
cookbook. A line carries the time, the requirements' version, which option
wrote it, the kind of event, the machine where there is one, and the detail.
The log is appended to and never read by this command; a window that shows
the interactions reads it. A log that cannot be written is said once on
standard error and stops nothing.

Local and advisory. It reads this machine and the peers named, so it says
different things on two machines.
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import datetime
import getpass
import hashlib
import ipaddress
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dashboard  # noqa: E402

HARNESS = next(s for s in dashboard.SURFACES if s.name == "harness")
ASK_SECONDS = 10.0
CONNECTS_WITHIN = 20.0  # seconds a forwarded connection has to carry an answer
PEERS = Path.home() / ".qm" / "peers.json"
EVENTS = Path.home() / ".qm" / "orchestrator-events.jsonl"
REQUIREMENTS = Path(__file__).resolve().parent / "orchestration.yaml"
KINDS = {"stated": ("path", "name"), "derived": ("from",),
         "measured": ("command", "commit", "machine"), "unknown": ("measurement",)}
"""What each kind of requirement carries."""
LISTENER = Path.home() / ".qm" / "listener.json"
SSH_PORT = 22
ANSWERS_WITHIN = 3.0  # seconds a machine that dialled in has to answer one question
ENDED = ("refused", "unanswered", "done", "failed")
"""The states an instruction ends in. Any other is still open."""


class NotReady(Exception):
    """A row is not ready; the message is what it would take."""


def requirements(path: Path = REQUIREMENTS) -> dict:
    import yaml

    said = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(said, dict) or not isinstance(said.get("requirements"), list):
        raise NotReady(f"{path} holds no list of requirements")
    return said


def version(path: Path = REQUIREMENTS) -> str:
    """The version the requirements carry, or `unknown` when they cannot be read."""
    try:
        return str(requirements(path).get("version", "unknown"))
    except (OSError, ValueError, NotReady):
        return "unknown"


def seal(said: dict) -> str:
    """A digest of the requirements themselves, apart from the version and seal."""
    body = json.dumps(said["requirements"], sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]


def findings(said: dict, root: Path, siblings: Callable[[str], Path | None]) -> list[str]:
    """What is wrong with a set of requirements. Empty when nothing is."""
    found, seen = [], set()
    roles = set(said.get("roles") or {})
    for each in said["requirements"]:
        name = each.get("id", "(no id)")
        if name in seen:
            found.append(f"{name}: the id is used twice")
        seen.add(name)
        for key in ("needs", "whose", "checked_by"):
            if not each.get(key):
                found.append(f"{name}: says no `{key}`")
        if not each.get("roles") or not set(each["roles"]) <= roles:
            found.append(f"{name}: names a role the file does not define")
        if each.get("whose") not in ("person", "session"):
            found.append(f"{name}: is neither a person's nor a session's")
        kind, carries = each.get("kind"), each.get("carries") or {}
        if kind not in KINDS:
            found.append(f"{name}: has no kind; an empty one is `unknown`, with its measurement")
            continue
        missing = [key for key in KINDS[kind] if not carries.get(key)]
        if missing:
            found.append(f"{name}: is `{kind}` and carries no {', '.join(missing)}")
        elif kind == "stated":
            base = siblings(carries["repo"]) if carries.get("repo") else root
            if base is None:
                continue
            cited = base / carries["path"]
            if not cited.is_file():
                found.append(f"{name}: cites {carries['path']}, which is not there")
            elif carries["name"] not in cited.read_text(encoding="utf-8", errors="replace"):
                found.append(f"{name}: cites `{carries['name']}`, which {carries['path']} "
                             "does not hold")
    if said.get("seal") != seal(said):
        found.append(f"the requirements do not match their seal: under a new version they "
                     f"carry `seal: {seal(said)}`")
    return found


def tally(said: dict) -> list[str]:
    """The requirements counted by role, kind, whose and what checks each."""
    each = said["requirements"]

    def count(of: Callable[[dict], list[str]]) -> str:
        counted: dict[str, int] = {}
        for one in each:
            for key in of(one):
                counted[key] = counted.get(key, 0) + 1
        return ", ".join(f"{key} {n}" for key, n in sorted(counted.items()))

    unchecked = [one["id"] for one in each if one.get("checked_by") == "nothing"]
    unknown = [one["id"] for one in each if one.get("kind") == "unknown"]
    return [
        f"  requirements  {len(each)}, under version {said.get('version')}",
        f"  by role       {count(lambda one: one.get('roles') or [])}",
        f"  by kind       {count(lambda one: [one.get('kind') or 'none'])}",
        f"  whose         {count(lambda one: [one.get('whose') or 'nobody'])}",
        f"  checked by    {count(lambda one: [one.get('checked_by') or 'nothing'])}",
        "",
        "  Nothing checks: " + ", ".join(unchecked),
        "",
        "  Unknown, each with the measurement that would establish it:",
        *[f"    {one['id']}: {one['carries'].get('measurement', '(none written)')}"
          for one in each if one["id"] in unknown],
    ]


class Events:
    """The log of interactions, appended to one line at a time."""

    def __init__(self, path: Path | None, by: str, of: str) -> None:
        self.path, self.by, self.of, self.said = path, by, of, False

    def __call__(self, kind: str, machine: str | None = None, **detail: Any) -> None:
        if self.path is None:
            return
        line = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "version": self.of, "by": self.by, "kind": kind, "machine": machine,
                "detail": detail}
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as log:
                log.write(json.dumps(line, sort_keys=True) + "\n")
        except OSError as why:
            if not self.said:
                print(f"the event log is not written: {why}", file=sys.stderr)
            self.said = True


def silent(kind: str, machine: str | None = None, **detail: Any) -> None:
    """An event nobody is told."""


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


def changed(before: dict[str, str], now: dict[str, str]) -> list[tuple[str, str, str | None]]:
    """Each machine that arrived, left, or answers with a harness started at
    another time: what happened, its name, and the start time it now says."""
    said = [("arrived", name, now[name]) for name in sorted(now.keys() - before.keys())]
    said += [("left", name, None) for name in sorted(before.keys() - now.keys())]
    said += [("restarted", name, now[name])
             for name in sorted(now.keys() & before.keys()) if now[name] != before[name]]
    return said


def changes(before: dict[str, str], now: dict[str, str]) -> list[str]:
    """One line for each of those."""
    return [f"{what:10} {name}" + (f", its harness started {started}" if started else "")
            for what, name, started in changed(before, now)]


def standing(known: dict[str, int], now: dict[str, str]) -> list[str]:
    return [f"  {'here' if name in now else 'away'}  {name:14} port {known[name]} here"
            + (f", its harness started {now[name]}" if name in now else "")
            for name in sorted(known)]


def watch(path: Path, port: int, every: float, *, passes: int | None = None,
          sleep: Callable[[float], None] = time.sleep, say: Callable[[str], None] = print,
          ask: Callable[[int, int], str | None] = here,
          tell: Callable[..., None] = silent) -> None:
    """Ask every expected machine each `every` seconds, and say what changed.
    The file is read on every pass, so a machine expected while this runs is
    asked from the next one. `tell` is told each thing said, as an event."""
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
            for name in sorted(known):
                tell("here" if name in now else "away", name, port_here=known[name],
                     started_at=now.get(name))
        else:
            stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
            for line in changes(before, now):
                say(f"{stamp}  {line}")
            for what, name, started in changed(before, now):
                tell(what, name, started_at=started)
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


def listening_at(text: str) -> ipaddress.IPv4Interface:
    """ADDRESS/PREFIX as an interface. The prefix is asked for and not
    assumed, because the firewall rule is written from it."""
    try:
        if "/" not in text:
            raise ValueError
        return ipaddress.IPv4Interface(text)
    except ValueError:
        raise NotReady(f"{text!r} is not an address with its network's prefix, "
                       "as in 10.1.2.3/24") from None


def plan(at: ipaddress.IPv4Interface, platform: str = sys.platform) -> list[tuple[str, list[str]]]:
    """The steps that make this machine listen at `at`, each with its lines.
    Raises `NotReady` on a platform no plan is written for."""
    if platform != "win32":
        raise NotReady(
            "no plan is written for this platform. What one has to do: a secure shell "
            f"server listening on {at.ip} and no other address, accepting keys only; the "
            f"firewall passing its port from {at.network} alone; and a list of authorised keys")
    config = r"C:\ProgramData\ssh\sshd_config"
    keys = r"C:\ProgramData\ssh\administrators_authorized_keys"
    return [
        ("Install the server, without starting it",
         ["Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0"]),
        ("Write its configuration before its first start, the three lines first: the "
         "file it ships ends in a block that refuses a listen address written after it",
         [f"$head = \"ListenAddress {at.ip}`nPasswordAuthentication no`n"
          "PubkeyAuthentication yes`n\"",
          f"Set-Content -Path '{config}' -Encoding ascii -Value ($head + (Get-Content "
          r"'C:\Windows\System32\OpenSSH\sshd_config_default' -Raw))"]),
        ("Remove the rule the install may add, which passes every address",
         ["Remove-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -ErrorAction SilentlyContinue"]),
        (f"Pass the server's port from {at.network} alone",
         ["New-NetFirewallRule -Name 'sshd-private-network' -DisplayName 'Secure shell from "
          f"the private network' -Direction Inbound -Protocol TCP -LocalPort {SSH_PORT} "
          f"-LocalAddress {at.ip} -RemoteAddress {at.network} -Action Allow"]),
        ("Make the list of authorised keys, for administrators and the system alone. An "
         "administrator's account has its keys read from here, not from its own folder",
         [f"New-Item -ItemType File -Force '{keys}'",
          f"icacls '{keys}' /inheritance:r /grant 'Administrators:F' /grant 'SYSTEM:F'"]),
        ("Start it. Its start is left manual: started with the machine, it can come up "
         "before the private address exists, fail to listen and stop",
         ["Start-Service sshd"]),
    ]


def remember(path: Path, at: ipaddress.IPv4Interface, account: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"listen": str(at), "account": account}, indent=2) + "\n",
                    encoding="utf-8")


def remembered(path: Path) -> dict | None:
    """Where machines dial in, as `--listen` kept it, or None."""
    if not path.is_file():
        return None
    try:
        said = json.loads(path.read_text(encoding="utf-8"))
        listening_at(said["listen"])
        return {"listen": said["listen"], "account": str(said["account"])}
    except (ValueError, KeyError, TypeError, NotReady):
        raise NotReady(f"{path} does not say where machines dial in; "
                       "`--listen ADDRESS/PREFIX` writes it") from None


def greeting(address: str, port: int) -> bytes | None:
    """What answers first at an address, or None when nothing connects."""
    try:
        with socket.create_connection((address, port), timeout=ANSWERS_WITHIN) as link:
            link.settimeout(ANSWERS_WITHIN)
            try:
                return link.recv(64)
            except OSError:
                return b""
    except OSError:
        return None


def listener_row(kept: dict, *, greet: Callable[[str, int], bytes | None] = greeting) -> str:
    at = listening_at(kept["listen"])
    said = greet(str(at.ip), SSH_PORT)
    if said is None:
        raise NotReady(f"nothing answers at {at.ip} port {SSH_PORT}; "
                       f"`uv run qm orchestrator --listen {at}` prints what a person runs")
    if not said.startswith(b"SSH-"):
        raise NotReady(f"what answers at {at.ip} port {SSH_PORT} is not a secure shell server")
    if greet("127.0.0.1", SSH_PORT) is not None:
        raise NotReady(f"a server answers on loopback port {SSH_PORT} too, so it listens on "
                       f"more than {at.ip}")
    return f"a secure shell server answers at {at.ip} and not on loopback"


@contextlib.contextmanager
def stand_in(port_here: int, port: int, said: dict) -> Iterator[None]:
    """A loopback server that answers a harness's health route with `said`."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            sent = json.dumps({"status": "healthy", "port": port, **said}).encode("utf-8")
            self.send_response(200 if self.path == "/health" else 404)
            self.send_header("Content-Length", str(len(sent)))
            self.end_headers()
            self.wfile.write(sent)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port_here), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield
    finally:
        server.shutdown()
        server.server_close()


COOKED = ("away", "arrived", "restarted", "left")


def cookbook(say: Callable[[str], None] = print, tell: Callable[..., None] = silent) -> int:
    """Walk one machine through being expected, arriving, restarting its
    harness and leaving, and check what the watch says at each. Returns 0 when
    every line was the one the step calls for."""
    did = ["expected, and not yet dialled in",
           "its harness answers on its port here",
           "its harness answers with another start time",
           "nothing answers on its port here"]
    with tempfile.TemporaryDirectory() as made, contextlib.ExitStack() as held:
        path = Path(made) / "peers.json"
        port_here = expect("stand-in", path)
        tell("expected", "stand-in", port_here=port_here, stand_in=True)
        said: dict = {"started_at": "the first start"}
        heard: list[str] = []
        steps = iter([
            lambda: held.enter_context(stand_in(port_here, HARNESS.port, said)),
            lambda: said.update(started_at="the second start"),
            held.close,
        ])
        watch(path, HARNESS.port, 0, passes=len(COOKED), sleep=lambda _: next(steps)(),
              say=heard.append,
              tell=lambda kind, machine=None, **detail: tell(kind, machine, stand_in=True,
                                                             **detail))
    ok = len(heard) == len(COOKED)
    for number, (step, want) in enumerate(zip(did, COOKED), start=1):
        line = heard[number - 1] if number <= len(heard) else "(the watch said nothing)"
        good = want in line and "stand-in" in line
        ok = ok and good
        say(f"  step {number}: {step}")
        say(f"  [{'ok' if good else 'NOT OK'}]   {' '.join(line.split())}")
    tell("walked", "stand-in", ok=ok, stand_in=True)
    return 0 if ok else 1


HARNESS_ENV, EVENTS_ENV = "QMCP_URL", "QM_ORCHESTRATOR_EVENTS"
"""What the web front end reads its harness's address and the event log's
path from."""


def window(name: str, port_here: int, checkout: Path, *, log: Path | None = None,
           pick: Callable[[], int] = free_port,
           start: Callable[..., tuple[bool, str]] = dashboard.start) -> tuple[bool, str, int]:
    """Start a web front end that reads the harness behind `port_here`, on a
    port of its own. Returns whether it answers, what the start said, and its
    port. The harness's address, and the event log's path when `log` names
    one, reach the front end through its environment and are put back here
    whatever the start does."""
    web = dashboard.BY_NAME["web"]
    port = pick()
    one = dataclasses.replace(
        web, name=f"web-{name}", port=port,
        command=tuple(str(port) if part == str(web.port) else part for part in web.command))
    handed = {HARNESS_ENV: f"http://127.0.0.1:{port_here}"}
    if log is not None:
        handed[EVENTS_ENV] = str(log)
    kept = {key: os.environ.get(key) for key in handed}
    os.environ.update(handed)
    try:
        ok, said = start(one, checkout)
    finally:
        for key, value in kept.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return ok, said, port


def invitation(name: str, port_here: int, dest: str = "ACCOUNT@ADDRESS") -> list[str]:
    """What a person and the arriving machine each need, with the port filled in."""
    whose = ("with this machine's account and private address" if dest == "ACCOUNT@ADDRESS"
             else "after one connection by hand to accept this machine's host key")
    return [
        f"{name} dials in to port {port_here} on this machine's loopback.",
        "",
        "Before its public key, in this machine's list of authorised keys, a person puts:",
        f'  restrict,port-forwarding,permitlisten="127.0.0.1:{port_here}",'
        f'permitopen="127.0.0.1:{port_here}",command="exit"',
        "",
        f"On {name}, in its qm clone, {whose}:",
        f"  uv run qm orchestrator --start --join {dest} --as {port_here}",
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
    parser.add_argument("--listen", metavar="ADDRESS/PREFIX",
                        help="the private address machines dial in to; keep it, and print "
                             "the plan a person runs")
    parser.add_argument("--listener", type=Path, default=LISTENER, metavar="PATH",
                        help="the file --listen keeps (default ~/.qm/listener.json)")
    parser.add_argument("--window", metavar="NAME",
                        help="start a web window reading an expected machine's harness")
    parser.add_argument("--close", metavar="NAME", help="stop the window --window started")
    parser.add_argument("--from", dest="checkout", type=Path, metavar="PATH",
                        help="with --window: the front end's checkout, in place of the clone "
                             "beside this one")
    parser.add_argument("--requirements", action="store_true",
                        help="check ci/orchestration.yaml and print its tally")
    parser.add_argument("--events", type=Path, default=EVENTS, metavar="PATH",
                        help="the log each interaction is appended to "
                             "(default ~/.qm/orchestrator-events.jsonl)")
    parser.add_argument("--cookbook", action="store_true",
                        help="walk a machine arriving and leaving against a stand-in, offline")
    args = parser.parse_args(argv)
    if args.requirements:
        try:
            said = requirements()
        except (OSError, ValueError, NotReady) as why:
            print(f"not read: {why}", file=sys.stderr)
            return 1
        wrong = findings(said, REQUIREMENTS.parent.parent,
                         lambda repo: next((base / repo for base in (
                             dashboard.SIBLINGS, dashboard.SIBLINGS.parent)
                             if (base / repo / "pyproject.toml").is_file()), None))
        print("WHAT ORCHESTRATION NEEDS")
        print("=" * 64)
        print("\n".join(tally(said)))
        for line in wrong:
            print(f"  FINDING  {line}")
        return 1 if wrong else 0

    def events(by: str) -> Events:
        return Events(args.events, by, version())

    if args.cookbook:
        print("A MACHINE THAT COMES AND GOES, AGAINST A STAND-IN")
        print("=" * 64)
        return cookbook(tell=events("cookbook"))
    if args.close:
        ok, said = dashboard.stop(f"web-{args.close}")
        print(f"web-{args.close}: {said}")
        events("window")("closed" if ok else "not-closed", args.close, said=said)
        return 0 if ok else 1
    if args.window:
        try:
            known = expected(args.peers)
        except NotReady as why:
            print(f"not opened: {why}", file=sys.stderr)
            return 1
        if args.window not in known:
            print(f"not opened: {args.window} is not an expected machine; "
                  f"`--expect {args.window}` gives it a port here", file=sys.stderr)
            return 1
        checkout = args.checkout or dashboard.repo_of(dashboard.BY_NAME["web"])
        if checkout is None or not (checkout / "pyproject.toml").is_file():
            print("not opened: the web front end's clone is not beside this one; "
                  "`--from PATH` names a checkout", file=sys.stderr)
            return 1
        ok, said, port = window(args.window, known[args.window], checkout.resolve(),
                                log=args.events.resolve())
        print(f"web-{args.window}: {said}")
        events("window")("opened" if ok else "not-opened", args.window, port=port,
                         port_here=known[args.window])
        if not ok:
            return 1
        print(f"\n  http://127.0.0.1:{port}/app reads {args.window}'s harness, through port "
              f"{known[args.window]} here.")
        print("  Its Estate panel says which harness answers. Where the checkout carries the "
              "Interactions\n  panel, that panel lists each instruction, question and answer, "
              "and reads again every few seconds.\n  Where it reads the event log, the panel "
              f"and its graph show {args.window} expected, arriving and leaving.")
        print(f"  Stop it with `uv run qm orchestrator --close {args.window}`.")
        return 0
    if args.listen:
        try:
            at = listening_at(args.listen)
            steps = plan(at)
        except NotReady as why:
            print(f"no plan: {why}", file=sys.stderr)
            return 1
        remember(args.listener, at, getpass.getuser())
        events("listen")("listening", None, address=str(at.ip), network=str(at.network))
        print(f"Machines dial in to {at.ip}, kept in {args.listener}.")
        print("None of these was run. Each is a person's, in an elevated shell, in order:")
        for number, (what, lines) in enumerate(steps, start=1):
            print(f"\n{number}. {what}.")
            for line in lines:
                print(f"   {line}")
        return 0
    try:
        kept = remembered(args.listener)
    except NotReady as why:
        print(f"not read: {why}", file=sys.stderr)
        return 1
    if bool(args.join) != (args.port_there is not None):
        parser.error("--join and --as are given together")

    if args.expect:
        try:
            given = expect(args.expect, args.peers)
        except NotReady as why:
            print(f"not written: {why}", file=sys.stderr)
            return 1
        events("expect")("expected", args.expect, port_here=given)
        dest = (f"{kept['account']}@{listening_at(kept['listen']).ip}" if kept
                else "ACCOUNT@ADDRESS")
        print("\n".join(invitation(args.expect, given, dest)))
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
        tell = events("join")
        tell("joining", None, port_there=args.port_there)
        try:
            ended = join(args.join, args.port_there, HARNESS.port)
        except NotReady as why:
            print(f"not joined: {why}", file=sys.stderr)
            tell("not-joined", None, why=str(why))
            return 1
        except KeyboardInterrupt:
            print("Left.")
            tell("left-by-hand", None)
            return 0
        print(f"The connection ended ({ended}).")
        tell("connection-ended", None, status=ended)
        return ended
    if args.watch:
        print("MACHINES EXPECTED TO DIAL IN")
        print("=" * 64)
        try:
            watch(args.peers, HARNESS.port, args.every, tell=events("watch"))
        except KeyboardInterrupt:
            pass
        return 0
    found = rows(url, HARNESS.port, dashboard.repo_of(HARNESS), args.peer)
    if kept:
        try:
            found.append({"row": "listener", "ready": True, "verdict": listener_row(kept)})
        except NotReady as why:
            found.append({"row": "listener", "ready": False, "verdict": str(why)})
    tell = events("report")
    for row in found:
        tell("ready" if row["ready"] else "not-ready", None, row=row["row"],
             verdict=row["verdict"])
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
