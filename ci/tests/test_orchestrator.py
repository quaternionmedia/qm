"""`qm orchestrator` says ready only of what answered, and what it would take
of the rest.

A harness is stood in for by a loopback server, so each row's requests are
real. The harness's own model check and the connection to a peer are handed
in, apart from one test that runs a client that cannot connect.

Each test names the mutation it was seen to fail under.
"""

from __future__ import annotations

import contextlib
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import orchestrator  # noqa: E402
from orchestrator import NotReady  # noqa: E402

PORT = 3141


@pytest.fixture(autouse=True)
def a_log_of_its_own(monkeypatch, tmp_path):
    """No test writes the machine's own event log."""
    monkeypatch.setattr(orchestrator, "EVENTS", tmp_path / "events.jsonl")
    return tmp_path / "events.jsonl"
ANSWERS = {
    "/health": {"status": "healthy", "port": PORT, "started_at": "2026-12-07T20:00:00+00:00"},
    "/v1/tools": {"tools": [{"name": "family_identity", "reads_only": True},
                            {"name": "family_fire", "reads_only": False}]},
    "/v1/human/requests?status=pending": {"requests": [{"id": "one"}]},
    "/v1/instructions": {"instructions": [{"status": "recorded"}, {"status": "done"},
                                          {"status": "asking"}]},
}


@contextlib.contextmanager
def harness(answers=None):
    """A loopback server answering `answers`, and the paths it was asked."""
    answers = ANSWERS if answers is None else answers
    asked: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            asked.append(self.path)
            found = answers.get(self.path)
            sent = json.dumps(found).encode("utf-8")
            self.send_response(200 if found is not None else 404)
            self.send_header("Content-Length", str(len(sent)))
            self.end_headers()
            self.wfile.write(sent)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", asked
    finally:
        server.shutdown()
        server.server_close()


def served(repo):
    return "served: a model; it was asked nothing"


def by_row(found):
    return {row["row"]: row for row in found}


def test_every_row_is_ready_when_everything_answers_and_only_lists_are_read():
    """Mutation seen red: the queue read one request at a time -- a request's
    own address was asked, which is the read that expires it."""
    with harness() as (url, asked):
        found = by_row(orchestrator.rows(url, PORT, Path("."), [], model=served))

    assert all(row["ready"] for row in found.values()), found
    assert found["tools"]["verdict"] == "2 published, 1 marked as only reading"
    assert found["queue"]["verdict"].startswith("1 request(s) wait on a person")
    assert found["inbox"]["verdict"] == "3 recorded, 2 still open"
    assert sorted(asked) == sorted(ANSWERS)


def test_a_harness_that_does_not_answer_leaves_its_rows_unasked():
    """Mutation seen red: the rows asked anyway -- each said nothing answers,
    three times over, in place of one row saying what to run."""
    found = by_row(orchestrator.rows("http://127.0.0.1:9", PORT, Path("."), [], model=served))

    assert not found["harness"]["ready"]
    assert "uv run qm orchestrator --start" in found["harness"]["verdict"]
    for name in ("tools", "queue", "inbox"):
        assert found[name] == {"row": name, "ready": False,
                               "verdict": "not asked: the harness does not answer"}
    assert found["model"]["ready"]


def test_another_instances_answer_is_not_this_harness():
    """Mutation seen red: the port a harness says it serves left unread --
    whatever answered on the port was called the harness."""
    other = {**ANSWERS, "/health": {**ANSWERS["/health"], "port": 4000}}
    with harness(other) as (url, _):
        with pytest.raises(NotReady, match="says it serves port 4000"):
            orchestrator.harness_row(url, PORT)
    with harness({"/health": {"status": "starting"}}) as (url, _):
        with pytest.raises(NotReady, match="not a healthy harness"):
            orchestrator.harness_row(url, PORT)


