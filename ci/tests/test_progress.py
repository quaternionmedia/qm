"""`ci/progress.py` cuts the organisation's pull requests into the bars of a
week, a quarter, a year and every year, and says what each span held.

The host is a fake that answers the two queries the reading makes, from pull
requests spread over several years, so no test asks GitHub.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import progress  # noqa: E402
import splash  # noqa: E402

NOW = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)       # a Thursday
PLACES = progress.Places(
    {"hearth": ["performing"], "carlos": ["instruments"], "qm": ["core"], "loose": []},
    {"performing": None, "instruments": "performing", "core": None}, ["performing", "instruments", "core"])
SEARCH = re.compile(r'(\w+): search\(query: "([^"]*)", type: ISSUE, first: (\d+)(?:, after: "(\d+)")?\)')


class Host:
    """What `gh` prints for a set of pull requests, and every query it was given."""

    def __init__(self, founded: str = "2023-05-01T00:00:00Z"):
        self.nodes, self.asked, self.error, self.founded, self.cap = [], [], "", founded, 1000

    def add(self, repo, opened, *, merged="", closed="", updated="", author="me", bot=False, title=None):
        number = len(self.nodes) + 1
        stamp = lambda day: f"{day}T12:00:00Z" if day and "T" not in day else day or None   # noqa: E731
        self.nodes.append({
            "id": f"P{number}", "number": number, "title": title or f"Change {number}", "isDraft": False,
            "state": "MERGED" if merged else "CLOSED" if closed else "OPEN", "createdAt": stamp(opened),
            "mergedAt": stamp(merged), "closedAt": stamp(merged or closed),
            "updatedAt": stamp(updated or merged or closed or opened),
            "author": {"login": author, "__typename": "Bot" if bot else "User"},
            "repository": {"nameWithOwner": f"o/{repo}", "isPrivate": False}})
        return self.nodes[-1]

    def found(self, terms: str) -> list[dict]:
        some = self.nodes
        if between := re.search(r"created:(\S+)\.\.(\S+)", terms):
            some = [n for n in some if between[1] <= n["createdAt"][:10] <= between[2]]
        if since := re.search(r"updated:>=(\S+)", terms):
            some = [n for n in some if n["updatedAt"][:10] >= since[1]]
        return some

    def __call__(self, *args):
        query = args[-1].removeprefix("query=")
        self.asked.append(query)
        if self.error:
            return SimpleNamespace(stdout="", stderr=self.error)
        data = {"viewer": {"login": "me"}, "organization": {"createdAt": self.founded}}
        for alias, terms, first, after in SEARCH.findall(query.replace('\\"', "'")):
            some, start = self.found(terms), int(after or 0)
            listed = some[:self.cap][start:start + int(first)]
            data[alias] = {"issueCount": len(some), "nodes": listed if "nodes" in query else [], "pageInfo": {
                "hasNextPage": start + int(first) < min(len(some), self.cap), "endCursor": str(start + int(first))}}
        return SimpleNamespace(stdout=json.dumps({"data": data}), stderr="")


def several_years() -> Host:
    """Pull requests from 2023 to the last day of 2026, at least one at the
    edge of each bar a scale cuts."""
    host = Host()
    host.add("hearth", "2023-06-01", merged="2023-06-02", title="The first of hearth")
    host.add("qm", "2024-12-31", merged="2025-01-01", title="Opened on the last day of a year")
    host.add("carlos", "2025-03-10", closed="2025-03-11", title="Closed unmerged")
    host.add("qm", "2025-11-03", title="Open and left alone")                       # never changed
    host.add("hearth", "2026-02-14", merged="2026-09-30", title="Merged on the last day of a quarter")
    host.add("carlos", "2026-10-01", merged="2026-10-01", title="Merged on the first day of a quarter")
    host.add("qm", "2026-10-04", merged="2026-10-05", title="Across a week's end")  # a Sunday to a Monday
    host.add("hearth", "2026-11-30", merged="2026-12-01", title="Across a month's end")
    host.add("qm", "2026-12-20", merged="2026-12-28", title="Waited for this week")  # merged on the Monday
    host.add("hearth", "2026-12-29", merged="2026-12-30", title="Opened and merged this week")
    host.add("loose", "2026-12-30", title="Opened this week", author="somebody")
    host.add("qm", "2026-12-29", merged="2026-12-29", author="a-bot", bot=True, title="Bump a dependency")
    host.add("carlos", "2026-12-01", updated="2026-12-29", title="Open, and changed this week")
    return host


def history(host: Host | None = None) -> progress.History:
    return progress.read("o", host or several_years(), NOW)


def seen(scale: str, scope: str = progress.EVERYBODY, at: date | None = None, **more) -> dict:
    return progress.view(history(), scale, scope, PLACES, at, NOW, **more)


def heights(found: dict) -> list[tuple[int, int, int]]:
    return [(bar["opened"], sum(bar["merged"].values()), bar["closed"]) for bar in found["bars"]]


def titles(pulls: list[dict]) -> list[str]:
    return [p["title"] for p in pulls]


def landed(found: dict, which: str = "landed") -> dict[str, list[str]]:
    return {one["family"]: [p["title"] for r in one["repositories"] for p in r["pulls"]] for one in found[which]}


# --- the reading


def test_one_reading_lists_every_pull_request_and_says_what_it_cost():
    """Mutation: read only the year now is in, and the earlier years are lost."""
    host = several_years()
    found = progress.read("o", host, NOW)
    assert len(found.pulls) == len(host.nodes) and found.login == "me" and not found.missing
    # The account and the founding year, every year counted at once, then one page: the years fit one search.
    assert found.requests == len(host.asked) == 3
    assert "created:2023-01-01..2026-12-31" in host.asked[-1]


def test_a_year_past_the_cap_is_read_by_its_months_and_a_month_by_its_days(monkeypatch):
    """Mutation: search a whole year whatever it holds, and all past the cap is lost."""
    monkeypatch.setattr(progress, "CAP", 4)
    monkeypatch.setattr(progress, "PAGE", 3)
    host = Host()
    host.cap = 4
    for n in range(6):
        host.add("qm", f"2026-03-{n % 2 + 1:02d}")      # six in one month, three to a day
    for month in (5, 6, 7, 8, 9):
        host.add("qm", f"2026-{month:02d}-10")
    host.add("hearth", "2025-01-01")
    found = progress.read("o", host, NOW)
    assert sorted(p.number for p in found.pulls) == list(range(1, 13)) and not found.missing
    assert any("created:2026-03-01..2026-03-01" in query for query in host.asked)


def test_what_the_host_counts_and_cannot_list_is_said_to_be_missing(monkeypatch):
    """Mutation: drop the count, and a day with more than the cap reads as complete."""
    monkeypatch.setattr(progress, "CAP", 2)
    host = Host()
    host.cap = 2
    for _ in range(3):
        host.add("qm", "2026-03-01")
    found = progress.read("o", host, NOW)
    assert found.missing == 1
    assert "some pull requests are missing" in progress.panel(progress.view(found, "year", now=NOW))


def test_a_later_reading_asks_only_for_what_changed():
    """Mutation: read all of it again each time, and every reading costs the first one's requests."""
    host = several_years()
    first = progress.read("o", host, NOW)
    host.asked.clear()
    host.nodes[3].update(mergedAt="2027-01-01T09:00:00Z", closedAt="2027-01-01T09:00:00Z",
                         updatedAt="2027-01-01T09:00:00Z")
    host.add("qm", "2027-01-01", title="Opened since")
    later = progress.update(first, "o", host, NOW + timedelta(days=1))
    assert len(host.asked) == 1 and "updated:>=2026-12-30" in host.asked[0]
    by = {p.number: p for p in later.pulls}
    assert len(by) == len(host.nodes) and by[4].merged and by[14].title == "Opened since"


