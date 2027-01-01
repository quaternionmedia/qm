"""What has landed, drawn over a span of time and said in words beside it.

The splash page's Progress panel. A person picks a span, which is a week, a
quarter, a year or every year, and whose pull requests to look at, which is the
organisation's, a family's, a repository's or their own. The panel draws what
was opened against what was merged or closed, a bar to each day, week, month or
year of the span and a colour to each family, and says beneath it what landed,
what was settled after a wait, what is open and unchanged since before the span,
and what the corpus holds in writing from the same span.

**What it reads.** Every pull request the organisation has had, from the host,
once in the life of this process: a search cut into spans of dates, because
the host lists no more than `CAP` results of a search. After that it asks only
for what changed since its last reading. The answer is kept in this process and
written nowhere, because it may name private repositories.

**What it shows.** No count. A bar's height is an amount and carries no
figure, and the lists name each pull request by its own title. The tallest
bar of a span fills the drawing, or, where a person asks, the tallest bar of
every span of that kind does, so a quiet span is drawn low beside a full one. `view` keeps the
figures, and `FIGURES` puts them in what a bar says when it is pointed at.

**Who else reads it.** `view` answers for any span and any of those four
scopes, so another panel asks it what one person landed in a month and draws
that its own way.

**What it cannot see.** A commit that reached a default branch with no pull
request. What a pull request changed or how large it was. Whether an unchanged
pull request was touched and left again inside a span that has ended: the host
says when it last changed and nothing before that.
"""

from __future__ import annotations

import html
import json
import re
import sys
from bisect import bisect_right
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assigned  # noqa: E402
import kept  # noqa: E402
import manage  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FRESH = 900         # seconds an answer stands
AGAIN = 60          # and a failure, before the host is asked again
WAIT = 60           # seconds one request may take
PAGE = 100          # pull requests in one page of a search
CAP = 1000          # results the host lists of one search
SHOWN = 6           # of a list's lines, before the rest are folded away
FIGURES = False     # whether a bar that is pointed at states its figures
NO_FAMILY = "in no family"
SCALES = ("week", "quarter", "year", "all")
EVERYBODY, MINE, FAMILY, REPOSITORY = "all", "mine", "family:", "repo:"

SCOPE = "is:pr org:{org}"
FIELDS = ("id number title isDraft state createdAt mergedAt closedAt updatedAt "
          "author { login __typename } repository { nameWithOwner isPrivate }")
WRITTEN = (("perspectives", "*.md"), ("docs/projects", "*/retrospective*.md"))
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
DATE_ROW = re.compile(r"^\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _gh(*args: str) -> SimpleNamespace:
    """`gh` as `manage` runs a command: no window, no prompt, and an end."""
    _, out, err = manage.run(["gh", *args], WAIT)
    return SimpleNamespace(stdout=out, stderr=err)


@dataclass(frozen=True)
class Pull:
    """One pull request, open or not, as the host listed it at one moment."""

    id: str
    repo: str
    number: int
    title: str = ""
    author: str = ""
    bot: bool = False
    created: str = ""
    merged: str = ""
    closed: str = ""
    updated: str = ""
    private: bool = False

    @classmethod
    def from_host(cls, node: dict) -> "Pull":
        repository, author = node.get("repository") or {}, node.get("author") or {}
        return cls(
            id=str(node.get("id", "")), repo=str(repository.get("nameWithOwner", "?")),
            number=int(node.get("number", 0)), title=str(node.get("title", "")),
            author=str(author.get("login", "")), bot=author.get("__typename") == "Bot",
            created=str(node.get("createdAt") or ""), merged=str(node.get("mergedAt") or ""),
            closed=str(node.get("closedAt") or ""), updated=str(node.get("updatedAt") or ""),
            private=bool(repository.get("isPrivate", False)))

    @property
    def name(self) -> str:
        return self.repo.split("/")[-1]

    @property
    def url(self) -> str:
        return f"https://github.com/{self.repo}/pull/{self.number}"


@dataclass
class History:
    """Every pull request the host listed, who asked, when, in how many
    requests, and how many it counted and did not list."""

    login: str
    pulls: list[Pull]
    as_of: datetime
    requests: int = 0
    missing: int = 0


@dataclass
class Places:
    """Which families a repository is in, which family sits within which, and
    the families in the order the map draws them."""

    families: dict[str, list[str]] = field(default_factory=dict)
    within: dict[str, str | None] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)

    @classmethod
    def from_systems(cls, joined: dict) -> "Places":
        return cls({s["id"]: list(s["family"]) for s in joined["systems"]},
                   {f["name"]: f.get("within") for f in joined["families"]},
                   [f["name"] for f in joined["families"]])

    def first(self, repo: str) -> str:
        """The family a repository's bar is coloured for."""
        return (self.families.get(repo) or [NO_FAMILY])[0]

    def holds(self, family: str, repo: str) -> bool:
        """Whether a repository is in a family, or in one that sits within it."""
        for name in self.families.get(repo) or []:
            seen: list[str | None] = []
            while name and name not in seen:
                if name == family:
                    return True
                seen.append(name)
                name = self.within.get(name)
        return False


