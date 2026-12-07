"""The agentic seam's rows: reached only when every step held, and otherwise
`not reached` with what it would take.

A hub and a qmcp are stood in for by one loopback server each, so the row's
own requests are real. The hearth check and the qmcp's start are handed in.
An exemplar is stood in for by a script in a directory of the test's own,
which this starts and stops as it does a real one.

Each test names the mutation it was seen to fail under.
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import family_agentic  # noqa: E402
import family_suite  # noqa: E402
from family_agentic import NotReached  # noqa: E402

DOCUMENT = {"families": [
    {"name": "irl", "within": None, "members": ["apothecary"]},
    {"name": "performing", "within": None, "members": []},
    {"name": "show-control", "within": "performing", "members": ["ShowRunner"]},
    {"name": "core", "within": None, "members": ["qmcp"]},
]}
IDENTITY = {"hub": "showrunner", "family": "show-control", "contract": "family/1"}


@contextlib.contextmanager
def answering(routes):
    """A loopback server answering `routes(method, path, body) -> (status, json)`."""
    class Handler(BaseHTTPRequestHandler):
        def _answer(self, method):
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length)) if length else None
            status, answer = routes(method, self.path, body)
            sent = json.dumps(answer).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(sent)))
            self.end_headers()
            self.wfile.write(sent)

        def do_GET(self):  # noqa: N802
            self._answer("GET")

        def do_POST(self):  # noqa: N802
            self._answer("POST")

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


class FakeQmcp:
    """A qmcp that publishes `tools`, answers the family reads from `identity`
    and `members`, and records each call under `door`."""

    def __init__(self, identity=IDENTITY, members=("ShowStopper", "leo"),
                 tools=family_agentic.READS + ("echo",), door="http"):
        self.identity, self.members, self.tools, self.door = identity, members, tools, door
        self.calls: list[dict] = []
        self.hubs: dict[str, str] | None = None

    def routes(self, method, path, body):
        if path == "/v1/tools":
            return 200, {"tools": [{"name": name} for name in self.tools]}
        if path.startswith("/v1/invocations"):
            return 200, {"invocations": list(reversed(self.calls))}
        tool = path.rsplit("/", 1)[-1]
        self.calls.append({"tool_name": tool, "door": self.door})
        if tool == "family_identity":
            return 200, {"result": self.identity}
        if tool == "family_deliveries":
            return 200, {"result": {"members": dict.fromkeys(self.members, "push"),
                                    "deliveries": []}}
        if tool == "family_member" and body["input"]["name"] == "broken":
            return 200, {"result": None, "error": "Tool execution failed: broken is down"}
        return 200, {"result": {"name": (body["input"] or {}).get("name")}}

    def serving(self, clone, hubs):
        self.hubs = hubs
        return answering(self.routes)


def clones(name):
    return Path(name)


def conforms(clone, url):
    return 0, "conforms"


@pytest.fixture
def hub():
    with answering(lambda method, path, body: (200, IDENTITY)) as url:
        yield url


def test_a_family_within_another_is_within_it_at_any_depth():
    """Mutation seen red: only the family itself counted -- show-control's hub
    was refused for performing."""
    deeper = {"families": [*DOCUMENT["families"],
                           {"name": "lighting", "within": "show-control", "members": []}]}
    assert family_agentic.families_within(deeper, "performing") == {
        "performing", "show-control", "lighting"}
    assert family_agentic.families_within(deeper, "irl") == {"irl"}


def test_a_hub_read_through_a_qmcp_and_judged_by_hearth_is_reached(hub):
    """Mutation seen red: the hearth check's status unread -- a hub hearth
    failed was reached."""
    qmcp = FakeQmcp()

    verdict = family_agentic.hub_row("performing", DOCUMENT, hub + "/", clones=clones,
                                     serving=qmcp.serving, check=conforms)

    assert qmcp.hubs == {"performing": hub}
    assert [call["tool_name"] for call in qmcp.calls] == [
        "family_identity", "family_deliveries", "family_member", "family_member"]
    assert "showrunner (show-control)" in verdict and "2 member(s)" in verdict
    assert "Not asked here" in verdict

    with pytest.raises(NotReached, match="hearth check --hub .* exited 1: does not conform"):
        family_agentic.hub_row("performing", DOCUMENT, hub, clones=clones,
                               serving=FakeQmcp().serving,
                               check=lambda clone, url: (1, "does not conform"))


def test_a_row_with_no_hub_named_says_what_to_pass():
    with pytest.raises(NotReached, match="--hub irl=<its URL>"):
        family_agentic.hub_row("irl", DOCUMENT, None, clones=clones)


def test_a_hub_of_another_family_is_not_this_familys_row(hub):
    """Mutation seen red: the hub's family unread -- show-control's hub was
    reached as irl's."""
    with pytest.raises(NotReached, match="coordinates show-control.*does not place in irl"):
        family_agentic.hub_row("irl", DOCUMENT, hub, clones=clones,
                               serving=FakeQmcp().serving, check=conforms)


