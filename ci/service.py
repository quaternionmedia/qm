#!/usr/bin/env python3
"""The splash page kept up on this machine, and a shortcut called QM that opens it.

    uv run qm service install --dry-run   # everything it would write, and write nothing
    uv run qm service install             # keep the page up, and add the shortcut
    uv run qm service status              # what is installed, and whether the page answers
    uv run qm service stop                # end it, and leave it ended until `start`
    uv run qm service start
    uv run qm service update              # move it to its ref's newest commit
    uv run qm service open                # what the shortcut runs
    uv run qm service uninstall           # take away everything `install` wrote

`records/DRAFT-a-standing-service-is-kept-by-the-operating-system.md` owns the
why. The operating system keeps the page up, for one person and with no
administrator's rights: Task Scheduler on Windows, launchd on macOS, a systemd
user unit on Linux. It starts at sign-in and comes back when it ends.

It runs from a copy of this corpus in `~/.qm/service`, at one commit, so no
session's branch reaches it and only `update` moves it. The page still shows
and drives the clones a person works in: the copy is told where they are by
`QM_CLONE`. The one server it starts is the page; every other waits for a press.

The shortcut opens the page in a window of its own, in one of `ci/app.py`'s
browsers: ungoogled-chromium where it is here, because it is the one that gives
a page a plain window. The others fill the screen.

What this cannot do: keep that browser up to date, or tell a page that is hung
from one that is starting.
"""

from __future__ import annotations

import argparse
import dataclasses
import functools
import getpass
import io
import json
import logging.handlers
import os
import plistlib
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path
from xml.sax.saxutils import escape

CI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CI_DIR))

HOME = Path.home() / ".qm" / "service"
NAME = "QM"
WHAT = "Quaternion Media: every repository and demo on this machine"
LABEL = "media.quaternion.qm"
DEFAULT_REF = "origin/main"
PREFERRED = "ungoogled-chromium"
WAIT = 45.0             # for the page to answer, or to be gone
AGAIN = 30              # seconds before an ended page is started again, where it can be said
LONGEST_LOG = 512 * 1024
QUIET = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Failed(RuntimeError):
    """What stopped it, in words for a person."""


def run(command: list[str], cwd: Path | None = None, **env: str) -> str:
    """One command's output. Raises `Failed` with its own last words."""
    around = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    try:
        done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", stdin=subprocess.DEVNULL, creationflags=QUIET,
                              env={**around, "GIT_TERMINAL_PROMPT": "0", **env})
    except OSError as error:
        raise Failed(f"{command[0]} could not be run: {error.strerror}") from error
    if done.returncode:
        said = (done.stderr or done.stdout).strip().splitlines()
        raise Failed(f"{Path(command[0]).name} {command[1] if command[1:] else ''}: "
                     f"{said[-1] if said else f'ended with status {done.returncode}'}")
    return done.stdout


def answers(command: list[str]) -> bool:
    try:
        run(command)
    except Failed:
        return False
    return True


# --- what is installed


