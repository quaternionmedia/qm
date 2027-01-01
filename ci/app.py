"""The way into QM: the splash page, filling the screen, in an openly licensed browser.

    uv run qm app                              # open it, until its window is closed
    uv run qm app --browser firefox            # in another of the browsers it knows
    uv run qm app --browser firefox --at PATH  # one kept somewhere it does not look
    uv run qm app --list                       # the browsers it knows, and which are here
    uv run qm app --walk                       # open each one here, walk the page, and say what held

It opens the page `qm splash` serves. Where that page is already up it is
used, and otherwise it is served here for as long as the window is open. The
browser runs under a profile of its own, in `~/.qm/browsers/profiles`, so it
shares no history, sign-in or setting with the browser a person uses.

`BROWSERS` is every browser it opens. Each has an open license, as
`records/DRAFT-open-license-exclusion-and-upstream-remediation.md` section 1
asks, and runs on Windows, macOS and Linux. It installs none: a browser is
looked for in `~/.qm/browsers/<name>`, then on the path, then where its
installer puts it.

To leave: Alt+F4 on Windows and Linux, Cmd+Q on macOS. In Chromium, F11 leaves
full screen and keeps the window.

The window has no toolbar, so what a link opens needs its own way back. In
Chromium that is `ci/assets/window`, an extension only this profile loads: a
right-click on any page opens rad's ring, with QM, Back, Forward and Reload on
it, and every page but QM's own has a button back to QM. The Gecko browsers
load no unsigned extension, so there it is Alt+Left (Cmd+[ on macOS).

What this cannot do: tell a browser that calls itself by another's name, when
`--at` hands it one; or keep a browser up to date.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import instances  # noqa: E402
import palette  # noqa: E402

HOME = Path.home() / ".qm" / "browsers"
WINDOW = Path(__file__).resolve().parent / "assets" / "window"
GECKO, BLINK = "gecko", "blink"
HOST = instances.HOST

# What a Gecko profile is told. LibreWolf empties a site's storage when it
# closes, which would lose what the page keeps: its arrangement and its scheme.
PREFERENCES = {
    "browser.aboutwelcome.enabled": False,
    "browser.shell.checkDefaultBrowser": False,
    "browser.startup.homepage_override.mstone": "ignore",
    "browser.sessionstore.resume_from_crash": False,
    "browser.translations.enable": False,
    "datareporting.policy.dataSubmissionEnabled": False,
    "privacy.clearOnShutdown_v2.cookiesAndStorage": False,
    "privacy.sanitize.sanitizeOnShutdown": False,
    "toolkit.telemetry.reportingpolicy.firstRun": False,
}


@dataclass(frozen=True)
class Browser:
    """One browser, and where each system keeps it."""

    name: str
    engine: str
    licence: str
    url: str
    unpacked: tuple[str, ...]
    """What its program is called inside a folder it was unpacked into."""
    on_path: tuple[str, ...]
    """Its command's names. Never one a proprietary browser answers to."""
    installed: dict[str, tuple[str, ...]]
    """`sys.platform` -> where its installer puts it."""
    packages: dict[str, str]
    """Package manager -> its name there, only where that install is one `find` finds."""


BROWSERS = (
    Browser("librewolf", GECKO, "MPL-2.0", "https://librewolf.net",
            ("librewolf.exe", "librewolf"), ("librewolf",),
            {"win32": ("%ProgramFiles%/LibreWolf/librewolf.exe",),
             "darwin": ("/Applications/LibreWolf.app/Contents/MacOS/librewolf",)},
            {"winget": "LibreWolf.LibreWolf", "choco": "librewolf", "brew": "librewolf"}),
    Browser("ungoogled-chromium", BLINK, "BSD-3-Clause",
            "https://github.com/ungoogled-software/ungoogled-chromium",
            # Its Windows program shares a name with Google Chrome's, so that
            # name is looked for only in a folder of its own.
            ("chrome.exe", "chrome", "Chromium"),
            ("ungoogled-chromium", "chromium", "chromium-browser"),
            {"win32": ("%LOCALAPPDATA%/Chromium/Application/chrome.exe",),
             "darwin": ("/Applications/Chromium.app/Contents/MacOS/Chromium",)},
            {"brew": "ungoogled-chromium"}),
    Browser("firefox", GECKO, "MPL-2.0", "https://www.mozilla.org/firefox",
            ("firefox.exe", "firefox"), ("firefox",),
            {"win32": ("%ProgramFiles%/Mozilla Firefox/firefox.exe",),
             "darwin": ("/Applications/Firefox.app/Contents/MacOS/firefox",)},
            {"winget": "Mozilla.Firefox", "choco": "firefox", "brew": "firefox"}),
)
BY_NAME = {b.name: b for b in BROWSERS}

# How each package manager is asked for one, in the order they are looked for.
MANAGERS = {"winget": "winget install --id {} --exact", "choco": "choco install {}",
            "brew": "brew install --cask {}"}


