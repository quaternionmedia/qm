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


def test_the_command_exits_non_zero_only_when_asked_to_check(monkeypatch, capsys):
    monkeypatch.setattr(orchestrator, "rows", lambda *a, **k: [
        {"row": "harness", "ready": False, "verdict": "nothing answers"}])

    assert orchestrator.main([]) == 0
    assert orchestrator.main(["--check"]) == 1
    said = capsys.readouterr().out
    assert "  not ready  harness        nothing answers" in said
    assert "No peer was named" in said