def load(home: Path) -> dict | None:
    try:
        return json.loads((home / "service.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def save(home: Path, state: dict) -> None:
    home.mkdir(parents=True, exist_ok=True)
    (home / "service.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def python_of(home: Path, platform: str = sys.platform) -> Path:
    """The copy's own interpreter; on Windows the one that opens no console."""
    venv = home / "corpus" / ".venv"
    return venv / "Scripts" / "pythonw.exe" if platform == "win32" else venv / "bin" / "python"


def argv(home: Path, act: str, platform: str = sys.platform) -> list[str]:
    return [str(python_of(home, platform)), str(home / "corpus" / "ci" / "service.py"), act]


def the_app(state: dict | None):
    """`ci/app.py`, told which clones a person works in and where the tools
    are. Both are read as its modules load, so this is the only import of it."""
    if state:
        os.environ["QM_CLONE"] = state["clone"]
        os.environ["PATH"] = os.pathsep.join([*state["tools"], os.environ.get("PATH", "")])
    import app
    return app


# --- the three systems


def task_xml(command: list[str], user: str) -> str:
    """At sign-in, and every minute after. A start asked for while it runs is
    ignored, so the minute is how an ended page comes back: Task Scheduler's own
    restart is for a task that could not be started, not for one that ended."""
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>{escape(WHAT)}. Written by `qm service`.</Description></RegistrationInfo>
  <Triggers>
    <LogonTrigger><UserId>{escape(user)}</UserId></LogonTrigger>
    <TimeTrigger><Repetition><Interval>PT1M</Interval></Repetition><StartBoundary>2020-01-01T00:00:00</StartBoundary></TimeTrigger>
  </Triggers>
  <Principals><Principal id="Author"><UserId>{escape(user)}</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
  </Settings>
  <Actions Context="Author"><Exec><Command>{escape(command[0])}</Command><Arguments>{escape(subprocess.list2cmdline(command[1:]))}</Arguments></Exec></Actions>
</Task>
"""


class Windows:
    keeper = "Task Scheduler"
    runs_the_window = True
    """Whether the window is a process of the copy's, as the shortcut opens it."""

    def __init__(self, home: Path, menu: Path | None = None) -> None:
        self.home, self.name = home, NAME
        self.menu = menu or (Path(os.environ.get("APPDATA", Path.home()))
                             / "Microsoft" / "Windows" / "Start Menu" / "Programs")
        self.shortcut = self.menu / f"{NAME}.lnk"
        self.picture = home / "qm.ico"
        self.in_link = self.in_task = str(home)     # what says that one is this command's

    def ask(self, command: list[str], **env: str) -> str:
        """One of Windows' own commands."""
        return run(command, **env)

    def path(self, path: Path) -> str:
        """A path as Windows writes it."""
        return str(path)

    def find(self, app, browser) -> Path | None:
        return app.find(browser)

    def held(self, app, port: int) -> bool:
        return app.instances.listening(port)

    def writes(self) -> list[str]:
        return [f"a task called {self.name} in Task Scheduler, for this account only",
                f"{self.path(self.shortcut)}, in the Start menu"]

    def _link(self, script: str, **env: str) -> str:
        # What the shortcut holds is handed over in the environment, so no
        # path is ever read as a piece of the script.
        return self.ask(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                         "$ErrorActionPreference='Stop'; "
                         "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:QM_LINK); "
                         + script], QM_LINK=self.path(self.shortcut), **env)

    def foreign(self) -> str | None:
        """A shortcut or a task by this name that `install` did not write."""
        if self.shortcut.is_file() and self.in_link.lower() not in self._link(
                "$s.TargetPath + ' ' + $s.Arguments").lower():
            return self.path(self.shortcut)
        try:
            held = self.ask(["schtasks", "/Query", "/TN", self.name, "/XML"])
        except Failed:
            return None
        return None if self.in_task.lower() in held.lower() else f"the scheduled task {self.name}"

    def kept(self) -> list[str]:
        """What the task runs."""
        return argv(self.home, "run", "win32")

    def opened(self) -> list[str]:
        """What the shortcut runs."""
        return argv(self.home, "open", "win32")

    def register(self) -> None:
        user = self.ask(["whoami", "/user", "/fo", "csv", "/nh"]).strip().rsplit(",", 1)[1].strip('"')
        written = self.home / "task.xml"
        written.write_text(task_xml(self.kept(), user), encoding="utf-16")
        self.ask(["schtasks", "/Create", "/TN", self.name, "/XML", self.path(written), "/F"])

    def link(self) -> None:
        """Written over the one that is there, which keeps a key a person gave it."""
        import icon
        command = self.opened()
        self.picture.parent.mkdir(parents=True, exist_ok=True)
        self.picture.write_bytes(icon.ico())
        self.menu.mkdir(parents=True, exist_ok=True)
        self._link("$s.TargetPath=$env:QM_TARGET; $s.Arguments=$env:QM_ARGUMENTS; "
                   "$s.WorkingDirectory=$env:QM_IN; $s.IconLocation=$env:QM_ICON; "
                   "$s.Description=$env:QM_WHAT; $s.Save()",
                   QM_TARGET=command[0], QM_ARGUMENTS=subprocess.list2cmdline(command[1:]),
                   QM_IN=self.path(self.picture.parent), QM_ICON=f"{self.path(self.picture)},0",
                   QM_WHAT=WHAT)

    def start(self) -> None:
        self.ask(["schtasks", "/Change", "/TN", self.name, "/ENABLE"])
        self.ask(["schtasks", "/Run", "/TN", self.name])

    def stop(self) -> None:
        """Disabled first: the minute would bring it back."""
        self.ask(["schtasks", "/Change", "/TN", self.name, "/DISABLE"])
        try:
            self.ask(["schtasks", "/End", "/TN", self.name])
        except Failed:
            pass                                    # it was not running

    def registered(self) -> str:
        try:
            held = self.ask(["schtasks", "/Query", "/TN", self.name, "/XML"])
        except Failed:
            return "no"
        settings = held.split("<Settings>", 1)[-1].split("</Settings>", 1)[0]
        return "stopped" if "<Enabled>false</Enabled>" in settings else "yes"

    def remove(self) -> None:
        if self.registered() != "no":
            self.ask(["schtasks", "/Delete", "/TN", self.name, "/F"])
        self.shortcut.unlink(missing_ok=True)
        self.picture.unlink(missing_ok=True)

    def version(self, program: Path) -> str:
        return self.ask(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                         "(Get-Item -LiteralPath $env:QM_AT).VersionInfo.ProductVersion"],
                        QM_AT=self.path(program)).strip()


class Wsl(Windows):
    """A distribution in WSL, kept by the Windows it runs on.

    Windows shuts a distribution down once nothing of its own holds it, a
    systemd unit included, and signing in to Windows starts none. So the task
    is Windows', and what it runs is a `wsl.exe` that lasts as long as the page:
    it starts the distribution, and holds it. The window is a Windows browser's,
    which reaches the page on this machine's own loopback."""

    keeper = "Task Scheduler, on the Windows this runs in"
    runs_the_window = False

    def __init__(self, home: Path, distro: str, around: dict[str, str] | None = None) -> None:
        self.distro, self.system32 = distro, Path(self.linux("C:\\Windows\\System32"))
        # Windows' own answers: a distribution may be told to inherit none.
        self.around = around or json.loads(self.ask(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command",
             "$ProgressPreference='SilentlyContinue'; ConvertTo-Json -Compress @{"
             "APPDATA=$env:APPDATA; LOCALAPPDATA=$env:LOCALAPPDATA; "
             "ProgramFiles=$env:ProgramFiles; USERPROFILE=$env:USERPROFILE}"]))
        super().__init__(home, Path(self.linux(self.around["APPDATA"]))
                         / "Microsoft" / "Windows" / "Start Menu" / "Programs")
        self.name = f"{NAME} ({distro})"
        self.shortcut = self.menu / f"{self.name}.lnk"
        self.qm = Path(self.linux(self.around["USERPROFILE"])) / ".qm"
        self.picture = self.qm / f"wsl-{distro}.ico"
        self.in_link = f"wsl-{distro}"

    @staticmethod
    def linux(path: str) -> str:
        return run(["wslpath", "-u", path]).strip()

    def path(self, path: Path) -> str:
        # `wslpath` refuses a file that is not there yet; its folder is.
        if path.exists():
            return run(["wslpath", "-w", str(path)]).strip()
        return self.path(path.parent) + "\\" + path.name

    def ask(self, command: list[str], **env: str) -> str:
        folder = self.system32 / ("WindowsPowerShell/v1.0" if command[0] == "powershell" else "")
        # `WSLENV` names what crosses; a folder of Windows' own, because its
        # programs cannot start in one of Linux's.
        return run([str(folder / f"{command[0]}.exe"), *command[1:]], cwd=self.system32,
                   **env, WSLENV=":".join([*filter(None, [os.environ.get("WSLENV")]), *env]))

    def find(self, app, browser) -> Path | None:
        """The browser on Windows, in the places `ci/app.py` looks there."""
        places = []
        for place in browser.installed["win32"]:
            for name, value in self.around.items():
                place = place.replace(f"%{name}%", value)
            places.append(self.linux(place.replace("/", "\\")))
        on_windows = dataclasses.replace(browser, installed={"wsl": tuple(places)})
        return app.find(on_windows, self.qm / "browsers", "wsl", lambda name: None)

    def held(self, app, port: int) -> bool:
        """On either side: Windows hands a port to WSL only where it is free."""
        return app.instances.listening(port) or self.reached(port)

    def reached(self, port: int) -> bool:
        """Whether anything answers there on Windows' own loopback."""
        return "True" in self.ask(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command",
             "$c=New-Object Net.Sockets.TcpClient; try { $c.ConnectAsync('127.0.0.1', "
             "[int]$env:QM_PORT).Wait(1500) } catch { $false }"], QM_PORT=str(port))

    def kept(self) -> list[str]:
        windows = self.path(self.system32)
        # `--headless`: `wsl.exe` is a console program, and would open one.
        return [f"{windows}\\conhost.exe", "--headless", f"{windows}\\wsl.exe",
                "--distribution", self.distro, "--user", getpass.getuser(),
                "--cd", "~", "--exec", *argv(self.home, "run", "linux")]

    def opened(self) -> list[str]:
        """The browser itself, under a profile of this distribution's own. It
        needs nothing in WSL, so it opens at once."""
        state = _installed(self.home)
        app = the_app(state)
        browser = app.BY_NAME[state["browser"]]
        program = self.find(app, browser)
        if program is None:
            raise Failed(f"{browser.name} is no longer on Windows")
        profile = self.qm / "browsers" / "profiles" / f"wsl-{self.distro}"
        app.prepare(browser, profile)
        return app.command(browser, self.path(program), self.path(profile),
                           f"http://{app.splash.HOST}:{state['port']}/", "wsl", windowed=True)

    def open(self) -> None:
        self.ask(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                  "Start-Process -FilePath $env:QM_LINK"], QM_LINK=self.path(self.shortcut))


