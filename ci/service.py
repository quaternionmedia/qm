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
user unit on Linux, or cron where there is none. It comes back when it ends.
`ci/keepers.py` holds all that differs between them.

It runs from a copy of this corpus in `~/.qm/service`, at one commit, so no
session's branch reaches it and only `update` moves it. The page still shows
and drives the clones a person works in: the copy is told where they are by
`QM_CLONE`. The one server it starts is the page; every other waits for a press.

The shortcut opens the page in a window of its own, in one of `ci/app.py`'s
browsers: ungoogled-chromium where it is here, because it is the one that gives
a page a plain window. The others fill the screen. `install --no-window` keeps
the page up on a machine that has no browser, or no screen.

What this cannot do: keep that browser up to date, or tell a page that is hung
from one that is starting.
"""

from __future__ import annotations

import argparse
import functools
import io
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path

CI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CI_DIR))

from keepers import (  # noqa: E402
    KINDS, NAME, Failed, answers, installed, load, run, save, system, the_app)

HOME = Path.home() / ".qm" / "service"
DEFAULT_REF = "origin/main"
PREFERRED = "ungoogled-chromium"
NO_WINDOW = "no window of its own"
WAIT = 45.0             # for the page to answer, or to be gone
LONGEST_LOG = 512 * 1024
HELD = ("/*", "!/docs/*", "/docs/assets/", "!/docs/assets/*", "/docs/assets/fonts/")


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
    """The copy at this commit, with an environment of its own. It holds that
    commit alone and no documentation but the fonts, because the page reads
    neither: that is most of what a whole clone weighs."""
    copy = home / "corpus"
    if not (copy / ".git").exists():
        copy.mkdir(parents=True, exist_ok=True)
        run(["git", "init", "--quiet", str(copy)])
        run(["git", "-C", str(copy), "sparse-checkout", "set", "--no-cone", *HELD])
    # By address, because git takes a bare path as leave to ignore the depth.
    run(["git", "-C", str(copy), "fetch", "--quiet", "--no-tags", "--depth", "1",
         clone.as_uri(), commit])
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
    if state["browser"] and keeper.runs_the_window and app.in_use(app.HOME / "profiles" / state["browser"]):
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
    _, said = app.instances.fetch(f"http://{app.HOST}:{port}/health")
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
    browser = None
    if not args.no_window:
        look = functools.partial(keeper.find, app)
        asked = args.browser or (PREFERRED if look(app.BY_NAME[PREFERRED]) else None)
        chosen = app.choose(asked, None, look)
        if isinstance(chosen, str):
            raise Failed(f"{chosen}\nThen run this again. To carry on now with no window of its own:\n"
                         f"  uv run qm service install --no-window\n"
                         f"It keeps the page at http://{app.HOST}:{args.port}/, to open in any browser.")
        browser = chosen[0].name
    if taken := keeper.foreign():
        raise Failed(f"{taken} is there already and is not this command's, so it was left alone")
    if keeper.held(app, args.port):
        raise Failed(f"something already answers on {args.port}; `qm instances --port "
                     f"{args.port}` says what. Stop it, or name another with --port")
    print(f"The page        http://{app.HOST}:{args.port}/, this machine only\n"
          f"Kept up by      {keeper.keeper}, {keeper.since}\n"
          f"Runs            {args.ref} at {commit[:7]}\n"
          f"Shows           the clones beside {clone}\n"
          f"Opens in        {browser or NO_WINDOW}\n"
          f"Writes          {home}")
    print(f"                {keeper.writes()}")
    if browser:
        print(f"                {keeper.path(keeper.shortcut)}, {keeper.menu_is}")
    if args.dry_run:
        print("Nothing was written.")
        return 0
    state = {"schema": 1, "clone": str(clone), "ref": args.ref, "commit": commit,
             "port": args.port, "browser": browser,
             "tools": sorted({str(Path(p).parent) for p in tools.values() if p}),
             "keeper": keeper.kind}
    save(home, state)           # first, so `uninstall` can take back an install that failed
    try:
        place(home, clone, commit, tools["uv"])
        keeper.register()
        if browser:
            keeper.link()
        keeper.start()
    except Failed as error:
        raise Failed(f"{error}\nIt is half installed; `qm service uninstall` takes it away") from None
    if not await_page(app, args.port, True):
        raise Failed(f"it is installed and the page has not answered; read {home / 'service.log'}")
    if why := keeper.unreached(args.port):
        raise Failed(why)
    print("The page is up." + (f" {keeper.shortcut.stem} opens it, from the system's own search."
                               if browser else ""))
    return 0


def status(args, home: Path, keeper) -> int:
    state = installed(home)
    app = the_app(state)
    row = declared(app, state["port"])
    kept = keeper.registered()
    said = {"yes": keeper.since, "stopped": "stopped until `qm service start`",
            "no": "not registered; uninstall and install again"}[kept]
    try:
        newest = commit_of(Path(state["clone"]), state["ref"])
        behind = "" if newest == state["commit"] else f"; {state['ref']} is now at {newest[:7]}"
    except Failed as error:
        behind = f"; {error}"
    browser = keeper.find(app, app.BY_NAME[state["browser"]]) if state["browser"] else None
    window = (NO_WINDOW if not state["browser"] else
              f"{state['browser']} {version(keeper, browser) if browser else 'which is not here'}")
    url = f"http://{app.HOST}:{state['port']}/"
    print(f"The page        {url} {'up, pid ' + str(row['pid']) if row else 'not answering'}")
    if row and row.get("session") != "service":
        print("                started by hand, so the service stands aside until it ends")
    print(f"Kept up by      {keeper.keeper}, {said}\n"
          f"Runs            {state['ref']} at {state['commit'][:7]}{behind}\n"
          f"Shows           the clones beside {state['clone']}\n"
          f"Shortcut        {keeper.shortcut if keeper.shortcut.exists() else 'gone' if state['browser'] else 'none'}\n"
          f"Opens in        {window}\n"
          f"Log             {home / 'service.log'}")
    return 0 if row and kept == "yes" else 1


def version(keeper, program: Path) -> str:
    """The browser's own version: one kept by hand has no updater to ask."""
    try:
        return keeper.version(program)
    except Failed:
        return "(version unknown)"


