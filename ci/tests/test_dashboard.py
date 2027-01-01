"""`qm dashboard` says started only of a server that answers, stops only what it
started, and leaves no run-file behind the process it ended.

Each test runs a real child, a few lines of Python that exits, binds a port or
sleeps, in place of a surface's server: `RUNNER` is emptied so the command is
the child itself rather than `uv run` in a sibling repository. Every port is a
free one, and every file the dashboard writes goes under the test's own
directory.
"""

from __future__ import annotations

import dataclasses
import json
import socket
import subprocess
import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import dashboard  # noqa: E402
import instances  # noqa: E402

EXITS = "import sys; print('no such option: --demo'); sys.exit(2)"
SLEEPS = "import time; time.sleep(60)"
# Binds the port it is given and declares itself in the run directory it is
# given, as qmcp does, then sleeps until it is ended outright.
SERVES = ("import json, os, pathlib, socket, sys, time\n"
          "s = socket.socket(); s.bind(('127.0.0.1', int(sys.argv[1]))); s.listen()\n"
          "d = pathlib.Path(sys.argv[2]); d.mkdir(parents=True, exist_ok=True)\n"
          "(d / f'qmcp-{os.getpid()}.json').write_text(json.dumps("
          "{'pid': os.getpid(), 'port': int(sys.argv[1])}))\n"
          "time.sleep(60)\n")


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture
def machine(tmp_path, monkeypatch):
    """The dashboard's state, its logs and both run directories, all under
    tmp_path, and surfaces that run a child directly."""
    monkeypatch.setattr(dashboard, "STATE", tmp_path / "dashboard.json")
    monkeypatch.setattr(dashboard, "RUNNER", ())
    monkeypatch.setenv("QM_RUN_DIR", str(tmp_path / "run"))
    monkeypatch.setenv("QMCP_RUN_DIR", str(tmp_path / "qmcp-run"))
    monkeypatch.setenv("QM_REGISTERED", str(tmp_path / "registered.json"))
    children: list[int] = []
    yield tmp_path, children
    for pid in children:
        if instances.alive(pid):
            instances.stop_tree(pid)


def surface(port: int, *command: str, declares_itself: bool = False,
            health: str = "/health") -> dashboard.Surface:
    return dashboard.Surface(name="probe", repo="probe", role="a test's child", port=port,
                             constant="", command=(sys.executable, "-c", *command),
                             detachable=True, declares_itself=declares_itself,
                             health=health)


def run_files(tmp_path: Path) -> list[Path]:
    return sorted([*tmp_path.glob("run/*.json"), *tmp_path.glob("qmcp-run/*.json")])


def test_a_server_that_exits_before_its_port_answers_is_not_called_started(machine):
    """What happened on 2026-10-29: apothecary's `serve` had no `--demo`, the
    command exited, and the dashboard had printed its pid. Mutation: return
    success straight after `Popen`, without waiting, and this fails."""
    tmp_path, _ = machine
    ok, detail = dashboard.start(surface(free_port(), EXITS), tmp_path, wait=20)
    assert ok is False
    assert "exited with status 2" in detail and "no such option: --demo" in detail
    assert dashboard.running() == {}
    assert run_files(tmp_path) == []


def test_a_server_whose_port_never_answers_is_reported_and_kept_stoppable(machine):
    tmp_path, children = machine
    ok, detail = dashboard.start(surface(free_port(), SLEEPS), tmp_path, wait=1)
    children.append(dashboard.running()["probe"]["pid"])
    assert ok is False
    assert "did not answer within 1s" in detail and "--stop probe" in detail
    assert dashboard.stop("probe")[0] is True


def test_a_started_server_is_declared_with_its_own_health_path(machine):
    """`qm instances` asks only the declared path, and joe answers on
    `/api/health`. Mutation: drop `health` from the declaration in `start`, and
    the run-file names `/health`, where joe answers nothing."""
    tmp_path, children = machine
    dashboard.start(surface(free_port(), SLEEPS, health="/api/health"), tmp_path, wait=0.5)
    children.append(dashboard.running()["probe"]["pid"])
    [declared] = run_files(tmp_path)
    assert json.loads(declared.read_text(encoding="utf-8"))["health"] == "/api/health"
    assert dashboard.stop("probe")[0] is True