def test_a_hub_that_does_not_answer_is_not_reached():
    with pytest.raises(NotReached, match="nothing usable answers at http://127.0.0.1:9/"):
        family_agentic.hub_row("irl", DOCUMENT, "http://127.0.0.1:9", clones=clones)


@pytest.mark.parametrize(("qmcp", "why"), [
    (FakeQmcp(tools=("echo",)), "publishes no family_identity"),
    (FakeQmcp(identity={**IDENTITY, "hub": "another"}), "family_identity answered"),
    (FakeQmcp(members=("broken",)), "family_member answered: .*broken is down"),
    (FakeQmcp(door=None), "the rows name: .*may not record a door"),
])
def test_a_qmcp_that_cannot_read_the_hub_is_not_reached(hub, qmcp, why):
    """Mutation seen red: a tool's error unread -- the member that is down was
    counted as read. And the rows' doors unread -- a qmcp that records none
    was reached."""
    with pytest.raises(NotReached, match=why):
        family_agentic.hub_row("performing", DOCUMENT, hub, clones=clones,
                               serving=qmcp.serving, check=conforms)


def test_a_missing_clone_is_named(hub):
    with pytest.raises(NotReached, match="qmcp is not on this disk"):
        family_agentic.hub_row("performing", DOCUMENT, hub, clones=lambda name: None)
    with pytest.raises(NotReached, match="hearth is not on this disk"):
        family_agentic.hub_row("performing", DOCUMENT, hub,
                               clones=lambda name: None if name == "hearth" else Path(name))
    with pytest.raises(NotReached, match="has no environment"):
        with family_agentic.serving_qmcp(Path("no-such-clone"), {}):
            pass


def test_the_hubless_row_asks_qmcps_side_and_is_never_reached():
    """Mutation seen red: the row returning a verdict -- core was reached with
    the window never asked."""
    qmcp = FakeQmcp()
    with pytest.raises(NotReached, match="core keeps no hub.*window"):
        family_agentic.hubless_row("core", clones=clones, serving=qmcp.serving)
    assert qmcp.calls == [{"tool_name": "echo", "door": "http"}]

    with pytest.raises(NotReached, match="may not record a door"):
        family_agentic.hubless_row("core", clones=clones, serving=FakeQmcp(door=None).serving)


def test_rows_cover_the_wanted_families_and_a_failure_is_a_row():
    """Mutation seen red: a row that raised dropped -- the batch listed only
    what was reached."""
    def hub_row(family, document, url):
        if url is None:
            raise NotReached("no hub was named")
        return f"read {url}"

    def hubless(family):
        raise NotReached("the window is not asked")

    found = family_agentic.rows(DOCUMENT, {"irl", "core", "games"},
                                {"irl": "http://hub.test"}, hub=hub_row, hubless=hubless)
    none = family_agentic.rows(DOCUMENT, {"performing"}, {}, hub=hub_row, hubless=hubless)

    assert found == [
        {"family": "irl", "reached": True, "verdict": "read http://hub.test"},
        {"family": "core", "reached": False, "verdict": "the window is not asked"}]
    assert none == [{"family": "performing", "reached": False, "verdict": "no hub was named"}]
    assert family_agentic.render(found)[0].startswith("  reached      irl")
    assert family_agentic.render(found)[1].startswith("  not reached  core")