class Posix:
    """What macOS and Linux do alike."""

    runs_the_window = True

    def find(self, app, browser) -> Path | None:
        return app.find(browser)

    def held(self, app, port: int) -> bool:
        return app.instances.listening(port)

    def version(self, program: Path) -> str:
        return run([str(program), "--version"]).strip()


class Mac(Posix):
    keeper = "launchd"

    def __init__(self, home: Path, base: Path | None = None) -> None:
        self.home, base = home, base or Path.home()
        self.unit = base / "Library" / "LaunchAgents" / f"{LABEL}.plist"
        self.shortcut = base / "Applications" / f"{NAME}.app"

    def writes(self) -> list[str]:
        return [f"{self.unit}, which launchd reads", f"{self.shortcut}, an application"]

    def foreign(self) -> str | None:
        inner = self.shortcut / "Contents" / "MacOS" / NAME
        for path, held in ((self.unit, self.unit), (self.shortcut, inner)):
            if path.exists() and not (held.is_file() and str(self.home) in
                                      held.read_text(encoding="utf-8", errors="replace")):
                return str(path)
        return None

    @property
    def domain(self) -> str:
        return f"gui/{os.getuid()}"

    def register(self) -> None:
        self.unit.parent.mkdir(parents=True, exist_ok=True)
        self.unit.write_bytes(plistlib.dumps({
            "Label": LABEL, "ProgramArguments": argv(self.home, "run", "darwin"),
            "RunAtLoad": True, "KeepAlive": True, "ThrottleInterval": AGAIN,
            # What a press started is not the page's to end.
            "AbandonProcessGroup": True}))

    def link(self) -> None:
        import icon
        inside = self.shortcut / "Contents"
        for folder in ("MacOS", "Resources"):
            (inside / folder).mkdir(parents=True, exist_ok=True)
        (inside / "Resources" / "qm.icns").write_bytes(icon.icns())
        (inside / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleName": NAME, "CFBundleDisplayName": NAME, "CFBundleIdentifier": f"{LABEL}.open",
            "CFBundleExecutable": NAME, "CFBundleIconFile": "qm", "CFBundlePackageType": "APPL",
            "CFBundleGetInfoString": WHAT}))
        import shlex
        program = inside / "MacOS" / NAME
        program.write_text(f"#!/bin/sh\nexec {shlex.join(argv(self.home, 'open', 'darwin'))}\n",
                           encoding="utf-8", newline="\n")
        program.chmod(0o755)

    def start(self) -> None:
        if self.registered() != "yes":
            run(["launchctl", "bootstrap", self.domain, str(self.unit)])

    def stop(self) -> None:
        answers(["launchctl", "bootout", f"{self.domain}/{LABEL}"])

    def registered(self) -> str:
        if not self.unit.is_file():
            return "no"
        return "yes" if answers(["launchctl", "print", f"{self.domain}/{LABEL}"]) else "stopped"

    def remove(self) -> None:
        self.unit.unlink(missing_ok=True)
        shutil.rmtree(self.shortcut, ignore_errors=True)


