"""`ci/todo.py` lists what needs a person, dearest first, each with its way out."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import splash  # noqa: E402
import todo  # noqa: E402

NOW = datetime(2026, 1, 20, tzinfo=timezone.utc)


def row(name, **more):
    return {"id": name, "state": "cloned", "dirty": 0, "only_here": 0, "behind": 0, "origin": True,
            "fetched": "2026-01-19T00:00:00Z", "acts": ["fetch", "open"], "job": None, **more}


def steps(*rows, waiting=0, unknown=(), settle=()):
    return todo.steps(list(rows), waiting, list(unknown), list(settle), NOW)


SETTLE = {"id": "odd", "title": "in no family", "how": "Give it one in `a file`."}
ALL = dict(waiting=1, unknown=[3141], settle=[SETTLE])
ROWS = (row("mine", only_here=2), row("late", behind=1, acts=["fetch", "update"]),
        row("old", fetched=None), row("odd", state="unreadable", acts=["open"], why="no head"))


def test_nothing_to_do_is_said_where_all_is_in_order():
    """Mutation: list a clone that is in order."""
    assert steps(row("calm")) == []
    assert "Nothing needs you" in splash._todo([], {}, set())


def test_every_step_can_be_acted_on():
    """Mutation: take the command off a step that has no press."""
    found = steps(*ROWS, **ALL)
    assert len(found) == 7
    for step in found:
        assert step["how"] and (step["act"] or step["command"] or "`" in step["how"]), step["title"]


def test_somebody_waiting_and_work_on_one_disk_come_before_the_rest():
    """Mutation: put what is only out of date first."""
    titles = [s["title"] for s in steps(*ROWS, **ALL)]
    assert titles[0].startswith("1 request waits") and "git cannot read" in titles[1]
    assert "only this computer holds" in titles[2] and "out of date" in titles[3]
    assert titles[-1] == "1 repository in no family"


def test_the_most_to_lose_is_first_and_says_what_it_is():
    """Mutation: order by name."""
    step, = steps(row("a", dirty=1), row("b", only_here=3, dirty=2), row("c", only_here=1, origin=False))
    assert [i["id"] for i in step["items"]] == ["b", "c", "a"]
    assert step["items"][0]["said"] == "3 commits not pushed, 2 files not committed"
    assert step["items"][1]["said"].endswith("no remote to push to")


def test_only_a_clone_that_can_be_updated_is_said_to_be_out_of_date():
    """Mutation: list every clone that is behind."""
    step, = steps(row("late", behind=4, acts=["update"]), row("held", behind=4))
    assert [i["id"] for i in step["items"]] == ["late"] and step["every"] is None


def test_a_clone_is_old_after_a_week():
    """Mutation: compare with a day."""
    assert steps(row("a", fetched="2026-01-14T00:00:00Z")) == []
    assert steps(row("a", fetched="2026-01-12T00:00:00Z"))[0]["act"] == "fetch"


def test_a_long_list_is_folded_and_what_it_holds_is_escaped():
    """Mutation: draw them all, or drop the escape."""
    rows = [row(f"<{n}>", only_here=1) for n in range(splash.SHOWN + 2)]
    text = splash._todo(steps(*rows), {r["id"]: r for r in rows}, set())
    assert "2 more</summary>" in text and "&lt;0&gt;" in text and "<0>" not in text
    assert text.count('data-act="open"') == len(rows)


def test_a_review_somebody_waits_for_comes_before_a_draft_and_each_has_its_link():
    """Mutation: put both at the foot, or draw what the host said as markup."""
    one = {"id": "<r>", "said": "by a", "links": [{"said": "3 <Plan>", "url": 'https://x/3?a="b"'}]}
    found = todo.steps([row("late", behind=4, acts=["update"])], 0, [], [], NOW,
                       proposed=[{"title": "to archive", "how": "h", "items": [{"id": "z", "said": ""}]}],
                       pulls={"reviews": [one], "drafts": [one, {**one, "id": "s"}]})
    assert [s["key"] for s in found] == ["reviews", "behind", "drafts", "decide-to archive"]
    assert found[0]["title"].startswith("1 repository has") and found[2]["title"].startswith("2 repositories have")
    text = splash._todo(found, {}, set())
    assert '<a href="https://x/3?a=&quot;b&quot;">3 &lt;Plan&gt;</a>' in text and "<Plan>" not in text
    assert todo.things(found)["reviews/<r>"]["said"] == "3 <Plan>; by a"