def test_tools_that_carry_no_mark_are_not_ready():
    """Mutation seen red: the mark not looked for -- a harness that marks
    nothing was reported as having no tool that only reads, and ready."""
    with harness({"/v1/tools": {"tools": [{"name": "echo"}]}}) as (url, _):
        with pytest.raises(NotReady, match="none says whether it only reads"):
            orchestrator.tools_row(url)
    with harness({"/v1/tools": {"tools": []}}) as (url, _):
        with pytest.raises(NotReady, match="publishes no tools"):
            orchestrator.tools_row(url)


@pytest.mark.parametrize(("code", "out", "ready"), [
    (0, "  gpu: a card\n  served:     a-model at http://127.0.0.1:1\n", True),
    (0, "  gpu: a card\n", False),
    (0, "  served:     nothing\n", False),
    (1, "  served:     a-model at http://127.0.0.1:1\n", False),
])
def test_a_model_is_ready_only_when_the_harness_s_check_finds_one_served(code, out, ready):
    """Mutation seen red: the check's exit left unread -- a check that failed
    after printing a model was reported ready."""
    def run(command, **given):
        assert command == ["uv", "run", "qmcp", "localmodel", "check"]
        return subprocess.CompletedProcess(command, code, stdout=out, stderr="")

    if ready:
        assert orchestrator.model_row(Path("."), run=run).startswith("served: a-model")
    else:
        with pytest.raises(NotReady, match="no local model is served"):
            orchestrator.model_row(Path("."), run=run)
    with pytest.raises(NotReady, match="not on this disk"):
        orchestrator.model_row(None, run=run)


def test_a_peer_is_asked_through_the_forward_and_named_in_its_row():
    """Mutation seen red: a peer's harness not asked -- a machine that was
    reached and runs no harness was reported ready."""
    with harness() as (url, asked):
        @contextlib.contextmanager
        def forwarding(peer, port):
            assert (peer, port) == ("stage-left", PORT)
            yield url

        said = orchestrator.peer_row("stage-left", PORT, forwarding=forwarding)
        found = by_row(orchestrator.rows(url, PORT, Path("."), ["stage-left"], model=served,
                                         peer=lambda name, port: said))

    assert said.startswith("its harness answers") and "1 request(s) wait" in said
    assert found["peer stage-left"] == {"row": "peer stage-left", "ready": True,
                                        "verdict": said}

    with harness({}) as (empty, _):
        @contextlib.contextmanager
        def to_nothing(peer, port):
            yield empty

        with pytest.raises(NotReady, match="was reached and nothing answers"):
            orchestrator.peer_row("stage-left", PORT, forwarding=to_nothing)


def test_a_connection_that_ends_says_what_the_client_said(tmp_path):
    """Mutation seen red: a client's exit not looked for -- the row waited the
    whole time allowed and said the connection carried nothing."""
    client = tmp_path / "client.py"
    client.write_text("import sys\nsys.stderr.write('no such host\\n')\nsys.exit(255)\n",
                      encoding="utf-8")
    runner = tmp_path / ("client.cmd" if sys.platform == "win32" else "client.sh")
    if sys.platform == "win32":
        runner.write_text(f'@"{sys.executable}" "{client}"\n', encoding="utf-8")
    else:
        runner.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{client}"\n', encoding="utf-8")
        runner.chmod(0o755)

    with pytest.raises(NotReady, match=r"ended \(255\): no such host"):
        with orchestrator.forwarded("stage-left", PORT, client=str(runner), within=20):
            pass


def test_a_machine_with_no_client_says_so(monkeypatch):
    monkeypatch.setattr(orchestrator.shutil, "which", lambda name: None)

    with pytest.raises(NotReady, match="no secure shell client"):
        with orchestrator.forwarded("stage-left", PORT):
            pass