class Linux(Posix):
    keeper = "systemd"

    def __init__(self, home: Path, base: Path | None = None) -> None:
        self.home, base = home, base or Path.home()
        self.unit = base / ".config" / "systemd" / "user" / "qm.service"
        self.shortcut = base / ".local" / "share" / "applications" / "qm.desktop"

    def writes(self) -> list[str]:
        return [f"{self.unit}, which systemd reads", f"{self.shortcut}, in the applications menu"]

    def foreign(self) -> str | None:
        for path in (self.unit, self.shortcut):
            if path.is_file() and str(self.home) not in path.read_text(encoding="utf-8", errors="replace"):
                return str(path)
        return None

    @staticmethod
    def _quoted(command: list[str]) -> str:
        return " ".join('"' + word.replace("%", "%%") + '"' for word in command)

    def register(self) -> None:
        self.unit.parent.mkdir(parents=True, exist_ok=True)
        self.unit.write_text(
            f"[Unit]\nDescription={WHAT}\nStartLimitIntervalSec=0\n\n"
            f"[Service]\nExecStart={self._quoted(argv(self.home, 'run', 'linux'))}\n"
            # `process`: what a press started is not the page's to end.
            f"Restart=always\nRestartSec={AGAIN}\nKillMode=process\n\n"
            "[Install]\nWantedBy=default.target\n", encoding="utf-8", newline="\n")
        run(["systemctl", "--user", "daemon-reload"])

    def link(self) -> None:
        import icon
        picture = self.home / "qm.png"
        picture.write_bytes(icon.png(256))
        self.shortcut.parent.mkdir(parents=True, exist_ok=True)
        self.shortcut.write_text(
            f"[Desktop Entry]\nType=Application\nName={NAME}\nComment={WHAT}\n"
            f"Exec={self._quoted(argv(self.home, 'open', 'linux'))}\nIcon={picture}\n"
            "Terminal=false\nCategories=Development;\nKeywords=qm;quaternion;media;\n",
            encoding="utf-8", newline="\n")

    def start(self) -> None:
        run(["systemctl", "--user", "enable", "--now", "qm.service"])

    def stop(self) -> None:
        run(["systemctl", "--user", "disable", "--now", "qm.service"])

    def registered(self) -> str:
        if not self.unit.is_file():
            return "no"
        return "yes" if answers(["systemctl", "--user", "is-enabled", "qm.service"]) else "stopped"

    def remove(self) -> None:
        self.unit.unlink(missing_ok=True)
        self.shortcut.unlink(missing_ok=True)
        answers(["systemctl", "--user", "daemon-reload"])