# --- asking the host


def _search(terms: str, rest: str) -> str:
    return f"search(query: {json.dumps(terms)}, type: ISSUE, {rest}"


def _between(first: date, last: date) -> str:
    return f"created:{first:%Y-%m-%d}..{last:%Y-%m-%d}"


def counting(org: str, spans: list[tuple[date, date]]) -> str:
    """How many pull requests were opened in each span, in one request."""
    scope = SCOPE.format(org=org)
    return ("{ viewer { login } organization(login: " + json.dumps(org) + ") { createdAt } " + " ".join(
        f"s{i}: " + _search(f"{scope} {_between(*span)}", "first: 1) { issueCount }")
        for i, span in enumerate(spans)) + " }")


def listing(org: str, terms: str, cursor: str | None) -> str:
    """One page of the pull requests a search finds."""
    after = f", after: {json.dumps(cursor)}" if cursor else ""
    return ("{ found: " + _search(f"{SCOPE.format(org=org)} {terms}", f"first: {PAGE}{after}) "
            f"{{ issueCount pageInfo {{ hasNextPage endCursor }} nodes {{ ... on PullRequest {{ {FIELDS} }} }} }}") + " }")


def _data(done) -> dict:
    try:
        reply = json.loads(done.stdout)
    except (json.JSONDecodeError, TypeError):
        reply = None
    data = reply.get("data") if isinstance(reply, dict) else None
    if not isinstance(data, dict):
        raise assigned.Unreadable((done.stderr or "").strip() or "no data in the reply")
    return data


def _years(first: int, last: int) -> list[tuple[date, date]]:
    return [(date(year, 1, 1), date(year, 12, 31)) for year in range(first, last + 1)]


def _finer(span: tuple[date, date]) -> list[tuple[date, date]]:
    """A year as its months, a month as its days, and a day as itself."""
    first, last = span
    if first.month != last.month:
        starts = [date(first.year, month, 1) for month in range(1, 13)]
        return [(start, (starts[i + 1] if i < 11 else date(first.year + 1, 1, 1)) - timedelta(days=1))
                for i, start in enumerate(starts)]
    return [(first + timedelta(days=n),) * 2 for n in range((last - first).days + 1)] if first != last else [span]


class _Asking:
    """The host, and how many requests it has been sent."""

    def __init__(self, org: str, ask) -> None:
        self.org, self.ask, self.requests = org, ask, 0

    def __call__(self, query: str) -> dict:
        self.requests += 1
        return _data(self.ask("api", "graphql", "-f", "query=" + query))

    def pages(self, terms: str) -> tuple[list[Pull], int]:
        """Every page of one search, and how many the host counted."""
        pulls, cursor, counted = [], None, 0
        while True:
            result = self(listing(self.org, terms, cursor)).get("found")
            if not isinstance(result, dict):
                raise assigned.Unreadable("the reply carries no pull requests")
            counted = int(result.get("issueCount") or 0)
            nodes = [node for node in result.get("nodes") or [] if node]
            pulls.extend(Pull.from_host(node) for node in nodes)
            page = result.get("pageInfo") or {}
            if not (nodes and page.get("hasNextPage") and page.get("endCursor")):
                return pulls, counted
            cursor = str(page["endCursor"])


