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
    monkeypatch.setattr(splash.decisions, "KEPT", tmp_path / "decisions.json")
    monkeypatch.setattr(dashboard, "STATE", tmp_path / "dashboard.json")
    monkeypatch.setattr(splash.modelservice, "find", lambda: None)


def surfaces(document):
    return {entry["name"]: entry for entry in document["surfaces"]}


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


def test_a_server_a_run_file_declares_is_listed_once_and_the_page_never_is():
    """Mutation: drop `placed` from the filter and the harness is listed twice;
    drop the page's own port and it lists itself."""
    document = splash.read(collected(row("qmcp", 3141), row("dossier", 9000, session="mine"),
                                     row("qm", 9001)), silent, own_port=9001)
    assert [(o["name"], o["url"]) for o in document["others"]] == [
        ("dossier", "http://127.0.0.1:9000/")]


def test_nothing_but_the_harness_list_is_asked_of_what_answers():
    """Reading one request of a harness's queue expires it, and reading the list
    does not. Mutation: fetch any other path, or another surface's port."""
    asked = []
    splash.read(collected(row("qmcp", 3141), undeclared=[18400, 2718, 9999]),
                lambda url: (asked.append(url), (0, None))[1])
    assert asked == ["http://127.0.0.1:3141/v1/human/requests?status=pending",
                     "http://127.0.0.1:3141/v1/model-ready"]


def test_a_setups_ports_are_its_own_and_a_family_elsewhere_is_listed():
    """Mutation: leave out the setups' ports and Loopback's hub is listed twice;
    leave out the family's own and one started by hand is nowhere."""
    document = splash.read(collected(undeclared=[18700, 18505, 18400]), silent)
    assert [one["port"] for one in document["others"]] == [18400]


def test_a_setup_is_drawn_with_what_it_offers_and_escaped():
    """Mutation: draw a member that is down as a link, or print unescaped."""
    one = {"id": "loopback", "name": "Play", "what": "One show.", "state": "up", "words": "up",
           "why": "", "acts": ["stop"], "report": None, "next": "Press GO.", "restart": True,
           "links": [{"what": "GO", "url": "http://127.0.0.1:1/go"}], "printed": ["<b>"],
           "job": {"act": "restart", "of": "loopback/leo", "state": "done", "said": "leo is back"},
           "parts": [{"name": "hub", "up": True, "url": "http://127.0.0.1:1/", "last": "cue 2: done"},
                     {"name": "leo", "up": False, "url": None, "last": ""}]}
    text = splash._setup(one)
    assert 'data-act="stop" data-repository="setup/loopback"' in text
    assert 'data-act="restart" data-repository="setup/loopback/leo"' in text
    assert 'href="http://127.0.0.1:1/go"' in text and "cue 2: done" in text
    assert 'data-said="setup/loopback/leo">leo is back' in text       # the button pressed finds it
    assert "not up yet" in text and "&lt;b&gt;" in text and "<b>" not in text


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
    assert "<script>alert" not in said and said.count("&lt;script&gt;alert") == 6


def test_what_is_running_comes_first():
    entries = splash.read(collected(row("joe", 1259)), silent)["surfaces"]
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
    assert text.count('data-act="stop"') == 3      # its row, its page, and its application's
    assert text.count('data-act="fetch" data-repository="qmcp"') == 2
    assert 'data-act="update"' not in text and 'data-act="start"' not in text


def test_a_command_is_shown_only_where_nothing_can_be_pressed():
    """Mutation: write the command whatever the row offers."""
    command = "uv run qm dashboard --start harness"
    assert command in drawn(repository("qmcp"))
    assert command not in drawn(repository("qmcp", acts=["start"]))


def machine_panel(*others):
    return splash._machines(list(others), "This one.")


