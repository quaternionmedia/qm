"""`ci/overview.py` puts every open pull request under its next act, a stack,
a repository's updates and a repository's drafts are each one line, and the
panel states no count.

The host is a fake that answers the two queries the reading makes, so no test
asks GitHub.
"""

from __future__ import annotations

import html
import json
import re
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import overview  # noqa: E402
import splash  # noqa: E402

NOW = datetime(2026, 6, 30, 12, tzinfo=timezone.utc)
OLD, NEW = "2026-03-01T00:00:00Z", "2026-06-29T00:00:00Z"


class Host:
    """What `gh` prints for a set of pull requests, and every query it was given."""

    def __init__(self):
        self.nodes, self.state, self.asked, self.error, self.counted = [], {}, [], "", None
        self.unknown: set[str] = set()
        self.week = {"opened": 9, "merged": 7, "closed": 1}

    def add(self, repo, head, *, base="main", draft=False, author="me", bot=False, asks=(), updated=NEW,
            mergeable="MERGEABLE", checks="SUCCESS", title=None):
        number = len(self.nodes) + 1
        one = f"P{number}"
        self.nodes.append({
            "id": one, "number": number, "title": title or f"Change {number}", "isDraft": draft,
            "createdAt": updated, "updatedAt": updated, "baseRefName": base, "headRefName": head,
            "author": {"login": author, "__typename": "Bot" if bot else "User"},
            "repository": {"nameWithOwner": f"o/{repo}", "isPrivate": False},
            "reviewRequests": {"nodes": [{"requestedReviewer": {"login": who}} for who in asks]}})
        self.state[one] = (mergeable, checks)
        return one

    def stack(self, repo, depth, **bottom):
        """`depth` pull requests in `repo`, each on the one before; all but the bottom are drafts."""
        first = self.add(repo, f"{repo}/1", **bottom)
        for n in range(2, depth + 1):
            self.add(repo, f"{repo}/{n}", base=f"{repo}/{n - 1}", draft=True)
        return first

    def __call__(self, *args):
        query = args[-1]
        self.asked.append(query)
        if self.error:
            return SimpleNamespace(stdout="", stderr=self.error)
        if "nodes(ids:" in query:
            ids = json.loads(re.search(r"nodes\(ids: (\[.*?\])\)", query).group(1))
            nodes = [{"id": i, "mergeable": "UNKNOWN" if i in self.unknown else self.state[i][0],
                      "commits": {"nodes": [{"commit": {"statusCheckRollup": (
                          {"state": self.state[i][1]} if self.state[i][1] else None)}}]}} for i in ids]
            self.unknown.clear()
            return SimpleNamespace(stderr="", stdout=json.dumps({"data": {"nodes": nodes}}))
        start = int((re.search(r'after: "(\d+)"', query) or [0, 0])[1])
        some, end = self.nodes[start:start + overview.PAGE], start + overview.PAGE
        return SimpleNamespace(stderr="", stdout=json.dumps({"data": {
            "viewer": {"login": "me"},
            "open": {"issueCount": self.counted or len(self.nodes), "nodes": some,
                     "pageInfo": {"hasNextPage": end < len(self.nodes), "endCursor": str(end)}},
            **{word: {"issueCount": n} for word, n in self.week.items()}}}))

    def states_asked(self) -> list[list[str]]:
        return [json.loads(re.search(r"nodes\(ids: (\[.*?\])\)", q).group(1)) for q in self.asked if "nodes(ids:" in q]


def organisation() -> Host:
    """A few hundred pull requests, shaped as an organisation's are: most of
    them in a few deep stacks and in a bot's updates."""
    host = Host()
    host.stack("forge", 140, updated=OLD)
    host.stack("stage", 30, mergeable="CONFLICTING")
    host.stack("pit", 3, draft=True)
    fork = host.add("wing", "wing/1", checks="FAILURE")
    host.add("wing", "wing/left", base="wing/1")
    host.add("wing", "wing/right", base="wing/1")
    for repo in range(12):
        for _ in range(10):
            host.add(f"lib{'abcdefghijkl'[repo]}", f"dependabot/{len(host.nodes)}", author="dependabot", bot=True, updated=OLD)
    for _ in range(3):
        host.add("door", f"theirs/{len(host.nodes)}", author="ann", asks=("me", "cy"))
    for _ in range(5):
        host.add("door", f"theirs/{len(host.nodes)}", author="cy")
    for _ in range(4):
        host.add("corpus", f"adr/{len(host.nodes)}", base="project/forge", checks="FAILURE")
    for _ in range(6):
        host.add("desk", f"fix/{len(host.nodes)}")
    host.add("desk", "fix/conflict", mergeable="CONFLICTING")
    host.add("desk", "fix/red", checks="FAILURE")
    host.add("desk", "fix/running", checks="PENDING")
    host.add("desk", "fix/none", checks="")
    for _ in range(40):
        host.add("attic", f"feat/{len(host.nodes)}", draft=True, updated=OLD)
    host.add("desk", "feat/today", draft=True)
    host.fork = fork
    return host


