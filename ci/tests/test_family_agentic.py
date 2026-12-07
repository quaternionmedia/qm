"""The agentic seam's rows: reached only when every step held, and otherwise
`not reached` with what it would take.

A hub and a qmcp are stood in for by one loopback server each, so the row's
own requests are real and nothing else is started. The hearth check and the
qmcp's start are handed in.

Each test names the mutation it was seen to fail under.
"""

from __future__ import annotations

import contextlib
import json
import sys
import threading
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

    def rows(document, wanted, hubs):
        asked.update(wanted=wanted, hubs=hubs)
        return [{"family": "irl", "reached": False, "verdict": "no hub was named"}]

    monkeypatch.setattr(family_suite.family_agentic, "rows", rows)
    monkeypatch.setattr(family_suite, "run_member",
                        lambda name: {"member": name, "ran": False, "passed": False,
                                      "why": "not run in this test"})

    status = family_suite.main(["--family", "irl", "--hub", "irl=http://127.0.0.1:8000"])

    said = capsys.readouterr().out
    assert status == 0
    assert asked == {"wanted": {"irl"}, "hubs": {"irl": "http://127.0.0.1:8000"}}
    assert "THE AGENTIC SEAM" in said
    assert "  not reached  irl         no hub was named" in said