def gets(wanted: list[Browser], which=shutil.which) -> str | None:
    """The one command that installs a browser here, or None where this
    machine has no package manager that carries one."""
    for manager, command in MANAGERS.items():
        if which(manager):
            for browser in wanted:
                if manager in browser.packages:
                    return command.format(browser.packages[manager])
    return None


# --- finding one


def find(browser: Browser, home: Path | None = None, platform: str = sys.platform,
         which=shutil.which) -> Path | None:
    """Its program, or None. The first place that holds one answers."""
    folder = (home or HOME) / browser.name
    if folder.is_dir():
        # The shallowest: a browser carries helpers in folders further down.
        held = sorted((p for name in browser.unpacked for p in folder.rglob(name)
                       if p.is_file()), key=lambda p: (len(p.parts), str(p)))
        if held:
            return held[0]
    for name in browser.on_path:
        if found := which(name):
            return Path(found)
    for place in browser.installed.get(platform, ()):
        path = Path(os.path.expandvars(place))
        if path.is_file():
            return path
    return None


def choose(asked: str | None, at: str | None, look=find, which=shutil.which) -> tuple[Browser, Path] | str:
    """The browser to open and its program, or why there is none and what gets one."""
    if at:
        if not asked:
            return "--at needs --browser, which says how that program is started"
        path = Path(at).expanduser()
        return (BY_NAME[asked], path) if path.is_file() else f"{at} is not a file"
    for browser in (BY_NAME[asked],) if asked else BROWSERS:
        if path := look(browser):
            return browser, path
    wanted = [BY_NAME[asked]] if asked else list(BROWSERS)
    places = "\n".join(f"  {b.name:<20}{b.licence:<14}{b.url}" for b in wanted)
    command = gets(wanted, which)
    return ("none of these is on this machine:\n" + places + "\n"
            + (f"This installs one:\n  {command}\n" if command else
               "Install one from its page, or with this system's package manager.\n")
            + f"One unpacked into {instances.tilde(HOME) or HOME}/<name> is found too.")


# --- opening it


def prepare(browser: Browser, profile: Path, url: str) -> None:
    """The profile's folder, and what its browser reads from it as it starts:
    preferences for Gecko, and for Blink the ring that leads back to `url`."""
    profile.mkdir(parents=True, exist_ok=True)
    if browser.engine == GECKO:
        (profile / "user.js").write_text("".join(
            f"user_pref({json.dumps(name)}, {json.dumps(value)});\n"
            for name, value in PREFERENCES.items()), encoding="utf-8", newline="\n")
        return
    shutil.copytree(WINDOW, profile / "window", dirs_exist_ok=True)
    colours = {k: v for k, v in palette.variables(palette.DARK).items() if v.startswith("#")}
    (profile / "window" / "settings.js").write_text(
        f"'use strict';\nconst qm = {json.dumps({'home': url, 'colours': colours})};\n",
        encoding="utf-8", newline="\n")


def fullscreen(browser: Browser, url: str, windowed: bool = False) -> list[str]:
    """What makes it fill the screen with the page and nothing of its own.
    `windowed` is a plain window with nothing of its own, which only Blink has."""
    if browser.engine == BLINK:
        return [f"--app={url}", *([] if windowed else ["--start-fullscreen"]), "--no-first-run",
                "--no-default-browser-check"]
    return ["--kiosk"]


def command(browser: Browser, program: Path, profile: Path, url: str,
            platform: str = sys.platform, windowed: bool = False) -> list[str]:
    """The whole command, which runs until the window is closed."""
    if browser.engine == BLINK:
        return [str(program), f"--user-data-dir={profile}", f"--load-extension={profile}/window",
                *fullscreen(browser, url, windowed)]
    # On Windows its first process hands over to a second and leaves.
    wait = ["--wait-for-browser"] if platform == "win32" else []
    return [str(program), *wait, "--no-remote", "--profile", str(profile),
            *fullscreen(browser, url), url]


def serving(port: int, fetch=instances.fetch, declared=None) -> bool:
    """Whether the splash page is what answers there: its health answer names
    a process that a run-file of this corpus's declares on that port."""
    status, said = fetch(f"http://{HOST}:{port}/health")
    if status != 200 or not isinstance(said, dict) or not said.get("pid"):
        return False
    rows = instances.read_run_files(instances.run_dirs()) if declared is None else declared
    return any(r.get("repo") == "qm" and r.get("pid") == said["pid"]
               and r.get("port") == port for r in rows)


def in_use(profile: Path) -> int:
    """The process of a window this command opened that still has the profile,
    or 0. A second would hand its page to the first and leave at once. When it
    started is asked as well: a machine that restarts leaves the file, and
    hands its pid to something else."""
    try:
        pid, began = map(int, (profile / "qm-app.pid").read_text(encoding="utf-8").split())
    except (OSError, ValueError):
        return 0
    return pid if instances.alive(pid) and (instances.created(pid) or 0) == began else 0