def system(home: Path, asked: str | None = None):
    """What keeps it here. In WSL that is Windows, unless `--keeper systemd`
    was asked for as it was installed."""
    distro = os.environ.get("WSL_DISTRO_NAME") if sys.platform == "linux" else None
    if asked and not distro:
        raise Failed("--keeper chooses between the two that WSL has, and this is not WSL")
    if distro and (asked or (load(home) or {}).get("keeper", "windows")) == "windows":
        return Wsl(home, distro)
    return {"win32": Windows, "darwin": Mac}.get(sys.platform, Linux)(home)


# --- the copy it runs from


def clone_of(checkout: Path) -> Path:
    """The clone a checkout belongs to: itself, or the one its worktree is of."""
    shared = Path(run(["git", "-C", str(checkout), "rev-parse", "--path-format=absolute",
                       "--git-common-dir"]).strip())
    return shared.parent


def commit_of(clone: Path, ref: str) -> str:
    try:
        commit = run(["git", "-C", str(clone), "rev-parse", "--verify", "--quiet",
                      f"{ref}^{{commit}}"]).strip()
    except Failed:
        raise Failed(f"{ref} names no commit in {clone}") from None
    if not answers(["git", "-C", str(clone), "cat-file", "-e", f"{commit}:ci/service.py"]):
        raise Failed(f"{ref} is at {commit[:7]}, which has no `qm service` to run; "
                     "--ref names a branch that has")
    return commit


def place(home: Path, clone: Path, commit: str, uv: str) -> None:
    """The copy at this commit, with an environment of its own."""
    copy = home / "corpus"
    if not (copy / ".git").exists():
        home.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--quiet", "--no-checkout", "--no-tags", str(clone), str(copy)])
    run(["git", "-C", str(copy), "fetch", "--quiet", "--no-tags", "--prune", str(clone),
         "+refs/heads/*:refs/clone/heads/*", "+refs/remotes/*:refs/clone/remotes/*"])
    run(["git", "-C", str(copy), "checkout", "--quiet", "--force", "--detach", commit])
    run([uv, "sync", "--quiet", "--frozen", "--no-install-project"], cwd=copy)


def discard(home: Path) -> None:
    """The service's folder. git marks its objects read-only, which Windows
    will not delete until it is told."""
    def allow(remove, path, _):
        os.chmod(path, stat.S_IWRITE)
        remove(path)
    how = {"onexc" if sys.version_info >= (3, 12) else "onerror": allow}
    try:
        # The copy first: `service.json` is what lets this be asked for again.
        for folder in (home / "corpus", home):
            if folder.exists():
                shutil.rmtree(folder, **how)
    except OSError as error:
        raise Failed(f"{error.filename or home} is in use, so it is still there; close what "
                     "uses it and uninstall again") from None


def no_window(app, state: dict, keeper) -> None:
    """Refuses while the window is open: it runs from the copy, and Windows
    changes no program that is running."""
    if keeper.runs_the_window and app.in_use(app.HOME / "profiles" / state["browser"]):
        raise Failed(f"{NAME} is open; close its window first. Nothing was changed")


