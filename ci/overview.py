"""Every open pull request in the organisation, sorted by what happens to it next.

The splash page's Pull requests panel. A long list says nothing about what is
left, so each pull request is put in one group, named for the next act and who
makes it, and a group is a heading, a sentence and the lines to act on. A stack
is one line, because only its bottom can move. One repository's updates from a
bot, or its drafts, are one line, because they are settled together.

**What it reads.** One search of the host for every open pull request, a page
at a time, and then the merge state and the checks of those whose next act
depends on them: what asks for a review, the bottom of each stack, and what
stands alone and is not a draft. The first page also counts what was opened,
merged and closed in the last `WEEK` days. The answer is kept in this process
and written nowhere, because it may name private repositories.

**What it shows.** No count. A group is named for what happens next, a line
opens into its pull requests, and a stack that holds most of a repository's
says so in words. `sort` keeps the figures, and `/status.json` gives them.

**What it does.** Nothing on the host. It proposes and links; a merge is a
person's press on GitHub or `uv run qm merge`, which holds the definition of
ready and reads more than this does.

**What it cannot see.** Whether a passing pull request is right. A required
review, a gate that never ran, or a branch protection: `uv run qm merge` reads
those before it merges. Anything past the host's cap on search results, which
the panel reports as missing.
"""

from __future__ import annotations

import html
import json
import sys
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assigned  # noqa: E402
import kept  # noqa: E402
import manage  # noqa: E402

FRESH = 900         # seconds an answer stands
AGAIN = 60          # and a failure, before the host is asked again
WAIT = 60           # seconds one request may take
PAGE = 100          # pull requests in one page of the search
SOME = 100          # and in one request for merge states and checks
QUIET = 30          # days without a change before a draft has gone quiet
WEEK = 7            # days the opened, merged and closed counts look back
SHOWN = 6           # of a group's lines, before the rest are folded away
NO_FAMILY = "in no family"

SCOPE = "is:pr archived:false org:{org}"
FIELDS = ("id number title isDraft createdAt updatedAt baseRefName headRefName "
          "author { login __typename } repository { nameWithOwner isPrivate } "
          "reviewRequests(first: 10) { nodes { requestedReviewer { ... on User { login } } } }")
STATE = "id mergeable commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }"


def _gh(*args: str) -> SimpleNamespace:
    """`gh` as `manage` runs a command: no window, no prompt, and an end."""
    _, out, err = manage.run(["gh", *args], WAIT)
    return SimpleNamespace(stdout=out, stderr=err)


@dataclass(frozen=True)
class Pull:
    """One open pull request, as the host listed it at one moment. `mergeable`
    and `checks` are empty where they were not asked for."""

    id: str
    repo: str
    number: int
    title: str = ""
    author: str = ""
    bot: bool = False
    draft: bool = False
    created: str = ""
    updated: str = ""
    base: str = ""
    head: str = ""
    asked: tuple[str, ...] = ()
    private: bool = False
    mergeable: str = ""
    checks: str = ""

    @classmethod
    def from_host(cls, node: dict) -> "Pull":
        repository, author = node.get("repository") or {}, node.get("author") or {}
        asked = [(r or {}).get("requestedReviewer") or {} for r in (node.get("reviewRequests") or {}).get("nodes") or []]
        return cls(
            id=str(node.get("id", "")), repo=str(repository.get("nameWithOwner", "?")),
            number=int(node.get("number", 0)), title=str(node.get("title", "")),
            author=str(author.get("login", "")), bot=author.get("__typename") == "Bot",
            draft=bool(node.get("isDraft", False)), created=str(node.get("createdAt", ""))[:10],
            updated=str(node.get("updatedAt", ""))[:10], base=str(node.get("baseRefName", "")),
            head=str(node.get("headRefName", "")),
            asked=tuple(sorted(str(a["login"]) for a in asked if a.get("login"))),
            private=bool(repository.get("isPrivate", False)))

    @property
    def name(self) -> str:
        return self.repo.split("/")[-1]

    @property
    def url(self) -> str:
        return f"https://github.com/{self.repo}/pull/{self.number}"


@dataclass
class Reading:
    """Every open pull request the host listed, how many it counted, and what
    the last `WEEK` days brought."""

    login: str
    pulls: list[Pull]
    counted: int
    week: dict[str, int]


# --- asking the host


def _search(terms: str, rest: str) -> str:
    return f"search(query: {json.dumps(terms)}, type: ISSUE, {rest}"


