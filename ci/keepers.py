"""What keeps the splash page up on each operating system, and opens its window.

`ci/service.py` is the command, and this is everything in it that differs from
one system to another. Each is one class with one interface, `Keeper`:

    Windows   Task Scheduler and the Start menu
    Wsl       Windows' own, holding a distribution and the page in it
    Mac       launchd and an application
    Systemd   a systemd user unit and a desktop entry
    Cron      a crontab line and a desktop entry, where there is no such systemd

`system` is the one place that chooses. A system that is none of these is a
class more here, and nothing elsewhere.
"""

from __future__ import annotations

import dataclasses
import getpass
import json
import os
import shlex
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

CI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CI_DIR))

NAME = "QM"
WHAT = "Quaternion Media: every repository and demo on this machine"
LABEL = "media.quaternion.qm"
AGAIN = 30              # seconds before an ended page is started again, where it can be said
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


def installed(home: Path) -> dict:
    state = load(home)
    if state is None:
        raise Failed("it is not installed; `qm service install --dry-run` says what that writes")
    return state


# --- one class for each system


class Keeper:
    """What one operating system does for the service. Every other file asks
    these and never which system it is on."""

    keeper = kind = ""
    """What a person knows it by, and what `--keeper` and `service.json` call it."""
    runs_the_window = True
    """Whether the window is a process of the copy's, as the shortcut opens it."""
    ends_the_page = True
    """Whether `stop` ends the page itself, or only what brings it back."""
    since = "from sign-in"
    menu_is = "in the applications menu"
    home: Path
    shortcut: Path

    def find(self, app, browser) -> Path | None:
        return app.find(browser)

    def held(self, app, port: int) -> bool:
        return app.instances.listening(port)

    def unreached(self, port: int) -> str:
        """Why the page, up, does not reach the person's browser, or nothing."""
        return ""

    def open(self) -> bool:
        """Open the window some way of its own; False where `ci/app.py` opens it."""
        return False

    def bring_forward(self, pid: int) -> bool:
        """Whether the window that process has open is now in front."""
        return False

    def path(self, path: Path) -> str:
        """A path as the person's own programs write it."""
        return str(path)

    def writes(self) -> str:
        """What keeps the page up, as `install` lists it beside the shortcut."""
        raise NotImplementedError

    def foreign(self) -> str | None:
        """What is there by this name and was not written by `install`."""
        raise NotImplementedError

    def register(self) -> None:
        raise NotImplementedError

    def link(self) -> None:
        """The shortcut, written over the one that is there."""
        raise NotImplementedError

    def start(self) -> None:
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError

    def registered(self) -> str:
        """`yes`, `stopped` or `no`."""
        raise NotImplementedError

    def remove(self) -> None:
        raise NotImplementedError

    def version(self, program: Path) -> str:
        raise NotImplementedError

    def tell(self, message: str) -> None:
        """Said on the screen: a shortcut has no terminal to say it in."""
        raise NotImplementedError


def task_xml(command: list[str], user: str) -> str:
    """At sign-in, and every minute after. A start asked for while it runs is
    ignored, so the minute is how an ended page comes back: Task Scheduler's own
    restart is for a task that could not be started, not for one that ended. Its
    usual priority, 7, puts a task and all it starts behind every other program;
    5 is what a program a person opens has."""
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
    <Priority>5</Priority>
  </Settings>
  <Actions Context="Author"><Exec><Command>{escape(command[0])}</Command><Arguments>{escape(subprocess.list2cmdline(command[1:]))}</Arguments></Exec></Actions>
