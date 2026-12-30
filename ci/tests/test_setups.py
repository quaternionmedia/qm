"""The ways to bring the performing family up: what is offered, and what a press does.

Nothing here starts a member. What a real one does is `uv run qm family-demo`'s
to check.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import setups  # noqa: E402

LOOPBACK = [port for _, page, _, answers in setups.LOOPBACK for port in (page, answers)]


@pytest.fixture(autouse=True)
def kept(tmp_path, monkeypatch):
    monkeypatch.setattr(setups, "KEPT", tmp_path / "kept" / "setups.json")
    monkeypatch.setattr(setups.manage, "BESIDE", tmp_path)
    monkeypatch.setattr(setups.dashboard, "unprepared", lambda path: False)
    (tmp_path / "hearth").mkdir()


def made(tmp_path, held=(), lacks=(), fetch=lambda url: (0, None), start=None):
    return setups.Setups(dev=lambda: (tmp_path, list(lacks)), listening=lambda port: port in held,
                         fetch=fetch, start=start or subprocess.Popen)


def rows(some):
    return {row["id"]: row for row in some.now()}


def settled(some, name):
    until = time.monotonic() + 40
    while some.jobs[name]["state"] == "running" and time.monotonic() < until:
        time.sleep(0.05)
    return some.jobs[name]


def running(monkeypatch, *names):
    """As if this page had started each of them."""
    monkeypatch.setattr(setups, "alive", bool)
    monkeypatch.setattr(setups, "_load", lambda: {n: {"pid": 1, "log": "none"} for n in names})


def test_the_checkouts_are_found_where_every_member_is_one(tmp_path):
    """Mutation: take the first folder, or one of clones on other branches."""
    for folder, members in ((".a/dev", 1), (".b/dev", 5), ("", 5)):
        for member in setups.MEMBERS[:members]:
            (tmp_path / folder / member / ".git").mkdir(parents=True)
    assert setups.beside(tmp_path) == (tmp_path / ".b" / "dev", [])


def test_the_checks_are_those_kept_beside_the_members(tmp_path):
    """Mutation: always run this checkout's, and branches ahead of it fail."""
    assert setups.corpus(tmp_path) == setups.manage.HERE
    kept = tmp_path / "qm" / setups.PLAN
    kept.parent.mkdir(parents=True)
    kept.write_text((setups.manage.HERE / setups.PLAN).read_text(encoding="utf-8"), encoding="utf-8")
    where = {one["id"]: one["where"] for one in setups.catalogue(tmp_path)}
    assert where["check"] == where["family"] == tmp_path / "qm"


def test_a_setup_is_offered_only_where_it_could_start(tmp_path):
    """Mutation: offer Start whatever is missing or held."""
    assert all(row["acts"] == ["start"] for row in rows(made(tmp_path)).values())
    lacking = rows(made(tmp_path, lacks=["leo"]))["loopback"]
    assert lacking["acts"] == [] and "a checkout of leo" in lacking["why"]
    held = rows(made(tmp_path, held=[18500]))["check"]
    assert held["acts"] == [] and "18500" in held["why"]


def test_it_is_up_once_every_page_answers_and_the_last_cue_is_told(tmp_path, monkeypatch):
    """Mutation: say up at the hub alone, or keep a cue's outcome to itself."""
    running(monkeypatch, "loopback")
    some = rows(made(tmp_path, held=LOOPBACK[:-2]))["loopback"]
    assert (some["state"], some["words"], some["acts"]) == ("starting", "4 of 5 up", ["stop"])
    told = {"last": [{"cue": {"number": 3}, "member": "carlos", "done": True, "ms": 12.4, "error": None}]}
    whole = rows(made(tmp_path, held=LOOPBACK, fetch=lambda url: (200, told)))["loopback"]
    assert whole["state"] == "up" and whole["acts"] == ["stop", "check"]
    assert {p["name"]: p["last"] for p in whole["parts"]}["carlos"] == "cue 3: done in 12 ms"
    assert whole["links"][0]["url"].endswith(":18700/programmer")


def test_the_family_is_up_once_its_own_dashboard_is_ready(tmp_path, monkeypatch):
    """Mutation: take its port's answer for that, and its link opens nothing."""
    running(monkeypatch, "family")
    monkeypatch.setattr(setups, "printed", lambda record, lines=0: [setups.HELD_UP])
    held = [port for _, page, _, answers in setups.plan_parts(setups.manage.HERE) for port in (page, answers)]
    held.append(setups.stage_port(setups.manage.HERE))
    for status, state in ((503, "starting"), (200, "up")):
        some = made(tmp_path, held=held, fetch=lambda url, said=status: (said, {}))
        assert rows(some)["family"]["state"] == state