def query(org: str, cursor: str | None, since: str) -> str:
    """One page of the open pull requests, and on the first the week's counts."""
    scope = SCOPE.format(org=org)
    after = f", after: {json.dumps(cursor)}" if cursor else ""
    parts = ["viewer { login }", "open: " + _search(
        f"is:open {scope}", f"first: {PAGE}{after}) {{ issueCount pageInfo {{ hasNextPage endCursor }} "
        f"nodes {{ ... on PullRequest {{ {FIELDS} }} }} }}")]
    if not cursor:
        parts += [f"{alias}: " + _search(f"{terms}:>={since} {scope}", "first: 1) { issueCount }")
                  for alias, terms in (("opened", "created"), ("merged", "is:merged merged"),
                                       ("closed", "is:unmerged closed"))]
    return "{ " + " ".join(parts) + " }"


def states(ids: list[str]) -> str:
    """The merge state and the checks of the pull requests named."""
    return f"{{ nodes(ids: {json.dumps(ids)}) {{ ... on PullRequest {{ {STATE} }} }} }}"


def _data(done) -> dict:
    try:
        reply = json.loads(done.stdout)
    except (json.JSONDecodeError, TypeError):
        reply = None
    data = reply.get("data") if isinstance(reply, dict) else None
    if not isinstance(data, dict):
        raise assigned.Unreadable((done.stderr or "").strip() or "no data in the reply")
    return data


def decides(pulls: list[Pull], login: str) -> list[Pull]:
    """The pull requests whose next act depends on their merge state: what is
    not a draft and is neither a bot's nor above the bottom of a stack."""
    found, stacked = sift(pulls, login)
    return [p for p in [*found["review"], *found["others"], *found["records"], *found["alone"],
                        *(stack[0] for stack in stacked)] if not p.draft]


def read(org: str, ask=_gh, now: datetime | None = None) -> Reading:
    """Every page of the search, then the states that decide a next act."""
    since = f"{(now or datetime.now(timezone.utc)) - timedelta(days=WEEK):%Y-%m-%d}"
    pulls, cursor, login, counted, week = [], None, "", 0, {}
    while True:
        data = _data(ask("api", "graphql", "-f", "query=" + query(org, cursor, since)))
        login = login or str((data.get("viewer") or {}).get("login", ""))
        result = data.get("open")
        if not login or not isinstance(result, dict):
            raise assigned.Unreadable("the reply carries no open pull requests")
        if not cursor:
            week = {alias: int((data.get(alias) or {}).get("issueCount") or 0)
                    for alias in ("opened", "merged", "closed")}
        counted = int(result.get("issueCount") or 0)
        nodes = [node for node in result.get("nodes") or [] if node]
        pulls.extend(Pull.from_host(node) for node in nodes)
        page = result.get("pageInfo") or {}
        # A page with nothing on it ends the search whatever it says next.
        if not (nodes and page.get("hasNextPage") and page.get("endCursor")):
            break
        cursor = str(page["endCursor"])
    ids, said = [p.id for p in decides(pulls, login)], {}

    def take(some: list[str]) -> None:
        for node in _data(ask("api", "graphql", "-f", "query=" + states(some))).get("nodes") or []:
            if node:
                last = ((node.get("commits") or {}).get("nodes") or [{}])[-1].get("commit") or {}
                said[node.get("id")] = (str(node.get("mergeable") or ""),
                                        str((last.get("statusCheckRollup") or {}).get("state") or "none"))
    for start in range(0, len(ids), SOME):
        take(ids[start:start + SOME])
    # The host works a merge state out when it is first asked, and says UNKNOWN
    # meanwhile, so those are asked once more.
    if unsaid := [i for i in ids if said.get(i, ("",))[0] == "UNKNOWN"][:SOME]:
        take(unsaid)
    pulls = [replace(p, mergeable=said[p.id][0], checks=said[p.id][1]) if p.id in said else p for p in pulls]
    return Reading(login, pulls, counted, week)


# --- sorting what it said


def record(pull: Pull) -> bool:
    """A decision record of one project: `docs/ref/namespaces.md` names the branches."""
    return pull.head.startswith("adr/") or pull.base.startswith("project/")


