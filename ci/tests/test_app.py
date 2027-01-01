"""`qm app` opens only an open browser, under a profile of its own, on this page.

No test here opens a browser: `uv run qm app --walk` does, and
`ci/tests/test_panel_walk.py` where a browser is on the machine.
"""

from __future__ import annotations

import json
import os
import socket
import sys
import threading
from contextlib import nullcontext
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import app  # noqa: E402
import app_walk  # noqa: E402

WOLF, CHROMIUM, FOX = app.BROWSERS
NOWHERE = {"which": lambda name: None, "platform": "none"}


def program(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")
    return path


def test_a_browser_is_looked_for_in_its_own_folder_first(tmp_path):
    """The shallowest answers, a browser carrying helpers further down.
    Mutation: ask the path first, or take the last found."""
    held = program(tmp_path / "firefox" / "core" / "firefox.exe")
    program(tmp_path / "firefox" / "core" / "a" / "firefox.exe")
    on_path = {"which": lambda name: f"/bin/{name}", "platform": "none"}
    assert app.find(FOX, tmp_path, **on_path) == held
    assert app.find(WOLF, tmp_path, **on_path) == Path("/bin/librewolf")
    assert app.find(WOLF, tmp_path, **NOWHERE) is None


def test_no_proprietary_browser_is_looked_for(tmp_path):
    """Google Chrome's program is `chrome`, as ungoogled-chromium's is, so
    that name counts only in a folder of its own. Mutation: add it to
    `on_path`, or add Chrome's own folder to `installed`."""
    asked = []
    for browser in app.BROWSERS:
        app.find(browser, tmp_path, "none", asked.append)
        places = " ".join(p for some in browser.installed.values() for p in some).lower()
        assert not any(word in places for word in ("google", "microsoft", "edge", "brave"))
    assert not {n for n in asked if n.startswith(("google", "chrome", "msedge", "microsoft"))}
    assert {b.licence for b in app.BROWSERS} <= {"MPL-2.0", "BSD-3-Clause"}


def test_the_first_here_is_opened_and_none_is_said_plainly(tmp_path):
    """Mutation: return the first of the table whether it is here or not."""
    here = tmp_path / "x"
    assert app.choose(None, None, lambda b: here if b is FOX else None) == (FOX, here)
    assert app.choose("firefox", None, lambda b: here) == (FOX, here)
    none = app.choose(None, None, lambda b: None)
    assert all(b.name in none and b.url in none for b in app.BROWSERS)
    assert "librewolf" not in app.choose("firefox", None, lambda b: None)
    assert "--browser" in app.choose(None, str(tmp_path))
    assert "not a file" in app.choose("firefox", str(tmp_path / "gone"))


@pytest.mark.parametrize("browser", app.BROWSERS, ids=lambda b: b.name)
def test_every_browser_fills_the_screen_under_its_own_profile(browser):
    """Mutation: drop the profile from either branch, and the window opens in
    a person's own browser."""
    said = app.command(browser, Path("prog"), Path("prof"), "http://127.0.0.1:1/", "linux")
    assert said[0] == "prog" and any("prof" in word for word in said)
    assert {"--kiosk", "--start-fullscreen"} & set(said)
    assert sum("http://127.0.0.1:1/" in word for word in said) == 1


def test_a_plain_window_is_blinks_alone():
    """Mutation: keep `--start-fullscreen`, or drop `--app` and show an address bar."""
    said = app.command(CHROMIUM, Path("p"), Path("d"), "u", windowed=True)
    assert "--app=u" in said and "--start-fullscreen" not in said
    assert "--kiosk" in app.command(FOX, Path("p"), Path("d"), "u", windowed=True)


def test_on_windows_a_gecko_browser_is_waited_for():
    """Its first process leaves at once, and the page's server with it.
    Mutation: drop the flag, or pass it on every system."""
    said = {p: app.command(FOX, Path("f"), Path("d"), "u", p) for p in ("win32", "linux", "darwin")}
    assert [p for p, words in said.items() if "--wait-for-browser" in words] == ["win32"]


def test_a_gecko_profile_keeps_what_the_page_keeps(tmp_path):
    """Mutation: leave out the preference, and LibreWolf forgets the arrangement."""
    app.prepare(WOLF, tmp_path / "wolf", "http://127.0.0.1:1/")
    app.prepare(CHROMIUM, tmp_path / "chromium", "http://127.0.0.1:1/")
    told = (tmp_path / "wolf" / "user.js").read_text(encoding="utf-8").splitlines()
    assert 'user_pref("privacy.sanitize.sanitizeOnShutdown", false);' in told
    assert not (tmp_path / "chromium" / "user.js").exists()


def test_a_page_already_up_is_known_by_its_declaration_and_not_its_port():
    """Mutation: take any 200, or leave out the comparison of the pid, the
    repository or the port."""
    mine = {"repo": "qm", "pid": 7, "port": 9}
    answers = lambda url: (200, {"pid": 7})  # noqa: E731
    assert app.serving(9, answers, [mine])
    assert not app.serving(9, answers, [])
    assert not app.serving(9, lambda url: (200, {"pid": 8}), [mine])
    assert not app.serving(9, lambda url: (200, "hello"), [mine])
    assert not app.serving(9, lambda url: (0, None), [mine])
    assert not app.serving(9, answers, [{**mine, "repo": "joe"}])
    assert not app.serving(9, answers, [{**mine, "port": 10}])


def test_a_port_something_else_holds_is_refused(monkeypatch):
    """Mutation: open whatever answers there."""
    monkeypatch.setattr(app, "serving", lambda port: False)
    with socket.socket() as other:
        other.bind((app.HOST, 0))
        other.listen()
        said, stop = app.page_at(other.getsockname()[1])
    assert stop is None and "--port" in said


class Opened:
    pid = os.getpid()

    def __init__(self, command):
        self.command = command

    def wait(self):
        return 0


def test_the_window_closing_ends_what_was_started_for_it(tmp_path, monkeypatch):
    """Mutation: leave out `stop`, or leave the pid's file behind."""
    stopped = []
    monkeypatch.setattr(app, "page_at", lambda port: ("http://127.0.0.1:1/",
                                                      lambda: stopped.append(port)))
    assert app.open_app(FOX, Path("f"), 5, tmp_path, Opened) == 0
    assert stopped == [5]
    assert not (tmp_path / "profiles" / "firefox" / "qm-app.pid").exists()


def test_a_browser_that_will_not_start_is_said_and_leaves_nothing_up(tmp_path, monkeypatch, capsys):
    """Mutation: let the error out, and the page's server is left running."""
    stopped = []
    monkeypatch.setattr(app, "page_at", lambda port: ("u", lambda: stopped.append(port)))

    def refuse(command):
        raise OSError(13, "refused")
    assert app.open_app(FOX, Path("f"), 5, tmp_path, refuse) == 1
    assert stopped == [5] and "could not be started" in capsys.readouterr().err


def test_a_second_window_on_one_profile_is_refused(tmp_path, monkeypatch):
    """Mutation: skip `in_use`. A file left by a process that ended does not
    count, so its pid is asked about: mutation, count any file."""
    monkeypatch.setattr(app, "page_at", lambda port: ("u", lambda: None))
    held = program(tmp_path / "profiles" / "firefox" / "qm-app.pid")
    began = app.instances.created(os.getpid()) or 0
    held.write_text(f"{os.getpid()} {began}", encoding="utf-8")
    assert app.open_app(FOX, Path("f"), 5, tmp_path, Opened) == 1
    assert held.is_file()
    # The same pid, handed to another process since the machine restarted.
    # Mutation: leave out when it started.
    held.write_text(f"{os.getpid()} {began + 1}", encoding="utf-8")
    assert app.in_use(held.parent) == 0
    held.write_text(f"{os.getpid()} {began}", encoding="utf-8")
    monkeypatch.setattr(app.instances, "alive", lambda pid: False)
    assert app.open_app(FOX, Path("f"), 5, tmp_path, Opened) == 0


def test_the_page_served_for_it_is_the_splash_page():
    """Mutation: serve nothing, or leave the run-file behind."""
    url, stop = app.page_at(0)
    port = int(url.rstrip("/").rsplit(":", 1)[1])
    try:
        assert app.serving(port)
    finally:
        stop()
    assert not app.serving(port)


# --- the walk's own parts, with no browser


class Page:
    """A page that says yes to everything, or no."""

    def __init__(self, well):
        self.well, self.keyboard = well, self

    def goto(self, url):
        pass

    press = type = wait_for_timeout = goto

    def wait_for_function(self, script, arg=None, timeout=0):
        if not self.well:
            raise TimeoutError

    def evaluate(self, script, arg=None):
        return "kept" if self.well and "getItem" in script else ""


def test_the_walk_fails_where_a_step_or_a_browser_does(monkeypatch, capsys):
    """Mutation: keep only the last step's answer, or return 0 where a
    browser could not be driven."""
    def run(steps, well=True):
        monkeypatch.setattr(app_walk, "steps", lambda page: steps)
        monkeypatch.setattr(app_walk, "gecko", lambda *a: nullcontext(Page(well)))
        return app_walk.main(["u", "firefox=f"])
    assert run([("a", True)]) == 0
    assert run([("a", False), ("b", True)]) == 1
    assert run([("a", True)], well=False) == 1

    def broken(*_):
        raise RuntimeError("no such program")
    monkeypatch.setattr(app_walk, "gecko", broken)
    assert app_walk.main(["u", "firefox=f"]) == 1
    assert "no such program" in capsys.readouterr().out
    assert app_walk.main(["u"]) == 2


def test_a_step_that_never_comes_true_is_said_and_not_raised():
    """Mutation: let `soon` raise, and the first miss hides every later step."""
    first = next(iter(app_walk.steps(Page(False))))
    assert first == ("it fills the screen", False)


def test_a_gecko_browser_is_spoken_to_in_its_own_framing():
    """Mutation: count characters rather than bytes, or drop an error."""
    heard = []
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()

        def browser():
            wire, _ = server.accept()
            with wire, wire.makefile("rb") as said:
                wire.sendall(b'2:{}')
                for error in (None, None, {"message": "refused"}):
                    size = b""
                    while (byte := said.read(1)) != b":":
                        size += byte
                    heard.append(json.loads(said.read(int(size))))
                    body = json.dumps([1, heard[-1][1], error, {"value": "\u00e9"}],
                                      ensure_ascii=False).encode()
                    wire.sendall(str(len(body)).encode() + b":" + body)
        threading.Thread(target=browser, daemon=True).start()
        page = app_walk.Gecko(server.getsockname()[1])
        assert page.evaluate("a => a", "\u00e9") == "\u00e9"
        with pytest.raises(RuntimeError, match="refused"):
            page.press("Enter")
        page.wire.close()
    assert [name for _, _, name, _ in heard] == [
        "WebDriver:NewSession", "WebDriver:ExecuteScript", "WebDriver:PerformActions"]