def read(org: str, ask=_gh, now: datetime | None = None) -> History:
    """Every pull request the organisation has had. The years are counted in
    one request, a year past the cap is counted by its months and a month by
    its days, and neighbours that fit under the cap together are one search."""
    now, host = now or datetime.now().astimezone(), _Asking(org, ask)
    data = host(counting(org, [(date(now.year, 1, 1), date(now.year, 12, 31))]))
    login = str((data.get("viewer") or {}).get("login", ""))
    founded = str((data.get("organization") or {}).get("createdAt") or "")[:4]
    if not login or not founded.isdigit():
        raise assigned.Unreadable("the reply names no account or no organisation")
    waiting, sized = _years(int(founded), now.year), []
    while waiting:
        data = host(counting(org, waiting))
        counts = [int((data.get(f"s{i}") or {}).get("issueCount") or 0) for i in range(len(waiting))]
        again = []
        for span, count in zip(waiting, counts):
            if count > CAP and (finer := _finer(span)) != [span]:
                again += finer
            elif count:
                sized.append((span, count))
        waiting = again
    searches: list[list] = []
    for span, count in sorted(sized):
        if searches and searches[-1][2] + count <= CAP:
            searches[-1][1], searches[-1][2] = span[1], searches[-1][2] + count
        else:
            searches.append([span[0], span[1], count])
    found, missing = {}, 0
    for first, last, _ in searches:
        pulls, counted = host.pages(_between(first, last))
        found.update((p.id, p) for p in pulls)
        missing += max(counted - len(pulls), 0)
    return History(login, list(found.values()), now, host.requests, missing)


def update(history: History, org: str, ask=_gh, now: datetime | None = None) -> History:
    """The same history with what changed since it was read. Where more changed
    than one search lists, all of it is read again."""
    now, host = now or datetime.now().astimezone(), _Asking(org, ask)
    since = history.as_of.astimezone(timezone.utc) - timedelta(days=1)
    pulls, counted = host.pages(f"updated:>={since:%Y-%m-%d}")
    if counted > len(pulls):
        return read(org, ask, now)
    found = {p.id: p for p in history.pulls}
    found.update((p.id, p) for p in pulls)
    return History(history.login, list(found.values()), now, host.requests, history.missing)


# --- a span, and the bars it is cut into


def _month(day: date, add: int = 0) -> date:
    months = day.year * 12 + day.month - 1 + add
    return date(months // 12, months % 12 + 1, 1)


def _dm(day: date) -> str:
    return f"{day.day} {MONTHS[day.month - 1]}"


def span(scale: str, at: date, first: int | None = None, today: date | None = None) -> dict:
    """The span of one scale that holds a day, and its bars. `first` is the
    year the `all` scale begins with, and `today` the day it ends with. A bar
    is (first day, the day after its last, its label, its name)."""
    today = today or at
    if scale == "week":
        start = at - timedelta(days=at.weekday())
        end = start + timedelta(days=7)
        bars = [(day, day + timedelta(days=1), DAYS[day.weekday()][:3], f"{DAYS[day.weekday()]} {_dm(day)}")
                for day in (start + timedelta(days=n) for n in range(7))]
        name = f"Week of {_dm(start)} {start.year}"
        during = f"In the week of {_dm(start)} {start.year}"
    elif scale == "quarter":
        start = date(at.year, (at.month - 1) // 3 * 3 + 1, 1)
        end = _month(start, 3)
        bars, day, month = [], start, 0
        while day < end:
            after = min(day + timedelta(days=7 - day.weekday()), end)
            # A label on the first week that begins in each month, so a narrow panel has room for each.
            label, month = (MONTHS[day.month - 1][:3], day.month) if day.month != month else ("", month)
            bars.append((day, after, label, f"the week of {_dm(day)}"))
            day = after
        name = f"{MONTHS[start.month - 1]} to {MONTHS[start.month + 1]} {start.year}"
        during = f"From {name}"
    elif scale == "year":
        start, end = date(at.year, 1, 1), date(at.year + 1, 1, 1)
        bars = [(_month(start, n), _month(start, n + 1), MONTHS[n][:3], f"{MONTHS[n]} {at.year}") for n in range(12)]
        name, during = str(at.year), f"In {at.year}"
    elif scale == "all":
        first = min(first or today.year, today.year)
        start, end = date(first, 1, 1), date(today.year + 1, 1, 1)
        bars = [(date(year, 1, 1), date(year + 1, 1, 1), str(year), str(year)) for year in range(first, today.year + 1)]
        name = str(first) if first == today.year else f"{first} to {today.year}"
        during = f"Since {first}"
    else:
        raise ValueError(f"no scale is called {scale!r}; there are {', '.join(SCALES)}")
    return {"scale": scale, "start": start, "end": end, "bars": bars, "name": name, "during": during,
            "earlier": None if scale == "all" else start - timedelta(days=1),
            "later": None if scale == "all" or end > today else end}


# --- what a span holds


def _day(text: str, zone) -> date | None:
    """The day an instant fell on, where the reader is."""
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(zone).date() if text else None


def scoped(pulls: list[Pull], scope: str, login: str, places: Places) -> list[Pull]:
    """The pull requests of one scope: everybody's, one account's own, a
    family's, or a repository's."""
    if scope == EVERYBODY:
        return list(pulls)
    if scope == MINE:
        return [p for p in pulls if p.author == login]
    if scope.startswith(FAMILY):
        family = scope[len(FAMILY):]
        if family == NO_FAMILY:
            return [p for p in pulls if not places.families.get(p.name)]
        return [p for p in pulls if places.holds(family, p.name)]
    if scope.startswith(REPOSITORY):
        return [p for p in pulls if p.name == scope[len(REPOSITORY):]]
    raise ValueError(f"no scope is called {scope!r}")


def written(start: date, end: date, scope: str, places: Places, root: Path = ROOT) -> list[dict]:
    """The retrospectives the corpus holds that are dated in a span: every
    perspective where the scope is everybody's, and a project's own where the
    scope holds that project."""
    found = []
    for folder, pattern in WRITTEN:
        for path in sorted((root / folder).glob(pattern)):
            project = path.parent.name if folder != "perspectives" else ""
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            dated = DATED.match(path.name) or DATE_ROW.search(text)
            if not dated or path.name == "README.md":
                continue
            day = date.fromisoformat(dated.group(1))
            mine = (scope in (EVERYBODY, MINE) if not project else scope in (EVERYBODY, MINE, REPOSITORY + project)
                    or scope.startswith(FAMILY) and places.holds(scope[len(FAMILY):], project))
            if start <= day < end and mine:
                title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), path.stem)
                found.append({"day": day.isoformat(), "title": title, "project": project,
                              "path": path.relative_to(root).as_posix()})
    return sorted(found, key=lambda one: (one["day"], one["path"]))