def test_a_host_that_cannot_be_read_is_said_and_the_last_history_stands():
    """Mutation: let the error out, and the page is a stack trace."""
    host = several_years()
    past = progress.Progress("o", host, lambda: PLACES)
    assert past.view(wait=None)["as_of"]
    host.error = "HTTP 401: Bad credentials"
    past.asked.at = None
    found = past.view(wait=None)
    assert found["as_of"] and "401" in found["why"]
    assert "GitHub could not be read" in progress.panel(found, PLACES)
    unread = progress.Progress("o", host, lambda: PLACES).view(wait=None)
    assert unread["as_of"] is None and "no history is drawn" in progress.panel(unread)


# --- the bars of each scale


def test_a_week_is_its_seven_days_and_a_day_ahead_is_marked():
    """Mutation: begin the week on a Sunday, and Monday's merge falls out of it."""
    found = seen("week")
    assert found["span"]["name"] == "Week of 28 December 2026"
    assert [bar["label"] for bar in found["bars"]] == ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    assert heights(found) == [(0, 1, 0), (1, 0, 0), (1, 1, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
    assert [bar["ahead"] for bar in found["bars"]] == [False] * 4 + [True] * 3


def test_a_quarter_is_its_weeks_cut_at_the_quarters_own_edges():
    """Mutation: let the first week run back to its Monday, and September's merge is drawn in October."""
    found = seen("quarter")
    assert found["span"]["name"] == "October to December 2026"
    assert [bar["start"] for bar in found["bars"]][:3] == ["2026-10-01", "2026-10-05", "2026-10-12"]
    assert found["bars"][-1]["start"] == "2026-12-28" and len(found["bars"]) == 14
    assert [bar["label"] for bar in found["bars"] if bar["label"]] == ["Oct", "Nov", "Dec"]
    assert heights(found)[:2] == [(2, 1, 0), (0, 1, 0)]     # the Sunday is the first week's, the Monday the second's
    assert "Merged on the last day of a quarter" not in str(found["landed"])
    assert "Merged on the last day of a quarter" in str(seen("quarter", at=date(2026, 9, 30))["landed"])


def test_a_year_is_its_twelve_months():
    """Mutation: cut a month at thirty days, and a merge on the first lands in the month before."""
    found = seen("year")
    assert found["span"]["name"] == "2026" and len(found["bars"]) == 12
    by = dict(zip((bar["label"] for bar in found["bars"]), heights(found)))
    assert by["Feb"] == (1, 0, 0) and by["Sep"] == (0, 1, 0) and by["Oct"] == (2, 2, 0)
    assert by["Nov"] == (1, 0, 0) and by["Dec"] == (4, 3, 0)
    earlier = seen("year", at=date(2025, 6, 1))
    assert dict(zip((bar["label"] for bar in earlier["bars"]), heights(earlier)))["Jan"] == (0, 1, 0)
    assert dict(zip((bar["label"] for bar in earlier["bars"]), heights(earlier)))["Mar"] == (1, 0, 1)


def test_every_year_runs_from_the_first_pull_request_to_now():
    """Mutation: begin at the year now is in, and the organisation has no past."""
    found = seen("all")
    assert found["span"]["name"] == "2023 to 2026" and found["span"]["during"] == "Since 2023"
    assert [bar["label"] for bar in found["bars"]] == ["2023", "2024", "2025", "2026"]
    assert heights(found) == [(1, 1, 0), (1, 0, 0), (2, 1, 1), (8, 6, 0)]
    assert found["span"]["earlier"] is None and found["span"]["later"] is None


def test_a_day_is_the_readers_own_and_not_the_hosts():
    """Mutation: cut the instant's first ten characters, and a late evening lands on the wrong day."""
    host = Host()
    host.add("qm", "2026-12-28T23:30:00Z", merged="2026-12-29T23:30:00Z")
    east = datetime(2026, 12, 31, 12, tzinfo=timezone(timedelta(hours=2)))
    found = progress.view(progress.read("o", host, east), "week", places=PLACES, now=east)
    assert heights(found)[:3] == [(0, 0, 0), (1, 0, 0), (0, 1, 0)]


def test_a_span_can_be_stepped_back_and_forward_and_never_past_today():
    """Mutation: offer Later on the span that holds today, and it opens on nothing."""
    now, back = seen("week")["span"], seen("week", at=date(2026, 12, 27))["span"]
    assert now["earlier"] == "2026-12-27" and now["later"] is None
    assert back["name"] == "Week of 21 December 2026" and back["later"] == "2026-12-28"
    assert seen("year", at=date(2023, 6, 1))["span"]["earlier"] is None      # no pull request is older


# --- what a span held, in words


def test_what_landed_is_named_by_title_under_its_family():
    """Mutation: key a family by the repository's last family, and hearth's work is nobody's."""
    found = seen("week")
    assert landed(found) == {"performing": ["Opened and merged this week"], "core": ["Waited for this week"]}
    assert found["families"] == ["performing", "core"]
    assert found["bars"][0]["merged"] == {"core": 1} and found["bars"][2]["merged"] == {"performing": 1}


def test_what_was_settled_after_a_wait_and_what_is_untouched_are_told_apart():
    """Mutation: call everything open untouched, and a pull request changed yesterday is named as left."""
    found = seen("week")
    assert titles(found["settled"]) == ["Waited for this week"] and found["settled"][0]["said"] == "merged"
    assert landed(found, "untouched") == {"core": ["Open and left alone"]}
    assert found["untouched"][0]["repositories"][0]["pulls"][0]["said"] == "last changed over a year ago"
    year = seen("year", at=date(2025, 6, 1))
    assert titles(year["settled"]) == ["Opened on the last day of a year"]


def test_the_sentence_says_which_way_the_span_went():
    """Mutation: compare merged alone with opened, and a span that closed more than it opened reads as falling behind."""
    assert seen("week")["trend"] == "as many were opened as were merged or closed"
    assert seen("year")["trend"] == "more were opened than were merged or closed"
    assert seen("quarter", at=date(2025, 1, 15))["trend"] == "more were merged or closed than were opened"
    assert seen("week", at=date(2024, 6, 5))["trend"] == "no pull request was opened, merged or closed"


def test_a_bots_updates_are_in_no_bar_and_no_list_and_the_panel_says_so():
    """Mutation: count a bot's merges, and a week of updates reads as a week of work."""
    found = seen("week")
    assert found["bots"] and "Bump a dependency" not in json.dumps(found)
    assert "Dependency updates from a bot are left out" in progress.panel(found, PLACES)
    assert not seen("week", at=date(2026, 12, 14))["bots"]


# --- whose pull requests


def test_a_scope_is_the_organisation_a_family_a_repository_or_the_reader():
    """Mutation: match a family by its own name alone, and the families within performing fall out of it."""
    assert landed(seen("year", progress.FAMILY + "performing")).keys() == {"performing", "instruments"}
    assert landed(seen("year", progress.FAMILY + "instruments")).keys() == {"instruments"}
    assert landed(seen("all", progress.REPOSITORY + "carlos")) == {
        "instruments": ["Merged on the first day of a quarter"]}
    assert seen("week", progress.MINE)["opened"] == 1 and seen("week")["opened"] == 2
    assert seen("week", progress.FAMILY + progress.NO_FAMILY)["opened"] == 1
    with pytest.raises(ValueError):
        seen("week", "nobody")


# --- what the corpus holds in writing


def corpus(tmp_path: Path) -> Path:
    (tmp_path / "perspectives").mkdir()
    (tmp_path / "docs" / "projects" / "hearth").mkdir(parents=True)
    (tmp_path / "perspectives" / "README.md").write_text("# How to write one\n", encoding="utf-8")
    (tmp_path / "perspectives" / "2026-12-29-a-week.md").write_text("# What a week taught\n", encoding="utf-8")
    (tmp_path / "perspectives" / "2025-02-01-older.md").write_text("# An older one\n", encoding="utf-8")
    (tmp_path / "docs" / "projects" / "hearth" / "retrospective-1.0.md").write_text(
        "# Retrospective: hearth 1.0\n\n**Date:** 2026-11-15, in hearth\n", encoding="utf-8")
    return tmp_path


def test_a_written_retrospective_is_linked_where_its_date_is_in_the_span(tmp_path):
    """Mutation: list every one the corpus holds, and a week links to a year of them."""
    root = corpus(tmp_path)
    assert [one["title"] for one in seen("week", root=root)["written"]] == ["What a week taught"]
    assert [one["title"] for one in seen("year", root=root)["written"]] == [
        "Retrospective: hearth 1.0", "What a week taught"]
    assert [one["title"] for one in seen("year", progress.REPOSITORY + "hearth", root=root)["written"]] == [
        "Retrospective: hearth 1.0"]
    assert not seen("year", progress.REPOSITORY + "qm", root=root)["written"]
    assert "perspectives/2026-12-29-a-week.md" in progress.panel(seen("week", root=root), PLACES)
    assert "holds no retrospective dated in this span" in progress.panel(seen("week", at=date(2024, 6, 5), root=root))


def test_the_corpus_own_retrospectives_are_found():
    """Mutation: look for them in a folder the corpus does not have, and none is ever linked."""
    found = progress.written(date(2026, 1, 1), date(2027, 1, 1), progress.EVERYBODY, PLACES)
    assert {"docs/projects/alfred/retrospective-0.3.0.md"} <= {one["path"] for one in found}
    assert any(one["path"].startswith("perspectives/") for one in found)


# --- the panel


def test_the_bars_are_drawn_to_one_scale_with_a_fill_to_each_family():
    """Mutation: scale each bar to itself, and every bar is as tall as the drawing."""
    found = seen("all")
    drawn = progress.chart(found)
    tall = sorted(float(h) for h in re.findall(r'class="came"[^>]* height="([\d.]+)"', drawn))
    assert tall[-1] == progress.HIGH and tall[0] < progress.HIGH / 4
    assert drawn.count('<g class="bar">') == 4
    assert 'class="landed" data-family="performing"' in drawn and 'class="shut"' in drawn
    assert "merged in instruments" in drawn and "closed without merging" in drawn and ">opened<" in drawn


def test_a_held_scale_draws_a_quiet_span_low_and_a_full_one_to_the_top():
    """Mutation: take this span's tallest bar whatever was asked, and a week
    with one pull request is drawn as tall as the busiest day there has been;
    count a bot's, and the busiest day is one no bar draws."""
    host = several_years()
    for _ in range(3):
        host.add("qm", "2026-03-04", merged="2026-03-04")
    host.add("qm", "2026-03-04", merged="2026-03-04", author="a-bot", bot=True)
    past = progress.read("o", host, NOW)
    tall = lambda found: max(float(h) for h in re.findall(   # noqa: E731
        r'class="came"[^>]* height="([\d.]+)"', progress.chart(found)))
    quiet = progress.view(past, "week", progress.EVERYBODY, PLACES, None, NOW)
    assert quiet["top"] == 3 and not quiet["held"] and tall(quiet) == progress.HIGH
    held = progress.view(past, "week", progress.EVERYBODY, PLACES, None, NOW, held=True)
    assert held["held"] and tall(held) == progress.HIGH / 3
    full = progress.view(past, "week", progress.EVERYBODY, PLACES, date(2026, 3, 4), NOW, held=True)
    assert tall(full) == progress.HIGH
    assert progress.view(past, "quarter", at=date(2026, 3, 4), now=NOW)["top"] == 3
    assert progress.view(past, "year", at=date(2026, 3, 4), now=NOW)["top"] == 4      # December 2026
    assert not progress.view(past, "all", now=NOW, held=True)["held"]                # every year is one span


def test_the_panel_offers_both_scales_and_says_which_is_drawn():
    """Mutation: drop `top` from what a page may ask, and the press draws the
    span's own scale and marks it chosen."""
    past = progress.Progress("o", several_years(), lambda: PLACES)
    past.view(wait=None)
    first = past.drawn({})
    assert 'aria-label="What a full-height bar stands for"' in first and "Full height is" in first
    assert 'data-progress-top="span" aria-pressed="true">this span\'s busiest day<' in first.replace("&#x27;", "'")
    assert 'data-progress-top="held" aria-pressed="false">the busiest day of any week<' in first
    asked = past.drawn({"top": ["held"], "scale": ["year"]})
    assert 'data-progress-top="held" aria-pressed="true">the busiest month of any year<' in asked
    assert "data-progress-top" not in past.drawn({"top": ["held"], "scale": ["all"]})
    assert 'data-progress-top="held" aria-pressed="false"' in past.drawn({"top": ["nonsense"]})


def test_the_first_reading_is_said_to_be_under_way():
    """Mutation: drop `data-running`, and the page waits for its next reading
    to draw what GitHub has already answered; mark a page that keeps no
    history, and it asks each second for what never comes."""
    assert re.search(r'<p class="note wait" data-running><span class="dots"></span>Reading the history',
                     progress.panel({"as_of": None, "why": ""}))
    assert "Reading the history" in progress.panel(None) and "data-running" not in progress.panel(None)
    assert "data-running" not in progress.panel(seen("week"))
    assert "data-running" not in progress.panel({"as_of": None, "why": "no network"})


def test_no_bar_states_a_figure_until_figures_are_asked_for():
    """Mutation: write each bar's counts in what it says, and the panel states figures again."""
    found = seen("week")
    said = re.findall(r"<title>([^<]*)</title>", progress.chart(found))
    assert said[0] == "Monday 28 December: merged in core. More were merged or closed than were opened."
    assert said[3] == "Thursday 31 December: no pull request was opened, merged or closed."
    assert said[4] == "Friday 1 January: still to come."
    assert not any(re.search(r"\d+ (opened|merged|closed)", one) for one in said)
    asked = re.findall(r"<title>([^<]*)</title>", progress.chart(found, figures=True))
    assert asked[2] == "Wednesday 30 December: 1 opened, 1 merged, 1 in performing, 0 closed without merging."


def numbers_shown(text: str) -> list[str]:
    """Each figure the panel shows a person, outside a link, a date and a drawing's own geometry."""
    text = re.sub(r"<svg.*?</svg>|<a .*?</a>|<time.*?</time>|<option.*?</option>|<[^>]+>", " ", text, flags=re.S)
    text = re.sub(r"\b\d{1,2} (?:%s)\b|\b(?:19|20)\d\d\b" % "|".join(progress.MONTHS), " ", text)
    return re.findall(r"\d+", text)


def test_the_panel_states_no_count():
    """Mutation: head a list with how many it holds, and this names the figure."""
    assert numbers_shown("<p>12 landed</p><h3>Week of 28 December 2026</h3>") == ["12"]
    for scale in progress.SCALES:
        assert not numbers_shown(progress.panel(seen(scale), PLACES)), scale


def test_the_panel_names_the_span_the_scope_and_every_choice():
    """Mutation: leave the chosen span unmarked, and nothing says which is drawn."""
    text = progress.panel(seen("quarter", progress.FAMILY + "performing"), PLACES)
    assert '<h3>October to December 2026</h3>' in text
    assert "Pull requests of the performing family, by the week each was opened, merged or closed." in text
    assert 'data-progress-scale="quarter" aria-pressed="true"' in text
    assert 'data-progress-scale="week" aria-pressed="false"' in text
    assert '<option value="family:performing" selected>' in text and '<option value="repo:hearth">' in text
    assert 'data-progress-at="2026-09-30">Earlier' in text and 'aria-disabled="true">Later' in text
    assert "#10 Opened and merged this week" in text and "https://github.com/o/hearth/pull/10" in text


def test_a_long_list_is_folded_after_its_first_lines():
    """Mutation: list every one, and the panel is as long as the organisation's history."""
    host = Host()
    for n in range(progress.SHOWN + 2):
        host.add("qm", "2026-12-01", merged="2026-12-29", title=f"Left {n}")
    text = progress.panel(progress.view(history(host), "week", places=PLACES, now=NOW), PLACES)
    shown, folded = text.split("<h3>Settled after a wait</h3>")[1].split("<details", 1)
    assert "Left 5" in shown and "Left 6" not in shown and "Left 6" in folded and "The rest" in folded


def test_what_the_host_wrote_is_escaped():
    """Mutation: write a title as it came, and a pull request can put markup on the page."""
    host = Host()
    host.add("qm", "2026-12-29", merged="2026-12-30", title="<script>alert(1)</script>")
    text = progress.panel(progress.view(history(host), "week", places=PLACES, now=NOW), PLACES)
    assert "<script>" not in text and "&lt;script&gt;" in text


def test_the_page_asked_for_a_view_gets_it_and_nonsense_gets_the_first():
    """Mutation: trust what a page asks for, and a mistyped scale is a server error."""
    past = progress.Progress("o", several_years(), lambda: PLACES)
    past.view(wait=None)
    assert "<h3>2023 to 20" in past.drawn({"scale": ["all"], "scope": ["repo:hearth"]})
    assert "<h3>Week of " in past.drawn({"scale": ["decade"], "scope": ["nobody"], "at": ["soon"]})
    assert "<h3>2025</h3>" in past.drawn({"scale": ["year"], "at": ["2025-06-01"]})


# --- on the page


def test_the_page_has_the_panel_placed_and_served():
    """Mutation: leave the panel out of the arrangement, and the page refuses to be drawn."""
    text = splash.page({**splash.UNREAD, "repositories": None, "progress": seen("week")})
    assert 'data-panel="progress" data-title="Progress" data-still' in text
    assert "<h3>Week of 28 December 2026</h3>" in text and 'src="/progress.js"' in text
    assert "progress" in splash.dock.ids_in(splash.LAYOUT)
    waiting = splash.page({**splash.UNREAD, "repositories": None})
    assert "Reading the history of every pull request on GitHub" in waiting


def test_the_server_answers_for_another_span():
    """Mutation: drop the route, and every press on the panel is answered with not here."""
    import threading
    import urllib.request
    past = progress.Progress("o", several_years(), lambda: PLACES)
    past.view(wait=None)
    server = splash.Server(("127.0.0.1", 0), splash.handler(None, {}, None, past=past))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        with urllib.request.urlopen(f"{base}{progress.ROUTE}?scale=year&at=2025-06-01", timeout=10) as answer:
            assert "<h3>2025</h3>" in answer.read().decode()
        with urllib.request.urlopen(f"{base}/progress.js", timeout=10) as answer:
            assert "data-progress" in answer.read().decode()
    finally:
        server.shutdown()
        server.server_close()


def test_no_text_the_panel_shows_calls_anything_a_thing():
    """Mutation: head a list "Things that landed", and this names the file."""
    import test_welcome
    for name in ("ci/progress.py", "ci/assets/progress.js"):
        found = test_welcome.texts(CI_DIR.parent / name)
        assert found, name
        assert not [text for text in found if test_welcome.vague(text)], name
