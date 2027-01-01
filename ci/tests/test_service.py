"""`qm service` writes only what it says, takes all of it away, and leaves what
is not its own.

No test here registers anything with an operating system, or writes outside its
own folder: `docs/ref/ci/service.md` says how an installed one is checked.
"""

from __future__ import annotations

import inspect
import json
import os
import plistlib
import struct
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import app  # noqa: E402
import icon  # noqa: E402
import keepers  # noqa: E402
import service  # noqa: E402

TASK = "{http://schemas.microsoft.com/windows/2004/02/mit/task}"


class Keeper(keepers.Keeper):
    """An operating system that only remembers what it was asked."""

    keeper = kind = "nothing"

    def __init__(self, shortcut: Path, foreign: str | None = None) -> None:
        self.asked, self.shortcut, self.other = [], shortcut, foreign

    def writes(self):
        return "a registration"

    def foreign(self):
        return self.other

    def find(self, app, browser):
        return Path("browser")

    def held(self, app, port):
        return app.instances.listening(port)

    def registered(self):
        return "yes" if "register" in self.asked else "no"

    def register(self):
        self.asked.append("register")

    def link(self):
        self.asked.append("link")

    def start(self):
        self.asked.append("start")

    def stop(self):
        self.asked.append("stop")

    def remove(self):
        self.asked.append("remove")


class App:
    """`ci/app.py`, with one browser and a page that answers as it is told."""

    BY_NAME = {service.PREFERRED: SimpleNamespace(name=service.PREFERRED)}
    HOST = "127.0.0.1"
    HOME = Path("browsers")

    def __init__(self, held: bool = False) -> None:
        self.instances = SimpleNamespace(listening=lambda port: held)
        self.up, self.window = True, 0

    def find(self, browser):
        return Path("browser")

    def choose(self, asked, at, look=None):
        return self.BY_NAME[service.PREFERRED], Path("browser")

    def in_use(self, profile):
        return self.window

    def serving(self, port):
        return self.up


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """A clone with a service in it, and somewhere to install."""
    clone = tmp_path / "estate" / "qm"
    (clone / "ci").mkdir(parents=True)
    (clone / "ci" / "service.py").write_text("", encoding="utf-8")

    def git(*args):
        return subprocess.run(["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@t",
                               "-c", "commit.gpgsign=false", *args],
                              check=True, capture_output=True, text=True).stdout.strip()
    git("init", "-q", "-b", "main")
    git("add", ".")
    git("commit", "-qm", "one")
    monkeypatch.setattr(service, "WAIT", 0)
    placed = []
    monkeypatch.setattr(service, "place", lambda home, clone, commit, uv: placed.append(commit))
    monkeypatch.setattr(service.shutil, "which", lambda name: str(tmp_path / "bin" / name))
    app = App()
    monkeypatch.setattr(service, "the_app", lambda state: app)
    monkeypatch.setattr(service, "halt", lambda app, state, keeper: keeper.stop())
    return SimpleNamespace(clone=clone, home=tmp_path / "service", git=git, placed=placed, app=app,
                           keeper=Keeper(tmp_path / "QM"),
                           args=SimpleNamespace(clone=str(clone), ref="main", browser=None,
                                                port=2236, dry_run=False, no_window=False))


def test_a_dry_run_writes_nothing(desk, capsys):
    """Mutation: return after the copy is placed rather than before."""
    desk.args.dry_run = True
    assert service.install(desk.args, desk.home, desk.keeper) == 0
    said = capsys.readouterr().out
    assert not desk.home.exists() and not desk.keeper.asked and not desk.placed
    assert str(desk.home) in said and "a registration" in said and str(desk.keeper.shortcut) in said and service.PREFERRED in said


def test_an_install_is_recorded_before_anything_is_registered(desk, monkeypatch):
    """So one that fails half way can be taken back. Mutation: save it last."""
    def fail(*_):
        raise service.Failed("no")
    monkeypatch.setattr(service, "place", fail)
    with pytest.raises(service.Failed, match="uninstall"):
        service.install(desk.args, desk.home, desk.keeper)
    assert service.load(desk.home)["commit"] == desk.git("rev-parse", "HEAD")