</Task>
"""


class Windows(Keeper):
    keeper, kind = "Task Scheduler", "windows"
    menu_is = "in the Start menu"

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

    def writes(self) -> str:
        return f"a task called {self.name} in Task Scheduler, for this account only"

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

    def bring_forward(self, pid: int) -> bool:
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

    def tell(self, message: str) -> None:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, message, NAME, 0x10040)


class Wsl(Windows):
    """A distribution in WSL, kept by the Windows it runs on.

    Windows shuts a distribution down once nothing of its own holds it, a
    systemd unit included, and signing in to Windows starts none. So the task
    is Windows', and what it runs is a `wsl.exe` that lasts as long as the page:
    it starts the distribution, and holds it. The window is a Windows browser's,
    which reaches the page on this machine's own loopback."""

    keeper = "Task Scheduler, on the Windows this runs in"
    runs_the_window = ends_the_page = False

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
        return app.instances.listening(port) or self._reached(port)

    def _reached(self, port: int) -> bool:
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
        state = installed(self.home)
        app = the_app(state)
        browser = app.BY_NAME[state["browser"]]
        program = self.find(app, browser)
        if program is None:
            raise Failed(f"{browser.name} is no longer on Windows")
        profile = self.qm / "browsers" / "profiles" / f"wsl-{self.distro}"
        url = f"http://{app.HOST}:{state['port']}/"
        app.prepare(browser, profile, url)
        return app.command(browser, self.path(program), self.path(profile), url, "wsl",
                           windowed=True)

    def open(self) -> bool:
        self.ask(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                  "Start-Process -FilePath $env:QM_LINK"], QM_LINK=self.path(self.shortcut))
        return True

    def unreached(self, port: int) -> str:
        return "" if self._reached(port) else (
            "the page is up in WSL and Windows does not reach it; `localhostForwarding` in "
            ".wslconfig, or a networking mode with no loopback, is what stops it")

    def bring_forward(self, pid: int) -> bool:
        return False

    def tell(self, message: str) -> None:
        """Said in the terminal alone: in WSL it is never the shortcut that asks."""


class Posix(Keeper):
    """What macOS and Linux do alike."""

    def version(self, program: Path) -> str:
        return run([str(program), "--version"]).strip()


class Mac(Posix):
    keeper = kind = "launchd"
    menu_is = "an application"

    def __init__(self, home: Path, base: Path | None = None) -> None:
        self.home, base = home, base or Path.home()
        self.unit = base / "Library" / "LaunchAgents" / f"{LABEL}.plist"
        self.shortcut = base / "Applications" / f"{NAME}.app"

    def writes(self) -> str:
        return f"{self.unit}, which launchd reads"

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
        import plistlib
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
        import plistlib
        (inside / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleName": NAME, "CFBundleDisplayName": NAME, "CFBundleIdentifier": f"{LABEL}.open",
            "CFBundleExecutable": NAME, "CFBundleIconFile": "qm", "CFBundlePackageType": "APPL",
            "CFBundleGetInfoString": WHAT}))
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

    def tell(self, message: str) -> None:
        answers(["osascript", "-e", f"display alert {json.dumps(NAME)} message {json.dumps(message)}"])


class Linux(Posix):
    """The shortcut, which every Linux desktop reads alike. What keeps the page
    up differs, and is a class of its own below."""

    def __init__(self, home: Path, base: Path | None = None) -> None:
        self.home, self.base = home, base or Path.home()
        self.shortcut = self.base / ".local" / "share" / "applications" / "qm.desktop"

    def _others(self, *paths: Path) -> str | None:
        for path in paths:
            if path.is_file() and str(self.home) not in path.read_text(encoding="utf-8", errors="replace"):
                return str(path)
        return None

    def foreign(self) -> str | None:
        return self._others(self.shortcut)

    @staticmethod
    def _quoted(command: list[str]) -> str:
        return " ".join('"' + word.replace("%", "%%") + '"' for word in command)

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

    def remove(self) -> None:
        self.shortcut.unlink(missing_ok=True)

    def tell(self, message: str) -> None:
        answers(["notify-send", NAME, message])