def test_stop_withdraws_the_run_file_the_server_could_not(machine):
    """A stop ends the tree outright, so the server's own cleanup never runs and
    its run-file outlives it. Mutation: drop the sweep of the freed port from
    `forget`, and the server's own run-file is left."""
    tmp_path, children = machine
    port = free_port()
    ok, detail = dashboard.start(
        surface(port, SERVES, str(port), str(tmp_path / "qmcp-run"), declares_itself=True),
        tmp_path, wait=20)
    children.append(dashboard.running()["probe"]["pid"])
    assert ok is True, detail
    assert len(run_files(tmp_path)) == 1

    ok, detail = dashboard.stop("probe")
    assert ok is True, detail
    assert "1 run-file(s) withdrawn" in detail
    assert run_files(tmp_path) == []
    assert not dashboard.listening(port)


def test_a_pid_that_is_now_another_process_is_never_stopped(machine):
    """A pid recorded before a restart can be handed to a stranger. Mutation:
    drop the start-time comparison, and the stranger is ended."""
    tmp_path, children = machine
    stranger = subprocess.Popen([sys.executable, "-c", SLEEPS])
    children.append(stranger.pid)
    dashboard._remember("probe", {"pid": stranger.pid, "port": free_port(),
                                  "created": (instances.created(stranger.pid) or 0) + 1})
    ok, detail = dashboard.stop("probe")
    assert ok is False and "another process" in detail
    assert instances.alive(stranger.pid)
    assert dashboard.running() == {}


def test_a_server_already_gone_is_forgotten_with_its_run_files(machine):
    tmp_path, _ = machine
    gone = subprocess.Popen([sys.executable, "-c", "pass"])
    gone.wait()
    port = free_port()
    instances.declare("probe", gone.pid, port, ["x"], directory=tmp_path / "run")
    dashboard._remember("probe", {"pid": gone.pid, "port": port})
    ok, detail = dashboard.stop("probe")
    assert ok is True and "already exited" in detail and "1 run-file(s)" in detail
    assert run_files(tmp_path) == [] and dashboard.running() == {}


def test_start_registered_starts_the_registered_surfaces_and_no_others(machine, monkeypatch):
    """Mutation: start every surface, registered or not, and this fails."""
    tmp_path, _ = machine
    (tmp_path / "registered.json").write_text(json.dumps(
        {"name": "local", "families": [], "repos": ["qmcp", "apothecary", "vox"],
         "registered_at": "2026-10-30T00:00:00Z"}), encoding="utf-8")
    started = []
    monkeypatch.setattr(dashboard, "repo_of", lambda s: tmp_path)
    monkeypatch.setattr(dashboard, "listening", lambda port: port == 3141)
    monkeypatch.setattr(dashboard, "start",
                        lambda s, repo, wait: (started.append(s.name), (True, "up"))[1])
    assert dashboard.start_registered() == 0
    assert started == ["parts"], "the harness was already up; only apothecary's surface was not"


def test_start_registered_names_who_starts_a_stack_and_starts_none_of_it(machine, monkeypatch,
                                                                        capsys):
    """alfred's editor is a container stack its owner session starts for every
    other. Mutation: let an owner-started surface fall through to the terminal
    line, or to `start`, and this fails."""
    tmp_path, _ = machine
    (tmp_path / "registered.json").write_text(json.dumps(
        {"name": "local", "families": [], "repos": ["alfred"],
         "registered_at": "2026-10-30T00:00:00Z"}), encoding="utf-8")
    started = []
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "family.py").write_text("", encoding="utf-8")
    monkeypatch.setattr(dashboard, "repo_of", lambda s: tmp_path)
    monkeypatch.setattr(dashboard, "listening", lambda port: False)
    monkeypatch.setattr(dashboard, "docker_answers", lambda: True)
    monkeypatch.setattr(dashboard, "start",
                        lambda s, repo, wait: (started.append(s.name), (True, "up"))[1])
    assert dashboard.start_registered() == 0
    out = capsys.readouterr().out
    assert started == []
    assert "editor: cd alfred && ./al family up" in out
    assert f"({dashboard.BY_NAME['editor'].note})" in out
    assert "draws in a terminal" not in out and "uv run" not in out