def test_what_another_program_holds_is_left_alone(desk):
    """Mutation: skip `foreign`, and a person's own shortcut is written over;
    or skip the port, and it is registered against somebody else's server."""
    with pytest.raises(service.Failed, match="mine"):
        service.install(desk.args, desk.home, Keeper(desk.keeper.shortcut, "mine"))
    desk.app.instances.listening = lambda port: True
    with pytest.raises(service.Failed, match="2236"):
        service.install(desk.args, desk.home, desk.keeper)
    assert not desk.home.exists() and not desk.keeper.asked


def test_a_ref_without_the_service_is_refused(desk):
    """Mutation: take any commit, and what is registered can never start."""
    desk.git("checkout", "-q", "--orphan", "bare")
    desk.git("rm", "-rqf", ".")
    desk.git("commit", "-qm", "bare", "--allow-empty")
    with pytest.raises(service.Failed, match="has no"):
        service.commit_of(desk.clone, "bare")
    with pytest.raises(service.Failed, match="names no commit"):
        service.commit_of(desk.clone, "gone")


def test_an_update_that_does_not_come_up_goes_back(desk):
    """Mutation: leave the new commit in place."""
    service.install(desk.args, desk.home, desk.keeper)
    first = service.load(desk.home)["commit"]
    desk.git("commit", "-qm", "two", "--allow-empty")
    second = desk.git("rev-parse", "HEAD")
    answers = iter([False, True])
    desk.app.serving = lambda port: next(answers)
    with pytest.raises(service.Failed, match="back at"):
        service.update(SimpleNamespace(ref=None), desk.home, desk.keeper)
    assert desk.placed == [first, second, first]
    assert service.load(desk.home)["commit"] == first

    desk.app.serving = lambda port: True
    assert service.update(SimpleNamespace(ref=None), desk.home, desk.keeper) == 0
    assert service.load(desk.home)["commit"] == second


def test_uninstalling_leaves_nothing_of_its_own(desk):
    """git marks its objects read-only. Mutation: a bare `rmtree`, on Windows;
    or leave out `remove`."""
    service.install(desk.args, desk.home, desk.keeper)
    held = desk.home / "corpus" / "object"
    held.parent.mkdir()
    held.write_text("", encoding="utf-8")
    held.chmod(0o444)
    assert service.uninstall(None, desk.home, desk.keeper) == 0
    assert not desk.home.exists() and "remove" in desk.keeper.asked
    with pytest.raises(service.Failed, match="not installed"):
        service.uninstall(None, desk.home, desk.keeper)


def test_an_open_window_is_left_running_what_it_runs(desk):
    """Windows deletes no program that is running, and the window runs from
    the copy. Mutation: leave `no_window` out of either."""
    service.install(desk.args, desk.home, desk.keeper)
    desk.git("commit", "-qm", "two", "--allow-empty")
    asked, desk.app.window = list(desk.keeper.asked), 7
    for act in (service.uninstall, service.update):
        with pytest.raises(service.Failed, match="close its window"):
            act(SimpleNamespace(ref=None), desk.home, desk.keeper)
    assert desk.keeper.asked == asked and len(desk.placed) == 1


def test_a_folder_in_use_can_be_uninstalled_again(desk, monkeypatch):
    """Mutation: let the error out, or take the whole folder at once."""
    service.install(desk.args, desk.home, desk.keeper)
    (desk.home / "corpus").mkdir()

    def held(path, **_):
        raise PermissionError(13, "in use", str(path))
    monkeypatch.setattr(service.shutil, "rmtree", held)
    with pytest.raises(service.Failed, match="uninstall again"):
        service.uninstall(None, desk.home, desk.keeper)
    assert service.load(desk.home)


def test_a_worktree_shows_its_clones_neighbours(desk):
    """Mutation: return the checkout itself."""
    tree = desk.clone.parent.parent / "elsewhere"
    desk.git("worktree", "add", "-q", "--detach", str(tree))
    assert service.clone_of(tree).resolve() == desk.clone.resolve()


