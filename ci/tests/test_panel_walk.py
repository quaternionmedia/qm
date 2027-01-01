"""The page's panels, opened in a real browser: `ci/panel_walk.py`.

The walk runs where Playwright is. `test_the_panels_hold_in_a_browser` serves
a page of its own and runs the walk at the family demo's pin, in a Chromium
`ci/app.py` finds on this machine. Where there is no such browser, or uv's
cache does not hold that Playwright, it is skipped and says which: a skip is
not a pass, and `uv run qm app --walk` fetches the Playwright it names.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import app  # noqa: E402
import dashboard  # noqa: E402
import journey_pictures  # noqa: E402
import manage  # noqa: E402
import panel_walk  # noqa: E402
import splash  # noqa: E402
import test_progress  # noqa: E402


class Page:
    """A page that says yes to everything, or no."""

    def __init__(self, well):
        self.well, self.keyboard = well, self

    def goto(self, *args, **more):
        pass

    press = click = focus = reload = wait_for_timeout = set_viewport_size = on = goto

    def wait_for_function(self, script, arg=None, timeout=0):
        if not self.well:
            raise TimeoutError

    def evaluate(self, script, arg=None):
        return [["a", "A"], ["b", "B"]] if "setItem" in script else 0 if arg in ("tallest", "high") else ""


def test_the_walk_fails_where_a_step_or_the_browser_does(monkeypatch, capsys):
    """Mutation: keep only the last step's answer, or return 0 where the
    browser could not be driven."""
    def run(steps, well=True):
        monkeypatch.setattr(panel_walk, "steps", lambda page: steps)
        return panel_walk.main(["u", "p"], lambda program: (Page(well), lambda: None))
    assert run([("a", True)]) == 0
    assert run([("a", False), ("b", True)]) == 1

    def broken(program):
        raise RuntimeError("no such program")
    assert panel_walk.main(["u", "p"], broken) == 1
    assert "no such program" in capsys.readouterr().out
    assert panel_walk.main(["u"]) == 2


def test_a_step_that_never_comes_true_is_said_and_not_raised():
    """Mutation: let `soon` raise, and the first miss hides every later step."""
    assert next(iter(panel_walk.steps(Page(False)))) == ("the panels are in the dock", False)


def test_the_panels_are_walked_only_in_a_chromium(monkeypatch, capsys):
    """Mutation: take the first browser here whatever its engine, and a Gecko
    browser is handed to a walk that cannot drive it."""
    monkeypatch.setattr(app, "page_at", lambda port: pytest.fail("no page is needed"))
    fox = next(b for b in app.BROWSERS if b.engine != app.BLINK)
    assert app.panels([(fox, Path("f"))], 1) == 1
    assert "Chromium" in capsys.readouterr().err
    ran = []
    monkeypatch.setattr(app, "page_at", lambda port: ("http://page/", lambda: ran.append("stopped")))
    monkeypatch.setattr(app.subprocess, "run", lambda command: ran.append(command) or type("Done", (), {"returncode": 3}))
    chromium = next(b for b in app.BROWSERS if b.engine == app.BLINK)
    assert app.panels([(fox, Path("f")), (chromium, Path("c"))], 1) == 3
    assert ran[0][-3:] == [str(CI_DIR / "panel_walk.py"), "http://page/", "c"] and ran[1] == "stopped"


# --- in a browser


def repository(name, **more):
    return {"id": name, "name": name, "path": "x", "url": f"https://github.com/o/{name}",
            "rostered": True, "on_host": True, "archived": False, "family": [], "what": "",
            "state": manage.CLONED, "branch": "main", "dirty": 0, "only_here": 0, "behind": 0,
            "fetched": None, "job": None, "acts": ["fetch", "open"], "why_none": "", **more}


class Estate:
    def now(self, wait=None):
        return [repository("alpha"), repository("late", behind=2)]

    def age(self):
        return 0.0


class Quiet(splash.Server):
    def handle_error(self, request, client_address):
        """A browser that closes leaves a request unanswered, which is no fault."""


@pytest.fixture
def served(tmp_path, monkeypatch):
    """The page, from a reading of this test's own: nothing on this machine is
    dialled, and nothing a person keeps is read."""
    (tmp_path / ".venv").mkdir()
    monkeypatch.setattr(dashboard, "repo_of", lambda surface: tmp_path)
    monkeypatch.setattr(dashboard, "STATE", tmp_path / "dashboard.json")
    monkeypatch.setattr(splash.decisions, "KEPT", tmp_path / "decisions.json")
    monkeypatch.setattr(splash.welcome, "KEPT", tmp_path / "welcome.json")
    monkeypatch.setattr(splash.modelservice, "find", lambda: None)
    collected = {"generated_at": "2026-12-28T00:00:00Z", "instances": [], "undeclared": []}
    reading = splash.Reading(lambda: splash.read(collected, lambda url: (0, None), listening=lambda *a: False))
    past = splash.progress.Progress("o", test_progress.several_years(), lambda: test_progress.PLACES)
    past.view(wait=None)
    server = Quiet(("127.0.0.1", 0), splash.handler(reading, {}, Estate(), past=past))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()
    server.server_close()


def walker() -> list[str]:
    """The command that runs the walk, less the page, or a skip that says why."""
    found = next((path for browser in app.BROWSERS if browser.engine == app.BLINK
                  and (path := app.find(browser))), None)
    uv = shutil.which("uv")
    if not found or not uv:
        pytest.skip("no Chromium that `uv run qm app --list` knows is on this machine" if uv else "uv is not on the path")
    _, playwright = journey_pictures.pin()
    under = [uv, "run", "--offline", *app.under_playwright()[2:]]      # from the cache, or not at all
    if subprocess.run([*under, "-c", "import playwright"], capture_output=True, timeout=300).returncode:
        pytest.skip(f"uv's cache does not hold playwright {playwright}; `uv run qm app --walk` fetches it")
    return [*under, str(CI_DIR / "panel_walk.py"), "{url}", str(found)]


def test_the_panels_hold_in_a_browser(served):
    """Mutation: in `ci/assets/dock/dock.js`, leave `welcome` out of `open`,
    and a layout kept before a panel existed never shows it; or leave the list
    of what has been shown unwritten, and a panel closed comes back. Give a
    panel in `ci/splash.py` an empty body, a body wider than a narrow page,
    or have `ci/assets/splash.js` throw, and the walk names the panel or the
    error. Drop the `top` press from `ci/assets/progress.js`, and Progress's
    other scale is never chosen."""
    command = [served if part == "{url}" else part for part in walker()]
    done = subprocess.run(command, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "[ok]" in done.stdout and "NOT OK" not in done.stdout