def test_every_stack_that_needs_docker_names_its_run_without_it():
    """Docker absent, every application still runs. Mutation: drop the
    editor's `without_docker`, or add a stack with none, and this fails."""
    stacks = [s for s in dashboard.SURFACES if s.owner_starts]
    assert stacks
    for surface in stacks:
        assert surface.without_docker and surface.without_docker_needs, surface.name
    for surface in dashboard.SURFACES:
        assert "docker" not in " ".join((*surface.command, *surface.without_docker))


def test_without_docker_the_local_run_is_the_one_named(tmp_path, monkeypatch):
    """Mutation: give the containers' command whatever Docker says, and a
    machine with none is told to run what cannot start."""
    editor = dashboard.BY_NAME["editor"]
    (tmp_path / "scripts").mkdir()
    for name in ("host.py", "family.py"):
        (tmp_path / "scripts" / name).write_text("", encoding="utf-8")
    monkeypatch.setattr(dashboard, "docker_answers", lambda: False)
    command, note = dashboard.bring_up(editor, tmp_path)
    assert command == "./al host up" and "MongoDB" in note
    monkeypatch.setattr(dashboard, "docker_answers", lambda: True)
    assert dashboard.bring_up(editor, tmp_path) == ("./al family up", editor.note)


def stack(tmp_path, monkeypatch, command, docker=False, needs=0):
    """A stack whose own command is a shell script, on a port nobody holds."""
    (tmp_path / "host.py").write_text("", encoding="utf-8")
    (tmp_path / "up.sh").write_text(command, encoding="utf-8", newline="\n")
    (tmp_path / "down.sh").write_text("echo down > stopped", encoding="utf-8", newline="\n")
    monkeypatch.setattr(dashboard, "docker_answers", lambda: docker)
    monkeypatch.setattr(dashboard, "repo_of", lambda s: None)
    monkeypatch.setattr(dashboard, "STATE", tmp_path / "state" / "dashboard.json")
    monkeypatch.delenv("ALFRED_HOST_DB", raising=False)
    return dataclasses.replace(
        dashboard.BY_NAME["editor"], port=free_port(), command=("up.sh", "contained"),
        command_file="up.sh", without_docker=("up.sh",), without_docker_file="host.py", without_docker_port=needs,
        stops=(("down.sh",), ("down.sh",)))


def test_a_stack_is_started_by_its_own_command_and_stopped_by_it(tmp_path, monkeypatch, capsys):
    """Mutation: run the containers' command where Docker is down, or keep no
    record, and the page offers no Stop. Ask the record for a pid, and the
    report of a stack that is up ends in an error."""
    one = stack(tmp_path, monkeypatch, 'echo "ran $1" > said')
    up = iter([False, True, True])                   # its port, before and after
    monkeypatch.setattr(dashboard, "listening", lambda port: next(up, False))
    ok, detail = dashboard.start(one, tmp_path)
    assert ok is True and "without Docker" in detail
    assert (tmp_path / "said").read_text().strip() == "ran"
    assert dashboard.running()["editor"]["stop"] == ["down.sh"]
    with monkeypatch.context() as while_up:
        while_up.setattr(dashboard, "listening", lambda port: True)
        while_up.setattr(dashboard, "repo_of", lambda s: tmp_path)
        assert dashboard.report() == 0 and "(started here)" in capsys.readouterr().out
    assert dashboard.stop("editor") == (True, "stopped")
    assert (tmp_path / "stopped").is_file() and dashboard.running() == {}


def test_a_stack_that_is_up_is_shared_and_never_started_twice(tmp_path, monkeypatch):
    """Mutation: drop the question, and a second one collides with the first."""
    one = stack(tmp_path, monkeypatch, "echo ran > said")
    monkeypatch.setattr(dashboard, "listening", lambda port: True)
    ok, detail = dashboard.start(one, tmp_path)
    assert ok is False and "already up" in detail and not (tmp_path / "said").exists()


def test_a_stack_says_what_it_lacks_before_it_starts_anything(tmp_path, monkeypatch):
    """Mutation: start first, and joe is left running beside nothing."""
    one = stack(tmp_path, monkeypatch, "echo ran > said", needs=free_port())
    ok, detail = dashboard.start(one, tmp_path)
    assert ok is False and "Docker is not running" in detail and "MongoDB" in detail
    assert not (tmp_path / "said").exists()