def test_the_command_exits_non_zero_only_when_asked_to_check(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(orchestrator, "PEERS", tmp_path / "none.json")
    monkeypatch.setattr(orchestrator, "rows", lambda *a, **k: [
        {"row": "harness", "ready": False, "verdict": "nothing answers"}])

    nobody = ["--peers", str(tmp_path / "none.json"), "--listener", str(tmp_path / "no.json")]
    assert orchestrator.main(nobody) == 0
    assert orchestrator.main([*nobody, "--check"]) == 1
    said = capsys.readouterr().out
    assert "  not ready  harness        nothing answers" in said
    assert "No machine is expected and no peer was named" in said


def test_an_expected_machine_keeps_the_port_it_was_given(tmp_path):
    """Mutation seen red: a name already in the file given a new port -- the
    port a person had put beside the machine's key stopped being its port."""
    path = tmp_path / "deep" / "peers.json"
    picks = iter([5001, 5001, 5002, 5003])

    first = orchestrator.expect("stage-left", path, pick=lambda: next(picks))
    second = orchestrator.expect("stage-right", path, pick=lambda: next(picks))
    again = orchestrator.expect("stage-left", path, pick=lambda: next(picks))

    assert (first, second, again) == (5001, 5002, 5001)
    assert orchestrator.expected(path) == {"stage-left": 5001, "stage-right": 5002}
    assert orchestrator.expected(tmp_path / "absent.json") == {}
    path.write_text('{"stage-left": "5001"}', encoding="utf-8")
    with pytest.raises(NotReady, match="names against ports"):
        orchestrator.expected(path)


def test_only_a_harness_of_the_port_asked_for_counts_as_here():
    """Mutation seen red: the port a dialled-in harness says it serves left
    unread -- whatever answered on a machine's port here was called that
    machine."""
    with harness() as (url, asked):
        port_here = int(url.rsplit(":", 1)[1])
        assert orchestrator.here(port_here, PORT) == "2026-12-07T20:00:00+00:00"
        assert orchestrator.here(port_here, 4000) is None
        assert asked == ["/health", "/health"]
    assert orchestrator.here(port_here, PORT) is None


def test_a_watch_says_who_arrived_left_and_restarted_and_nothing_else():
    """Mutation seen red: a harness started at another time not compared -- a
    machine that left and came back between two passes was never mentioned."""
    passes = iter([
        {"a": "t1", "b": "t1"},
        {"a": "t1", "b": "t1"},
        {"a": "t2", "c": "t1"},
        {},
    ])
    seen = {}

    def ask(port_here, port):
        return seen.get(port_here)

    said: list[str] = []
    known = {"a": 1, "b": 2, "c": 3}

    def sleep(seconds):
        assert seconds == 7
        seen.clear()
        seen.update({known[name]: at for name, at in next(passes).items()})

    seen.update({known[name]: at for name, at in next(passes).items()})

    class Path_:
        def is_file(self):
            return True

        def read_text(self, encoding):
            return json.dumps(known)

    orchestrator.watch(Path_(), PORT, 7, passes=4, sleep=sleep, say=said.append, ask=ask)

    assert said[:3] == ["  here  a              port 1 here, its harness started t1",
                        "  here  b              port 2 here, its harness started t1",
                        "  away  c              port 3 here"]
    assert [line.split("  ", 1)[1] for line in said[3:]] == [
        "arrived    c, its harness started t1",
        "left       b",
        "restarted  a, its harness started t2",
        "left       a",
        "left       c",
    ]


def test_joining_hands_this_machines_harness_port_back_and_nothing_else():
    """Mutation seen red: the forward bound to every address there -- the
    harness, which asks for no account, was open to the private network."""
    ran: list[list[str]] = []

    def run(command):
        ran.append(command)
        return 255

    assert orchestrator.join("conductor", 5001, PORT, client="ssh", run=run) == 255
    command = ran[0]
    assert command[:2] == ["ssh", "-N"] and command[-1] == "conductor"
    assert command[command.index("-R") + 1] == f"127.0.0.1:5001:127.0.0.1:{PORT}"
    assert "BatchMode=yes" in command and "ExitOnForwardFailure=yes" in command
    assert "-L" not in command


def test_the_report_lists_expected_machines_without_counting_one_that_is_away(
        monkeypatch, capsys, tmp_path):
    """Mutation seen red: an expected machine that is away counted by --check
    -- a machine that had gone home made the orchestrating machine not ready."""
    monkeypatch.setattr(orchestrator, "rows", lambda *a, **k: [
        {"row": "harness", "ready": True, "verdict": "answers"}])
    path = tmp_path / "peers.json"
    path.write_text('{"stage-left": 9}', encoding="utf-8")

    alone = ["--listener", str(tmp_path / "no.json"), "--peers", str(path)]
    assert orchestrator.main([*alone, "--check"]) == 0
    said = capsys.readouterr().out
    assert "MACHINES EXPECTED TO DIAL IN\n  away  stage-left     port 9 here" in said
    assert "no peer was named" not in said

    assert orchestrator.main([*alone, "--expect", "stage-left"]) == 0
    invited = capsys.readouterr().out
    assert 'permitlisten="127.0.0.1:9"' in invited
    assert "--join ACCOUNT@ADDRESS --as 9" in invited
    with pytest.raises(SystemExit):
        orchestrator.main([*alone, "--join", "conductor"])


AT = "10.9.8.7/24"


def test_a_plan_confines_the_server_to_the_address_and_its_network():
    """Mutation seen red: the prefix assumed -- an address given with no prefix
    was planned as a network of one address, and its firewall rule passed
    nobody."""
    steps = orchestrator.plan(orchestrator.listening_at(AT), "win32")
    lines = [line for _, each in steps for line in each]
    said = "\n".join(lines)

    assert "ListenAddress 10.9.8.7`n" in said and "PasswordAuthentication no" in said
    assert "-LocalAddress 10.9.8.7 -RemoteAddress 10.9.8.0/24 " in said
    written = next(i for i, line in enumerate(lines) if "Set-Content" in line)
    started = next(i for i, line in enumerate(lines) if "Start-Service" in line)
    assert written < started
    with pytest.raises(NotReady, match="with its network's prefix"):
        orchestrator.listening_at("10.9.8.7")
    with pytest.raises(NotReady, match=r"no plan is written.*10\.9\.8\.7.*10\.9\.8\.0/24"):
        orchestrator.plan(orchestrator.listening_at(AT), "linux")


@pytest.mark.parametrize(("there", "loopback", "wanted"), [
    (b"SSH-2.0-a server", None, None),
    (None, None, "nothing answers at 10.9.8.7 port 22"),
    (b"HTTP/1.1 400", None, "is not a secure shell server"),
    (b"SSH-2.0-a server", b"SSH-2.0-a server", "listens on more than 10.9.8.7"),
])
def test_a_listener_is_ready_only_on_its_address_and_nowhere_else(there, loopback, wanted):
    """Mutation seen red: loopback not asked -- a server listening on every
    address was reported as confined to the private one."""
    def greet(address, port):
        assert port == 22
        return {"10.9.8.7": there, "127.0.0.1": loopback}[address]

    kept = {"listen": AT, "account": "somebody"}
    if wanted is None:
        assert orchestrator.listener_row(kept, greet=greet) == (
            "a secure shell server answers at 10.9.8.7 and not on loopback")
    else:
        with pytest.raises(NotReady, match=wanted):
            orchestrator.listener_row(kept, greet=greet)


def test_the_cookbook_walks_a_machine_through_and_fails_on_a_line_it_did_not_call_for(
        monkeypatch):
    """Mutation seen red: the cookbook's lines not compared -- a watch that
    said something else at every step was walked as passing."""
    said: list[str] = []
    assert orchestrator.cookbook(said.append) == 0
    assert [line.split("]")[0].strip() for line in said[1::2]] == ["[ok"] * 4
    assert "arrived stand-in" in said[3] and "left stand-in" in said[7]

    monkeypatch.setattr(orchestrator, "changes", lambda before, now: ["nothing to see"])
    said.clear()
    assert orchestrator.cookbook(said.append) == 1
    assert "[NOT OK]" in said[3]


def test_listen_keeps_the_address_prints_the_plan_and_runs_none_of_it(
        monkeypatch, capsys, tmp_path):
    """Mutation seen red: a listener that does not answer left out of --check
    -- a machine whose server was never installed was reported ready to be
    dialled in to."""
    def refuse(*args, **kwargs):
        raise AssertionError(f"a command was run: {args}")

    for name in ("run", "call", "Popen"):
        monkeypatch.setattr(orchestrator.subprocess, name, refuse)
    monkeypatch.setattr(orchestrator.sys, "platform", "win32")
    monkeypatch.setattr(orchestrator, "plan",
                        lambda at, platform="win32", _plan=orchestrator.plan: _plan(at, "win32"))
    kept = tmp_path / "deep" / "listener.json"

    assert orchestrator.main(["--listener", str(kept), "--listen", AT]) == 0
    printed = capsys.readouterr().out
    assert "None of these was run." in printed and "ListenAddress 10.9.8.7" in printed
    assert orchestrator.remembered(kept)["listen"] == AT

    monkeypatch.setattr(orchestrator, "rows", lambda *a, **k: [
        {"row": "harness", "ready": True, "verdict": "answers"}])
    monkeypatch.setattr(orchestrator, "greeting", lambda address, port: None)
    monkeypatch.setattr(orchestrator, "listener_row",
                        lambda kept, _row=orchestrator.listener_row: _row(
                            kept, greet=orchestrator.greeting))
    here = ["--listener", str(kept), "--peers", str(tmp_path / "peers.json")]
    assert orchestrator.main([*here, "--check"]) == 1
    assert "not ready  listener       nothing answers at 10.9.8.7 port 22" in capsys.readouterr().out

    assert orchestrator.main([*here, "--expect", "stage-left"]) == 0
    assert "@10.9.8.7 --as " in capsys.readouterr().out

    kept.write_text('{"listen": "10.9.8.7"}', encoding="utf-8")
    assert orchestrator.main(here) == 1
    assert orchestrator.main(["--listener", str(kept), "--listen", "10.9.8.7"]) == 1


def tampered(change):
    said = orchestrator.requirements()
    change(said)
    return orchestrator.findings(said, CI_DIR.parent, lambda repo: None)


def test_the_committed_requirements_rest_on_what_their_kinds_call_for():
    """Mutations seen red: the seal not compared -- a requirement reworded
    under the same version passed; a cited name not looked for -- a
    requirement citing a function that had gone passed; what a kind carries
    not asked for -- an unknown with no measurement passed."""
    said = orchestrator.requirements()
    assert orchestrator.findings(said, CI_DIR.parent, lambda repo: None) == []
    assert said["version"] == orchestrator.version()

    def reword(said):
        said["requirements"][0]["needs"] += " and more"

    def cite_nothing(said):
        said["requirements"][0]["carries"]["name"] = "def a_function_that_is_not_there"
        said["seal"] = orchestrator.seal(said)

    def carry_nothing(said):
        one = next(each for each in said["requirements"] if each["kind"] == "unknown")
        one["carries"] = {}
        said["seal"] = orchestrator.seal(said)

    def no_kind(said):
        said["requirements"][0]["kind"] = ""
        said["seal"] = orchestrator.seal(said)

    assert "do not match their seal" in tampered(reword)[0]
    assert "does not hold" in tampered(cite_nothing)[0]
    assert "carries no measurement" in tampered(carry_nothing)[0]
    assert "an empty one is `unknown`" in tampered(no_kind)[0]


def test_the_tally_counts_each_requirement_once_for_each_role_it_names():
    said = {"version": "9.9.9", "requirements": [
        {"id": "a", "roles": ["x", "y"], "kind": "stated", "whose": "person",
         "checked_by": "nothing", "carries": {}},
        {"id": "b", "roles": ["x"], "kind": "unknown", "whose": "session",
         "checked_by": "harness", "carries": {"measurement": "run it"}}]}

    lines = orchestrator.tally(said)

    assert lines[0] == "  requirements  2, under version 9.9.9"
    assert lines[1] == "  by role       x 2, y 1"
    assert lines[2] == "  by kind       stated 1, unknown 1"
    assert "  Nothing checks: a" in lines and "    b: run it" in lines


def test_each_interaction_is_one_line_of_the_log_under_the_requirements_version(
        monkeypatch, capsys, tmp_path, a_log_of_its_own):
    """Mutation seen red: a restart not told -- the log held a machine's
    arrival and departure and never that its harness had been started again."""
    monkeypatch.setattr(orchestrator, "rows", lambda *a, **k: [
        {"row": "harness", "ready": False, "verdict": "nothing answers"}])
    here = ["--listener", str(tmp_path / "no.json"), "--peers", str(tmp_path / "peers.json")]
    assert orchestrator.main(here) == 0
    assert orchestrator.main([*here, "--expect", "stage-left"]) == 0
    assert orchestrator.main([*here, "--cookbook"]) == 0
    capsys.readouterr()

    lines = [json.loads(line) for line in a_log_of_its_own.read_text("utf-8").splitlines()]

    assert {line["version"] for line in lines} == {orchestrator.version()}
    assert [(line["by"], line["kind"], line["machine"]) for line in lines] == [
        ("report", "not-ready", None),
        ("expect", "expected", "stage-left"),
        ("cookbook", "expected", "stand-in"),
        ("cookbook", "away", "stand-in"),
        ("cookbook", "arrived", "stand-in"),
        ("cookbook", "restarted", "stand-in"),
        ("cookbook", "left", "stand-in"),
        ("cookbook", "walked", "stand-in"),
    ]
    assert lines[0]["detail"] == {"row": "harness", "verdict": "nothing answers"}
    assert all(line["detail"]["stand_in"] for line in lines[2:])


def test_a_log_that_cannot_be_written_stops_nothing(monkeypatch, capsys, tmp_path):
    held = tmp_path / "a-file"
    held.write_text("", encoding="utf-8")
    tell = orchestrator.Events(held / "under-a-file" / "events.jsonl", "watch", "0.0.0")

    tell("arrived", "stage-left")
    tell("left", "stage-left")

    assert capsys.readouterr().err.count("the event log is not written") == 1
    assert orchestrator.main(["--requirements"]) == 0
    assert "under version" in capsys.readouterr().out


def test_a_window_reads_the_machine_it_was_opened_on_and_leaves_the_environment_as_it_was(
        monkeypatch, capsys, tmp_path):
    """Mutations seen red: the harness's address not handed to the window --
    a window opened on another machine drew this machine's own harness under
    that machine's name; the address not put back -- every surface started
    afterwards read the other machine; the event log's path not handed to the
    window -- a window opened under `--events` read the default log, which
    does not hold its machine; the path not put back."""
    monkeypatch.setenv("QMCP_URL", "http://kept")
    monkeypatch.delenv("QM_ORCHESTRATOR_EVENTS", raising=False)
    seen = {}

    def start(surface, repo):
        seen.update(name=surface.name, port=surface.port, command=surface.command,
                    reads=orchestrator.os.environ.get("QMCP_URL"), repo=repo,
                    log=orchestrator.os.environ.get("QM_ORCHESTRATOR_EVENTS"))
        return True, "answers"

    ok, said, port = orchestrator.window("stage-left", 5001, tmp_path, pick=lambda: 6001,
                                         start=start, log=tmp_path / "events.jsonl")

    assert (ok, said, port) == (True, "answers", 6001)
    assert seen == {"name": "web-stage-left", "port": 6001, "repo": tmp_path,
                    "command": ("codecarto", "serve", "--port", "6001"),
                    "reads": "http://127.0.0.1:5001",
                    "log": str(tmp_path / "events.jsonl")}
    assert orchestrator.os.environ["QMCP_URL"] == "http://kept"
    assert "QM_ORCHESTRATOR_EVENTS" not in orchestrator.os.environ

    here = ["--listener", str(tmp_path / "no.json"), "--peers", str(tmp_path / "peers.json")]
    assert orchestrator.main([*here, "--window", "nobody"]) == 1
    assert "nobody is not an expected machine" in capsys.readouterr().err