def test_another_machine_has_its_state_and_the_one_command_that_changes_it():
    """Mutation: give a machine that is away the command of one that is here."""
    text = machine_panel({"name": "a", "here": True}, {"name": "<b>", "here": False})
    assert "--window a" in text and "--expect a" not in text
    assert "--expect &lt;b&gt;" in text and "--window &lt;b" not in text and "<b>" not in text


def test_with_no_other_machine_the_panel_is_how_to_add_one():
    """Mutation: fold the two steps away whether or not a machine is listed."""
    assert "<details" not in machine_panel() and "--listen" in machine_panel()
    assert "<details" in machine_panel({"name": "a", "here": False})


def test_a_machine_is_asked_only_where_its_port_is_held(tmp_path, monkeypatch):
    """Mutation: say a machine is here because the file names it."""
    import orchestrator
    kept = tmp_path / "peers.json"
    monkeypatch.setattr(orchestrator, "PEERS", kept)
    assert splash.machines(lambda port: True) == []
    kept.write_text('{"b": 2, "a": 1}', encoding="utf-8")
    assert splash.machines(lambda port: "since" if port == 1 else None) == [
        {"name": "a", "here": True}, {"name": "b", "here": False}]
    kept.write_text("not json", encoding="utf-8")
    assert splash.machines(lambda port: True) == []


def test_who_waits_is_counted_from_the_list_and_only_of_a_harness_that_is_up():
    """Reading one request expires it. Mutation: ask for a request by its name."""
    asked = []

    def fetch(url):
        asked.append(url)
        return 200, {"requests": [{}, {}]}
    assert splash.waiting([{"name": "harness", "state": "down", "port": 1}], fetch) == 0 and not asked
    assert splash.waiting([{"name": "harness", "state": splash.UP, "port": 1}], fetch) == 2
    assert asked == ["http://127.0.0.1:1/v1/human/requests?status=pending"]


def test_how_a_press_ended_is_on_its_row_and_escaped():
    text = drawn(repository("a", job={"act": "fetch", "state": "failed", "said": "<b>no"}),
                 repository("b", acts=[], job={"act": "fetch", "state": "running", "said": ""}))
    assert "&lt;b&gt;no" in text and "<b>no" not in text
    assert "data-running" in text


class Pressed:
    """An estate that keeps what it was asked and does nothing."""

    def __init__(self):
        self.asked = []

    def now(self, wait=None):
        return [repository("alpha")]

    def age(self):
        return 0.0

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


def test_a_press_on_a_setup_goes_to_the_setups(estate):
    """Mutation: pass it to the clones, which hold nothing by that name."""
    some = Pressed()
    some.now = list
    server = splash.Server(("127.0.0.1", 0), splash.handler(
        splash.Reading(lambda: splash.read(collected(), silent)), {}, estate, some))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert press(server.server_port, '{"repository": "setup/family/leo", "act": "restart"}') == 202
        assert ask(server.server_port, "/")[0] == 200
    finally:
        server.shutdown()
        server.server_close()
    assert some.asked == [("family/leo", "restart")] and estate.asked == []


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


class Unread(Pressed):
    """An estate whose first reading has not ended, until the test says so."""

    def __init__(self):
        super().__init__()
        self.read = threading.Event()

    def now(self, wait=None):
        return super().now() if self.read.wait(10 if wait is None else wait) else None


def test_the_page_is_drawn_before_the_machine_has_been_read(monkeypatch):
    """It says what it is still reading, and states no figure it does not have.
    Mutation: wait for the clones or the ports, and the first answer never comes;
    draw no rows as none, and it says that nothing is to do."""
    monkeypatch.setattr(splash, "PATIENCE", 0)
    ports, estate = threading.Event(), Unread()
    reading = splash.Reading(lambda: ports.wait(10) and splash.read(collected(), silent))
    server = splash.Server(("127.0.0.1", 0), splash.handler(reading, {}, estate))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        status, text = ask(server.server_port, "/")
        assert status == 200 and "Reading the clones here" in text and "Reading the applications here" in text
        assert "data-running" in text and 'class="map"' in text
        for figure in ("Nothing to do", "Nothing needs you", "Nothing running", "Running:", "To do:", "No repository is cloned",
                       "No other server", "0 clones", " to do<"):
            assert figure not in text
        ports.set()
        reading.now()
        text = ask(server.server_port, "/")[1]
        assert "Reading the clones here" in text and "Reading the applications here" not in text
        assert "Nothing to do" not in text
        estate.read.set()
        assert "data-running" not in ask(server.server_port, "/")[1]
    finally:
        server.shutdown()
        server.server_close()