def test_containers_are_brought_up_in_the_checkout_that_has_the_command(tmp_path, monkeypatch):
    """The clone is on an old branch and a worktree is not. Mutation: run it in
    the clone whatever is there, and its command is unknown."""
    clone, tree = tmp_path / "clone", tmp_path / "tree"
    (clone / ".git" / "worktrees" / "tree").mkdir(parents=True)
    tree.mkdir()
    (clone / ".git" / "worktrees" / "tree" / "gitdir").write_text(f"{tree / '.git'}\n", encoding="utf-8")
    one = stack(tree, monkeypatch, 'echo "ran $1" > said', docker=True)
    assert dashboard.by_hand(one, clone)[0].endswith("tree && up.sh contained")
    up = iter([False, True, True])                   # its port, before and after
    monkeypatch.setattr(dashboard, "listening", lambda port: next(up, False))
    assert dashboard.start(one, clone)[0] is True
    assert (tree / "said").read_text().strip() == "ran contained" and not (clone / "said").exists()
    assert dashboard.running()["editor"]["repo"] == str(tree)


def test_a_command_no_checkout_has_is_said_and_never_run(tmp_path, monkeypatch):
    """Mutation: fall back to the clone, and a person reads its usage."""
    one = dataclasses.replace(stack(tmp_path, monkeypatch, "echo ran > said", docker=True),
                              command_file="scripts/family.py")
    command, note = dashboard.bring_up(one, tmp_path)
    assert command == "" and "has `up.sh contained`" in note and "scripts/family.py" in note
    assert dashboard.start(one, tmp_path) == (False, note) and not (tmp_path / "said").exists()
    assert "&&" not in dashboard.by_hand(one, tmp_path)[0]


def test_what_went_wrong_is_shown_from_above_a_long_usage(tmp_path):
    """Mutation: show the last lines alone, and they are a list of commands."""
    log = tmp_path / "log"
    usage = [f"command {n}" for n in range(9)]
    log.write_text("\n".join(["hello", "Unknown command: family", "Error when running family up", *usage]))
    said = dashboard.tail(log, 0)
    assert "Unknown command: family" in said and "command 8" in said and "hello" not in said
    log.write_text("\n".join([*usage, "Error: no disk"]))
    assert dashboard.tail(log, 0).count("\n") == 5 and "..." not in dashboard.tail(log, 0)


def test_a_stack_that_fails_says_what_it_printed(tmp_path, monkeypatch):
    one = stack(tmp_path, monkeypatch, "echo no node here; exit 1")
    ok, detail = dashboard.start(one, tmp_path)
    assert ok is False and "no node here" in detail and dashboard.running() == {}


def test_the_local_run_is_found_in_a_worktree_that_has_it(tmp_path):
    """Mutation: look in the clone alone, and a branch checked out beside it is
    not found."""
    clone, tree = tmp_path / "clone", tmp_path / "tree"
    (clone / ".git" / "worktrees" / "tree").mkdir(parents=True)
    tree.mkdir()
    (clone / ".git" / "worktrees" / "tree" / "gitdir").write_text(f"{tree / '.git'}\n", encoding="utf-8")
    assert dashboard.checkout_with(clone, "host.py") is None
    (tree / "host.py").write_text("", encoding="utf-8")
    assert dashboard.checkout_with(clone, "host.py") == tree


def test_what_an_application_needs_is_installed_when_its_locks_move(tmp_path, monkeypatch):
    """Mutation: ask only whether an environment exists, and one behind its
    lock file fails to start with no way out."""
    monkeypatch.setattr(dashboard, "STATE", tmp_path / "state" / "dashboard.json")
    ran = "open('ran', 'a').write('x')"
    one = dataclasses.replace(dashboard.BY_NAME["parts"], installs=((".", (sys.executable, "-c", ran)),))
    assert dashboard.needs_install(one, tmp_path)
    (tmp_path / ".venv").mkdir()
    (tmp_path / "uv.lock").write_text("one", encoding="utf-8")
    assert dashboard.needs_install(one, tmp_path)
    assert dashboard.install(one, tmp_path)[0] is True and (tmp_path / "ran").read_text() == "x"
    assert not dashboard.needs_install(one, tmp_path)
    (tmp_path / "uv.lock").write_text("two", encoding="utf-8")
    assert dashboard.needs_install(one, tmp_path)
    broken = dataclasses.replace(one, installs=((".", (sys.executable, "-c", "raise SystemExit('no disk')")),))
    ok, detail = dashboard.install(broken, tmp_path)
    assert ok is False and "no disk" in detail and dashboard.needs_install(one, tmp_path)


