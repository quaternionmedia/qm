"""To do lists what the host says now, and the page never waits for it."""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import pulls  # noqa: E402
import splash  # noqa: E402


def node(repo, number, *, draft=False, author="ann", updated="2026-01-02T00:00:00Z"):
    return {"number": number, "title": f"Change {number}", "updatedAt": updated, "isDraft": draft, "baseRefName": "main",
            "author": {"login": author}, "repository": {"nameWithOwner": f"o/{repo}", "isPrivate": False}}


class Host:
    """What `gh` prints, and every command it was given."""

    def __init__(self, reviews=(), drafts=(), own=()):
        self.nodes, self.asked, self.error = {"reviews": list(reviews), "drafts": list(drafts), "own": list(own)}, [], ""

    def __call__(self, *args):
        self.asked.append(args)
        if self.error:
            return SimpleNamespace(stdout="", stderr=self.error)
        return SimpleNamespace(stderr="", stdout=json.dumps({"data": {"viewer": {"login": "me"}, **{
            name: {"issueCount": len(some), "pageInfo": {}, "nodes": some} for name, some in self.nodes.items()}}}))


def test_each_review_is_linked_and_drafts_are_counted_by_repository():
    """Mutation: list every draft by itself, or take the newest date for the oldest."""
    host = Host([node("b", 4, draft=True), node("b", 3, author="cy")],
                [node("a", 1), node("b", 4), node("b", 9, updated="2025-12-01T00:00:00Z")])
    found = pulls.Pulls("o", host).now(wait=5)
    one, = found["reviews"]
    assert one["id"] == "b" and one["said"] == "by ann, cy"
    assert [x["said"] for x in one["links"]] == ["3 Change 3", "4 Change 4 (draft)"]
    assert one["links"][0]["url"] == "https://github.com/o/b/pull/3"
    assert [(d["id"], d["links"][0]["said"], d["said"]) for d in found["drafts"]] == [
        ("b", "2 drafts", "the oldest last changed 2025-12-01"), ("a", "1 draft", "last changed 2026-01-02")]
    query = host.asked[0][-1]
    assert "review-requested:@me" in query and "is:pr draft:true" in query and "mutation" not in query


def test_a_row_leaves_once_the_host_no_longer_lists_it(monkeypatch):
    """Mutation: keep what an earlier reading found."""
    host = Host([node("b", 3)])
    one = pulls.Pulls("o", host)
    assert one.now(wait=5)["reviews"]
    host.nodes["reviews"] = []
    monkeypatch.setattr(pulls, "FRESH", -1)
    assert one.now(wait=5)["reviews"] == []


def test_a_host_that_cannot_be_read_keeps_the_last_answer_and_says_why(monkeypatch):
    """Mutation: empty the list, and nothing seems to wait for anybody."""
    host = Host([node("b", 3)])
    one = pulls.Pulls("o", host)
    good = one.now(wait=5)
    host.error = "not <signed> in"
    monkeypatch.setattr(pulls, "FRESH", -1)
    bad = one.now(wait=5)
    assert bad["reviews"] == good["reviews"] and bad["as_of"] == good["as_of"]
    said = splash._host(bad)
    assert "not &lt;signed&gt; in" in said and "are from" in said
    assert splash._host(good) == "" and splash._host({**bad, "as_of": None}) == ""
    step = splash.todo.steps([], 0, [], [], pulls={**bad, "as_of": None})[0]
    assert step["key"] == "host" and "not <signed> in" in step["how"] and step["command"] == "gh auth status"


def test_the_page_does_not_wait_for_the_host():
    """Mutation: wait for the answer, and the page opens when GitHub does."""
    answer = threading.Event()
    host = Host()

    def slow(*args):
        assert answer.wait(10)
        return host(*args)

    one = pulls.Pulls("o", slow)
    try:
        found = one.now()
        assert found["as_of"] is None
        assert "Reading" in splash._host(found) and "data-running" not in splash._host(found)
    finally:
        answer.set()
    assert one.now(wait=5)["as_of"]