def test_a_reading_from_long_ago_is_said_to_be_taken_again():
    """Mutation: show what was read hours ago as it stands now."""
    document = {**splash.read(collected(), silent), "repositories": [repository("alpha")]}
    assert "data-running" not in splash.page(document)
    assert "data-running>reading again" in splash.page({**document, "late": True})
    text = splash.page({**document, "rereading": True})
    assert "Reading the clones here again" in text and 'data-repository="alpha"' in text


def test_a_server_begins_to_read_before_it_is_asked(tmp_path, monkeypatch):
    """Mutation: leave the first reading to the first page."""
    begun = [threading.Event(), threading.Event()]
    monkeypatch.setenv("QM_RUN_DIR", str(tmp_path))
    monkeypatch.setattr(splash, "read", lambda **_: begun[0].set() or {})
    monkeypatch.setattr(manage.Estate, "refresh", lambda self: begun[1].set())
    server, declared = splash.start(0)
    server.server_close()
    assert all(one.wait(10) for one in begun) and declared.parent == tmp_path


def test_one_connection_brings_many_files_and_a_press_ends_it(served):
    """Mutation: speak HTTP/1.0, or close after a press without saying so."""
    connection = http.client.HTTPConnection("127.0.0.1", served, timeout=10)
    connection.connect()
    first = connection.sock
    for path in ("/splash.css", "/splash.js", "/elsewhere"):
        connection.request("GET", path)
        connection.getresponse().read()
        assert connection.sock is first
    connection.request("POST", "/act", "{}", {"Origin": f"http://127.0.0.1:{served}"})
    assert connection.getresponse().getheader("Connection") == "close"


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


def shown(document):
    return splash.page({**document, "repositories": []}).split('data-panel="show"')[1].split("</section>")[0]


def test_a_show_that_is_up_opens_each_page_whose_port_answers(monkeypatch):
    """The show's ports are stood in for by what the reading collected, so no
    show on this machine is dialled. Mutation: leave `shows` out of `read`, or
    the Show panel out of `page`, and GO is not on the page; link a page
    whatever its port says, and ShowStopper's clock is a link to nothing."""
    monkeypatch.setattr(dashboard, "show_repo", lambda show: Path("hearth"))
    document = splash.read(collected(undeclared=[18700, 18730]), silent)
    loopback = document["shows"][0]
    assert loopback["up"] and loopback["name"] == "Loopback"
    answers = {page["url"]: page["answers"] for page in loopback["pages"]}
    assert answers["http://127.0.0.1:18700/programmer"] and answers["http://127.0.0.1:18730/joe/stand/"]
    assert not answers["http://127.0.0.1:18710/"]
    text = shown(document)
    for place in ("18700/programmer", "18700/script", "18730/joe/stand/"):
        assert f'href="http://127.0.0.1:{place}"' in text
    assert 'href="http://127.0.0.1:18710/"' not in text
    clock = text.split("ShowStopper&#x27;s clock")[1].split("</li>")[0]
    assert "does not answer" in clock
    assert "joe&#x27;s stand" in text           # a repository keeps its own spelling
    assert "up on 18700" in text and "demo/loopback.py" not in text
    assert '<ul class="links">' in text and 'class="names"' not in text