def await_page(app, port: int, up: bool) -> bool:
    """Whether the page came to answer, or to stop answering, in time."""
    deadline = time.monotonic() + WAIT
    while app.serving(port) != up:
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.3)
    return True


def declared(app, port: int) -> dict | None:
    """The run-file of the page that answers there."""
    _, said = app.instances.fetch(f"http://{app.splash.HOST}:{port}/health")
    pid = said.get("pid") if isinstance(said, dict) else None
    return next((r for r in app.instances.read_run_files(app.instances.run_dirs())
                 if pid and r.get("pid") == pid and r.get("port") == port), None)


# --- the commands


def install(args, home: Path, keeper) -> int:
    if load(home):
        raise Failed("it is installed; `qm service status` says how it is, and "
                     "`qm service update` moves it")
    clone = Path(args.clone).expanduser().resolve() if args.clone else clone_of(CI_DIR)
    commit = commit_of(clone, args.ref)
    tools = {name: shutil.which(name) for name in ("uv", "git", "gh")}
    if missing := [name for name in ("uv", "git") if not tools[name]]:
        raise Failed(f"{' and '.join(missing)} is not on the path, and the page needs it")
    app = the_app(None)
    look = functools.partial(keeper.find, app)
    asked = args.browser or (PREFERRED if look(app.BY_NAME[PREFERRED]) else None)
    chosen = app.choose(asked, None, look)
    if isinstance(chosen, str):
        raise Failed(chosen)
    if taken := keeper.foreign():
        raise Failed(f"{taken} is there already and is not this command's, so it was left alone")
    if keeper.held(app, args.port):
        raise Failed(f"something already answers on {args.port}; `qm instances --port "
                     f"{args.port}` says what. Stop it, or name another with --port")
    print(f"The page        http://{app.splash.HOST}:{args.port}/, this machine only\n"
          f"Kept up by      {keeper.keeper}, from sign-in\n"
          f"Runs            {args.ref} at {commit[:7]}\n"
          f"Shows           the clones beside {clone}\n"
          f"Opens in        {chosen[0].name}\n"
          f"Writes          {home}")
    for line in keeper.writes():
        print(f"                {line}")
    if args.dry_run:
        print("Nothing was written.")
        return 0
    state = {"schema": 1, "clone": str(clone), "ref": args.ref, "commit": commit,
             "port": args.port, "browser": chosen[0].name,
             "tools": sorted({str(Path(p).parent) for p in tools.values() if p}),
             "keeper": "windows" if isinstance(keeper, Windows) else "systemd"}
    save(home, state)           # first, so `uninstall` can take back an install that failed
    try:
        place(home, clone, commit, tools["uv"])
        keeper.register()
        keeper.link()
        keeper.start()
    except Failed as error:
        raise Failed(f"{error}\nIt is half installed; `qm service uninstall` takes it away") from None
    if not await_page(app, args.port, True):
        raise Failed(f"it is installed and the page has not answered; read {home / 'service.log'}")
    if isinstance(keeper, Wsl) and not keeper.reached(args.port):
        raise Failed("the page is up in WSL and Windows does not reach it; `localhostForwarding` "
                     "in .wslconfig, or a networking mode with no loopback, is what stops it")
    print(f"The page is up. {keeper.shortcut.stem} opens it, from the system's own search.")
    return 0


def _installed(home: Path) -> dict:
    state = load(home)
    if state is None:
        raise Failed("it is not installed; `qm service install --dry-run` says what that writes")
    return state


def status(args, home: Path, keeper) -> int:
    state = _installed(home)
    app = the_app(state)
    row = declared(app, state["port"])
    kept = keeper.registered()
    said = {"yes": "from sign-in", "stopped": "stopped until `qm service start`",
            "no": "not registered; uninstall and install again"}[kept]
    try:
        newest = commit_of(Path(state["clone"]), state["ref"])
        behind = "" if newest == state["commit"] else f"; {state['ref']} is now at {newest[:7]}"
    except Failed as error:
        behind = f"; {error}"
    browser = keeper.find(app, app.BY_NAME[state["browser"]])
    url = f"http://{app.splash.HOST}:{state['port']}/"
    print(f"The page        {url} {'up, pid ' + str(row['pid']) if row else 'not answering'}")
    if row and row.get("session") != "service":
        print("                started by hand, so the service stands aside until it ends")
    print(f"Kept up by      {keeper.keeper}, {said}\n"
          f"Runs            {state['ref']} at {state['commit'][:7]}{behind}\n"
          f"Shows           the clones beside {state['clone']}\n"
          f"Shortcut        {keeper.shortcut if keeper.shortcut.exists() else 'gone'}\n"
          f"Opens in        {state['browser']} {version(keeper, browser) if browser else 'which is not here'}\n"
          f"Log             {home / 'service.log'}")
    return 0 if row and kept == "yes" else 1