def _one(pull: Pull, said: str = "") -> dict:
    return {"repo": pull.name, "number": pull.number, "title": pull.title, "url": pull.url, "said": said}


def _by_family(pulls: list[tuple[Pull, str]], places: Places) -> list[dict]:
    """Pull requests under their family and then their repository, the
    families in the order the map draws them."""
    found: dict[str, dict[str, list[dict]]] = {}
    for pull, said in pulls:
        found.setdefault(places.first(pull.name), {}).setdefault(pull.name, []).append(_one(pull, said))
    names = [name for name in [*places.order, *sorted(found)] if name in found and name != NO_FAMILY]
    return [{"family": name, "repositories": [{"id": repo, "pulls": some} for repo, some in
                                              sorted(found[name].items(), key=lambda pair: pair[0].lower())]}
            for name in [*dict.fromkeys(names), *([NO_FAMILY] if NO_FAMILY in found else [])]]


def _ago(day: date | None, today: date) -> str:
    """How long since a day, in words and no figure."""
    days = (today - day).days if day else 0
    return ("today" if days <= 0 else "this week" if days <= 7 else "in the last month" if days <= 30 else
            "over a month ago" if days < 60 else "months ago" if days < 365 else
            "over a year ago" if days < 730 else "years ago")


def _unit(day: date, scale: str):
    """The bar a day falls in, in whichever span of a scale holds that day."""
    if scale == "week":
        return day
    if scale == "quarter":      # a week, cut where its quarter begins
        return max(day - timedelta(days=day.weekday()), date(day.year, (day.month - 1) // 3 * 3 + 1, 1))
    return (day.year, day.month) if scale == "year" else day.year


def tallest(days: list[tuple], scale: str) -> int:
    """The most one bar of a scale has held, opened or settled, in any span."""
    came: dict = {}
    went: dict = {}
    for pull, created, merged, closed, _ in days:
        if pull.bot:
            continue
        for day, into in ((created, came), (merged or closed, went)):
            if day:
                into[_unit(day, scale)] = into.get(_unit(day, scale), 0) + 1
    return max([*came.values(), *went.values()], default=0)


def view(history: History, scale: str = "week", scope: str = EVERYBODY, places: Places | None = None,
         at: date | None = None, now: datetime | None = None, root: Path = ROOT, held: bool = False) -> dict:
    """What one span held for one scope: its bars, and what landed, what was
    settled after a wait, and what is open and unchanged since before it.
    A bot's pull requests are in none of it, and `bots` says whether any fell
    in the span. Days are the reader's own, by the zone of `now`. `top` is the
    most any bar of this scale has held for this scope, and `held` whether the
    bars are to be drawn against it and not against this span's own tallest."""
    places, now = places or Places(), now or datetime.now().astimezone()
    today, zone = now.date(), now.tzinfo
    mine = scoped(history.pulls, scope, history.login, places)
    days = [(p, _day(p.created, zone), _day(p.merged, zone), _day(p.closed, zone), _day(p.updated, zone))
            for p in mine]
    first = min((created.year for _, created, *_ in days if created), default=today.year)
    found = span(scale, at or today, first, today)
    start, end = found["start"], found["end"]
    starts = [bar[0] for bar in found["bars"]]

    def bar(day: date | None) -> int | None:
        return bisect_right(starts, day) - 1 if day and start <= day < end else None
    bars = [{"label": label, "name": name, "start": first_day.isoformat(), "ahead": first_day > today,
             "opened": 0, "closed": 0, "merged": {}} for first_day, _, label, name in found["bars"]]
    landed, settled, untouched, bots = [], [], [], False
    for pull, created, merged, closed, updated in sorted(days, key=lambda one: (one[2] or one[3] or one[1] or today,
                                                                                one[0].repo.lower(), one[0].number)):
        came, went = bar(created), bar(merged or closed)
        if pull.bot:
            bots = bots or came is not None or went is not None
            continue
        if came is not None:
            bars[came]["opened"] += 1
        if went is not None:
            if merged:
                family = places.first(pull.name)
                bars[went]["merged"][family] = bars[went]["merged"].get(family, 0) + 1
                landed.append((pull, ""))
            else:
                bars[went]["closed"] += 1
            if created and created < start:
                settled.append((pull, "merged" if merged else "closed without merging"))
        if created and created < start and not (merged or closed) and updated and updated < start:
            untouched.append((updated, pull))
    opened = sum(b["opened"] for b in bars)
    went = sum(b["closed"] + sum(b["merged"].values()) for b in bars)
    trend = ("no pull request was opened, merged or closed" if not opened + went else
             "more were merged or closed than were opened" if went > opened else
             "more were opened than were merged or closed" if opened > went else
             "as many were opened as were merged or closed")
    drawn = {name for b in bars for name in b["merged"]}
    return {
        "as_of": history.as_of.isoformat(timespec="seconds"), "why": "", "login": history.login,
        "scale": scale, "scope": scope, "missing": history.missing,
        "top": tallest(days, scale), "held": held and scale != "all",
        "span": {"name": found["name"], "during": found["during"], "start": start.isoformat(),
                 "end": end.isoformat(), "at": (at or today).isoformat(),
                 "earlier": found["earlier"].isoformat() if found["earlier"] and found["earlier"].year >= first else None,
                 "later": found["later"].isoformat() if found["later"] else None},
        "bars": bars, "opened": opened, "merged": len(landed), "closed": went - len(landed), "trend": trend,
        "families": [name for name in [*places.order, NO_FAMILY] if name in drawn],
        "landed": _by_family(landed, places), "settled": [_one(p, said) for p, said in settled],
        "untouched": _by_family([(p, f"last changed {_ago(updated, today)}") for updated, p in sorted(
            untouched, key=lambda one: (one[0], one[1].repo.lower(), one[1].number))], places),
        "written": written(start, end, scope, places, root), "bots": bots,
        "repositories": sorted({p.name for p in history.pulls if not p.bot}, key=str.lower),
    }


# --- the panel

HIGH, SLOT, GAP = 150, 40, 2    # the drawing's height, a bar's room, and the room between two fills
UNITS = {"week": "day", "quarter": "week", "year": "month", "all": "year"}
TOPS = ("span", "held")     # what a full-height bar stands for: this span's busiest, or the busiest of any
SCALE_NAMES = {"week": "Week", "quarter": "Quarter", "year": "Year", "all": "Every year"}
ROUTE = "/progress.html"


def _in(family: str) -> str:
    return "no family" if family == NO_FAMILY else family


def _and(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _said(bar: dict, figures: bool, order: list[str]) -> str:
    """What a bar says when it is pointed at, its families in the order drawn."""
    names = [name for name in order if name in bar["merged"]]
    if bar["ahead"]:
        return f'{bar["name"]}: still to come.'
    merged = sum(bar["merged"].values())
    if not bar["opened"] + bar["closed"] + merged:
        return f'{bar["name"]}: no pull request was opened, merged or closed.'
    if figures:
        return (f'{bar["name"]}: {bar["opened"]} opened, {merged} merged'
                + "".join(f', {bar["merged"][name]} in {_in(name)}' for name in names)
                + f', {bar["closed"]} closed without merging.')
    went, came = merged + bar["closed"], bar["opened"]
    return (f'{bar["name"]}: ' + (f"merged in {_and([_in(name) for name in names])}" if merged else "none merged") + ". "
            + ("More were merged or closed than were opened." if went > came else
               "More were opened than were merged or closed." if came > went else
               "As many were opened as were merged or closed."))


def chart(found: dict, figures: bool = FIGURES) -> str:
    """The bars: for each, what was opened beside what was merged, a fill to a
    family, with what was closed unmerged on top. Heights share one scale:
    this span's tallest bar fills the drawing, or, where the view is `held`,
    the tallest bar of any span of its scale does."""
    e, bars = html.escape, found["bars"]
    top = max((max(b["opened"], b["closed"] + sum(b["merged"].values())) for b in bars), default=0) or 1
    top = max(top, found.get("top") or 0) if found.get("held") else top
    tall = lambda n: 0 if not n else max(round(HIGH * n / top, 1), 3)     # noqa: E731
    out = [f'<svg class="bars" viewBox="0 0 {SLOT * len(bars)} {HIGH + 1}" preserveAspectRatio="none" role="img" '
           f'aria-label="{e(found["span"]["name"])}: what was opened beside what was merged or closed, '
           f'for each {UNITS[found["scale"]]}">']
    for i, bar in enumerate(bars):
        x = SLOT * i
        out.append(f'<g class="bar"><title>{e(_said(bar, figures, found["families"]))}</title>'
                   f'<rect class="hit" x="{x}" width="{SLOT}" height="{HIGH}"/>')
        if bar["opened"]:
            out.append(f'<rect class="came" x="{x + 6}" y="{HIGH - tall(bar["opened"]):g}" width="10" '
                       f'height="{tall(bar["opened"]):g}"/>')
        y = HIGH
        parts = [(name, bar["merged"][name]) for name in found["families"] if name in bar["merged"]]
        went = sum(n for _, n in parts) + bar["closed"]
        # The stack is as tall as what it holds, so it compares with the bar beside it; its parts share that.
        for kind, name, n in [*(("landed", name, n) for name, n in parts),
                              *([("shut", "", bar["closed"])] if bar["closed"] else [])]:
            high = tall(went) * n / went
            y -= high
            family = f' data-family="{e(name)}"' if name else ""
            out.append(f'<rect class="{kind}"{family} x="{x + 18}" y="{y:.1f}" width="16" '
                       f'height="{high - GAP if high > 2 * GAP else high:.1f}"/>')
        out.append("</g>")
    out.append(f'<line class="floor" x1="0" x2="{SLOT * len(bars)}" y1="{HIGH + .5}" y2="{HIGH + .5}"/></svg>')
    labels = "".join(f"<span>{e(bar['label'])}</span>" for bar in bars)
    legend = ('<li><span class="key came"></span>opened</li>'
              + "".join(f'<li><span class="key landed" data-family="{e(name)}"></span>merged in {e(_in(name))}</li>'
                        for name in found["families"])
              + '<li><span class="key shut"></span>closed without merging</li>')
    return f'{"".join(out)}<div class="ticks" aria-hidden="true">{labels}</div><ul class="legend">{legend}</ul>'


def _fold(key: str, summary: str, body: str) -> str:
    return f'<details data-fold="{html.escape(key)}"><summary>{html.escape(summary)}</summary>{body}</details>'


def _pulls(some: list[dict], named: bool = False) -> str:
    e = html.escape
    return "".join(
        "<li>" + (f'<span class="name">{e(p["repo"])}</span> ' if named else "")
        + f'<a href="{e(p["url"])}">#{p["number"]} {e(p["title"])}</a>'
        + (f' <span class="note">{e(p["said"])}</span>' if p["said"] else "") + "</li>" for p in some)


def _listed(key: str, some: list[dict]) -> str:
    """Pull requests of several repositories, the first few and the rest folded."""
    body = f'<ul class="pulls">{_pulls(some[:SHOWN], True)}</ul>'
    return body + (_fold(key, "The rest", f'<ul class="pulls">{_pulls(some[SHOWN:], True)}</ul>') if some[SHOWN:] else "")


def _families(found: dict, which: str) -> str:
    """Pull requests under their family: its repositories named, and a fold to each repository's own."""
    e, key = html.escape, f'progress {found["scale"]} {found["scope"]} {which}'
    rows = "".join(
        f'<li><div class="line"><span class="key landed" data-family="{e(one["family"])}"></span>'
        f'<span class="name">{e(one["family"])}</span>'
        f'<span class="note">{e(_and([r["id"] for r in one["repositories"]]))}</span></div>'
        + _fold(f'{key} {one["family"]}', "Its pull requests", "".join(
            f'<h4>{e(r["id"])}</h4><ul class="pulls">{_pulls(r["pulls"])}</ul>' for r in one["repositories"]))
        + "</li>" for one in found[which])
    return f'<ul class="toc families">{rows}</ul>'


def _unread(found: dict) -> str:
    if not found.get("why"):
        return ""
    taken = f"{datetime.fromisoformat(found['as_of']).astimezone():%d %B, %H:%M}" if found.get("as_of") else ""
    return (f'<p class="note">GitHub could not be read, so {f"this is from {taken}" if taken else "no history is drawn"}. '
            f'<code>gh auth status</code> says whether you are signed in. It said: {html.escape(found["why"])}</p>')


def _scope_name(scope: str, login: str) -> str:
    return ("the organisation" if scope == EVERYBODY else f"{login}" if scope == MINE else
            f"the {scope[len(FAMILY):]} family" if scope.startswith(FAMILY) and scope[len(FAMILY):] != NO_FAMILY else
            "repositories in no family" if scope.startswith(FAMILY) else scope[len(REPOSITORY):])


def _controls(found: dict, places: Places) -> str:
    e, at = html.escape, found["span"]
    spans = "".join(
        f'<button type="button" data-progress-scale="{name}" aria-pressed="{str(name == found["scale"]).lower()}">'
        f'{SCALE_NAMES[name]}</button>' for name in SCALES)

    def option(value: str, text: str) -> str:
        return f'<option value="{e(value)}"{" selected" if value == found["scope"] else ""}>{e(text)}</option>'
    families = [*places.order, NO_FAMILY]
    scopes = (option(EVERYBODY, "The organisation") + option(MINE, f'{found["login"]}, who is signed in')
              + '<optgroup label="A family">' + "".join(option(FAMILY + name, name) for name in families) + "</optgroup>"
              + '<optgroup label="A repository">'
              + "".join(option(REPOSITORY + name, name) for name in found["repositories"]) + "</optgroup>")
    step = "".join(
        f'<button type="button" data-progress-at="{e(at[key] or "")}"'
        + ("" if at[key] else ' aria-disabled="true"') + f">{word}</button>"
        for key, word in (("earlier", "Earlier"), ("later", "Later")))
    unit, scale = UNITS[found["scale"]], found["scale"]
    tops = "" if scale == "all" else (
        '<span class="acts" role="group" aria-label="What a full-height bar stands for">'
        '<span class="note">Full height is</span>' + "".join(
            f'<button type="button" data-progress-top="{name}" '
            f'aria-pressed="{str((name == "held") == bool(found.get("held"))).lower()}">{words}</button>'
            for name, words in (("span", f"this span's busiest {unit}"),
                                ("held", f"the busiest {unit} of any {scale}"))) + "</span>")
    return (f'<div class="filters" data-progress-at-now="{e(at["at"])}">'
            f'<span class="acts" role="group" aria-label="The span to draw">{spans}</span>'
            f'<label>Whose <select data-progress-scope data-hold>{scopes}</select></label>'
            f'<span class="acts" role="group" aria-label="Move the span">{step}</span>{tops}</div>')


def panel(found: dict | None, places: Places | None = None) -> str:
    """The panel's body, from one `view`. A view with no `as_of` and no `why`
    is a first reading under way, and the page asks again each second for it;
    no view is a page that keeps no history, which asks for nothing."""
    if not found or not found.get("as_of"):
        return ((_unread(found) if found else "")
                or '<p class="note wait"' + (" data-running" if found else "") + '><span class="dots"></span>Reading '
                   'the history of every pull request on GitHub, which can take a minute. '
                   'It is drawn here when GitHub answers.</p>')
    places, e, key = places or Places(), html.escape, f'progress {found["scale"]} {found["scope"]}'
    taken, whose = datetime.fromisoformat(found["as_of"]).astimezone(), _scope_name(found["scope"], found["login"])
    top = ('<p>What has landed, and whether more is being opened than settled. Choose a span and whose pull '
           'requests to draw. A bar\'s height is an amount and states no figure; the lists beneath name each '
           'pull request.</p>' + _controls(found, places))
    body = (f'<h3>{e(found["span"]["name"])}</h3>'
            f'<p>Pull requests of {e(whose)}, by the {UNITS[found["scale"]]} each was opened, merged or closed. '
            f'{e(found["span"]["during"])}, {e(found["trend"])}.</p>' + chart(found))
    body += "<h3>Landed</h3>" + (
        "<p>Merged in this span, by family. Open a family to read its pull requests by title.</p>" + _families(found, "landed")
        if found["landed"] else "<p>No pull request was merged in this span.</p>")
    body += "<h3>Settled after a wait</h3>" + (
        "<p>Opened before this span began, and merged or closed in it.</p>" + _listed(f"{key} settled", found["settled"])
        if found["settled"] else "<p>No pull request from before this span was merged or closed in it.</p>")
    body += "<h3>Untouched</h3>" + (
        "<p>Open since before this span began, and not changed since. Finish each, or close it. "
        "Open a family to read them, the longest unchanged first.</p>" + _families(found, "untouched")
        if found["untouched"] else "<p>No open pull request has gone unchanged since before this span.</p>")
    papers = "".join(
        f'<li><a href="https://github.com/{assigned.DEFAULT_ORG}/qm/blob/main/{e(one["path"])}">{e(one["title"])}</a>'
        f' <span class="note">{e(one["project"] or "a perspective")}, '
        f'{e(_dm(date.fromisoformat(one["day"])))}</span></li>' for one in found["written"])
    body += "<h3>Written retrospectives</h3>" + (
        "<p>What the corpus holds in writing, dated in this span.</p>"
        + f'<ul class="pulls">{papers}</ul>' if papers else
        "<p>The corpus holds no retrospective dated in this span. "
        "<code>perspectives/README.md</code> says how to write a retrospective.</p>")
    foot = (('<p class="note">Dependency updates from a bot are left out of the bars and the lists.</p>'
             if found["bots"] else "")
            + f'<p class="checked">As GitHub listed them for {e(found["login"])} on '
              f'<time datetime="{e(found["as_of"])}">{taken:%d %B at %H:%M}</time>.'
            + (" GitHub counted more than it listed, so some pull requests are missing." if found["missing"] else "")
            + "</p>" + _unread(found))
    return f'<div data-progress>{top}<div data-progress-view>{body}{foot}</div></div>'


class Progress:
    """The history the host last gave, read in full once and then kept up."""

    def __init__(self, org: str = assigned.DEFAULT_ORG, ask=_gh, places=None) -> None:
        self.org, self.ask, self.places = org, ask, places or (lambda: Places())
        self.history: History | None = None
        self.why = ""
        self.asked = kept.Kept(self._take, lambda: AGAIN if self.why else FRESH)

    def _take(self) -> History | None:
        try:
            self.history = (update(self.history, self.org, self.ask) if self.history else read(self.org, self.ask))
            self.why = ""
        except (assigned.HostUnavailable, assigned.Unreadable, ValueError, TypeError, KeyError) as error:
            self.why = (str(error).splitlines() or ["nothing"])[0][:200]
        return self.history

    def view(self, scale: str = "week", scope: str = EVERYBODY, at: date | None = None,
             wait: float | None = 0, held: bool = False) -> dict:
        """One span of one scope, from the last reading. `as_of` is None until
        the host has answered, and `why` says what went wrong when it was last asked."""
        self.asked.now(wait)
        if not self.history:
            return {"as_of": None, "why": self.why}
        return {**view(self.history, scale, scope, self.places(), at, held=held), "why": self.why}

    def drawn(self, asked: dict[str, list[str]]) -> str:
        """The panel for what a page asked: `scale`, `scope`, `at` and `top`,
        each falling back to the first view where it names nothing that exists."""
        scale, scope, at, top = ((asked.get(key) or [""])[0] for key in ("scale", "scope", "at", "top"))
        try:
            day = date.fromisoformat(at) if at else None
        except ValueError:
            day = None
        places = self.places()
        known = scope in (EVERYBODY, MINE) or scope.startswith((FAMILY, REPOSITORY))
        return panel(self.view(scale if scale in SCALES else "week", scope if known else EVERYBODY, day,
                               held=top == "held"), places)
