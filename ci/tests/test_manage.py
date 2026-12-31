"""`ci/manage.py` lists every repository, reads each clone truly, and refuses
what could lose a person's work.

Every clone here is made in a folder of the test's own; no host is asked and no
clone of this machine's is read.
"""

from __future__ import annotations

import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import dashboard  # noqa: E402
import manage  # noqa: E402


def sh(path, *args):
    subprocess.run(["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@example.test",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


def commit(path, name):
    (path / name).write_text(name, encoding="utf-8")
    sh(path, "add", name)
    sh(path, "commit", "-m", name)


@pytest.fixture
def pair(tmp_path):
    """A repository on a `host`, and a clone of it that is up to date."""
    host = tmp_path / "host"
    host.mkdir()
    sh(host, "init", "-b", "main")
    commit(host, "one")
    here = tmp_path / "here"
    sh(tmp_path, "clone", str(host), str(here))
    return host, here


@pytest.fixture(autouse=True)
def nothing_runs(monkeypatch):
    monkeypatch.setattr(dashboard, "running", lambda: {})
    monkeypatch.setattr(dashboard, "listening", lambda port: False)


def a_row(path=None, **more):
    return {"id": "alpha", "name": "alpha", "path": str(path) if path else None, "org": "o",
            "rostered": True, "on_host": True, **more}


def read(path):
    return manage.read_one(a_row(path))


def inventory(*rows):
    return {"generator": {"org": "o"}, "repositories": [
        {"private": False, "archived": False, **r} for r in rows]}


def test_every_repository_is_listed_once_wherever_it_is_named(tmp_path):
    """Mutation: drop any of the three sources and a repository is missing."""
    beside = tmp_path / "clones"
    for name in ("alpha", "secret", "stray"):
        (beside / name / ".git").mkdir(parents=True)
    (beside / "not-a-clone").mkdir()
    rows = manage.listed(
        inventory({"name": "alpha"}, {"name": "beta"}, {"ref": "private-01", "private": True},
                  {"ref": "private-02", "private": True}),
        [{"name": "alpha", "paths": ["clones/alpha"]}, {"name": "planned"}],
        {"private-01": "secret"}, beside)
    found = {r["id"]: r for r in rows}
    assert len(rows) == len(found)
    assert set(found) == {"alpha", "beta", "private-01", "private-02", "planned", "stray"}
    assert found["private-01"]["path"] == str((beside / "secret").resolve())
    assert found["stray"]["on_host"] is False and found["planned"]["path"] is None


def test_a_second_clone_of_one_repository_is_a_row_of_its_own(tmp_path):
    """Mutation: keep the first clone found and work in the other is unseen."""
    beside = tmp_path / "clones"
    for folder in (beside / "alpha", tmp_path / "alpha"):
        (folder / ".git").mkdir(parents=True)
    rows = manage.listed(inventory({"name": "alpha"}),
                         [{"name": "alpha", "paths": ["alpha", "clones/alpha"]}], {}, beside)
    assert {r["path"] for r in rows} == {str((beside / "alpha").resolve()),
                                         str((tmp_path / "alpha").resolve())}
    assert rows[0]["path"] == str((beside / "alpha").resolve())


def test_a_repository_with_nothing_to_press_says_why():
    for more in ({"on_host": False}, {"name": None}):
        row = {**a_row(**more), "state": manage.ABSENT}
        assert manage.acts(row) == [] and manage.why_none(row)
    row = {**a_row(), "state": manage.ABSENT}
    assert manage.acts(row) == ["clone"] and not manage.why_none(row)


def test_git_runs_nothing_outside_its_list(tmp_path):
    """Mutation: compare the first word alone and `fetch --force` runs."""
    for refused in (("push",), ("fetch", "--force"), ("reset", "--hard"), ("merge", "main")):
        with pytest.raises(manage.Refused):
            manage.git(tmp_path, *refused)


def test_a_clone_is_read_as_it_is(pair):
    host, here = pair
    row = read(here)
    assert (row["dirty"], row["ahead"], row["behind"], row["only_here"]) == (0, 0, 0, 0)
    commit(here, "mine")
    (here / "loose").write_text("x", encoding="utf-8")
    commit(host, "theirs")
    assert manage.fetch(row)[0]
    row = read(here)
    assert (row["dirty"], row["ahead"], row["behind"], row["only_here"]) == (1, 1, 1, 1)
    assert row["fetched"] and row["branch"] == "main"


def test_an_update_moves_a_clean_branch_forward(pair):
    host, here = pair
    commit(host, "two")
    manage.fetch(read(here))
    row = read(here)
    assert "update" in manage.acts(row)
    assert manage.update(row) == (True, "main moved forward 1 commit")
    assert (here / "two").is_file() and read(here)["behind"] == 0


@pytest.mark.parametrize("since", ["uncommitted", "committed"])
def test_an_update_is_refused_for_work_done_since_the_page_was_drawn(pair, since):
    """Mutation: trust the row the page was drawn from, and the refusal goes."""
    host, here = pair
    commit(host, "two")
    manage.fetch(read(here))
    drawn = read(here)
    if since == "committed":
        commit(here, "mine")
    else:
        (here / "one").write_text("changed", encoding="utf-8")
    ok, said = manage.update(drawn)
    assert not ok and "left as it is" in said
    assert not (here / "two").exists()
    assert "update" not in manage.acts(read(here))


def test_a_clone_never_lands_on_a_folder_that_is_there(tmp_path, monkeypatch):
    monkeypatch.setattr(manage, "run", lambda *a: pytest.fail("something ran"))
    (tmp_path / "alpha").mkdir()
    assert manage.clone(a_row(), tmp_path)[0] is False


def test_an_application_is_stopped_only_where_the_dashboard_started_it(tmp_path, monkeypatch):
    """Mutation: offer stop wherever the port answers and it is offered for a
    server another session started."""
    row = {**a_row(tmp_path, name="qmcp"), "state": manage.CLONED, "origin": True, "behind": 0}
    monkeypatch.setattr(dashboard, "running", dict)
    monkeypatch.setattr(dashboard, "listening", lambda port: False)
    assert "install" in manage.acts(row) and "start" not in manage.acts(row)
    (tmp_path / ".venv").mkdir()
    assert "start" in manage.acts(row) and "install" not in manage.acts(row)
    assert "start" in manage.acts({**row, "name": "alfred"})     # it runs in containers, or says why not
    monkeypatch.setattr(dashboard, "listening", lambda port: True)
    assert not {"start", "stop"} & set(manage.acts(row))
    monkeypatch.setattr(dashboard, "running", lambda: {"harness": {"pid": 1}})
    monkeypatch.setattr(dashboard, "still_ours", lambda record: True)
    assert "stop" in manage.acts(row)
    assert manage.surface_for("qm") is None


def settled(estate, repository="alpha"):
    for _ in range(200):
        row = next(r for r in estate.now() if r["id"] == repository)
        if row["job"] and row["job"]["state"] != "running":
            return row
        time.sleep(0.02)
    pytest.fail("it never ended")


def test_a_press_is_carried_out_once_and_only_where_it_is_offered():
    """Mutation: drop the offer check and an act the row does not offer runs."""
    ran, gate = [], threading.Event()

    def cloning(row):
        ran.append(row["id"])
        gate.wait(5)
        return False, "the host said no"

    absent = {**a_row(), "state": manage.ABSENT}
    estate = manage.Estate(lambda: [absent], dict, {"clone": cloning})
    estate.now()
    assert estate.press("elsewhere", "clone")[0] == 404
    assert estate.press("alpha", "fetch")[0] == 409
    assert estate.press("alpha", "rm")[0] == 409
    assert estate.press("alpha", "clone")[0] == 202
    assert estate.press("alpha", "clone")[0] == 409
    assert estate.now()[0]["acts"] == []
    gate.set()
    row = settled(estate)
    assert row["job"] == {"act": "clone", "state": "failed", "said": "the host said no"}
    assert ran == ["alpha"] and row["acts"] == ["clone"]


def test_one_press_updates_only_the_clones_an_update_is_offered_on():
    """Mutation: press every row whatever it offers, or let `*` clone."""
    ran = []
    late = {**a_row(), "state": manage.CLONED, "origin": True, "dirty": 0, "only_here": 0,
            "ahead": 0, "behind": 1, "branch": "main", "upstream": "origin/main"}
    rows = [{**late, "id": "late"}, {**late, "id": "touched", "dirty": 1}]
    estate = manage.Estate(lambda: rows, dict, {"update": lambda row: (ran.append(row["id"]), (True, ""))[1]})
    assert ["update" in row["acts"] for row in estate.now()] == [True, False]
    assert estate.press("*", "update")[0] == 202
    settled(estate, "late")
    assert ran == ["late"] and estate.press("*", "clone")[0] == 404


def test_an_act_that_breaks_is_said_to_have_failed():
    def broken(row):
        raise RuntimeError("no")
    estate = manage.Estate(lambda: [{**a_row(), "state": manage.ABSENT}], dict, {"clone": broken})
    estate.now()
    estate.press("alpha", "clone")
    assert settled(estate)["job"]["state"] == "failed"


def test_what_git_said_is_told_by_its_reason():
    assert manage._said(128, "", "Cloning...\nfatal: no such place\nhint: try\n", "") == (
        False, "fatal: no such place")


def test_the_clones_are_not_waited_for_where_the_page_will_not():
    """Mutation: wait for the first reading whatever is asked."""
    import threading
    go = threading.Event()
    estate = manage.Estate(lambda: go.wait(10) and [{**a_row(), "state": manage.ABSENT}], dict, {})
    assert estate.now(wait=0) is None and estate.age() is None
    go.set()
    assert [r["id"] for r in estate.now()] == [a_row()["id"]] and estate.age() is not None
