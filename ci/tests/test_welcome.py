"""The dashboard's first run: what Home says, what ends it, and what it leaves behind.

Every page is drawn from a document of the test's own, and `welcome.json` is a
file in the test's folder, so nothing here reads this machine or its state.
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import app  # noqa: E402
import dashboard  # noqa: E402
import splash  # noqa: E402
import todo  # noqa: E402
import welcome  # noqa: E402
from test_splash import collected, estate, press, repository, row, served, silent  # noqa: E402, F401

SIGNED_OUT = {**splash.pulls.NOBODY, "why": "To get started with GitHub CLI, please run:  gh auth login"}
SIGNED_IN = {**splash.pulls.NOBODY, "as_of": "2026-12-31T00:00:00+00:00", "login": "<new>", "own": 2,
             "reviews": [{"id": "a", "said": "by b", "links": [{"said": "1 x", "url": "u"}, {"said": "2 y", "url": "v"}]}]}


@pytest.fixture(autouse=True)
def a_state_folder_of_its_own(tmp_path, monkeypatch):
    (tmp_path / ".venv").mkdir()
    monkeypatch.setattr(dashboard, "repo_of", lambda surface: tmp_path)
    monkeypatch.setattr(splash.decisions, "KEPT", tmp_path / "decisions.json")
    monkeypatch.setattr(welcome, "KEPT", tmp_path / "welcome.json")
    monkeypatch.setattr(splash.modelservice, "find", lambda: None)


def document(*rows, repositories=(), model=False, **more):
    return {**splash.read(collected(*rows), silent, listening=lambda port: model),
            "repositories": list(repositories), **more}


def panel(text: str, name: str) -> str:
    return text.split(f'<section data-panel="{name}"')[1].split("</section>")[0]


def test_the_statement_is_the_sites_own():
    """Mutation: reword what Quaternion Media makes here, and the site and the
    dashboard say two things."""
    front = re.sub(r"<[^>]+>", "", (CI_DIR.parent / "docs" / "index.md").read_text(encoding="utf-8"))
    assert f"# {welcome.HEADLINE}" in front
    assert welcome.MAKES in front and welcome.EACH.rstrip(".") in front


def test_a_first_run_opens_on_home_and_says_what_this_is():
    """Mutation: draw To do in front, or leave the statement out."""
    text = splash.page(document(pulls=SIGNED_OUT))
    home = panel(text, "home")
    assert "data-first-run" in home and welcome.HEADLINE in home and welcome.MAKES in home
    assert json.loads(text.split('data-layout="')[1].split('"')[0].replace("&quot;", '"'))["row"][0]["column"][0]["stack"][:2] == [
        "home", "todo"]
    assert "Your first hour" in home and 'data-act="toured"' in home


def test_looking_round_is_kept_and_home_then_says_what_is_yours(tmp_path):
    """Mutation: keep nothing, and every visit is a first one; keep it in the
    browser alone, and the window and a tab disagree."""
    assert welcome.first(welcome.read())
    assert welcome.press("nonsense")[0] == 400 and not (tmp_path / "welcome.json").exists()
    assert welcome.press(welcome.TOURED)[0] == 200 and not welcome.first(welcome.read())
    text = splash.page(document(pulls=SIGNED_IN, welcome=welcome.read(),
                                repositories=[repository("a", only_here=1), repository("b")]))
    home = panel(text, "home")
    assert "data-first-run" not in home and "<h3>Yours</h3>" in home and 'data-act="tour"' in home
    assert "<dt>wait for your review</dt><dd>2</dd>" in home and "<dt>open, that you opened</dt><dd>2</dd>" in home
    assert "<dt>with work only this computer holds</dt><dd>1</dd>" in home and "<dt>cloned here</dt><dd>2</dd>" in home
    assert "&lt;new&gt;" in home and "<new>" not in home
    assert '"stack": ["home", "todo"' in text.replace("&quot;", '"')   # in front after the first run too
    assert text.index('data-panel="home"') < text.index('data-panel="todo"')
    assert welcome.press(welcome.TOUR)[0] == 200 and welcome.first(welcome.read())


def test_a_press_from_the_page_ends_the_first_run(served, estate):  # noqa: F811
    """Mutation: send the press to the estate, which knows no such repository."""
    assert press(served, json.dumps({"repository": welcome.KEY, "act": welcome.TOURED})) == 200
    assert not welcome.first(welcome.read()) and estate.asked == []


def test_a_state_file_that_cannot_be_read_is_a_first_run(tmp_path):
    """Mutation: raise, and a damaged file takes the page down."""
    (tmp_path / "welcome.json").write_text("[not json", encoding="utf-8")
    assert welcome.first(welcome.read())


def test_each_family_that_stands_alone_is_a_door_with_its_own_counts():
    """Mutation: count only a family's direct members, and performing loses
    everything its inner families hold."""
    joined = {"families": [{"name": "show", "within": None, "drives": "a show \u2014 what is seen"},
                           {"name": "room", "within": "show", "drives": "the room"},
                           {"name": "play", "within": None, "drives": "play"}],
              "systems": [{"id": "a", "family": ["show"]}, {"id": "b", "family": ["room"]},
                          {"id": "c", "family": ["play"]}, {"id": "d", "family": []}]}
    rows = [repository("b"), repository("c", path=None)]
    assert welcome.doors(joined, rows) == [
        {"name": "show", "drives": "a show", "more": "what is seen", "members": 2, "here": 1},
        {"name": "play", "drives": "play", "more": "", "members": 1, "here": 0}]


def test_the_header_names_what_there_is_and_each_name_is_a_press():
    """Mutation: put a count back, name a group To do does not hold, or list
    in Home fewer than the header names."""
    found = document(row("qm", 9000, session="somebody"), pulls=SIGNED_OUT)
    found["surfaces"][0].update(state="held", url="http://127.0.0.1:1/", note="")
    found.update(up=1, unidentified=1)
    text = splash.page(found)
    status = text.split('<div id="status">')[1].split("</div>")[0]
    said = re.sub(r"<[^>]+>", "", status.split('<p class="checked">')[0])
    assert said == "To do: GitHub sign-in\u00b7".replace("\u00b7", "") + "Running: qm \u00b7 a port to identify"
    assert not re.search(r"\d", said)
    assert '<button type="button" data-show="todo" data-at="todo-host">GitHub sign-in</button>' in status
    assert '<button type="button" data-show="home" data-at="home-running">qm</button>' in status
    assert 'data-show="home" data-at="home-unidentified">a port to identify</button>' in status
    assert 'id="todo-host"' in panel(text, "todo")
    home = panel(text, "home")
    assert 'id="home-running"' in home and 'id="home-unidentified"' in home
    listed = welcome.running(found)
    assert [one["known"] for one in listed] == [False, True] and "started by somebody" in home
    assert f'uv run qm instances --port {found["surfaces"][0]["port"]}' in home


def test_the_header_names_each_group_once_and_a_port_where_to_do_asks_about_it():
    """Mutation: name a port in both lines, or name each of two ports."""
    rows = [{**repository("kept", acts=[]), "only_here": 2, "dirty": 0}]
    steps = todo.steps(rows, 0, [9001], [{"id": "odd", "title": "in no family", "how": "Give it one."}],
                       pulls={"reviews": [{"id": "a", "said": "", "links": []}], "drafts": []})
    assert [g["name"] for g in todo.groups(steps)] == ["reviews waiting", "work not pushed", "a port to identify"]
    assert todo.groups(steps)[-1]["key"] == "port-9001"
    two = todo.steps([], 0, [9001, 9002], [])
    assert [g["name"] for g in todo.groups(two)] == ["ports to identify"]
    running = [{"name": "qmcp", "known": True}, {"name": "joe", "known": True}, {"name": "joe", "known": True},
               {"name": "x", "known": False}]
    words = lambda html: re.sub(r"<[^>]+>", "", html)                       # noqa: E731
    assert words(splash._tally(running, steps)) == "Running: qmcp \u00b7 joe"
    assert words(splash._tally(running, [])) == "Running: qmcp \u00b7 joe \u00b7 a port to identify"
    assert splash._tally([], steps) == "Nothing running"
    assert all(step["group"] and step["group"] == step["group"].strip() for step in steps)


def test_a_line_of_the_header_names_three_and_offers_the_rest_as_a_press():
    """Mutation: name every group or application, and the header wraps on a
    busy machine; or let the cap push the port out of sight."""
    words = lambda html: re.sub(r"<[^>]+>", "", html)                       # noqa: E731
    many = [{"name": n, "known": True} for n in ("a", "b", "c", "d")]
    assert words(splash._tally(many[:3], [])) == "Running: a \u00b7 b \u00b7 c"
    assert words(splash._tally(many, [])) == "Running: a \u00b7 b \u00b7 c \u00b7 and more"
    held = [{"name": "x", "known": False}, *many[:3]]
    assert words(splash._tally(held, [])) == "Running: a \u00b7 b \u00b7 a port to identify \u00b7 and more"
    assert words(splash._tally(held[:3], [])) == "Running: a \u00b7 b \u00b7 a port to identify"
    assert 'data-show="home" data-at="home-running">and more</button>' in splash._tally(many, [])
    rows = [{**repository("kept", acts=["update"]), "only_here": 2, "dirty": 0, "behind": 1}]
    pulls = {"reviews": [{"id": "a", "said": "", "links": []}], "drafts": [{"id": "a", "said": "", "links": []}],
             "why": "", "as_of": "2000-01-01T00:00:00Z"}
    found = document(pulls=pulls, repositories=rows)
    status = splash.page(found).split('<div id="status">')[1].split("</div>")[0]
    line = words(status.split("</p>")[0])
    assert line == "To do: reviews waiting \u00b7 work not pushed \u00b7 repositories out of date \u00b7 and more"
    assert '<button type="button" data-show="todo">and more</button>' in status


SHOWN_IN = ("ci/splash.py", "ci/welcome.py", "ci/todo.py", "ci/readback.py", "ci/modelservice.py",
            "ci/assets/splash.js", "ci/assets/triage.js",

            "ci/assets/systems.js", "ci/assets/space/space.js", "ci/assets/dock/dock.js")

def texts(path: Path) -> list[str]:
    """Every string a Python file holds but its docstrings, or a script with its comments taken out."""
    source = path.read_text(encoding="utf-8")
    if path.suffix != ".py":
        return [re.sub(r"/\*.*?\*/|(?<![:\\])//[^\n]*", "", source, flags=re.S)]
    tree = ast.parse(source)
    docs = {id(node.body[0].value) for node in ast.walk(tree)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant)}
    docs |= {id(node.value) for node in ast.walk(tree)                      # a string that documents a name
             if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)}
    return [node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs]


def vague(text: str) -> list[str]:
    return re.findall(r"(?<![A-Za-z])things?(?![A-Za-z])", text, flags=re.I)


def test_no_text_the_page_shows_calls_anything_a_thing():
    """Mutation: write "3 things to do" in the header, and this names the file."""
    assert vague("One thing. Two Things, and a thing's name.") == ["thing", "Things", "thing"]
    assert not vague("something, nothing, anything, everything, Nothing to do, plaything")
    root = Path(splash.__file__).resolve().parent.parent
    for name in SHOWN_IN:
        found = texts(root / name)
        assert found, name
        said = [t for t in found if vague(t)]
        assert not said, f"{name}: {said}"


def test_the_first_application_is_one_that_is_up_then_one_a_press_brings():
    """Mutation: offer the first in the table whatever its state, and a newcomer
    is sent to something that is not there."""
    found = document()
    names = [e["repo"] for e in sorted(found["surfaces"], key=lambda e: not e["look"])]
    rows = {name: repository(name, path=None, acts=["clone"]) for name in names}
    assert welcome.to_see(found, rows)["act"] == "clone" and welcome.to_see(found, rows)["name"] == names[0]
    rows[names[-1]] = repository(names[-1], acts=["start"])
    assert (welcome.to_see(found, rows)["name"], welcome.to_see(found, rows)["act"]) == (names[-1], "start")
    up = next(e for e in found["surfaces"] if e["repo"] == names[1])
    up.update(state="up", url="http://127.0.0.1:1/")
    assert welcome.to_see(found, rows)["links"] == [{"what": f"Open {names[1]}", "url": "http://127.0.0.1:1/"}]
    show = {"name": "A show", "what": "w", "state": "up", "next": "Press GO", "links": [{"what": "GO", "url": "g"}],
            "parts": []}
    assert welcome.to_see({**found, "setups": [show]}, rows)["look"] == "Press GO"
    assert welcome.to_see(document(), {}) is None


def test_what_triage_needs_is_a_path_with_a_press_and_goes_when_it_is_met():
    """Mutation: say nothing until Triage is pressed, and its needs arrive as an error."""
    found = document()
    harness = next(e for e in found["surfaces"] if e["name"] == "harness")
    qmcp = repository(harness["repo"], acts=["start"])
    first, second = welcome.needs(found, {harness["repo"]: qmcp})
    assert (first["state"], first["row"], second["state"]) == ("not running", qmcp, "not installed")
    assert second["service"]["command"] == "uv run qmcp localmodel plan"
    home = panel(splash.page({**found, "repositories": [qmcp]}), "home")
    assert "data-triage-needs" in home and f'data-act="start" data-repository="{harness["repo"]}"' in home
    assert "<div data-needs></div>" in splash.TRIAGE
    away = welcome.needs(found, {harness["repo"]: repository(harness["repo"], path=None, acts=["clone"])})[0]
    assert away["state"] == "not cloned"
    met = document(model=True)
    next(e for e in met["surfaces"] if e["name"] == "harness")["state"] = "up"
    assert welcome.needs(met, {})[1]["state"] == "running"       # a port that answers is not a model held
    met["model"]["state"] = "ready"
    assert welcome.needs(met, {}) == [] and "data-triage-needs" not in panel(splash.page(met), "home")
    only_model = welcome.needs(document(model=True), {})
    assert [n["met"] for n in only_model] == [False, False] and only_model[1]["state"] == "running"
    assert "qmcp is not running" in only_model[1]["said"]


def test_a_computer_that_is_not_signed_in_is_told_so_first_and_given_the_command():
    """Mutation: leave it as a note at the foot, under chores it cannot act on."""
    steps = todo.steps([], 0, [], [], pulls=SIGNED_OUT)
    assert [(s["key"], s["command"]) for s in steps] == [("host", "gh auth login")]
    assert todo.steps([], 0, [], [], pulls=SIGNED_IN)[0]["key"] == "reviews"
    home = panel(splash.page(document(pulls=SIGNED_OUT)), "home")
    assert "<code>gh auth login</code>" in home and "Open issues to take one from" in home


def test_upkeep_of_the_roster_is_folded_and_is_not_counted_as_yours():
    """Mutation: count it, and a newcomer's header names chores of the organisation's."""
    settle = [{"id": "odd", "title": "in no family", "how": "Give it one."}]
    steps = todo.steps([{**repository("late"), "behind": 1, "acts": ["update"]}], 0, [], settle)
    assert [s["whose"] for s in steps] == [todo.YOURS, todo.ROSTER] and len(todo.own(steps)) == 1
    text = splash._todo(steps, {}, set())
    assert text.index("is out of date") < text.index('<details data-fold="roster">') < text.index("in no family")
    assert "Keeping the roster: 1" in text
    alone = splash._todo(todo.steps([], 0, [], settle), {}, set())
    assert "Nothing needs you" in alone and "Keeping the roster: 1" in alone


def test_no_browser_names_the_command_that_gets_one():
    """Mutation: name three home pages and no command, and the install stops
    with nothing to run."""
    none = lambda browser: None                                             # noqa: E731
    said = app.choose(None, None, none, which=lambda name: name if name == "winget" else None)
    assert "winget install --id LibreWolf.LibreWolf --exact" in said
    assert "brew install --cask ungoogled-chromium" in app.choose(
        "ungoogled-chromium", None, none, which=lambda name: name if name == "brew" else None)
    bare = app.choose(None, None, none, which=lambda name: None)
    assert "This installs one" not in bare and "package manager" in bare
    # A manager that carries none of what was asked for is not offered.
    assert "This installs one" not in app.choose(
        "ungoogled-chromium", None, none, which=lambda name: name if name == "winget" else None)
    for browser in app.BROWSERS:
        assert set(browser.packages) <= set(app.MANAGERS)