def stacks(pulls: list[Pull]) -> list[list[Pull]]:
    """Each run of pull requests built on one another, its bottom first. A pull
    request is above another where its base is that one's branch."""
    heads = {(p.repo, p.head): p for p in pulls}
    under = {p.id: heads[p.repo, p.base] for p in pulls
             if (p.repo, p.base) in heads and heads[p.repo, p.base] is not p}

    def bottom(pull: Pull) -> tuple[Pull, int]:
        """The one a pull request rests on, and how far up it is."""
        seen = [pull]
        while seen[-1].id in under and under[seen[-1].id] not in seen:
            seen.append(under[seen[-1].id])
        if seen[-1].id in under:        # bases that lead round in a loop: its lowest number is the bottom
            loop = seen[seen.index(under[seen[-1].id]):]
            return min(loop, key=lambda p: p.number), len(seen)
        return seen[-1], len(seen)
    found: dict[str, list[tuple[bool, int, int, Pull]]] = {}
    for pull in pulls:
        below, up = bottom(pull)
        found.setdefault(below.id, []).append((pull is not below, up, pull.number, pull))
    return [[pull for *_, pull in sorted(some, key=lambda one: one[:3])]
            for some in found.values() if len(some) > 1]


def sift(pulls: list[Pull], login: str) -> tuple[dict[str, list[Pull]], list[list[Pull]]]:
    """Each pull request under the one thing that decides its next act, whose
    it is first: a review asked of the reader, a bot's, another person's, a
    stack, a record, and what stands alone."""
    found: dict[str, list[Pull]] = {key: [] for key in ("review", "updates", "others", "records", "alone")}
    own = []
    for pull in pulls:
        if login in pull.asked and pull.author != login:
            found["review"].append(pull)
        elif pull.bot:
            found["updates"].append(pull)
        elif pull.author != login:
            found["others"].append(pull)
        else:
            own.append(pull)
    stacked = stacks(own)
    held = {p.id for stack in stacked for p in stack}
    for pull in own:
        if pull.id not in held:
            found["records" if record(pull) else "alone"].append(pull)
    return found, stacked


def standing(pull: Pull) -> str:
    """What one pull request waits for: `draft`, `conflict`, `failing`,
    `checking`, or `merge` where nothing read here is in its way."""
    if pull.draft:
        return "draft"
    if pull.mergeable == "CONFLICTING":
        return "conflict"
    if pull.checks in ("FAILURE", "ERROR"):
        return "failing"
    if pull.mergeable != "MERGEABLE" or pull.checks not in ("SUCCESS", "none"):
        return "checking"
    return "merge"


WAITS = {"draft": "a draft", "conflict": "in conflict with {base}", "failing": "failing a check",
         "checking": "still being checked", "merge": "ready to merge into {base}"}
CHIP = {"draft": "draft", "conflict": "in conflict", "failing": "failing", "checking": "being checked",
        "merge": "ready to merge"}
MOOD = {"merge": "up", "conflict": "held", "failing": "held"}


def _days(day: str, now: datetime) -> int:
    return max((now.date() - datetime.fromisoformat(day).date()).days, 0) if day else 0


def _changed(day: str, now: datetime) -> str:
    """How long since a day, in words and no figure."""
    days = _days(day, now)
    return "changed " + ("today" if not days else "this week" if days <= WEEK else
                         "in the last month" if days <= QUIET else "over a month ago" if days < 2 * QUIET else
                         "months ago" if days < 365 else
                         "over a year ago" if days < 730 else "years ago")


def _one(pull: Pull, said: str = "") -> dict:
    return {"number": pull.number, "title": pull.title, "url": pull.url, "said": said}


def _each(pulls: list[Pull], said) -> list[dict]:
    """A line for every pull request, the one longest unchanged first."""
    return [{"id": p.name, "said": said(p), "state": "", "url": p.url, "link": f"#{p.number} {p.title}", "pulls": []}
            for p in sorted(pulls, key=lambda p: (p.updated, p.repo.lower(), p.number))]


def _listed(repo: str, search: str) -> str:
    return f"https://github.com/{repo}/pulls" + (f"?q={quote('is:pr is:open ' + search)}" if search else "")


def _together(pulls: list[Pull], now: datetime, link: str, search: str = "", who: bool = False) -> list[dict]:
    """A line for every repository, the one with the most first."""
    by: dict[str, list[Pull]] = {}
    for pull in sorted(pulls, key=lambda p: (p.updated, p.number)):
        by.setdefault(pull.repo, []).append(pull)
    return [{"id": some[0].name, "state": "", "url": _listed(repo, search),
             "link": link,
             "said": ("by " + ", ".join(sorted({p.author or "a deleted account" for p in some})) + ", " if who else "")
             + ("the oldest " if len(some) > 1 else "") + _changed(some[0].updated, now),
             "pulls": [_one(p, _changed(p.updated, now)) for p in some]}
            for repo, some in sorted(by.items(), key=lambda pair: (-len(pair[1]), pair[0].lower()))]


