"""The monitor adds up what is under way, and says only what was read."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import systems  # noqa: E402
import underway  # noqa: E402

NOW = datetime(2026, 1, 20, 12, tzinfo=timezone.utc)


def node(repo, number, branch="b", base="main", checks="SUCCESS", **more):
    return {"number": number, "title": f"<Change> {number}", "url": f"https://github.com/o/{repo}/pull/{number}",
            "isDraft": False, "mergeable": "MERGEABLE", "headRefName": branch, "baseRefName": base,
            "additions": 1000, "deletions": 20, "changedFiles": 3, "repository": {"nameWithOwner": f"o/{repo}"},
            "commits": {"totalCount": 1, "nodes": [{"commit": {"statusCheckRollup": {"state": checks} if checks else None}}]},
            **more}


def host(*open_, merged=(), more=0, asked=None):
    def run(command, _wait):
        if asked is not None:
            asked.append(command[-1])
        return 0, json.dumps({"data": {"open": {"issueCount": len(open_) + more, "nodes": list(open_)},
                                       "merged": {"issueCount": len(merged), "nodes": list(merged)}}}), ""
    return underway.hosted("o", run, NOW)


def tree(repo="hub", branch="mine", unpushed=2, dirty=0):
    return {"repo": repo, "folder": "hub-2", "branch": branch, "unpushed": unpushed, "dirty": dirty, "last": 1768900000}


@pytest.mark.parametrize("more, said", [
    ({}, "checks pass"), ({"checks": "FAILURE"}, "checks fail"), ({"checks": None}, "no checks"),
    ({"checks": "PENDING", "isDraft": True}, "draft, checks running"),
    ({"mergeable": "CONFLICTING"}, "conflicts with its base")])
def test_a_pull_request_stands_where_the_host_says(more, said):
    """Mutation: say its checks pass whatever else is in its way."""
    assert underway.standing(node("hub", 1, **more)) == said


def test_a_stack_adds_up_and_each_says_what_goes_first():
    """Mutation: name the base's branch from another repository."""
    asked = []
    found = host(node("hub", 1, "one"), node("hub", 2, "two", "one"), node("web", 3, "x", "one"), more=4, asked=asked)
    assert [p["after"] for p in found["open"]] == [None, 1, None] and found["more"] == 4
    assert "updated:>=2026-01-13" in asked[0] and "merged:>=2026-01-18" in asked[0] and "dependabot" in asked[0]
    whole = underway.join(found, [], [])
    assert (whole["added"], whole["removed"], whole["count"]) == (3000, 60, {"hub": 2, "web": 1})


def test_a_worktree_and_its_pull_request_are_one_change():
    """Mutation: count both."""
    whole = underway.join(host(node("hub", 1, "mine")), [tree(), tree(branch="other")], [])
    assert whole["count"] == {"hub": 2} and len(whole["here"]) == 2


def test_the_host_failing_keeps_what_was_read_and_says_why():
    """Mutation: empty the list, and nothing seems to be under way."""
    answers = [host(node("hub", 1))]

    def ask():
        if answers:
            return answers.pop()
        raise underway.Unread("not <signed> in")

    work = underway.Work(lambda: [], ask, lambda: [])
    assert work.now() is None or work.last
    good = work.now(5)
    work.asked.at = -1e9
    bad = work.now(5)
    assert bad["open"] == good["open"] and "not &lt;signed&gt; in" in underway.panel(bad)
    with pytest.raises(underway.Unread, match="who are you"):
        underway.hosted("o", lambda *_: (1, "", "who are you\nmore"), NOW)


def test_a_worktree_is_listed_while_it_holds_what_no_remote_has(tmp_path):
    """On a real clone. Mutation: list every worktree, or none with a new file."""
    def git(at, *args):
        subprocess.run(["git", "-C", str(at), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

    far, clone = tmp_path / "far", tmp_path / "hub"
    far.mkdir()
    git(far, "init", "-q")
    git(far, "commit", "-q", "--allow-empty", "-m", "one")
    git(tmp_path, "clone", "-q", str(far), str(clone))
    for name in ("still", "ahead", "changed"):
        git(clone, "worktree", "add", "-q", "-b", name, str(tmp_path / f"hub-{name}"))
    git(tmp_path / "hub-ahead", "commit", "-q", "--allow-empty", "-m", "two")
    (tmp_path / "hub-changed" / "new").write_text("x", encoding="utf-8")
    here = underway.Here()
    rows = [{"id": "hub", "name": "hub", "path": str(clone)}, {"id": "away", "name": "away", "path": None}]
    found = {w["branch"]: (w["unpushed"], w["dirty"]) for w in here.read(rows)}
    assert found == {"ahead": (1, 0), "changed": (0, 1)}


def test_an_agent_is_its_name_and_state_and_one_that_has_ended_is_gone(tmp_path):
    """Mutation: list what a record left behind says, or stop at one that cannot be read."""
    for pid, more in ((1, {"name": "b", "status": "idle"}), (2, {"name": "a", "status": "busy"}), (3, {"name": "gone", "status": "busy"})):
        (tmp_path / f"{pid}.json").write_text(json.dumps(
            {"pid": pid, "updatedAt": 1768900000000, "secret": "no", **more}), encoding="utf-8")
    (tmp_path / "4.json").write_text("not json", encoding="utf-8")
    (tmp_path / "1.key").write_text("no", encoding="utf-8")
    found = underway.agents(tmp_path, lambda pid: pid != 3)
    assert [(a["name"], a["state"]) for a in found] == [("a", "working"), ("b", "idle")]
    assert set(found[0]) == {"name", "state", "since"}
    assert underway.agents(tmp_path / "none") == []


def test_the_panel_puts_trouble_first_and_escapes_what_it_was_told():
    """Mutation: draw a title as markup, or list by number alone."""
    who = [{"name": "<x>", "state": "working", "since": "2026-01-20T11:30:00+00:00"}]
    found = {**underway.join(host(node("hub", 1), node("web", 2, checks="FAILURE"), merged=[node("hub", 9)]), [tree(dirty=1)], who),
             "why": "", "as_of": None}
    text = underway.panel(found, NOW)
    assert text.index("web 2</a>") < text.index("hub 1</a>")
    assert "<Change>" not in text and "<x>" not in text and "for 30 min" in text and "1 of 1" in text
    assert "2 commits not pushed, 1 file not committed" in text and "+2,000" in text
    mine = underway.of_system(found, "hub")
    assert "Under way" in mine and "web" not in mine and underway.of_system(found, "calm") == ""
    assert "Reading" in underway.panel(None)


def test_the_map_counts_what_is_under_way():
    """Mutation: draw a count of none on every system."""
    document = systems.read()
    one = systems.bands(document)[0][2][0]
    assert 'class="work"' not in systems.draw(document, {}) and "3 under way" in systems.draw(document, {}, {one: 3})