def test_the_copy_is_told_which_clone_a_person_works_in(tmp_path):
    """Mutation: read `inventory-private.json` or the neighbours beside the copy."""
    clone = tmp_path / "estate" / "qm"
    said = subprocess.run(
        [sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
         "import dashboard, manage, roster; print(manage.BESIDE, manage.PRIVATE.parent, "
         "dashboard.SIBLINGS, dashboard.repo_of(dashboard.BY_NAME['splash']), "
         "roster.LOCAL.parent.parent, roster.COMPANION.parent.parent, sep='|')", str(CI_DIR)],
        env={**os.environ, "QM_CLONE": str(clone)}, capture_output=True, text=True, check=True)
    beside = str(clone.parent)
    assert said.stdout.strip().split("|") == [beside, str(clone), beside, *[str(clone)] * 3]


# --- what each system is handed


def test_the_task_comes_back_and_is_never_ended_for_running_long():
    """Mutation: drop the minute, the time limit, or the instance policy; or ask
    for the highest rights."""
    task = ElementTree.fromstring(
        keepers.task_xml(["C:/a & b/pythonw.exe", "C:/a & b/service.py", "run"], "S-1").split("\n", 1)[1])
    text = {e.tag.removeprefix(TASK): e.text for e in task.iter()}
    assert task.find(f"{TASK}Triggers/{TASK}LogonTrigger/{TASK}UserId").text == "S-1"
    assert text["Interval"] == "PT1M" and text["ExecutionTimeLimit"] == "PT0S"
    assert text["MultipleInstancesPolicy"] == "IgnoreNew" and text["RunLevel"] == "LeastPrivilege"
    assert text["DisallowStartIfOnBatteries"] == text["StopIfGoingOnBatteries"] == "false"
    assert text["Command"] == "C:/a & b/pythonw.exe" and text["Arguments"] == '"C:/a & b/service.py" run'


def test_the_page_is_not_put_behind_every_other_program():
    """Mutation: leave the priority out, and Task Scheduler gives it 7."""
    assert "<Priority>5</Priority>" in keepers.task_xml(["python"], "me")


def test_the_shortcut_loads_nothing_of_the_page():
    """Mutation: import `splash` or `yaml` at the top of what the shortcut runs."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import service, app; "
            "print(*{'splash', 'dashboard', 'yaml', 'logging.handlers'} & set(sys.modules))")
    said = subprocess.run([sys.executable, "-c", code, str(CI_DIR)], capture_output=True, text=True, check=True)
    assert said.stdout.strip() == ""


def test_macos_is_handed_an_agent_and_an_application(tmp_path):
    """Mutation: leave out `KeepAlive`, or the application's program."""
    mac = keepers.Mac(tmp_path / "home", tmp_path)
    assert mac.foreign() is None
    mac.home.mkdir()
    mac.register()
    mac.link()
    said = plistlib.loads(mac.unit.read_bytes())
    assert said["KeepAlive"] and said["RunAtLoad"] and said["AbandonProcessGroup"]
    assert said["ProgramArguments"][-1] == "run"
    inside = mac.shortcut / "Contents"
    held = plistlib.loads((inside / "Info.plist").read_bytes())
    assert mac.shortcut.name == "QM.app" and held["CFBundleName"] == "QM"
    program = (inside / "MacOS" / held["CFBundleExecutable"]).read_text(encoding="utf-8")
    assert program.startswith("#!/bin/sh\nexec ") and program.endswith(" open\n")
    assert (inside / "Resources" / "qm.icns").read_bytes()[:4] == b"icns"
    assert mac.foreign() is None
    (inside / "MacOS" / "QM").write_text("another", encoding="utf-8")
    assert mac.foreign() == str(mac.shortcut)


def test_linux_is_handed_a_unit_and_an_entry(tmp_path, monkeypatch):
    """Mutation: leave out `Restart=always`, or let systemd end what a press started."""
    asked = []
    monkeypatch.setattr(keepers, "run", lambda command, **_: asked.append(command) or "")
    linux = keepers.Systemd(tmp_path / "home", tmp_path)
    linux.home.mkdir()
    linux.register()
    linux.link()
    unit = linux.unit.read_text(encoding="utf-8")
    assert "Restart=always\n" in unit and "KillMode=process\n" in unit and unit.count('run"\n') == 1
    entry = linux.shortcut.read_text(encoding="utf-8")
    assert "\nName=QM\n" in entry and 'open"\n' in entry and "\nTerminal=false\n" in entry
    assert linux.foreign() is None and asked == [["systemctl", "--user", "daemon-reload"]]
    linux.shortcut.write_text("another", encoding="utf-8")
    assert linux.foreign() == str(linux.shortcut)