def _stack(stack: list[Pull], now: datetime, beside: int) -> dict:
    """One stack. `beside` is how many pull requests its repository has open,
    so a stack that holds most of them says so, in words."""
    bottom, drafts = stack[0], sum(1 for p in stack if p.draft)
    waits = standing(bottom)
    size = (f"Every open pull request in {bottom.name} is in this stack. " if len(stack) == beside else
            f"Most of {bottom.name}'s open pull requests are in this stack. " if 2 * len(stack) > beside else "")
    unready = ("All of it is in draft. " if drafts == len(stack) else
               "All above its bottom are drafts. " if drafts == len(stack) - 1 and not bottom.draft else
               "Some of it is in draft. " if drafts else "")
    return {"id": bottom.name, "state": MOOD.get(waits, ""), "url": bottom.url,
            "link": f"#{bottom.number} {bottom.title}", "waits": waits,
            "said": f"{size}{unready}Its bottom is {WAITS[waits].format(base=bottom.base)}, "
                    f"and {_changed(bottom.updated, now)}.",
            "pulls": [_one(p, "draft" if p.draft else "") for p in stack]}


def _group(key: str, title: str, how: str, count: int, lines: list[dict]) -> dict:
    return {"key": key, "title": title, "how": how, "count": count, "lines": lines}


# What a repository's pull requests of each group are called, in a list of them.
SHORT = {"review": "waiting for your review", "merge": "ready to merge", "stacks": "in a stack",
         "fix": "unable to merge", "checking": "being checked", "records": "decision records",
         "updates": "dependency updates", "quiet": "quiet drafts", "drafting": "drafts under way",
         "others": "somebody else's"}


def sort(reading: Reading, now: datetime | None = None) -> dict:
    """What the panel says: the groups in the order they could cost something,
    every pull request in exactly one, and the same counted by repository."""
    now = now or datetime.now(timezone.utc)
    found, stacked = sift(reading.pulls, reading.login)
    alone: dict[str, list[Pull]] = {key: [] for key in ("merge", "fix", "checking", "quiet", "drafting")}
    for pull in found["alone"]:
        waits = standing(pull)
        alone["fix" if waits in ("conflict", "failing") else
              ("quiet" if _days(pull.updated, now) >= QUIET else "drafting") if waits == "draft" else waits].append(pull)
    beside: dict[str, int] = {}
    for pull in reading.pulls:
        beside[pull.repo] = beside.get(pull.repo, 0) + 1
    lines = sorted((_stack(stack, now, beside[stack[0].repo]) for stack in stacked),
                   key=lambda line: (("merge", "conflict", "failing", "checking", "draft").index(line["waits"]),
                                     -len(line["pulls"]), line["id"].lower()))
    within = sum(len(stack) for stack in stacked)
    waiting = lambda p: f"{WAITS[standing(p)].format(base=p.base)}, {_changed(p.updated, now)}"   # noqa: E731
    groups = [
        _group("review", "Waiting for your review",
               "Whoever opened each is waiting for you. Read it on GitHub, and approve it or say what to change.",
               len(found["review"]), _each(found["review"], lambda p: f"by {p.author or 'a deleted account'}, {_changed(p.updated, now)}")),
        _group("merge", "Ready to merge",
               "Nothing is in the way of these: no conflict, and no check failing. "
               "`uv run qm merge --repo <owner/name> --pr <number>` reads a pull request again and says what would stop it.",
               len(alone["merge"]), _each(alone["merge"], lambda p: f"into {p.base}, {_changed(p.updated, now)}")),
        _group("stacks", "In a stack",
               "A stack is a run of pull requests, each built on the last, and only its bottom can merge. "
               "Each line is a stack and what its bottom waits for. Settle the bottom, and the next becomes it.",
               within, lines),
        _group("fix", "Unable to merge as they stand",
               "Each is in conflict with its base or fails a check. Open it, and repair its branch or close it.",
               len(alone["fix"]), _each(alone["fix"], waiting)),
        _group("checking", "Still being checked",
               "A check is running, or GitHub has not yet said whether it can merge. The next reading sorts them.",
               len(alone["checking"]), _each(alone["checking"], waiting)),
        _group("records", "Decision records to read",
               "Each adds or changes a record of a project. Read it, and merge it into that project's branch "
               "or say what to change. Merging a record ratifies nothing.",
               len(found["records"]), _each(found["records"], waiting)),
        _group("updates", "Dependency updates from a bot",
               "Nobody is writing these. In each repository, merge the ones whose checks pass and close the rest.",
               len(found["updates"]), _together(found["updates"], now, "Its updates on GitHub")),
        _group("quiet", "Drafts gone quiet",
               "No change has been made to these for a month. Finish each and mark it ready, or close it.",
               len(alone["quiet"]), _together(alone["quiet"], now, "Its drafts on GitHub", "draft:true")),
        _group("drafting", "Drafts under way",
               "Somebody is still writing these. Mark a draft ready once it is finished.",
               len(alone["drafting"]), _together(alone["drafting"], now, "Its drafts on GitHub", "draft:true")),
        _group("others", "Opened by somebody else",
               "Each is its author's to finish, and none asks for your review.",
               len(found["others"]), _together(found["others"], now, "Its pull requests on GitHub", who=True)),
    ]
    where = {p.id: key for key, some in (("review", found["review"]), ("updates", found["updates"]),
                                         ("others", found["others"]), ("records", found["records"]),
                                         ("stacks", [p for stack in stacked for p in stack]),
                                         *alone.items()) for p in some}
    by: dict[str, list[Pull]] = {}
    for pull in reading.pulls:
        by.setdefault(pull.repo, []).append(pull)
    repositories = []
    for repo, some in sorted(by.items(), key=lambda pair: (-len(pair[1]), pair[0].lower())):
        written = [p for p in some if not p.bot] or some
        newest = max(written, key=lambda p: (p.updated, p.number))
        repositories.append({
            "id": some[0].name, "url": _listed(repo, ""), "open": len(some), "private": some[0].private,
            "parts": {key: n for key in SHORT if (n := sum(1 for p in some if where[p.id] == key))},
            "changed": _changed(newest.updated, now), "latest": newest.title,
            "latest_number": newest.number, "latest_url": newest.url})
    return {"as_of": now.isoformat(timespec="seconds"), "why": "", "login": reading.login,
            "open": len(reading.pulls), "counted": reading.counted, "week": reading.week,
            "to_settle": sum(len(g["lines"]) for g in groups), "groups": [g for g in groups if g["count"]],
            "repositories": repositories}