def sorted_out(host: Host) -> dict:
    return overview.sort(overview.read("o", host, NOW), NOW)


def groups(found: dict) -> dict[str, dict]:
    return {g["key"]: g for g in found["groups"]}


# The line over the by-family table is left as it stands.
KEPT = "Where the open pull requests are, and the last thing each repository changed."


def shown(text: str) -> str:
    """What the panel says in its own words: the text a person reads, without
    a link's text, which is a pull request's number and the title its author
    gave it, without the time of the reading, and without a command."""
    for tag in ("a", "time", "code"):
        text = re.sub(rf"<{tag}\b[^>]*>.*?</{tag}>", " ", text, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", text)).replace(KEPT, " ")


def test_a_few_hundred_pull_requests_are_each_counted_once_and_come_to_a_few_lines():
    """Mutation: give every pull request of a stack, or every draft of a
    repository, a line of its own, and the lines are as many as the list was."""
    host = organisation()
    found = sorted_out(host)
    by = groups(found)
    assert found["open"] == len(host.nodes) == 359
    assert sum(g["count"] for g in found["groups"]) == found["open"]
    assert {key: (g["count"], len(g["lines"])) for key, g in by.items()} == {
        "review": (3, 3), "merge": (7, 7), "stacks": (176, 4), "fix": (2, 2), "checking": (1, 1),
        "records": (4, 4), "updates": (120, 12), "quiet": (40, 1), "drafting": (1, 1), "others": (5, 1)}
    assert found["to_settle"] == 36
    assert sum(r["open"] for r in found["repositories"]) == found["open"]
    assert found["repositories"][0]["id"] == "forge" and found["repositories"][0]["parts"] == {"stacks": 140}
    assert found["week"] == {"opened": 9, "merged": 7, "closed": 1}


def test_a_stack_is_one_line_that_says_what_its_bottom_waits_for():
    """Mutation: read a stack's state from its top, or list the deepest first
    whatever its bottom waits for, and the one that can move is not the first read."""
    lines = groups(sorted_out(organisation()))["stacks"]["lines"]
    assert [(line["id"], line["waits"], len(line["pulls"])) for line in lines] == [
        ("forge", "merge", 140), ("stage", "conflict", 30), ("wing", "failing", 3), ("pit", "draft", 3)]
    forge = lines[0]
    assert forge["link"] == "#1 Change 1" and forge["url"] == "https://github.com/o/forge/pull/1"
    assert forge["said"] == ("Every open pull request in forge is in this stack. All above its bottom are drafts. "
                             "Its bottom is ready to merge into main, and changed months ago.")
    assert [p["number"] for p in forge["pulls"][:3]] == [1, 2, 3] and forge["pulls"][1]["said"] == "draft"
    assert "in conflict with main" in lines[1]["said"] and lines[1]["state"] == "held"


def test_two_branches_on_one_bottom_are_one_stack_and_a_loop_of_bases_ends():
    """Mutation: follow a base without remembering where it has been."""
    host = Host()
    host.add("a", "x", base="y")
    host.add("a", "y", base="x")
    host.add("a", "z", base="y")
    found, stacked = overview.sift(overview.read("o", host, NOW).pulls, "me")
    assert [len(stack) for stack in stacked] == [3] and not found["alone"]
    wing, = [line for line in groups(sorted_out(organisation()))["stacks"]["lines"] if line["id"] == "wing"]
    assert [p["title"] for p in wing["pulls"]] == ["Change 174", "Change 175", "Change 176"]


def test_whose_move_it_is_comes_before_what_it_is_built_on():
    """Mutation: sort by stack first, and a review somebody waits for is
    folded into a line about something else."""
    host = Host()
    asked = host.add("a", "theirs", author="ann", asks=("me",))
    host.add("a", "on-theirs", base="theirs", author="ann")
    host.add("a", "mine", asks=("me",))
    host.add("a", "bump", author="renovate", bot=True, base="mine")
    by = groups(sorted_out(host))
    assert [line["link"] for line in by["review"]["lines"]] == ["#1 Change 1"]
    assert by["others"]["count"] == 1 and by["updates"]["count"] == 1 and by["merge"]["count"] == 1
    assert "stacks" not in by and host.state[asked]


def test_the_host_is_asked_for_a_page_at_a_time_and_states_only_where_they_decide():
    """Mutation: ask every pull request's merge state, which the host answers
    slowly or not at all for a few hundred."""
    host = organisation()
    reading = overview.read("o", host, NOW)
    pages = [q for q in host.asked if "nodes(ids:" not in q]
    assert len(pages) == 4 and "created:>=2026-06-23" in pages[0] and "created:" not in pages[1]
    assert all("mutation" not in q for q in host.asked)
    asked, = host.states_asked()
    by = {n["id"]: n for n in host.nodes}
    assert len(asked) == 25 and len(host.asked) == 5
    assert not any(by[i]["isDraft"] or by[i]["author"]["__typename"] == "Bot" for i in asked)
    assert not any(by[i]["baseRefName"] in ("forge/1", "stage/1") for i in asked)
    assert {p.mergeable for p in reading.pulls if p.id not in asked} == {""}


def test_a_merge_state_the_host_has_not_worked_out_is_asked_once_more():
    """Mutation: take the first answer, and what the host had not yet worked
    out reads as still being checked until the next reading."""
    host = Host()
    one, two = host.add("a", "x"), host.add("a", "y", checks="PENDING")
    host.unknown = {one}
    by = groups(sorted_out(host))
    assert host.states_asked() == [[one, two], [one]]
    assert by["merge"]["count"] == 1 and by["checking"]["lines"][0]["link"] == "#2 Change 2"


def test_a_draft_goes_quiet_after_the_days_the_panel_names():
    """Mutation: compare against the newest draft of a repository, and one
    touched today hides the rest."""
    host = Host()
    host.add("a", "x", draft=True, updated="2026-05-31T00:00:00Z")
    host.add("a", "y", draft=True, updated="2026-06-01T00:00:00Z")
    by = groups(sorted_out(host))
    assert by["quiet"]["count"] == 1 and by["drafting"]["count"] == 1
    assert overview.QUIET == 30 and "for a month" in by["quiet"]["how"]
    assert by["quiet"]["lines"][0]["url"].endswith("/o/a/pulls?q=is%3Apr%20is%3Aopen%20draft%3Atrue")


def test_the_panel_says_what_each_group_is_and_links_every_pull_request():
    """Mutation: drop a group's sentence, or the fold that opens a line into its pull requests."""
    host = organisation()
    host.add("desk", "fix/odd", title="<b>odd</b> & `so`")
    found = sorted_out(host)
    text = overview.panel(found, {"forge": "irl", "desk": "core", "stage": "performing"}, ["performing", "irl", "core"])
    assert "<b>odd</b>" not in text and "&lt;b&gt;odd&lt;/b&gt; &amp; `so`" in text
    for group in found["groups"]:
        assert f"<h3>{group['title']}</h3>" in text
    assert "only its bottom can merge" in text and "<code>uv run qm merge --repo &lt;owner/name&gt; --pr &lt;number&gt;</code>" in text
    assert text.count('href="https://github.com/o/') >= 360 - 120 + 12
    assert 'href="https://github.com/o/forge/pull/140"' in text and "<summary>Its pull requests</summary>" in text
    assert '<time datetime="2026-06-30T12:00:00+00:00">' in text and " for me on " in text
    families = re.findall(r'<div class="line"><span class="name">([^<]+)</span>', text)
    assert families == ["performing", "irl", "core", overview.NO_FAMILY]
    assert "<button" not in text and "<form" not in text


def test_the_panel_states_no_count():
    """Mutation: put a count back in a heading, a stack's line, a fold, the
    week's sentence or a family's row, or say how long ago in days."""
    host = organisation()
    host.add("desk", "fix/old", updated="2021-01-01T00:00:00Z")
    host.counted = 1200
    found = sorted_out(host)
    assert found["open"] == 360 and found["to_settle"] == 37 and found["week"]["merged"] == 7
    text = overview.panel(found, {"forge": "irl", "desk": "core"}, ["irl", "core"])
    said = shown(text)
    assert len(said) > 2000 and "Its bottom is ready to merge into main" in said
    assert not re.search(r"\d", said), re.findall(r"[^.>]*\d[^.<]*", said)[:5]
    assert not re.search(r"\bthings?\b", said, flags=re.I)
    assert "<svg" not in text and "<dl" not in text and "<dd" not in text
    assert [g["title"] for g in found["groups"]] == [
        "Waiting for your review", "Ready to merge", "In a stack", "Unable to merge as they stand",
        "Still being checked", "Decision records to read", "Dependency updates from a bot",
        "Drafts gone quiet", "Drafts under way", "Opened by somebody else"]
    assert "<summary>The rest</summary>" in text and "<summary>Its repositories</summary>" in text
    assert "It lists fewer than it counts" in said
    assert KEPT in text


def test_size_is_said_in_words_where_a_stack_holds_most_of_a_repository():
    """Mutation: say it of every stack, or of none, and a line about a stack
    that is nearly all of a repository reads like any other."""
    host = Host()
    host.stack("all", 3)
    host.stack("most", 3, draft=True)
    host.add("most", "alone")
    first = host.add("some", "some/x")
    host.add("some", "some/y", base="some/x")
    host.add("some", "some/z", base="some/y", draft=True)
    for n in range(4):
        host.add("some", f"alone/{n}")
    assert first
    said = {line["id"]: line["said"] for line in groups(sorted_out(host))["stacks"]["lines"]}
    assert said == {
        "all": "Every open pull request in all is in this stack. All above its bottom are drafts. "
               "Its bottom is ready to merge into main, and changed this week.",
        "most": "Most of most's open pull requests are in this stack. All of it is in draft. "
                "Its bottom is a draft, and changed this week.",
        "some": "Some of it is in draft. Its bottom is ready to merge into main, and changed this week."}


def test_how_long_ago_and_the_week_are_said_in_words():
    """Mutation: say the days, or the week's three counts."""
    assert [overview._changed(day, NOW) for day in (
        "2026-06-30", "2026-06-25", "2026-06-10", "2026-05-20", "2026-02-01", "2025-03-01", "2021-01-01")] == [
        "changed today", "changed this week", "changed in the last month", "changed over a month ago",
        "changed months ago",
        "changed over a year ago", "changed years ago"]
    host = Host()
    host.add("a", "x")
    for week, words in (({"opened": 9, "merged": 7, "closed": 1}, "more were opened than were merged or closed"),
                        ({"opened": 2, "merged": 7, "closed": 1}, "more were merged or closed than were opened"),
                        ({"opened": 8, "merged": 7, "closed": 1}, "as many were opened as were merged or closed")):
        host.week = week
        assert f"<p>Over the last week {words}.</p>" in overview.panel(sorted_out(host))


def test_what_the_host_counted_and_did_not_list_is_said():
    """Mutation: say nothing where the host lists fewer than it counts."""
    host = Host()
    host.add("a", "x")
    host.counted = 1200
    assert "It lists fewer than it counts" in overview.panel(sorted_out(host))
    host.counted = None
    assert "fewer" not in overview.panel(sorted_out(host))


def test_with_nothing_open_the_panel_says_so():
    text = overview.panel(sorted_out(Host()))
    assert "No pull request is open" in text and "<ol" not in text


def test_a_host_that_cannot_be_read_keeps_the_last_answer_and_says_why(monkeypatch):
    """Mutation: empty the panel, and the organisation seems to have nothing open."""
    host = Host()
    host.add("a", "x")
    one = overview.Overview("o", host)
    good = one.now(wait=5)
    assert good["open"] == 1 and good["why"] == ""
    host.error = "not <signed> in"
    monkeypatch.setattr(overview, "FRESH", -1)
    bad = one.now(wait=5)
    assert bad["open"] == 1 and bad["as_of"] == good["as_of"]
    said = overview.panel(bad)
    assert "not &lt;signed&gt; in" in said and "this is from" in said and "<h3>Ready to merge</h3>" in said
    never = overview.Overview("o", host).now(wait=5)
    assert never["as_of"] is None and "no pull request is listed" in overview.panel(never)


def test_the_page_does_not_wait_for_the_host_and_places_the_panel_after_to_do():
    """Mutation: wait for the answer, and the page opens a minute late."""
    answer = threading.Event()
    host = Host()

    def slow(*args):
        assert answer.wait(10)
        return host(*args)

    one = overview.Overview("o", slow)
    try:
        found = one.now()
        assert found["as_of"] is None and "Reading every open pull request" in overview.panel(found)
    finally:
        answer.set()
    assert one.now(wait=5)["as_of"]
    assert splash.dock.ids_in(splash.LAYOUT)[:3] == ["todo", "home", "overview"]
    text = splash.page({**splash.UNREAD, "repositories": None, "overview": sorted_out(organisation())})
    assert '<section data-panel="overview" data-title="Pull requests" data-still>' in text
    assert "<h3>In a stack</h3>" in text