def test_a_hub_argument_is_a_family_and_a_url():
    assert family_agentic.parse_hubs(["irl=http://127.0.0.1:8000"]) == {
        "irl": "http://127.0.0.1:8000"}
    for wrong in ("irl", "irl=8000", "=http://127.0.0.1:8000"):
        with pytest.raises(ValueError, match="FAMILY=URL"):
            family_agentic.parse_hubs([wrong])


def test_the_suite_prints_a_row_for_each_family_it_ran(monkeypatch, capsys):
    """Mutation seen red: the suite not calling the rows -- the section was
    absent from its output."""
    asked = {}

    def rows(document, wanted, hubs, starts):
        asked.update(wanted=wanted, hubs=hubs, starts=starts)
        return [{"family": "irl", "reached": False, "verdict": "no hub was named"}]

    monkeypatch.setattr(family_suite.family_agentic, "rows", rows)
    monkeypatch.setattr(family_suite, "run_member",
                        lambda name: {"member": name, "ran": False, "passed": False,
                                      "why": "not run in this test"})

    status = family_suite.main(["--family", "irl", "--hub", "irl=http://127.0.0.1:8000"])

    said = capsys.readouterr().out
    assert status == 0
    assert asked == {"wanted": {"irl"}, "hubs": {"irl": "http://127.0.0.1:8000"},
                     "starts": {}}
    assert "THE AGENTIC SEAM" in said
    assert "  not reached  irl         no hub was named" in said


SERVES = '''"""A stand-in exemplar: it starts the process that serves, and waits on it."""
import json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

if len(sys.argv) == 2:
    Path("started.json").write_text(json.dumps({
        "state": os.environ.get("FAKE_STATE"), "kept": os.environ.get("FAKE_KEPT"),
        "other": os.environ.get("OTHER_KEPT")}), encoding="utf-8")
    sys.exit(subprocess.run([sys.executable, __file__, sys.argv[1], "serve"]).returncode)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        sent = json.dumps({"hub": "stand-in", "family": "irl"}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(sent)))
        self.end_headers()
        self.wfile.write(sent)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler)
threading.Timer(90, lambda: os._exit(0)).start()  # never outlives a test by long
server.serve_forever()
'''
STAND_IN = family_agentic.Exemplar(repo="stand-in", carries="serves.py",
                                   serve=("serves.py", "{port}"), state="FAKE_STATE",
                                   prefix="FAKE_")


def a_checkout(tmp_path, script=SERVES):
    checkout = tmp_path / "stand-in"
    checkout.mkdir()
    (checkout / "serves.py").write_text(script, encoding="utf-8")
    return checkout


def starting(checkout, **given):
    return family_agentic.serving_exemplar(
        "irl", checkout, exemplars={"irl": STAND_IN},
        interpreter=lambda _: Path(sys.executable), **given)


def answers(url):
    try:
        with urllib.request.urlopen(f"{url}/family/identity", timeout=3) as response:
            return response.status == 200
    except OSError:
        return False


def test_an_exemplar_is_started_with_state_of_its_own_and_stopped_with_what_it_started(
        tmp_path, monkeypatch):
    """Mutation seen red: only the process this started stopped -- the process
    it started in turn went on answering as the hub. Mutation seen red: the
    inherited variables left in -- the exemplar was started on the caller's
    own state."""
    monkeypatch.setenv("FAKE_STATE", "the caller's own state")
    monkeypatch.setenv("FAKE_KEPT", "the caller's own setting")
    monkeypatch.setenv("OTHER_KEPT", "left alone")
    checkout = a_checkout(tmp_path)

    with starting(checkout) as (url, name):
        was_up = answers(url)
        started = json.loads((checkout / "started.json").read_text(encoding="utf-8"))
        state = Path(started["state"])
        held = state.parent.is_dir()

    assert was_up and held
    assert name == "stand-in at an unknown commit"
    assert started["kept"] is None and started["other"] == "left alone"
    assert state.name == "state" and not state.parent.exists()
    assert not answers(url)