@pytest.fixture
def wsl(tmp_path, monkeypatch):
    """A distribution whose Windows is a folder, and what was asked of it."""
    asked = []

    def run(command, cwd=None, **env):
        if command[0] == "wslpath":
            path = command[2]
            return (str(tmp_path / path[3:].replace("\\", "/")) if command[1] == "-u"
                    else "C:\\" + str(Path(path).relative_to(tmp_path)).replace("/", "\\")) + "\n"
        asked.append((Path(command[0]).name, command[1:], env))
        return '"x","S-1-5"\n' if "whoami" in command[0] else ""
    monkeypatch.setattr(keepers, "run", run)
    browser = tmp_path / "me" / ".qm" / "browsers" / service.PREFERRED / "u" / "chrome.exe"
    for folder in (tmp_path / "Windows" / "System32", browser.parent):
        folder.mkdir(parents=True)
    browser.write_text("", encoding="utf-8")
    home = tmp_path / "home" / ".qm" / "service"
    service.save(home, {"port": 9, "browser": service.PREFERRED, "clone": str(tmp_path), "tools": []})
    monkeypatch.setattr(keepers, "the_app", lambda state: app)
    return SimpleNamespace(asked=asked, home=home, browser=browser, keeper=keepers.Wsl(home, "Ub", {
        "APPDATA": "C:\\me\\roaming", "LOCALAPPDATA": "C:\\me\\local",
        "ProgramFiles": "C:\\programs", "USERPROFILE": "C:\\me"}))


def test_in_wsl_windows_holds_the_distribution_and_the_page(wsl):
    """Mutation: hand it a systemd unit, which starts nothing at sign-in; or
    run `wsl.exe` bare, which opens a console."""
    wsl.keeper.register()
    task = (wsl.home / "task.xml").read_text(encoding="utf-16")
    text = {e.tag.removeprefix(TASK): e.text for e in
            ElementTree.fromstring(task.split("\n", 1)[1]).iter()}
    assert text["Command"].endswith("conhost.exe") and text["Arguments"].startswith("--headless ")
    assert "wsl.exe --distribution Ub --user " in text["Arguments"]
    assert text["Arguments"].endswith("service.py run")
    program, words, _ = wsl.asked[-1]
    assert program == "schtasks.exe" and "QM (Ub)" in words


def test_in_wsl_the_shortcut_is_windows_own_and_opens_a_windows_browser(wsl):
    """Under a name and a profile of the distribution's, so it stands beside
    the one Windows has. Mutation: the plain name; or leave `WSLENV` out, and
    nothing handed over in the environment arrives."""
    wsl.keeper.link()
    program, _, env = wsl.asked[-1]
    assert program == "powershell.exe" and wsl.keeper.shortcut.stem == "QM (Ub)"
    assert env["QM_TARGET"].startswith("C:\\me") and env["QM_TARGET"].endswith("chrome.exe")
    assert "wsl-Ub" in env["QM_ARGUMENTS"] and "--app=http://127.0.0.1:9/" in env["QM_ARGUMENTS"]
    assert set(env) - {"WSLENV"} <= set(env["WSLENV"].split(":"))
    assert wsl.keeper.picture.read_bytes() == icon.ico()
    wsl.keeper.remove()
    assert not wsl.keeper.picture.exists()


def test_in_wsl_a_port_windows_holds_is_held(wsl, monkeypatch):
    """Windows hands a port to WSL only where it is free. Mutation: ask Linux alone."""
    free = SimpleNamespace(instances=SimpleNamespace(listening=lambda port: False))
    assert not wsl.keeper.held(free, 9)
    monkeypatch.setattr(wsl.keeper, "ask", lambda command, **env: "True\n")
    assert wsl.keeper.held(free, 9)