def page_at(port: int):
    """(its address, what stops it), served here where it is not up, or why
    it cannot be."""
    if serving(port):
        return f"http://{HOST}:{port}/", lambda: None
    import splash       # only here: a window on a page that is up needs none of it
    try:
        server, declared = splash.start(port)
    except OSError as error:
        return (f"{port} is held by something that is not the splash page "
                f"({error.strerror}); --port names another"), None
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop() -> None:
        server.shutdown()
        server.server_close()
        declared.unlink(missing_ok=True)
    return f"http://{HOST}:{server.server_port}/", stop


def open_app(browser: Browser, program: Path, port: int, home: Path | None = None,
             run=subprocess.Popen, windowed: bool = False) -> int:
    profile = (home or HOME) / "profiles" / browser.name
    if in_use(profile):
        print(f"app: it is already open in {browser.name}", file=sys.stderr)
        return 1
    url, stop = page_at(port)
    if stop is None:
        print(f"app: {url}", file=sys.stderr)
        return 1
    held = profile / "qm-app.pid"
    try:
        prepare(browser, profile, url)
        opened = run(command(browser, program, profile, url, windowed=windowed))
        held.write_text(f"{opened.pid} {instances.created(opened.pid) or 0}", encoding="utf-8")
        leave = "Cmd+Q" if sys.platform == "darwin" else "Alt+F4"
        print(f"app: {url} in {browser.name}; {leave} closes it", flush=True)
        return opened.wait()
    except KeyboardInterrupt:
        opened.terminate()
        return 0
    except OSError as error:
        print(f"app: {browser.name} could not be started: {error.strerror}", file=sys.stderr)
        return 1
    finally:
        held.unlink(missing_ok=True)
        stop()


# --- walking it, in the browsers that are here


def walk(found: list[tuple[Browser, Path]], port: int) -> int:
    """Open each browser full screen under a throwaway profile, driven by
    Playwright, and say what held. Playwright comes at the family demo's pin,
    in an environment of its own."""
    url, stop = page_at(port)
    if stop is None:
        print(f"app: {url}", file=sys.stderr)
        return 1
    try:
        return subprocess.run([*under_playwright(), str(Path(__file__).with_name("app_walk.py")), url,
                               *[f"{b.name}={path}" for b, path in found]]).returncode
    finally:
        stop()


def under_playwright() -> list[str]:
    """The start of a command that runs a script where Playwright is, at the
    family demo's pin, in an environment of its own."""
    import journey_pictures
    python, playwright = journey_pictures.pin()
    return ["uv", "run", "--no-project", "--python", python, "--with", f"playwright=={playwright}",
            "--with", "pyyaml", "python"]


def panels(found: list[tuple[Browser, Path]], port: int) -> int:
    """Walk the page's panels in the first Chromium here, with no window, and
    say what held: `ci/panel_walk.py`."""
    program = next((path for browser, path in found if browser.engine == BLINK), None)
    if not program:
        print("app: --panels drives a Chromium, and none is here; --list says which browsers are",
              file=sys.stderr)
        return 1
    url, stop = page_at(port)
    if stop is None:
        print(f"app: {url}", file=sys.stderr)
        return 1
    try:
        return subprocess.run([*under_playwright(), str(Path(__file__).with_name("panel_walk.py")),
                               url, str(program)]).returncode
    finally:
        stop()


def main(argv: list[str] | None = None) -> int:
    from dashboard import BY_NAME as surfaces
    usual = surfaces["splash"].port
    parser = argparse.ArgumentParser(prog="qm app", description=__doc__.split("\n")[0])
    parser.add_argument("--browser", choices=list(BY_NAME),
                        help=f"which to open (default: the first here of {', '.join(BY_NAME)})")
    parser.add_argument("--at", metavar="PATH", help="the program of the browser --browser names")
    parser.add_argument("--port", type=int, default=usual,
                        help=f"the splash page's port (default {usual})")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--list", action="store_true", dest="listing",
                      help="say which browsers it knows and which are here, and open nothing")
    what.add_argument("--walk", action="store_true",
                      help="open each one here in turn, walk the page, and say what held")
    what.add_argument("--panels", action="store_true",
                      help="walk the page's panels in a Chromium here, with no window, and say what held")
    args = parser.parse_args(argv)
    if args.listing:
        for browser in BROWSERS:
            path = find(browser)
            print(f"{browser.name:<20}{browser.licence:<14}"
                  f"{(instances.tilde(path) or path) if path else 'not here; ' + browser.url}")
        return 0
    if args.panels:
        return panels([(b, p) for b in BROWSERS if (p := find(b))], args.port)
    chosen = choose(args.browser, args.at)
    if isinstance(chosen, str):
        print(f"app: {chosen}", file=sys.stderr)
        return 1
    if args.walk:
        here = [chosen] if args.browser else [(b, p) for b in BROWSERS if (p := find(b))]
        return walk(here, args.port)
    return open_app(*chosen, args.port)


if __name__ == "__main__":
    sys.exit(main())