def version(keeper, program: Path) -> str:
    """The browser's own version: one kept by hand has no updater to ask."""
    try:
        return keeper.version(program)
    except Failed:
        return "(version unknown)"


def start(args, home: Path, keeper) -> int:
    state = _installed(home)
    app = the_app(state)
    keeper.start()
    if not await_page(app, state["port"], True):
        raise Failed(f"the page has not answered; read {home / 'service.log'}")
    print("The page is up.")
    return 0


def halt(app, state: dict, keeper) -> None:
    row = declared(app, state["port"])
    keeper.stop()
    if row and row.get("session") == "service":
        # In WSL, ending the task ends what held the page and not the page.
        if sys.platform != "win32" and app.instances.alive(row["pid"]):
            os.kill(row["pid"], signal.SIGTERM)
        if not await_page(app, state["port"], False):
            raise Failed(f"pid {row['pid']} still answers on {state['port']}")
        # Ended outright on Windows, it could not take its own away.
        app.instances.withdraw("qm", row["pid"])


def stop(args, home: Path, keeper) -> int:
    state = _installed(home)
    halt(the_app(state), state, keeper)
    print("Stopped, and it stays so until `qm service start`.")
    return 0


def update(args, home: Path, keeper) -> int:
    state = _installed(home)
    app, clone, ref = the_app(state), Path(state["clone"]), args.ref or state["ref"]
    if not answers(["git", "-C", str(clone), "fetch", "--quiet", "origin"]):
        print("The host did not answer, so this is as of the clone's last fetch.")
    commit = commit_of(clone, ref)
    if commit == state["commit"]:
        save(home, {**state, "ref": ref})
        print(f"It already runs {ref} at {commit[:7]}.")
        return 0
    no_window(app, state, keeper)
    uv = shutil.which("uv")
    if not uv:
        raise Failed("uv is not on the path")
    was_kept = keeper.registered() == "yes"

    def move(to: dict) -> None:
        place(home, clone, to["commit"], uv)
        save(home, to)
        keeper.register()
        keeper.link()
        if was_kept:
            keeper.start()
            if not await_page(app, to["port"], True):
                raise Failed("the page did not answer")
        else:
            keeper.stop()
    halt(app, state, keeper)
    try:
        move({**state, "ref": ref, "commit": commit})
    except Failed as error:
        halt(app, state, keeper)
        move(state)
        raise Failed(f"{commit[:7]} did not come up ({error}), so it is back at "
                     f"{state['commit'][:7]}") from None
    print(f"Moved from {state['commit'][:7]} to {commit[:7]}, {ref}.")
    return 0


def uninstall(args, home: Path, keeper) -> int:
    state = _installed(home)
    if home in Path(sys.executable).parents:
        raise Failed("run this from a clone; the service cannot take away the copy it runs from")
    app = the_app(state)
    no_window(app, state, keeper)
    if keeper.registered() != "no":
        halt(app, state, keeper)
    if not keeper.foreign():
        keeper.remove()
    discard(home)
    print("Gone: the task, the shortcut, the copy and its log. The browsers and "
          "their profiles are left, in ~/.qm/browsers.")
    return 0


class Log(io.TextIOBase):
    """What the page prints, in a file that never outgrows `LONGEST_LOG` twice."""

    def __init__(self, path: Path) -> None:
        self.to = logging.handlers.RotatingFileHandler(
            path, maxBytes=LONGEST_LOG, backupCount=1, encoding="utf-8", delay=True)
        self.to.setFormatter(logging.Formatter("%(asctime)s %(message)s"))

    def write(self, text: str) -> int:
        for line in text.splitlines():
            if line.strip():
                self.to.emit(logging.LogRecord("qm", 20, "", 0, line, None, None))
        return len(text)


def serve(args, home: Path, keeper) -> int:
    """The page itself, as the operating system runs it."""
    sys.stdout = sys.stderr = Log(home / "service.log")
    state = _installed(home)
    app = the_app(state)
    port = state["port"]
    if app.serving(port):
        return 0                    # one started by hand; asked again shortly
    try:
        server, mine = app.splash.start(port, session="service")
    except OSError as error:
        print(f"{port} cannot be bound: {error.strerror}")
        return 1
    # One ended outright leaves its run-file, and a machine that restarts ends them all so.
    for row in app.instances.read_run_files(app.instances.run_dirs()):
        if (row.get("repo") == "qm" and row.get("port") == port
                and not app.instances.alive(int(row.get("pid") or 0))):
            Path(row["run_file"]).unlink(missing_ok=True)
    signal.signal(signal.SIGTERM,
                  lambda *_: threading.Thread(target=server.shutdown, daemon=True).start())
    print(f"serving {port} from {state['commit'][:7]}, pid {os.getpid()}")
    try:
        server.serve_forever()
    finally:
        server.server_close()
        mine.unlink(missing_ok=True)
    return 0