def test_an_exemplar_that_cannot_be_started_says_what_it_would_take(tmp_path):
    """Mutation seen red: the hub's file not looked for -- a checkout that
    serves no hub was started, and the row said it did not answer."""
    checkout = a_checkout(tmp_path)
    bare = tmp_path / "bare"
    bare.mkdir()

    with pytest.raises(NotReached, match="nothing here starts a hub for performing"):
        with family_agentic.serving_exemplar("performing"):
            pass
    with pytest.raises(NotReached, match="stand-in is not on this disk"):
        with family_agentic.serving_exemplar("irl", exemplars={"irl": STAND_IN},
                                             clones=lambda name: None):
            pass
    with pytest.raises(NotReached, match=r"holds no serves\.py.*--start irl=<a checkout"):
        with starting(bare):
            pass
    with pytest.raises(NotReached, match="has no environment; run `uv sync`"):
        with family_agentic.serving_exemplar("irl", checkout, exemplars={"irl": STAND_IN}):
            pass


def test_an_exemplar_that_exits_or_never_answers_is_not_reached(tmp_path):
    """Mutation seen red: an exit not looked for -- the row waited the whole
    time allowed and said nothing answered."""
    exits = a_checkout(tmp_path, "import sys\nprint('no state folder')\nsys.exit(3)\n")
    silent = tmp_path / "silent"
    silent.mkdir()
    (silent / "serves.py").write_text("import time\ntime.sleep(60)\n", encoding="utf-8")

    with pytest.raises(NotReached, match="exited 3 before it answered as a hub: no state"):
        with starting(exits, within=30):
            pass
    with pytest.raises(NotReached, match="did not answer /family/identity in 2 s"):
        with starting(silent, within=2):
            pass


def test_a_started_row_reads_the_hub_it_started_and_names_what_it_started():
    """Mutation seen red: a started family read where `--hub` would name it --
    the row said no hub was named."""
    seen = []

    @contextlib.contextmanager
    def fake_start(family, checkout):
        seen.append(("up", family, checkout))
        yield "http://127.0.0.1:1", "apothecary at abc1234"
        seen.append(("down", family))

    def started(family, document, checkout):
        return family_agentic.started_row(
            family, document, checkout, starting=fake_start,
            hub=lambda family, document, url: seen.append(("read", url)) or "read")

    def hub(family, document, url):
        raise NotReached("no hub was named")

    found = family_agentic.rows(DOCUMENT, {"irl", "performing"}, {}, {"irl": Path("named")},
                                started=started, hub=hub)

    assert seen == [("up", "irl", Path("named")), ("read", "http://127.0.0.1:1"),
                    ("down", "irl")]
    assert found[0] == {"family": "irl", "reached": True, "verdict":
                        "apothecary at abc1234, started for the run with a state directory "
                        "of its own: read"}
    assert found[1] == {"family": "performing", "reached": False,
                        "verdict": "no hub was named"}


def test_a_start_argument_is_a_family_and_perhaps_a_checkout():
    assert family_agentic.parse_starts(["irl", "performing=some/checkout"], {}) == {
        "irl": None, "performing": Path("some/checkout")}
    with pytest.raises(ValueError, match="FAMILY or FAMILY=CHECKOUT"):
        family_agentic.parse_starts(["=some/checkout"], {})
    with pytest.raises(ValueError, match="a row reads one hub"):
        family_agentic.parse_starts(["irl"], {"irl": "http://127.0.0.1:8000"})


def test_the_suite_hands_the_rows_what_to_start(monkeypatch, capsys):
    asked = {}
    monkeypatch.setattr(family_suite.family_agentic, "rows",
                        lambda document, wanted, hubs, starts: asked.update(starts=starts) or [])
    monkeypatch.setattr(family_suite, "run_member",
                        lambda name: {"member": name, "ran": False, "passed": False,
                                      "why": "not run in this test"})

    family_suite.main(["--family", "irl", "--start", "irl"])
    capsys.readouterr()

    assert asked == {"starts": {"irl": None}}