def test_what_keeps_it_is_what_the_system_has(tmp_path, monkeypatch):
    """And what was chosen is kept to. Mutation: read no `keeper` from what is
    installed; or take systemd without asking whether it answers."""
    monkeypatch.delenv("WSL_DISTRO_NAME", raising=False)
    monkeypatch.setattr(keepers.sys, "platform", "win32")
    with pytest.raises(service.Failed, match="it has windows"):
        service.system(tmp_path, "systemd")
    monkeypatch.setattr(keepers.sys, "platform", "linux")
    monkeypatch.setattr(keepers, "Wsl", lambda home, distro: distro)
    answers = []
    monkeypatch.setattr(keepers.Systemd, "here", staticmethod(lambda: answers[-1]))
    for here, kind in ((True, keepers.Systemd), (False, keepers.Cron)):
        answers.append(here)
        assert type(service.system(tmp_path)) is kind
    assert type(service.system(tmp_path, "systemd")) is keepers.Systemd
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ub")
    assert service.system(tmp_path) == "Ub"
    service.save(tmp_path, {"keeper": "cron"})
    assert type(service.system(tmp_path)) is keepers.Cron


def test_each_system_answers_all_that_is_asked_of_one(tmp_path):
    """So `ci/service.py` never asks which it is on. Mutation: leave a method
    out of one, or compare a platform in the command."""
    asked = [name for name, held in vars(keepers.Keeper).items()
             if callable(held) and "raise NotImplementedError" in inspect.getsource(held)]
    assert len(asked) > 8
    for kind in (*keepers.KINDS.values(), keepers.Wsl):
        assert [n for n in asked if getattr(kind, n) is getattr(keepers.Keeper, n)] == [], kind
    said = (CI_DIR / "service.py").read_text(encoding="utf-8")
    assert "sys.platform" not in said and "isinstance(keeper" not in said


def test_every_system_calls_it_qm(tmp_path):
    """A search for `qm` puts an exact name first. Mutation: a longer name."""
    names = {kind(tmp_path, tmp_path).shortcut.stem for kind in keepers.KINDS.values()}
    assert {name.lower() for name in names} == {"qm"}


@pytest.fixture
def crontab(tmp_path, monkeypatch):
    """Somebody's crontab, with a line of their own in it."""
    held = {"table": "0 5 * * * backup\n", "error": None}

    def run(command, cwd=None, **env):
        if command == ["crontab", "-l"]:
            if held["error"]:
                raise service.Failed(held["error"])
            return held["table"]
        if command[0] == "crontab":
            held["table"] = Path(command[1]).read_text(encoding="utf-8")
        return ""
    monkeypatch.setattr(keepers, "run", run)
    monkeypatch.setattr(keepers.shutil, "which", lambda name: name)
    monkeypatch.setattr(keepers.subprocess, "Popen", lambda command, **_: held.update(ran=command))
    cron = keepers.Cron(tmp_path / "50%" / "service", tmp_path)
    cron.home.mkdir(parents=True)
    return SimpleNamespace(held=held, cron=cron)


def test_cron_keeps_one_line_and_leaves_the_rest(crontab):
    """Mutation: write the line alone; leave out `flock`, and each minute
    starts Python; or leave the % as it is, which ends the command there."""
    cron, held = crontab.cron, crontab.held
    assert cron.registered() == "no"
    cron.register()
    assert cron.registered() == "stopped"
    for _ in range(2):
        cron.start()
        assert cron.registered() == "yes" and held["ran"][:2] == ["flock", "-n"]
    theirs, ours = held["table"].splitlines()
    assert theirs == "0 5 * * * backup" and ours.startswith("* * * * * flock -n ")
    assert "50\\%" in ours and " run " in ours
    cron.stop()
    assert cron.registered() == "stopped" and held["table"].splitlines()[1].startswith("#")
    cron.remove()
    assert held["table"] == "0 5 * * * backup\n"


def test_a_crontab_that_cannot_be_read_is_not_written_over(crontab):
    """Mutation: take every failure for an empty one."""
    crontab.held["error"] = "crontab -l: no crontab for pk"
    crontab.cron.register()
    crontab.held.update(error="crontab -l: not allowed", table="kept")
    with pytest.raises(service.Failed, match="not allowed"):
        crontab.cron.start()
    assert crontab.held["table"] == "kept"