# --- the panel


def _code(text: str) -> str:
    """Escaped, with what is between backticks as code."""
    parts = html.escape(text).split("`")
    return "".join(f"<code>{part}</code>" if i % 2 else part for i, part in enumerate(parts))


def _fold(key: str, summary: str, body: str) -> str:
    return f'<details data-fold="{html.escape(key)}"><summary>{html.escape(summary)}</summary>{body}</details>'


def _pulls(some: list[dict]) -> str:
    e = html.escape
    return '<ul class="pulls">' + "".join(
        f'<li><a href="{e(p["url"])}">#{p["number"]} {e(p["title"])}</a>'
        + (f' <span class="note">{e(p["said"])}</span>' if p["said"] else "") + "</li>" for p in some) + "</ul>"


def _line(group: str, line: dict) -> str:
    e = html.escape
    chip = f'<span class="state {e(line["state"])}">{e(CHIP[line["waits"]])}</span>' if line.get("waits") else ""
    return (f'<li><span class="name">{e(line["id"])}</span>'
            f'<div><a href="{e(line["url"])}">{e(line["link"])}</a> {chip}'
            f'<p class="note">{e(line["said"])}</p>'
            + (_fold(f'overview {group} {line["url"]}', "Its pull requests", _pulls(line["pulls"]))
               if len(line["pulls"]) > 1 else "") + "</div></li>")


def _of_group(group: dict, of: int) -> str:
    """One group. `of`, the number open, is not drawn: the panel shows no count."""
    lines = [_line(group["key"], line) for line in group["lines"]]
    body = f'<ul class="brief">{"".join(lines[:SHOWN])}</ul>'
    if lines[SHOWN:]:
        body += _fold(f'overview {group["key"]}', "The rest",
                      f'<ul class="brief">{"".join(lines[SHOWN:])}</ul>')
    return (f'<li data-group="{html.escape(group["key"])}"><h3>{html.escape(group["title"])}</h3>'
            f'<p>{_code(group["how"])}</p>{body}</li>')