def test_an_old_checkout_is_told_to_update(machine):
    """Mutation: show only what it printed, and a person has to know what an
    unknown option means."""
    tmp_path, _ = machine
    ok, detail = dashboard.start(
        surface(free_port(), "raise SystemExit('Error: No such option: --demo')"), tmp_path, wait=20)
    assert ok is False and "too old" in detail and "Update it" in detail


def test_joe_without_its_page_is_named_before_a_second_is_started(tmp_path, monkeypatch):
    """alfred starts joe's API alone. Mutation: ask of the page's port alone,
    and the second API cannot bind."""
    monkeypatch.setattr(dashboard, "listening", lambda port: port == dashboard.JOE_API)
    ok, detail = dashboard.start(dashboard.BY_NAME["speech"], tmp_path)
    assert ok is False and str(dashboard.JOE_API) in detail and "without its page" in detail


def test_a_checkout_without_the_local_run_is_told_so(tmp_path, monkeypatch):
    """Mutation: skip the file check, and an older checkout is told to run a
    command it does not have."""
    monkeypatch.setattr(dashboard, "docker_answers", lambda: False)
    command, note = dashboard.bring_up(dashboard.BY_NAME["editor"], tmp_path)
    assert command == "./al family up"
    assert "has no `./al host up`" in note and "Start Docker" in note


@pytest.mark.parametrize("outcome, up", [
    (subprocess.CompletedProcess([], 0, "27.3.1\n", ""), True),
    (subprocess.CompletedProcess([], 1, "", "cannot connect"), False),
    (subprocess.TimeoutExpired("docker", 5), False),
    (FileNotFoundError("docker"), False)])
def test_docker_answers_only_where_its_engine_does(monkeypatch, outcome, up):
    """Mutation: ask only whether the command exists, and a stopped engine
    reads as one that answers. The second ask is served from the first."""
    asked = []

    def run(*args, **kwargs):
        asked.append(args)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome
    monkeypatch.setattr(dashboard, "_DOCKER", {})
    monkeypatch.setattr(dashboard.subprocess, "run", run)
    assert dashboard.docker_answers() is up and dashboard.docker_answers() is up
    assert len(asked) == 1


def test_start_registered_refuses_when_nothing_is_registered(machine, capsys):
    assert dashboard.start_registered() == 1
    assert "nothing is registered" in capsys.readouterr().out


# Writes the directory it runs in beside the port it then binds.
SERVES_AND_SAYS_WHERE = ("import os, pathlib, socket, sys, time\n"
                         "pathlib.Path(sys.argv[2]).write_text(os.getcwd())\n"
                         "s = socket.socket(); s.bind(('127.0.0.1', int(sys.argv[1]))); s.listen()\n"
                         "time.sleep(60)\n")


def project(where: Path) -> Path:
    where.mkdir(parents=True, exist_ok=True)
    (where / "pyproject.toml").write_text("[project]\nname = 'probe'\n", encoding="utf-8")
    return where


def one_surface(monkeypatch, probe: dashboard.Surface, beside: Path) -> None:
    monkeypatch.setattr(dashboard, "SURFACES", (probe,))
    monkeypatch.setattr(dashboard, "BY_NAME", {probe.name: probe})
    monkeypatch.setattr(dashboard, "repo_of", lambda s: beside)