class Systemd(Linux):
    keeper = kind = "systemd"

    def __init__(self, home: Path, base: Path | None = None) -> None:
        super().__init__(home, base)
        self.unit = self.base / ".config" / "systemd" / "user" / "qm.service"

    @staticmethod
    def here() -> bool:
        """Whether a person's own systemd answers. Many small systems have none."""
        return bool(shutil.which("systemctl")) and answers(["systemctl", "--user", "show-environment"])

    @property
    def since(self) -> str:
        """A person's systemd starts as they sign in, unless told to linger."""
        lingers = Path("/var/lib/systemd/linger", getpass.getuser()).exists()
        return "from when the machine starts" if lingers else "from sign-in"

    def writes(self) -> str:
        return f"{self.unit}, which systemd reads"

    def foreign(self) -> str | None:
        return self._others(self.unit, self.shortcut)

    def register(self) -> None:
        self.unit.parent.mkdir(parents=True, exist_ok=True)
        self.unit.write_text(
            f"[Unit]\nDescription={WHAT}\nStartLimitIntervalSec=0\n\n"
            f"[Service]\nExecStart={self._quoted(argv(self.home, 'run', 'linux'))}\n"
            # `process`: what a press started is not the page's to end.
            f"Restart=always\nRestartSec={AGAIN}\nKillMode=process\n\n"
            "[Install]\nWantedBy=default.target\n", encoding="utf-8", newline="\n")
        run(["systemctl", "--user", "daemon-reload"])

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
        super().remove()
        answers(["systemctl", "--user", "daemon-reload"])


class Cron(Linux):
    """For a system with no systemd of a person's own, or nobody to sign in.
    One line, each minute: `flock` lets it begin only where the last has ended,
    so while the page is up a minute costs no Python."""

    keeper = kind = "cron"
    ends_the_page = False
    since = "from when the machine starts"
    MARK, OFF = "# qm service", "#stopped "

    def command(self) -> list[str]:
        return ["flock", "-n", str(self.home / "lock"), *argv(self.home, "run", "linux")]

    def writes(self) -> str:
        return "a line in this account's crontab"

    def _table(self) -> list[str]:
        """The crontab. One that could not be read is never taken for an empty one."""
        try:
            return run(["crontab", "-l"], LC_ALL="C").splitlines()
        except Failed as error:
            if "no crontab for" in str(error) or "No such file" in str(error):
                return []
            raise

    def _write(self, line: str | None) -> None:
        """Every other line stays as it was."""
        table = [row for row in self._table() if not row.endswith(self.MARK)]
        table += [line] if line else []
        if not table:
            answers(["crontab", "-r"])
            return
        written = self.home / "crontab"
        written.write_text("".join(f"{row}\n" for row in table), encoding="utf-8", newline="\n")
        run(["crontab", str(written)])

    def _line(self) -> str:
        # An unescaped % ends a command in a crontab.
        said = shlex.join(self.command()).replace("%", "\\%")
        return f"* * * * * {said} >/dev/null 2>&1 {self.MARK}"

    def register(self) -> None:
        if missing := [name for name in ("crontab", "flock") if not shutil.which(name)]:
            raise Failed(f"{' and '.join(missing)} is not on the path")
        if not answers(["pgrep", "-x", "cron|crond"]):
            raise Failed("cron is here and is not running, so nothing would start the page")
        self._write(self.OFF + self._line())

    def start(self) -> None:
        """The minute may be a minute away, so it is also begun now."""
        self._write(self._line())
        subprocess.Popen(self.command(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)

    def stop(self) -> None:
        self._write(self.OFF + self._line())

    def registered(self) -> str:
        held = [row for row in self._table() if row.endswith(self.MARK)]
        return "no" if not held else "stopped" if held[0].startswith(self.OFF) else "yes"

    def remove(self) -> None:
        if self.registered() != "no":
            self._write(None)
        super().remove()


KINDS = {"windows": Windows, "launchd": Mac, "systemd": Systemd, "cron": Cron}


def system(home: Path, asked: str | None = None) -> Keeper:
    """What keeps it here: the one asked for, the one it was installed with, or
    the first of this system's that can. In WSL that is Windows."""
    distro = os.environ.get("WSL_DISTRO_NAME") if sys.platform == "linux" else None
    can = {"win32": ("windows",), "darwin": ("launchd",)}.get(
        sys.platform, (*(("windows",) if distro else ()), "systemd", "cron"))
    if asked and asked not in can:
        raise Failed(f"--keeper {asked} is not one this system has; it has {', '.join(can)}")
    kind = asked or (load(home) or {}).get("keeper")
    if kind not in can:
        kind = can[0] if can[0] != "systemd" or Systemd.here() else "cron"
    return Wsl(home, distro) if distro and kind == "windows" else KINDS[kind](home)