def _parts(parts: dict) -> str:
    said = ", ".join(SHORT[key] for key in parts)
    return said[:1].upper() + said[1:]


def _of_family(name: str, some: list[dict], of: int) -> str:
    """One family. `of`, the number open, is not drawn: the panel shows no count."""
    e = html.escape
    rows = "".join(
        f'<li><span class="name"><a href="{e(r["url"])}">{e(r["id"])}</a></span>'
        f'<div><span class="note">{e(_parts(r["parts"]))}.</span>'
        f'<p class="note">'
        f'Last {e(r["changed"])}: <a href="{e(r["latest_url"])}">#{r["latest_number"]} {e(r["latest"])}</a>'
        f'</p></div></li>' for r in some)
    return (f'<li><div class="line"><span class="name">{e(name)}</span></div>'
            + _fold(f"overview family {name}", "Its repositories",
                    f'<ul class="brief">{rows}</ul>') + "</li>")


def _unread(found: dict) -> str:
    if found["why"]:
        taken = f"{datetime.fromisoformat(found['as_of']).astimezone():%d %B, %H:%M}" if found["as_of"] else ""
        return (f'<p class="note">GitHub could not be read, so {f"this is from {taken}" if taken else "no pull request is listed"}. '
                f'<code>gh auth status</code> says whether you are signed in. It said: {html.escape(found["why"])}</p>')
    return ""


def panel(found: dict | None, families: dict[str, str] | None = None, order: list[str] = ()) -> str:
    """The panel's body. `families` says which family a repository is in, and
    `order` the families in the order the map draws them."""
    if not found or not found["as_of"]:
        return ((_unread(found) if found else "")
                or '<p class="note">Reading every open pull request on GitHub, which can take a minute. '
                   'They are listed here when it answers.</p>')
    families, e = families or {}, html.escape
    taken, week = datetime.fromisoformat(found["as_of"]).astimezone(), found["week"]
    came, went = week.get("opened", 0), week.get("merged", 0) + week.get("closed", 0)
    trend = ("more were merged or closed than were opened" if went > came else
             "more were opened than were merged or closed" if came > went else
             "as many were opened as were merged or closed")
    top = (f'<p>Every open pull request in the organisation, under what happens to it next. A stack is a single line, '
           f'and so are a repository\'s updates or its drafts. A line opens to show its pull requests.</p>'
           f'<p>Over the last week {trend}.</p>'
           f'<p class="checked">As GitHub listed them for {e(found["login"])} on '
           f'<time datetime="{e(found["as_of"])}">{taken:%d %B at %H:%M}</time>.'
           + (' It lists fewer than it counts, so some are missing here: they are past its cap on search results.'
              if found["counted"] > found["open"] else "") + "</p>" + _unread(found))
    if not found["open"]:
        return top + "<h3>No pull request is open</h3><p>Nothing in the organisation waits to be merged.</p>"
    by: dict[str, list[dict]] = {}
    for row in found["repositories"]:
        by.setdefault(families.get(row["id"], NO_FAMILY), []).append(row)
    named = [name for name in [*order, *sorted(by)] if name in by and name != NO_FAMILY]
    named = [*dict.fromkeys(named), *([NO_FAMILY] if NO_FAMILY in by else [])]
    return (top + f'<ol class="steps">{"".join(_of_group(g, found["open"]) for g in found["groups"])}</ol>'
            + "<h3>By family</h3><p>Where the open pull requests are, and the last thing each repository changed.</p>"
            + f'<ul class="toc families">{"".join(_of_family(name, by[name], found["open"]) for name in named)}</ul>')


class Overview:
    """The last answer from the host, asked for again behind the page."""

    def __init__(self, org: str = assigned.DEFAULT_ORG, ask=_gh) -> None:
        self.org, self.ask = org, ask
        self.last: dict = {"as_of": None, "why": ""}
        self.asked = kept.Kept(self._take, lambda: AGAIN if self.last["why"] else FRESH)

    def _take(self) -> dict:
        try:
            self.last = sort(read(self.org, self.ask))
        except (assigned.HostUnavailable, assigned.Unreadable, ValueError, TypeError, KeyError) as error:
            self.last = {**self.last, "why": (str(error).splitlines() or ["nothing"])[0][:200]}
        return self.last

    def now(self, wait: float | None = 0) -> dict:
        """What the host last said. `as_of` is None until it has answered, and
        `why` says what went wrong when it was last asked."""
        self.asked.now(wait)
        return self.last