def tell(message: str) -> None:
    """Said on the screen: a shortcut has no terminal to say it in."""
    print(f"service: {message}", file=sys.stderr)
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, message, NAME, 0x10040)
    elif sys.platform == "darwin":
        answers(["osascript", "-e", f"display alert {json.dumps(NAME)} message {json.dumps(message)}"])
    else:
        answers(["notify-send", NAME, message])


def bring_forward(pid: int) -> bool:
    """Whether the window that process has open is now in front. Windows only."""
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes
    user, found = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(window, _):
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(window, ctypes.byref(owner))
        if owner.value == pid and user.IsWindowVisible(window) and user.GetWindowTextLengthW(window):
            found.append(window)
        return True
    user.EnumWindows(each, 0)
    if not found:
        return False
    if user.IsIconic(found[0]):
        user.ShowWindow(found[0], 9)                # SW_RESTORE
    user.SetForegroundWindow(found[0])
    return True


def open_it(args, home: Path, keeper) -> int:
    try:
        state = _installed(home)
        app = the_app(state)
        if isinstance(keeper, Wsl):
            if not app.serving(state["port"]):
                start(args, home, keeper)
            keeper.open()
            return 0
        chosen = app.choose(state["browser"], None)
        if isinstance(chosen, str):
            chosen = app.choose(None, None)
        if isinstance(chosen, str):
            raise Failed(chosen)
        browser, program = chosen
        profile = app.HOME / "profiles" / browser.name
        if pid := app.in_use(profile):
            if bring_forward(pid):
                return 0
            if browser.engine == app.BLINK:         # it opens a window beside the first
                subprocess.Popen(app.command(browser, program, profile, f"http://{app.splash.HOST}:"
                                             f"{state['port']}/", windowed=True))
                return 0
            raise Failed(f"{NAME} is already open, in {browser.name}")
        if not app.serving(state["port"]):
            keeper.start()
            await_page(app, state["port"], True)
        # Where the service still does not answer, the window serves the page itself.
        code = app.open_app(browser, program, state["port"], windowed=True)
        if code == 1:
            raise Failed(f"The page could not be opened. `qm service status` says how it is, "
                         f"and {home / 'service.log'} holds its log.")
        return 0
    except Failed as error:
        tell(str(error))
        return 1


COMMANDS = {"install": install, "status": status, "start": start, "stop": stop,
            "update": update, "uninstall": uninstall, "open": open_it, "run": serve}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qm service", description=__doc__.split("\n")[0])
    acts = parser.add_subparsers(dest="act", required=True, metavar="|".join(COMMANDS))
    add = acts.add_parser("install", help="keep the page up, and add the shortcut")
    add.add_argument("--dry-run", action="store_true", help="say what it would write, and write nothing")
    add.add_argument("--ref", default=DEFAULT_REF, help=f"what it runs (default {DEFAULT_REF})")
    add.add_argument("--clone", metavar="PATH",
                     help="the clone whose neighbours the page shows (default: this one's)")
    add.add_argument("--browser", choices=("librewolf", "ungoogled-chromium", "firefox"),
                     help=f"what the shortcut opens it in (default {PREFERRED}, where it is here)")
    add.add_argument("--port", type=int, default=2236, help="the page's port (default 2236)")
    add.add_argument("--keeper", choices=("windows", "systemd"),
                     help="in WSL alone: what keeps the page up (default windows, which starts "
                          "the distribution at sign-in and holds it)")
    acts.add_parser("status", help="what is installed, and whether the page answers; 1 if it does not")
    acts.add_parser("start", help="start it, now and at every sign-in")
    acts.add_parser("stop", help="end it, and leave it ended")
    move = acts.add_parser("update", help="move it to its ref's newest commit, or back if that fails")
    move.add_argument("--ref", help="follow this one from now on")
    acts.add_parser("uninstall", help="take away everything `install` wrote")
    acts.add_parser("open", help="open the page in its window, as the shortcut does")
    acts.add_parser("run", help="serve the page, as the operating system runs it")
    args = parser.parse_args(argv)
    try:
        return COMMANDS[args.act](args, HOME, system(HOME, getattr(args, "keeper", None)))
    except Failed as error:
        print(f"service: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
