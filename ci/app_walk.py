"""Walk the splash page in a real browser, full screen, by keyboard. `qm app --walk` runs it.

    python ci/app_walk.py URL NAME=PROGRAM ...

It runs where Playwright is, which this corpus's own environment is not. Each
browser opens with the arguments `ci/app.py` gives it, under a throwaway
profile. Chromium is driven by Playwright. The Gecko browsers are driven over
Marionette, the remote protocol each carries, because LibreWolf refuses the
new window Playwright asks for.

The status is 0 when every assertion held in every browser, 1 when one did not
or a browser could not be driven, and 2 when none was given.
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app  # noqa: E402

FULL = "() => innerWidth === screen.width && innerHeight === screen.height"
FRONT = "id => document.getElementById(`tab-${id}`)?.getAttribute('aria-selected') === 'true'"


# The Space panel, to a script that names a part of it.
SPACE = """arg => {
  const panel = document.querySelector('section[data-panel="space"]')
  const part = name => panel.querySelector(`[data-space="${name}"]`)
  const rows = [...part('list').children]
  const chosen = part('list').querySelector('[aria-selected="true"]')?.dataset.id
  return %s
}"""


def space(page, soon):
    """The same, for one graph after another in the Space panel."""
    def has(what: str, arg=None, timeout: int = 5000) -> bool:
        return soon(SPACE % what, arg, timeout)

    def now(what: str):
        return page.evaluate(SPACE % what)

    yield "the whole corpus is listed", has(
        "'ready' in panel.dataset && rows.length > 9", timeout=30000)
    drawn = now("Boolean(panel.eye())")
    yield ("it is drawn, as much as is listed" if drawn else
           "this browser does not draw it, and the page says so"), has(
        "Number(part('view').querySelector('canvas').dataset.nodes) === rows.length" if drawn
        else "!part('refused').hidden && part('view').offsetWidth === 0")
    now("rows.find(row => row.tabIndex === 0).focus()")
    page.keyboard.type("codec")
    yield "typing finds a node and says what it is", has(
        "document.activeElement.dataset.id === chosen"
        " && part('about').querySelector('h3').textContent === 'codecartographer'")
    here = now("chosen")
    if drawn:
        yield "the eye goes to it", has(
            "!panel.eye().moving && Math.hypot(...panel.eye().at) > 1")
    page.keyboard.press("Enter")
    yield "Enter goes into the graph it stands for", has(
        "part('pick').value === 'project/codecartographer/code'"
        " && document.activeElement === rows[0]", timeout=90000)     # its code is read now
    few = now("rows.length")
    for _ in range(few):                             # past what holds nothing
        page.keyboard.press("ArrowDown")
        if now("document.activeElement.getAttribute('aria-expanded')") == "false":
            break
    page.keyboard.press("ArrowRight")
    yield "an arrow opens a node", has("rows.length > arg", few)
    page.evaluate("() => document.querySelector('main').dispatchEvent(new Event('dock:again'))")
    page.wait_for_timeout(1500)
    yield "a reading leaves it open and the focus on it", now("rows.length") > few and now(
        "document.activeElement.dataset.id === chosen")
    page.keyboard.press("ArrowLeft")
    yield "and an arrow closes it", has("rows.length === arg", few)
    page.evaluate("() => history.back()")
    yield "Back is where it was left", has("chosen === arg", here, timeout=20000)
    if not drawn:
        return
    now("part('view').querySelector('canvas').focus()")
    yaw = now("panel.eye().yaw")
    page.keyboard.press("ArrowLeft")
    yield "an arrow turns the drawing", has("panel.eye().yaw !== arg", yaw)
    page.keyboard.press("Escape")
    yield "Escape goes to the list", has("document.activeElement.dataset.id === chosen")
    now("part('alone').focus()")
    page.keyboard.type(" ")
    yield "the list can be had alone", has(
        "part('view').offsetWidth === 0 && part('list').offsetWidth > 0")


def steps(page):
    """(what was asked, whether it held), one at a time."""
    def soon(script: str, arg=None, timeout: int = 5000) -> bool:
        try:
            page.wait_for_function(script, arg=arg, timeout=timeout)
            return True
        except Exception:                            # noqa: BLE001
            return False

    yield "it fills the screen", soon(FULL)
    yield "the panels are in the dock", soon("() => !!document.querySelector('.dock .map')")
    yield "it opens dark", page.evaluate(
        "() => getComputedStyle(document.documentElement).colorScheme") == "dark"
    page.evaluate("() => document.querySelector('.chip[tabindex=\"0\"]').focus()")
    at = "() => document.activeElement.dataset.hold"
    first = page.evaluate(at)
    page.keyboard.press("ArrowRight")
    second = page.evaluate(at)
    yield f"an arrow moves along the map ({first} to {second})", second != first
    page.keyboard.press("Enter")
    yield "Enter opens the system", soon(FRONT, "system") and page.evaluate(
        "() => [...document.querySelectorAll('article[data-system]')]"
        ".filter(a => !a.hidden).map(a => a.dataset.system).join()") == second.split(" ")[-1]
    yield "and moves to it", soon("() => document.activeElement.matches('article h3')")
    page.keyboard.press("Escape")
    yield "Escape goes back to the map", soon(
        "id => document.activeElement.dataset.system === id", second.split(" ")[-1])
    page.evaluate("() => { document.getElementById('tab-map').focus() }")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")
    yield "the graphs in space come forward by keyboard", soon(FRONT, "space")
    yield from space(page, soon)
    page.evaluate("() => { document.getElementById('tab-space').focus() }")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")
    yield "the inventory comes forward by keyboard", soon(FRONT, "inventory")
    page.evaluate("() => document.querySelector('[data-filter=text]').focus()")
    page.keyboard.type("hearth")
    shown = ("() => [...document.querySelectorAll('tr[data-row]')].filter(r => !r.hidden)"
             ".map(r => r.querySelector('a').textContent)")
    yield "typing finds a repository", "hearth" in page.evaluate(shown) and len(
        page.evaluate(shown)) < 10
    page.evaluate("() => document.querySelector('main').dispatchEvent(new Event('dock:again'))")
    page.wait_for_timeout(1500)
    yield "a reading leaves the search as it was", page.evaluate(
        "() => document.activeElement.value") == "hearth" and len(page.evaluate(shown)) < 10
    page.evaluate("() => localStorage.setItem('qm:walk', 'kept')")


def ways_back(page, url: str):
    """The same of the ring, on a page that is not QM's: this one again, by a
    name that is another origin, so no network is asked."""
    away = url.replace("127.0.0.1", "localhost")

    def home() -> bool:
        try:
            page.wait_for_url(url, timeout=9000, wait_until="commit")
            return True
        except Exception:                            # noqa: BLE001
            return False

    def leave() -> None:
        page.goto(away, wait_until="domcontentloaded")

    def ring() -> None:
        page.mouse.click(500, 400, button="right")

    page.goto(url)
    leave()
    ring()
    page.mouse.click(500, 328)
    yield "away from it, a right-click has QM at the top", home()
    leave()
    ring()
    page.mouse.click(428, 400)
    yield "and Back at the left", home()
    leave()
    page.mouse.move(500, 400)
    page.mouse.down(button="right")
    page.mouse.move(470, 400)
    page.mouse.move(425, 400, steps=4)
    page.mouse.up(button="right")
    yield "held, dragged there and let go is the same", home()
    leave()
    ring()
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")
    yield "and so are an arrow and Enter", home()
    leave()
    page.mouse.click(50, page.evaluate("() => innerHeight") - 30)
    yield "its button goes back to QM", home()
    page.evaluate("() => { location.href = 'http://127.0.0.1:2299/' }")
    # Asked for by hand: a wait for an address ends at the failure on its way there.
    for _ in range(90):
        if page.url.startswith("chrome-extension:"):
            break
        page.wait_for_timeout(100)
    page.wait_for_load_state()
    page.keyboard.press("Enter")
    yield "a page that does not answer leads back too", home()


class Gecko:
    """A page in a Gecko browser, with the few calls `steps` makes of one.
    A message is its length, a colon and its JSON."""

    KEYS = {"ArrowLeft": "\ue012", "ArrowRight": "\ue014", "ArrowDown": "\ue015",
            "Enter": "\ue007", "Escape": "\ue00c"}

    def __init__(self, port: int):
        self.wire = socket.create_connection(("127.0.0.1", port), timeout=30)
        self.keyboard = self
        self.asked = 0
        self._hear()                                 # what it is, said unasked
        self._ask("WebDriver:NewSession")

    def _hear(self):
        size = b""
        while (byte := self.wire.recv(1)) != b":":
            if not byte:
                raise ConnectionError("the browser closed the connection")
            size += byte
        body = b""
        while len(body) < int(size):
            body += self.wire.recv(int(size) - len(body))
        return json.loads(body)

    def _ask(self, name: str, **given):
        self.asked += 1
        body = json.dumps([0, self.asked, name, given]).encode()
        self.wire.sendall(str(len(body)).encode() + b":" + body)
        _, _, error, said = self._hear()
        if error:
            raise RuntimeError(f"{name}: {error['message']}")
        return said

    def goto(self, url: str) -> None:
        self._ask("WebDriver:Navigate", url=url)

    def evaluate(self, script: str, arg=None):
        return self._ask("WebDriver:ExecuteScript", script=f"return ({script})(arguments[0])",
                         args=[arg])["value"]

    def wait_for_timeout(self, milliseconds: int) -> None:
        time.sleep(milliseconds / 1000)

    def wait_for_function(self, script: str, arg=None, timeout: int = 5000) -> None:
        until = time.monotonic() + timeout / 1000
        while not self.evaluate(script, arg):
            if time.monotonic() > until:
                raise TimeoutError(script)
            time.sleep(0.05)

    def type(self, text: str) -> None:
        self._ask("WebDriver:PerformActions", actions=[{
            "type": "key", "id": "keys", "actions": [
                {"type": kind, "value": key} for key in text for kind in ("keyDown", "keyUp")]}])

    def press(self, key: str) -> None:
        self.type(self.KEYS[key])

    def quit(self) -> None:
        """As a person closes it, so it clears what it clears on closing."""
        try:
            self._ask("Marionette:Quit", flags=["eAttemptQuit"])
        except ConnectionError:
            pass                                     # it was gone before it answered


@contextmanager
def gecko(browser: app.Browser, program: str, profile: Path, url: str):
    app.prepare(browser, profile, "about:blank")
    with (profile / "user.js").open("a", encoding="utf-8") as told:
        told.write('user_pref("marionette.port", 0);\n')
    (profile / "MarionetteActivePort").unlink(missing_ok=True)
    command = app.command(browser, Path(program), profile, "about:blank")
    running = subprocess.Popen([command[0], "--marionette", *command[1:]],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    page = None
    try:
        said, until = profile / "MarionetteActivePort", time.monotonic() + 30
        while not (said.is_file() and said.read_text().strip()):
            if time.monotonic() > until:
                raise TimeoutError("it did not say which port it listens on")
            time.sleep(0.1)
        page = Gecko(int(said.read_text()))
        yield page
    finally:
        if page:
            page.quit()
        else:
            running.terminate()
        running.wait(timeout=20)


@contextmanager
def chromium(browser: app.Browser, program: str, profile: Path, url: str):
    from playwright.sync_api import sync_playwright
    app.prepare(browser, profile, url)
    with sync_playwright() as playwright:
        # Without its sandbox it draws a warning over the top of the page.
        context = playwright.chromium.launch_persistent_context(
            profile, executable_path=program, headless=False, no_viewport=True,
            chromium_sandbox=True, ignore_default_args=["--disable-extensions"],
            args=[f"--load-extension={profile}/window", *app.fullscreen(browser, "about:blank")],
            timeout=30000)
        try:
            yield context.pages[0] if context.pages else context.wait_for_event("page")
        finally:
            context.close()


def drive(browser: app.Browser, program: str, url: str) -> bool:
    held = True
    how = chromium if browser.engine == app.BLINK else gecko

    def said(what: str, well: bool) -> None:
        nonlocal held
        held = held and well
        print(f"  [{'ok' if well else 'NOT OK'}] {what}", flush=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        with how(browser, program, Path(folder), url) as page:
            page.goto(url)
            for what, well in steps(page):
                said(what, well)
            if browser.engine == app.BLINK:
                for what, well in ways_back(page, url):
                    said(what, well)
        with how(browser, program, Path(folder), url) as page:
            page.goto(url)
            said("closed and opened again, it has what the page kept", page.evaluate(
                "() => localStorage.getItem('qm:walk')") == "kept")
    return held


def main(argv: list[str]) -> int:
    url, *asked = argv
    if not asked:
        print("no browser was named")
        return 2
    well = True
    for pair in asked:
        name, _, program = pair.partition("=")
        print(name, flush=True)
        try:
            well = drive(app.BY_NAME[name], program, url) and well
        except Exception as error:                   # noqa: BLE001
            well = False
            print(f"  [NOT OK] it could not be driven: {str(error).splitlines()[0]}")
    return 0 if well else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