def test_a_surface_is_started_from_the_checkout_named_for_it(machine, monkeypatch, capsys):
    """Mutation: take the clone beside this one whatever `--from` says, in
    `main`, and the child runs there. Mutation: drop the checkout from the
    report's line, and nothing says which tree is being served."""
    tmp_path, children = machine
    beside, worktree = project(tmp_path / "beside"), project(tmp_path / "worktree")
    port, said = free_port(), tmp_path / "cwd.txt"
    one_surface(monkeypatch, surface(port, SERVES_AND_SAYS_WHERE, str(port), str(said)), beside)
    assert dashboard.main(["--start", "probe", "--from", f"probe={worktree}", "--wait", "20"]) == 0
    record = dashboard.running()["probe"]
    children.append(record["pid"])
    assert Path(said.read_text()).resolve() == worktree.resolve()
    assert Path(record["repo"]).resolve() == worktree.resolve()
    line = next(row for row in capsys.readouterr().out.splitlines() if row.startswith("probe "))
    assert f"started here, pid {record['pid']}, from " in line and "worktree" in line


def test_a_surface_started_from_the_clone_beside_this_one_names_no_checkout(machine, monkeypatch,
                                                                            capsys):
    """Mutation: name the checkout on every started surface, and the ordinary
    start carries a path nobody asked about."""
    tmp_path, children = machine
    beside = project(tmp_path / "beside")
    port, said = free_port(), tmp_path / "cwd.txt"
    one_surface(monkeypatch, surface(port, SERVES_AND_SAYS_WHERE, str(port), str(said)), beside)
    assert dashboard.main(["--start", "probe", "--wait", "20"]) == 0
    pid = dashboard.running()["probe"]["pid"]
    children.append(pid)
    line = next(row for row in capsys.readouterr().out.splitlines() if row.startswith("probe "))
    assert line.rstrip().endswith(f"(started here, pid {pid})")


def test_start_registered_takes_the_named_checkout(machine, monkeypatch):
    """Mutation: leave `sources` out of `start_registered`, and the registered
    surface starts from the clone beside this one."""
    tmp_path, _ = machine
    (tmp_path / "registered.json").write_text(json.dumps(
        {"name": "local", "families": [], "repos": ["apothecary"],
         "registered_at": "2026-10-30T00:00:00Z"}), encoding="utf-8")
    started = []
    monkeypatch.setattr(dashboard, "repo_of", lambda s: tmp_path)
    monkeypatch.setattr(dashboard, "listening", lambda port: False)
    monkeypatch.setattr(dashboard, "start",
                        lambda s, repo, wait: (started.append((s.name, repo)), (True, "up"))[1])
    worktree = project(tmp_path / "worktree")
    assert dashboard.start_registered(sources={"parts": worktree}) == 0
    assert started == [("parts", worktree)]


def test_a_from_that_names_no_surface_or_no_project_is_refused(machine):
    """Mutation: drop the `pyproject.toml` test from `checkouts`, and a
    mistyped path is a directory the command is run in. Mutation: drop the
    name test, and a mistyped surface is silently never started."""
    tmp_path, _ = machine
    with pytest.raises(ValueError, match="is not a surface"):
        dashboard.checkouts([f"nosuch={project(tmp_path / 'p')}"])
    (tmp_path / "empty").mkdir()
    with pytest.raises(ValueError, match="holds no pyproject.toml"):
        dashboard.checkouts([f"web={tmp_path / 'empty'}"])
    with pytest.raises(ValueError, match="holds no pyproject.toml"):
        dashboard.checkouts(["web"])
    with pytest.raises(SystemExit):
        dashboard.main(["--start", "web", "--from", f"web={tmp_path / 'empty'}"])


def test_the_report_says_started_here_only_of_the_process_it_started(machine, monkeypatch,
                                                                     capsys):
    """A record outlives a process ended outside `--stop`, and another process
    may take its port. Mutation: say `started here` of any recorded name, in
    `report` or in `--json`, and a stranger on the port is called this
    command's."""
    tmp_path, _ = machine
    gone = subprocess.Popen([sys.executable, "-c", "pass"])
    gone.wait()
    port = free_port()
    one_surface(monkeypatch, surface(port, SLEEPS), project(tmp_path / "beside"))
    (tmp_path / "dashboard.json").write_text(json.dumps(
        {"probe": {"pid": gone.pid, "port": port, "repo": str(tmp_path / "beside"),
                   "created": 1}}), encoding="utf-8")
    with socket.socket() as stranger:
        stranger.bind(("127.0.0.1", port))
        stranger.listen()
        assert dashboard.report() == 0
        line = next(row for row in capsys.readouterr().out.splitlines()
                    if row.startswith("probe "))
        assert "something is listening" in line and "started here" not in line
        assert dashboard.main(["--json"]) == 0
        answer = json.loads(capsys.readouterr().out)["probe"]
        assert answer["listening"] is True
        assert answer["started_here"] is False and answer["started_from"] is None