def test_the_family_is_a_persons_once_it_has_played_the_show(tmp_path, monkeypatch):
    """Mutation: say up while it is still playing, and a restart is refused."""
    log = tmp_path / "log"
    held = [port for _, page, _, answers in setups.plan_parts(setups.manage.HERE) for port in (page, answers)]
    held.append(setups.stage_port(setups.manage.HERE))
    some = made(tmp_path, held=held, fetch=lambda url: (200, {}))
    monkeypatch.setattr(setups, "alive", bool)
    monkeypatch.setattr(setups, "_load", lambda: {"family": {"pid": 1, "log": str(log)}})
    for said, words, restart in (("running the show headless", "playing the show once", False),
                                 ("holding every member up; open it", "up", True)):
        log.write_text(said, encoding="utf-8")
        row = rows(some)["family"]
        assert (row["words"], row["restart"]) == (words, restart)


def test_one_started_elsewhere_is_shown_and_never_stopped(tmp_path):
    """Mutation: offer Stop for what this page did not start."""
    told = {"last": [{"cue": {"number": 1}, "member": "leo", "done": True, "ms": None}]}
    some = made(tmp_path, held=LOOPBACK, fetch=lambda url: (200, told))
    row = rows(some)["loopback"]
    assert row["state"] == "up" and "stop" not in row["acts"] and "somewhere else" in row["why"]
    assert some.press("loopback", "stop")[0] == 409


def test_two_that_share_ports_are_not_run_at_once(tmp_path, monkeypatch):
    """Mutation: compare the names and not the ports."""
    running(monkeypatch, "check")
    some = rows(made(tmp_path))
    assert some["family"]["acts"] == [] and "Check each application" in some["family"]["why"]
    assert some["loopback"]["acts"] == ["start"]


@pytest.mark.parametrize("name, act, status", [
    ("nothing", "start", 404), ("family/stranger", "restart", 404), ("loopback", "stop", 409),
    ("loopback/leo", "restart", 409), ("loopback/leo", "start", 409), ("loopback", "go", 409)])
def test_a_press_that_is_not_offered_does_nothing(tmp_path, name, act, status):
    """Mutation: carry out what was asked without reading the row."""
    some = made(tmp_path)
    assert some.press(name, act)[0] == status and some.jobs == {}


def test_what_is_started_is_stopped_with_all_it_started(tmp_path, monkeypatch):
    """Mutation: end the process alone, and what it started goes on."""
    child = ("import subprocess, sys, time; p = subprocess.Popen([sys.executable, '-c', "
             "'import time; time.sleep(60)']); print('child', p.pid, flush=True); time.sleep(60)")

    def start(command, **said):
        said["cwd"] = tmp_path
        return subprocess.Popen([sys.executable, "-c", child], **said)
    some = made(tmp_path, start=start)
    assert some.press("loopback", "start")[0] == 202
    assert settled(some, "loopback")["state"] == "done"
    pid = int(setups.printed(setups._load()["loopback"])[0].split()[1])
    assert setups.instances.alive(pid) and rows(some)["loopback"]["acts"] == ["stop"]
    assert some.press("loopback", "stop")[0] == 202
    assert settled(some, "loopback")["state"] == "done"
    until = time.monotonic() + 10
    while setups.instances.alive(pid) and time.monotonic() < until:
        time.sleep(0.1)
    assert not setups.instances.alive(pid)
    assert rows(some)["loopback"]["acts"] == ["start"]


def test_what_fails_at_once_says_why(tmp_path):
    """Mutation: say it is starting whatever became of it."""
    def start(command, **said):
        said["cwd"] = tmp_path
        return subprocess.Popen([sys.executable, "-c", "raise SystemExit('no such folder')"], **said)
    some = made(tmp_path, start=start)
    some.press("loopback", "start")
    ended = settled(some, "loopback")
    assert ended["state"] == "failed" and "no such folder" in ended["said"]


@pytest.mark.parametrize("said, record, state, words", [
    ("overall pass; unknowns 0\npage     file:///C:/a%20b/index.html", {}, "passed", "passed"),
    ("overall fail; unknowns 1", {}, "failed", "failed"),
    ("overall unknown; unknowns 2", {}, "failed", "could not say"),
    ("Traceback", {}, "failed", "ended early"), ("", {"stopped": True}, "ended", "stopped")])
def test_a_check_that_ended_is_what_it_printed(tmp_path, said, record, state, words):
    """Mutation: read any ending as a pass."""
    log = tmp_path / "log"
    log.write_text(said, encoding="utf-8")
    found = setups.verdict({"log": str(log), **record})
    assert found[:2] == (state, words)
    assert found[2] == ("C:/a b/index.html" if "page" in said else None)