def start(args, home: Path, keeper) -> int:
    state = installed(home)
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
        if not keeper.ends_the_page and app.instances.alive(row["pid"]):
            os.kill(row["pid"], signal.SIGTERM)
        if not await_page(app, state["port"], False):
            raise Failed(f"pid {row['pid']} still answers on {state['port']}")
        # Ended outright on Windows, it could not take its own away.
        app.instances.withdraw("qm", row["pid"])


def stop(args, home: Path, keeper) -> int:
    state = installed(home)
    halt(the_app(state), state, keeper)
    print("Stopped, and it stays so until `qm service start`.")
    return 0


def update(args, home: Path, keeper) -> int:
    state = installed(home)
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
        if state["browser"]:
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
    state = installed(home)
    if home in Path(sys.executable).parents:
        raise Failed("run this from a clone; the service cannot take away the copy it runs from")
    app = the_app(state)
    no_window(app, state, keeper)
    if keeper.registered() != "no":
        halt(app, state, keeper)
    if not keeper.foreign():
        keeper.remove()
    discard(home)
    print("Gone: what kept it up, its shortcut, the copy and its log. Browsers and "
          "their profiles are left, in ~/.qm/browsers.")
    return 0


class Log(io.TextIOBase):
    """What the page prints, in a file that never outgrows `LONGEST_LOG` twice."""

    def __init__(self, path: Path) -> None:
        import logging.handlers     # the shortcut keeps no log, and need not wait for it
        self.record = lambda line: logging.LogRecord("qm", 20, "", 0, line, None, None)
        self.to = logging.handlers.RotatingFileHandler(
            path, maxBytes=LONGEST_LOG, backupCount=1, encoding="utf-8", delay=True)
        self.to.setFormatter(logging.Formatter("%(asctime)s %(message)s"))

    def write(self, text: str) -> int:
        for line in text.splitlines():
            if line.strip():
                self.to.emit(self.record(line))
        return len(text)


def serve(args, home: Path, keeper) -> int:
    """The page itself, as the operating system runs it."""
    sys.stdout = sys.stderr = Log(home / "service.log")
    state = installed(home)
    app = the_app(state)
    port = state["port"]
    if app.serving(port):
        return 0                    # one started by hand; asked again shortly
    try:
        import splash
        server, mine = splash.start(port, session="service")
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


def open_it(args, home: Path, keeper) -> int:
    try:
        state = installed(home)
        app = the_app(state)
        if not state["browser"]:
            raise Failed(f"it was installed with no window; the page is at "
                         f"http://{app.HOST}:{state['port']}/")
        if not app.serving(state["port"]):
            keeper.start()
            await_page(app, state["port"], True)
        if keeper.open():
            return 0
        chosen = app.choose(state["browser"], None)
        if isinstance(chosen, str):
            chosen = app.choose(None, None)
        if isinstance(chosen, str):
            raise Failed(chosen)
        browser, program = chosen
        profile = app.HOME / "profiles" / browser.name
        if pid := app.in_use(profile):
            if keeper.bring_forward(pid):
                return 0
            if browser.engine == app.BLINK:         # it opens a window beside the first
                subprocess.Popen(app.command(browser, program, profile, f"http://{app.HOST}:"
                                             f"{state['port']}/", windowed=True))
                return 0
            raise Failed(f"{NAME} is already open, in {browser.name}")
        # Where the service still does not answer, the window serves the page itself.
        code = app.open_app(browser, program, state["port"], windowed=True)
        if code == 1:
            raise Failed(f"The page could not be opened. `qm service status` says how it is, "
                         f"and {home / 'service.log'} holds its log.")
        return 0
    except Failed as error:
        print(f"service: {error}", file=sys.stderr)
        keeper.tell(str(error))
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
    add.add_argument("--no-window", action="store_true",
                     help="keep the page up and add no shortcut, where there is no browser")
    add.add_argument("--port", type=int, default=2236, help="the page's port (default 2236)")
    add.add_argument("--keeper", choices=tuple(KINDS),
                     help="what keeps the page up, where a system has more than one: on Linux "
                          "systemd (the default where a person has one) or cron, and in WSL also "
                          "windows (the default there), which starts the distribution and holds it")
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