def test_a_fresh_clone_is_refused_with_what_to_run_in_it(machine, monkeypatch):
    """A clone nobody has synced has no environment for `uv run --no-sync` to
    run in. Mutation: drop the check from `start`, and the server is launched
    into nothing and reported only by its log."""
    tmp_path, _ = machine
    monkeypatch.setattr(dashboard, "RUNNER", ("uv", "run", "--no-sync"))
    ok, detail = dashboard.start(surface(free_port(), EXITS), tmp_path, wait=5)
    assert ok is False
    assert "has no environment yet" in detail and "`uv sync`" in detail
    assert dashboard.running() == {} and run_files(tmp_path) == []


def test_the_report_says_where_to_look_and_what_a_fresh_clone_runs_first(machine, monkeypatch,
                                                                        capsys):
    """A person who opens an application cold is not told where its answer is,
    and one with a fresh clone is not told to sync it. Mutation: drop either
    line from `report`, or probe the terminal front end's port as if it were
    the front end, and this fails."""
    tmp_path, _ = machine
    monkeypatch.setattr(dashboard, "repo_of", lambda s: tmp_path)
    monkeypatch.setattr(dashboard, "listening", lambda port: port == 1414)
    assert dashboard.report() == 0
    out = capsys.readouterr().out
    assert f"({dashboard.BY_NAME['prose'].look})" in out
    assert "first, once, in qmcp: uv sync" in out
    assert "first, once, in codecartographer: uv sync, then in web/" in out
    terminal = next(line for line in out.splitlines() if line.startswith("terminal "))
    assert "a terminal application" in terminal and "nothing listening" not in terminal


def test_a_family_s_show_is_reported_with_every_page_of_it_and_the_command_that_starts_it(
        machine, monkeypatch, capsys):
    """A show that is down says the one command that brings it up, and a show
    that is up says which of its pages does not answer. Mutation: drop
    `report_shows` from `report`, or the stand from Loopback's pages, and this
    fails."""
    tmp_path, _ = machine
    (tmp_path / "hearth").mkdir()
    (tmp_path / "hearth" / "pyproject.toml").write_text("", encoding="utf-8")
    monkeypatch.setattr(dashboard, "SIBLINGS", tmp_path)
    monkeypatch.setattr(dashboard, "repo_of", lambda s: tmp_path)

    monkeypatch.setattr(dashboard, "listening", lambda port: False)
    assert dashboard.report() == 0
    down = capsys.readouterr().out
    assert "THE PERFORMING FAMILY'S SHOW: Loopback" in down
    assert "cd hearth && uv run python demo/loopback.py --dev DEV" in down
    assert "http://127.0.0.1:18700/programmer" in down
    assert "http://127.0.0.1:18730/joe/stand/" in down
    assert "[not answering]" not in down

    monkeypatch.setattr(dashboard, "listening", lambda port: port in (18700, 18730))
    assert dashboard.report() == 0
    up = capsys.readouterr().out.split("THE PERFORMING FAMILY'S SHOW")[1]
    assert "up: its hub answers on 18700" in up and "cd hearth" not in up
    stand, clock = (up.split(f"http://127.0.0.1:{place}")[1].splitlines()[1]
                    for place in ("18730/joe/stand/", "18710/"))
    assert "[not answering]" not in stand and "[not answering]" in clock


def test_a_show_s_ports_are_its_own_and_no_surface_s():
    """A show keeps its repository's ports, and a surface keeps a constant's:
    neither table may take a port of the other's."""
    surfaces = {s.port for s in dashboard.SURFACES}
    for show in dashboard.SHOWS:
        ports = {show.port, *(int(place.split("/")[0]) for place in show.pages)}
        assert not ports & surfaces, f"{show.name} shares a port with a surface"
        assert f"{show.port}/" in "".join(show.pages), f"{show.name} lists no page of its hub"