def test_a_show_that_is_down_says_the_command_that_starts_it_and_links_nowhere(monkeypatch):
    """Mutation: link a page of a show whose hub does not answer, or drop the
    command, and a person is sent to a dead page with no way to bring it up."""
    monkeypatch.setattr(dashboard, "show_repo", lambda show: Path("hearth"))
    document = splash.read(collected(undeclared=[18730]), silent)     # a member alone is no show
    assert not document["shows"][0]["up"]
    text = shown(document)
    assert "<code>uv run python demo/loopback.py --dev DEV</code>" in text and "in hearth" in text
    assert "not running" in text and "href=" not in text and "does not answer" not in text
    assert "GO: fires the next cue" in text
    # Mutation: list them as the links are, side by side, and with no link to
    # mark where one name ends the next begins on the same line.
    assert '<ul class="names"><li>GO: fires the next cue</li>' in text and 'class="links"' not in text

    monkeypatch.setattr(dashboard, "show_repo", lambda show: None)
    absent = shown(splash.read(collected(), silent))
    assert "hearth is not cloned beside this clone" in absent and "demo/loopback.py" not in absent


def test_the_show_panel_offers_start_and_no_press_that_fires_a_cue():
    """The one press on the panel is the Start of the setup that runs the same
    show, and only where that setup offers it. Mutation: offer a press while
    the show is up, or one the setup does not offer, and this fails."""
    show = {"name": "Loopback", "family": "performing", "repo": "hearth", "port": 18700,
            "up": False, "present": True, "command": "run <it>", "note": "a note",
            "pages": [{"url": "http://127.0.0.1:18700/programmer", "what": "GO", "answers": False}]}
    setup = {"id": "loopback", "acts": ["start"], "why": "", "job": None}
    down = splash._shows([show], [setup])
    assert down.count("<button") == 1
    assert 'data-act="start" data-repository="setup/loopback"' in down
    assert "run &lt;it&gt;" in down and "<it>" not in down
    held = splash._shows([show], [{**setup, "acts": [], "why": "It needs a checkout of leo."}])
    assert "<button" not in held and "It needs a checkout of leo." in held
    starting = splash._shows([show], [{**setup, "acts": [], "job": {
        "act": "start", "of": "loopback", "state": "running", "said": ""}}])
    assert "<button" not in starting and "data-running" in starting
    up = splash._shows([{**show, "up": True, "pages": [{**show["pages"][0], "answers": True}]}],
                       [{**setup, "acts": ["stop", "check"]}])
    assert "<button" not in up and 'href="http://127.0.0.1:18700/programmer"' in up
    assert "data-act" not in up and "<form" not in up


def test_every_panel_is_in_one_group_and_each_group_has_a_stack():
    """Mutation: leave a panel out of `GROUPS`, and the page cannot be drawn;
    mix two groups in a stack of the arrangement, and a stack is headed by neither."""
    text = splash.page({**splash.read(collected(), silent), "repositories": []})
    drawn = text.split("<main")[1]
    assert drawn.count("<section ") == drawn.count(' data-group="') == len(splash.GROUP)
    assert drawn.count("data-group-first") == len(splash.GROUPS)
    stacks = []
    def walk(node):
        stacks.append(node["stack"]) if "stack" in node else [walk(child) for child in node.get("row") or node["column"]]
    walk(splash.layout())
    for stack in stacks:
        assert len({splash.GROUP[panel] for panel in stack} - {"Start here"}) == 1, stack


def test_what_was_decided_is_with_what_needs_a_person_and_home_is_in_front_of_both():
    """Mutation: group Decided with Progress, or put To do first in the stack
    Home shares, and Reset layout lands a person somewhere else."""
    assert splash.GROUP["decided"] == splash.GROUP["todo"] == "What needs you"
    assert splash.LAYOUT["row"][0]["column"][0]["stack"] == [
        "home", *dict(splash.GROUPS)["What needs you"]]
    text = splash.page({**splash.read(collected(), silent), "repositories": []})
    assert '<section data-panel="decided" data-title="Decided" data-group="What needs you">' in text
