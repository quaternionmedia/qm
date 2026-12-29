"""`qm splash` says up only of what says it is up, links only to that, starts
nothing, and answers loopback alone.

Every reading is given a collected document and a `fetch` of the test's own, so
no test dials this machine's demos. The server tests bind a free port.
"""

from __future__ import annotations

import http.client
import json
import sys
import threading
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import dashboard  # noqa: E402
import splash  # noqa: E402


def row(repo, port, state="answering", **more):
    return {"repo": repo, "port": port, "pid": 1, "state": state, "why": "said so",
            "session": None, **more}


def collected(*rows, undeclared=()):
    return {"generated_at": "2026-12-28T00:00:00Z", "instances": list(rows),
            "undeclared": [{"port": p, "reserved_for": "something"} for p in undeclared]}


def silent(url):
    return 0, None


@pytest.fixture(autouse=True)
def every_clone_is_here(tmp_path, monkeypatch):
    """Every repository beside this one and synced, whatever is on the disk."""
    (tmp_path / ".venv").mkdir()
    monkeypatch.setattr(dashboard, "repo_of", lambda surface: tmp_path)


def surfaces(document):
    return {entry["name"]: entry for entry in document["surfaces"]}


def shows(document):
    return {entry["name"]: entry for entry in document["shows"]}


def test_a_surface_is_up_only_where_its_own_repository_declares_the_answer():
    """Mutation: say up of any held port and the web front end, held by a
    server nothing declares, reads as up; drop the repository comparison and
    the prose reader's port, held by another repository, does."""
    document = splash.read(collected(row("qmcp", 3141, "identified"), row("joe", 1414),
                                     undeclared=[2718]), silent)
    found = surfaces(document)
    assert found["harness"]["state"] == splash.UP
    assert found["web"]["state"] == splash.HELD
    assert found["prose"]["state"] == splash.HELD
    assert found["parts"]["state"] == splash.DOWN
    assert (document["up"], document["unidentified"]) == (1, 2)


def test_an_entry_that_is_down_has_its_command_and_no_link():
    """Mutation: give every surface its url whatever its state, and the page
    links to nothing."""
    found = surfaces(splash.read(collected(), silent))
    assert found["web"]["url"] is None and found["web"]["links"] == []
    assert found["web"]["start"] == "uv run qm dashboard --start web"
    assert found["editor"]["start"] == "./al family up"
    assert found["terminal"]["state"] == splash.TERMINAL
    assert 'href="http' not in splash.page(splash.read(collected(), silent))


def test_a_stale_run_file_is_counted_and_never_listed():
    """Mutation: keep stale rows and a server that has gone is listed."""
    document = splash.read(collected(row("dossier", 9000, "stale")), silent)
    assert document["stale"] == 1 and document["others"] == [] and document["up"] == 0


def test_a_performing_demo_is_up_only_where_an_application_says_what_it_is():
    """Mutation: say up of any held performing port and this fails."""
    held = splash.read(collected(undeclared=[18700, 18720]), silent)
    assert shows(held)["Loopback"]["state"] == splash.HELD

    def hub(url):
        return (200, {"hub": "showrunner"}) if url == (
            "http://127.0.0.1:18700/family/identity") else (0, None)
    loopback = shows(splash.read(collected(undeclared=[18700, 18720, 18731]), hub))["Loopback"]
    assert loopback["state"] == splash.UP
    assert [link["url"] for link in loopback["links"]] == [
        "http://127.0.0.1:18700/programmer", "http://127.0.0.1:18720/rack"]


def test_the_dev_loops_family_is_an_entry_only_while_it_runs():
    """Mutation: list every offset and a second family stands on every page."""
    offset = "The performing family, ports +100"
    assert offset not in shows(splash.read(collected(), silent))
    found = shows(splash.read(collected(undeclared=[18500]), silent))
    assert found[offset]["state"] == splash.HELD
    assert found["The performing family"]["state"] == splash.DOWN


def test_a_server_a_run_file_declares_is_listed_once_and_the_page_never_is():
    """Mutation: drop `placed` from the filter and the harness is listed twice;
    drop the page's own port and it lists itself."""
    document = splash.read(collected(row("qmcp", 3141), row("dossier", 9000, session="mine"),
                                     row("qm", 9001)), silent, own_port=9001)
    assert [(o["name"], o["url"]) for o in document["others"]] == [
        ("dossier", "http://127.0.0.1:9000/")]


def test_only_the_identity_path_of_a_performing_port_is_asked():
    """A read of a harness's queue can write to it. Mutation: fetch any other
    path, or a surface's port, and this fails."""
    asked = []
    splash.read(collected(row("qmcp", 3141), undeclared=[18400, 2718, 9999]),
                lambda url: (asked.append(url), (0, None))[1])
    assert asked == ["http://127.0.0.1:18400/family/identity"]


def test_the_live_demo_names_the_surfaces_it_waits_for():
    commands = {c["name"]: c for c in splash.read(
        collected(row("qmcp", 3141)), silent)["commands"]}
    assert commands["The running front ends"]["waiting"] == ["web"]
    for command in commands.values():
        assert set(command["needs"]) <= set(dashboard.BY_NAME)


def test_what_a_run_file_says_is_escaped_on_the_page():
    """A run-file is written by whatever server put it there. Mutation: drop
    the escape from a name, a reason or a session, and this fails."""
    text = "<script>alert(1)</script>"
    said = splash.page(splash.read(
        collected(row(text, 9000, session=text, why=text)), silent))
    assert "<script>alert" not in said and said.count("&lt;script&gt;alert") == 3


def test_what_is_running_comes_first():
    entries = splash.read(collected(row("joe", 1059)), silent)["surfaces"]
    assert [e["name"] for e in splash.in_order(entries)][:2] == ["speech", "harness"]


@pytest.fixture
def served():
    reading = splash.Reading(lambda: splash.read(collected(), silent))
    server = splash.Server(("127.0.0.1", 0), splash.handler(reading, {"pid": 7}))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_port
    server.shutdown()
    server.server_close()


def ask(port, path, host=None, method="GET"):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request(method, path, headers={"Host": host} if host else {})
    answer = connection.getresponse()
    return answer.status, answer.read().decode("utf-8")


def test_the_page_the_data_and_the_health_answer_are_served(served):
    status, text = ask(served, "/")
    assert status == 200 and "<h1>Demos</h1>" in text
    status, text = ask(served, "/status.json")
    assert status == 200 and json.loads(text)["schema"] == 1
    assert ask(served, "/splash.css")[0] == 200
    assert ask(served, "/health") == (200, '{"pid": 7}')
    assert ask(served, "/elsewhere")[0] == 404
    assert ask(served, "/", method="POST")[0] == 501


def test_a_request_addressed_to_another_name_is_refused(served):
    """A page elsewhere can point its own name at 127.0.0.1. Mutation: drop the
    Host comparison and it reads what is on this machine."""
    assert ask(served, "/status.json", host="elsewhere.example:80")[0] == 421
    assert ask(served, "/status.json", host="localhost:1")[0] == 200


def test_one_reading_serves_the_requests_that_follow_it_closely(monkeypatch):
    """Mutation: take a reading for every request and several open tabs each
    dial every reserved port."""
    taken = []
    reading = splash.Reading(lambda: taken.append(1) or {"n": len(taken)})
    assert reading.now() is reading.now()
    assert len(taken) == 1
    monkeypatch.setattr(splash, "FRESH", -1.0)
    reading.now()
    assert len(taken) == 2