def test_a_machine_with_no_browser_keeps_the_page_and_no_shortcut(desk, monkeypatch, capsys):
    """Mutation: write the shortcut anyway, look for a browser first, or name
    the flag without the command that carries on."""
    desk.app.choose = lambda *_: "none of these is on this machine"
    with pytest.raises(service.Failed, match="uv run qm service install --no-window") as refused:
        service.install(desk.args, desk.home, desk.keeper)
    assert f":{desk.args.port}/, to open in any browser" in str(refused.value)
    desk.args.no_window = True
    assert service.install(desk.args, desk.home, desk.keeper) == 0
    assert desk.keeper.asked == ["register", "start"]
    assert str(desk.keeper.shortcut) not in capsys.readouterr().out
    monkeypatch.setattr(service, "declared", lambda app, port: {"pid": 1, "session": "service"})
    assert service.status(None, desk.home, desk.keeper) == 0
    assert service.NO_WINDOW in capsys.readouterr().out
    desk.git("commit", "-qm", "two", "--allow-empty")
    assert service.update(SimpleNamespace(ref=None), desk.home, desk.keeper) == 0
    assert "link" not in desk.keeper.asked
    assert service.uninstall(None, desk.home, desk.keeper) == 0


def test_the_copy_holds_one_commit_and_no_documentation_but_the_fonts(desk, monkeypatch):
    """Mutation: clone it whole, which on this corpus is twenty times as much."""
    monkeypatch.undo()
    for name in ("docs/a.md", "docs/assets/b.png", "docs/assets/fonts/c.woff2", "records/d.md"):
        path = desk.clone / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name, encoding="utf-8")
    desk.git("add", ".")
    desk.git("commit", "-qm", "two")
    ran = service.run
    monkeypatch.setattr(service, "run", lambda c, **k: "" if c[0] == "uv" else ran(c, **k))
    copy = desk.home / "corpus"
    for more in ("two", "three"):               # and again, as `update` does
        service.place(desk.home, desk.clone, desk.git("rev-parse", "HEAD"), "uv")
        held = sorted(p.relative_to(copy).as_posix() for p in copy.rglob("*")
                      if p.is_file() and ".git" not in p.parts)
        assert held == ["ci/service.py", "docs/assets/fonts/c.woff2", "records/d.md"]
        assert ran(["git", "-C", str(copy), "rev-list", "--count", "HEAD"]).strip() == "1"
        desk.git("commit", "-qm", more, "--allow-empty")
    service.discard(desk.home)


@pytest.mark.skipif(sys.platform != "win32", reason="a Windows shortcut")
def test_writing_the_shortcut_again_keeps_the_key_a_person_gave_it(tmp_path):
    """Mutation: delete the shortcut before it is written."""
    keeper = keepers.Windows(tmp_path / "home", tmp_path)
    keeper.home.mkdir()
    keeper.link()
    keeper._link("$s.Hotkey='Ctrl+Alt+Q'; $s.Save()")
    keeper.link()
    said = keeper._link("$s.TargetPath; $s.Arguments; $s.Hotkey; $s.Description").splitlines()
    assert said[0].endswith("pythonw.exe") and said[1].endswith("service.py open")
    assert "Q" in said[2] and "Ctrl" in said[2] and said[3] == keepers.WHAT


def test_the_log_stays_within_its_length(tmp_path, monkeypatch):
    """Mutation: a plain file."""
    monkeypatch.setattr(service, "LONGEST_LOG", 2000)
    log = service.Log(tmp_path / "service.log")
    for _ in range(300):
        print("a line of the page's own", file=log)
    log.to.close()
    held = list(tmp_path.iterdir())
    assert len(held) == 2 and sum(p.stat().st_size for p in held) <= 4000


def test_what_is_installed_is_read_back(tmp_path):
    service.save(tmp_path, {"port": 1})
    assert service.load(tmp_path) == {"port": 1}
    (tmp_path / "service.json").write_text("{", encoding="utf-8")
    assert service.load(tmp_path) is None
    assert json.loads(json.dumps(service.load(tmp_path / "none"))) is None


# --- the mark


def test_the_mark_is_a_picture_at_every_size_an_icon_holds():
    """Mutation: an offset that ignores the pictures before it."""
    held = icon.ico((16, 32))
    assert struct.unpack("<HHH", held[:6]) == (0, 1, 2)
    for n, size in enumerate((16, 32)):
        length, at = struct.unpack("<II", held[6 + 16 * n + 8:6 + 16 * n + 16])
        assert held[at:at + length] == icon.png(size)
        assert struct.unpack(">II", icon.png(size)[16:24]) == (size, size)
