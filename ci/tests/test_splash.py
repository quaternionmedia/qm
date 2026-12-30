"""`qm splash` says up only of what says it is up, links only to that, acts only
on a press from its own page, and answers loopback alone.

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
import manage  # noqa: E402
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


def test_an_entry_that_is_down_has_its_command_and_no_link(monkeypatch):
    """Mutation: give every surface its url whatever its state, and the page
    links to what is down. Its links to the host are https, and stay."""
    monkeypatch.setattr(splash.dashboard, "bring_up", lambda s, repo: ("./al host up", "why"))
    found = surfaces(splash.read(collected(), silent))
    assert found["web"]["url"] is None and found["web"]["links"] == []
    assert found["web"]["start"] == "uv run qm dashboard --start web"
    assert found["editor"]["start"] == "./al host up" and found["editor"]["note"] == "why"
    assert found["terminal"]["state"] == splash.TERMINAL
    assert 'href="http://' not in drawn()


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
    said = splash.page({**splash.read(
        collected(row(text, 9000, session=text, why=text)), silent), "repositories": []})
    assert "<script>alert" not in said and said.count("&lt;script&gt;alert") == 3


def test_what_is_running_comes_first():
    entries = splash.read(collected(row("joe", 1059)), silent)["surfaces"]
    assert [e["name"] for e in splash.in_order(entries)][:2] == ["speech", "harness"]


def repository(name, **more):
    """A clone as `manage.Estate` gives it, in order unless told otherwise."""
    return {"id": name, "name": name, "path": "x", "url": f"https://github.com/o/{name}",
            "rostered": True, "on_host": True, "archived": False, "family": [], "what": "",
            "state": manage.CLONED, "branch": "main", "dirty": 0, "only_here": 0, "behind": 0,
            "fetched": None, "job": None, "acts": ["fetch", "open"], "why_none": "", **more}


def drawn(*repositories):
    return splash.page({**splash.read(collected(), silent), "repositories": list(repositories)})


def test_every_repository_is_drawn_and_what_needs_a_person_comes_first():
    """Mutation: drop the not-cloned panel and a repository is on no panel."""
    text = drawn(repository("calm"), repository("late", behind=2),
                 repository("away", state=manage.ABSENT, acts=["clone"]),
                 repository("odd", state=manage.UNREADABLE, why="not <a> clone", acts=["open"]))
    for name in ("calm", "late", "away", "odd"):
        assert f'data-repository="{name}"' in text
    assert text.index('data-repository="late"') < text.index('data-repository="calm"')
    assert "2 behind" in text and "not &lt;a&gt; clone" in text


def test_only_what_is_offered_has_a_button():
    text = drawn(repository("qmcp", acts=["fetch", "stop"]))
    assert text.count('data-act="stop"') == 2      # its row, and its application's
    assert text.count('data-act="fetch" data-repository="qmcp"') == 1
    assert 'data-act="update"' not in text and 'data-act="start"' not in text


def test_how_a_press_ended_is_on_its_row_and_escaped():
    text = drawn(repository("a", job={"act": "fetch", "state": "failed", "said": "<b>no"}),
                 repository("b", acts=[], job={"act": "fetch", "state": "running", "said": ""}))
    assert "&lt;b&gt;no" in text and "<b>no" not in text
    assert "data-running" in text


class Pressed:
    """An estate that keeps what it was asked and does nothing."""

    def __init__(self):
        self.asked = []

    def now(self):
        return [repository("alpha")]

    def press(self, name, act):
        self.asked.append((name, act))
        return 202, "started"


@pytest.fixture
def estate():
    return Pressed()


@pytest.fixture
def served(estate):
    reading = splash.Reading(lambda: splash.read(collected(), silent))
    server = splash.Server(("127.0.0.1", 0), splash.handler(reading, {"pid": 7}, estate))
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
    assert status == 200 and "<h1>Dashboard</h1>" in text and "<title>QM</title>" in text
    status, text = ask(served, "/status.json")
    assert status == 200 and json.loads(text)["schema"] == 1
    assert ask(served, "/splash.css")[0] == 200
    assert ask(served, "/health") == (200, '{"pid": 7}')
    assert ask(served, "/elsewhere")[0] == 404
    assert ask(served, "/splash.js")[0] == 200


def press(port, body='{"repository": "alpha", "act": "fetch"}', path="/act", **headers):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request("POST", path, body, {"Origin": f"http://127.0.0.1:{port}", **headers})
    return connection.getresponse().status


def test_a_press_from_the_page_is_passed_on(served, estate):
    assert press(served) == 202
    assert estate.asked == [("alpha", "fetch")]


def test_a_press_from_anywhere_else_is_refused(served, estate):
    """A page on another site, or another port here, can send this server a
    request. Mutation: drop the Origin comparison and it presses a button."""
    for origin in ("http://elsewhere.example", "http://127.0.0.1:1", "null", ""):
        assert press(served, Origin=origin) == 403
    named = {"Host": "elsewhere.example", "Origin": "http://elsewhere.example"}
    assert press(served, **named) == 421
    assert ask(served, "/act", method="POST")[0] == 403
    assert ask(served, "/act")[0] == 404
    assert estate.asked == []


def test_a_press_that_names_nothing_is_refused(served, estate):
    for body in ("", "[]", "{}", "no", '{"repository": 1, "act": "fetch"}', '"' + "x" * 5000 + '"'):
        assert press(served, body) == 400
    assert press(served, path="/elsewhere") == 404
    assert estate.asked == []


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
