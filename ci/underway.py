"""The work under way: who is on it, what it has changed, and how far it has got.

The dashboard's Monitor panel, the count on each system of the map, and the
list on that system's page are all drawn from one reading here. It joins three
things that nothing else puts side by side:

    the host            each pull request changed in the last week, with its size,
                        its base, its checks and whether it conflicts
    this machine's git  each worktree with work that is on no remote yet
    agents at work      each session a coding assistant has open here, by the
                        record it keeps of itself

Each pull request's size is counted from its own base, so a stack of them adds
up to what it changes and nothing is counted twice.

**It forms no verdict on merging.** `uv run qm merge` holds the one definition
of ready. This gives the host's own words for the checks and for a conflict.

What it cannot see: an agent on another machine, or one that keeps no such
record, which agent wrote which change, and a branch that was pushed and has no
pull request. The answer is kept in this process
and written nowhere, because it may name private repositories.
"""

from __future__ import annotations

import html
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import instances  # noqa: E402
import kept  # noqa: E402
import manage  # noqa: E402
from merge_review import DEFAULT_ORG  # noqa: E402

FRESH = 60          # seconds a reading stands
SETTLED = 600       # and what git counted, while the commit is the same
WAIT = 60           # seconds one request to the host may take
PAGE = 60           # pull requests read; past these, only how many there are
OPEN, MERGED = timedelta(days=7), timedelta(days=2)

FIELDS = ("number title url isDraft mergeable headRefName baseRefName additions deletions changedFiles updatedAt "
          "repository { nameWithOwner } commits(last: 1) { totalCount nodes { commit { statusCheckRollup { state } } } }")
SEARCHES = {"open": "is:open updated:>={open}", "merged": "is:merged merged:>={merged}"}
CHECKS = {"SUCCESS": "checks pass", "FAILURE": "checks fail", "ERROR": "checks fail",
          "PENDING": "checks running", "EXPECTED": "checks running", None: "no checks"}
SESSIONS = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "sessions"
AT_WORK = {"busy": "working", "idle": "idle"}


class Unread(RuntimeError):
    """The host could not be read; the words are for a person."""


# --- the host


def standing(node: dict) -> str:
    """What the host says stands in a pull request's way, or that its checks pass."""
    head = ((node.get("commits") or {}).get("nodes") or [{}])[0].get("commit") or {}
    if node.get("mergeable") == "CONFLICTING":
        return "conflicts with its base"
    checks = CHECKS.get((head.get("statusCheckRollup") or {}).get("state"), "checks unknown")
    if node.get("isDraft"):
        return f"draft, {checks}"
    return checks


def _pull(node: dict) -> dict:
    return {"repo": node["repository"]["nameWithOwner"].split("/")[-1], "number": node["number"],
            "title": node["title"], "url": node["url"], "branch": node["headRefName"], "base": node["baseRefName"],
            "added": node["additions"], "removed": node["deletions"], "files": node["changedFiles"],
            "commits": node["commits"]["totalCount"], "standing": standing(node), "after": None}


def hosted(org: str = DEFAULT_ORG, run=manage.run, now: datetime | None = None) -> dict:
    """The open pull requests that moved in a week, and what merged in two days.
    A bot that only moves versions is left out."""
    now = now or datetime.now(timezone.utc)
    since = {"open": f"{now - OPEN:%Y-%m-%d}", "merged": f"{now - MERGED:%Y-%m-%d}"}
    asked = " ".join(
        f"{name}: search(type: ISSUE, first: {PAGE}, query: "
        + json.dumps(f"is:pr archived:false -author:app/dependabot org:{org} sort:updated-desc " + terms.format(**since))
        + f") {{ issueCount nodes {{ ... on PullRequest {{ {FIELDS} }} }} }}" for name, terms in SEARCHES.items())
    _, out, error = run(["gh", "api", "graphql", "-f", "query={ " + asked + " }"], WAIT)
    try:
        data = json.loads(out)["data"]
        found = {name: [_pull(node) for node in data[name]["nodes"] if node] for name in SEARCHES}
        found["more"] = max(0, data["open"]["issueCount"] - len(found["open"]))
    except (ValueError, KeyError, TypeError, IndexError) as wrong:
        raise Unread((error.strip().splitlines() or ["the host's answer could not be read"])[0][:200]) from wrong
    heads = {(p["repo"], p["branch"]): p["number"] for p in found["open"]}
    for one in found["open"]:
        one["after"] = heads.get((one["repo"], one["base"]))
    return found


# --- this machine


def _worktrees(path: Path) -> list[tuple[Path, str, str]]:
    """(folder, branch, commit) of each worktree beside the clone's own."""
    status, out, _ = manage.git(path, "worktree", "list", "--porcelain")
    found = []
    for block in out.split("\n\n")[1:] if status == 0 else ():
        said = dict((line.split(" ", 1) + [""])[:2] for line in block.strip().splitlines())
        if said.get("worktree") and Path(said["worktree"]).is_dir():
            found.append((Path(said["worktree"]), said.get("branch", "").removeprefix("refs/heads/"), said.get("HEAD", "")))
    return found


def _number(path: Path, *command: str) -> int | None:
    status, out, _ = manage.git(path, *command)
    return int(out) if status == 0 and out.strip().isdecimal() else None


class Here:
    """What each worktree holds. The counts are taken again only once its commit
    has changed, or after a while, since the host's branches move too."""

    def __init__(self) -> None:
        self.counted: dict[tuple[str, str], tuple[float, dict]] = {}

    def _one(self, repo: str, path: Path, branch: str, commit: str) -> dict:
        at, counts = self.counted.get((str(path), commit), (0.0, {}))
        if not counts or time.monotonic() - at > SETTLED:
            _, last, _ = manage.git(path, *manage.LAST)
            counts = {"unpushed": _number(path, *manage.ONLY_HERE), "last": int(last.strip() or 0)}
            self.counted[(str(path), commit)] = (time.monotonic(), counts)
        status, out, _ = manage.git(path, "status", "--porcelain=v2", "--branch")
        dirty = sum(1 for line in out.splitlines() if not line.startswith("# ")) if status == 0 else 0
        return {"repo": repo, "folder": path.name, "branch": branch or "no branch", "dirty": dirty, **counts}

    def read(self, rows: list[dict]) -> list[dict]:
        """Every worktree with work in it, the newest first."""
        clones = [(r["name"] or r["id"], Path(r["path"])) for r in rows
                  if r.get("path") and (Path(r["path"]) / ".git" / "worktrees").is_dir()]
        with ThreadPoolExecutor(4) as readers:
            each = [(repo, *one) for (repo, _), some in
                    zip(clones, readers.map(lambda c: _worktrees(c[1]), clones)) for one in some]
            found = list(readers.map(lambda one: self._one(*one), each))
        return sorted((w for w in found if w["unpushed"] or w["dirty"]),
                      key=lambda w: w["last"], reverse=True)


def agents(folder: Path | None = None, alive=instances.alive) -> list[dict]:
    """Each session open here, by the name it goes by. Only its name, its state
    and when that began are read: no conversation, and no key beside it."""
    found = []
    for path in (folder or SESSIONS).glob("*.json"):
        try:
            said = json.loads(path.read_text(encoding="utf-8"))
            if not alive(int(said["pid"])):
                continue
            since = datetime.fromtimestamp((said.get("statusUpdatedAt") or said["updatedAt"]) / 1000, timezone.utc)
            state = str(said["status"])
            found.append({"name": str(said.get("name") or "A session with no name"),
                          "state": AT_WORK.get(state, state), "since": since.isoformat(timespec="seconds")})
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            continue                    # another tool's own record, whose form may change
    return sorted(found, key=lambda a: (a["state"] != "working", a["state"] == "idle", a["name"].lower()))


# --- the two together


def join(host: dict, trees: list[dict], who: list[dict]) -> dict:
    """What to draw. A worktree whose branch has an open pull request is one
    change with it, however much it still holds."""
    pulls = {(p["repo"], p["branch"]) for p in host["open"]}
    count: dict[str, int] = {}
    for one in [*host["open"], *(w for w in trees if (w["repo"], w["branch"]) not in pulls)]:
        count[one["repo"]] = count.get(one["repo"], 0) + 1
    return {"agents": who, "open": host["open"], "more": host["more"], "merged": host["merged"], "here": trees,
            "count": count, "added": sum(p["added"] for p in host["open"]),
            "removed": sum(p["removed"] for p in host["open"])}


# --- drawn


SHOWN = 6           # of a list, before the rest are folded away


def _many(n: int, one: str, more: str) -> str:
    return f"{n:,} {one if n == 1 else more}"


def _ago(since: datetime, now: datetime) -> str:
    minutes = max(0, int((now - since).total_seconds() // 60))
    return (f"{minutes} min" if minutes < 60 else f"{minutes // 60} h" if minutes < 48 * 60 else
            f"{minutes // 1440} days")


def _list(rows: list[str], key: str) -> str:
    first, rest = rows[:SHOWN], rows[SHOWN:]
    return f'<ul class="toc under">{"".join(first)}</ul>' + (
        f'<details data-fold="monitor {key}"><summary>{len(rest)} more</summary>'
        f'<ul class="toc under">{"".join(rest)}</ul></details>' if rest else "")


def _row(name: str, state: str, kind: str, note: str) -> str:
    return (f'<li><div class="line"><span class="name">{name}</span>'
            f'<span class="state {kind}">{html.escape(state)}</span></div>'
            + (f'<p class="note">{note}</p>' if note else "") + "</li>")


def _kind(standing: str) -> str:
    return "held" if "fail" in standing or "conflict" in standing else "up" if standing == "checks pass" else ""


def _asked(one: dict, named: bool = True) -> str:
    e = html.escape
    size = (f'{_many(one["commits"], "commit", "commits")} in {_many(one["files"], "file", "files")}: '
            f'{one["added"]:,} lines added, {one["removed"]:,} taken out')
    after = f'. It follows {one["after"]}, so that one goes first' if one["after"] else ""
    return _row(f'<a href="{e(one["url"])}">{e(one["repo"]) + " " if named else ""}{one["number"]}</a> {e(one["title"])}',
                one["standing"], _kind(one["standing"]), size + after)


def _held(one: dict, named: bool = True) -> str:
    e = html.escape
    said = [_many(n, *words) for n, words in ((one["unpushed"], ("commit", "commits")),) if n]
    said = [f"{said[0]} not pushed"] if said else []
    said += [f'{_many(one["dirty"], "file", "files")} not committed'] if one["dirty"] else []
    when = f'{datetime.fromtimestamp(one["last"], timezone.utc):%Y-%m-%d}' if one["last"] else ""
    return _row(f'{e(one["repo"]) + " " if named else ""}<span class="branch">{e(one["branch"])}</span>',
                ", ".join(said), "", f'In the folder {e(one["folder"])}' + (f", last commit {when}" if when else ""))


def summary(found: dict) -> str:
    """The whole of it in a few figures."""
    working = sum(a["state"] == "working" for a in found["agents"])
    clear = sum(p["standing"] == "checks pass" for p in found["open"])
    stuck = sum(_kind(p["standing"]) == "held" for p in found["open"])
    figures = ((f'{working} of {len(found["agents"])}', "agents working"),
               (f'{len(found["open"]) + found["more"]:,}', "pull requests open"),
               (f"{clear:,}", "with checks passing"), (f"{stuck:,}", "failing or in conflict"),
               (f'+{found["added"]:,} \u2212{found["removed"]:,}', "lines added and taken out"),
               (f'{len(found["here"]):,}', "worktrees not pushed"))
    return '<dl class="sum">' + "".join(
        f"<div><dt>{html.escape(what)}</dt><dd>{html.escape(n)}</dd></div>" for n, what in figures) + "</dl>"


def panel(found: dict | None, now: datetime | None = None) -> str:
    if found is None:
        return '<p class="note">Reading the work under way.</p>'
    now, e = now or datetime.now(timezone.utc), html.escape
    unread = (f'<p class="note">GitHub could not be read, so what is on it is '
              + ("from " + _ago(datetime.fromisoformat(found["as_of"]), now) + " ago" if found["as_of"] else "not here")
              + f'. It said: {e(found["why"])}</p>') if found["why"] else ""
    who = [_row(e(a["name"]), a["state"], "up" if a["state"] == "working" else "" if a["state"] == "idle" else "held",
                f'for {_ago(datetime.fromisoformat(a["since"]), now)}') for a in found["agents"]]
    order = sorted(found["open"], key=lambda p: (("held", "up", "").index(_kind(p["standing"])), p["repo"].lower(), p["number"]))
    merged = [_asked({**p, "standing": "merged", "after": None}) for p in found["merged"]]
    return summary(found) + unread + "".join(
        f"<h3>{title}</h3>" + (f"<p>{how}</p>" if how else "") + _list(rows, title) for title, how, rows in (
            ("Agents", "", who),
            ("Open pull requests", "Changed in the last week. <code>uv run qm merge</code> says which can be merged."
             + (f' {found["more"]} more are not listed.' if found["more"] else ""), [_asked(p) for p in order]),
            ("Only on this computer", "Push a branch once it is worth keeping.", [_held(w) for w in found["here"]]),
            ("Merged in the last two days", "", merged)) if rows)


def of_system(found: dict | None, repo: str) -> str:
    """The same of one repository, for its own page."""
    if not found:
        return ""
    rows = ([_asked(p, named=False) for p in found["open"] if p["repo"] == repo]
            + [_held(w, named=False) for w in found["here"] if w["repo"] == repo])
    return f"<h4>Under way</h4>{_list(rows, repo)}" if rows else ""


NOTHING = {"open": [], "merged": [], "more": 0}


class Work:
    """The last reading, taken again behind the page."""

    def __init__(self, clones, host=hosted, who=agents, here: Here | None = None) -> None:
        self.clones, self.host, self.who, self.here = clones, host, who, here or Here()
        self.found, self.last, self.why, self.as_of = NOTHING, None, "", None
        self.asked = kept.Kept(self._take, lambda: FRESH)

    def _take(self) -> dict:
        try:
            self.found, self.why = self.host(), ""
            self.as_of = datetime.now(timezone.utc).isoformat(timespec="seconds")
        except Unread as error:
            self.why = str(error)
        self.last = {**join(self.found, self.here.read(self.clones() or []), []), "why": self.why, "as_of": self.as_of}
        return self.last

    def now(self, wait: float | None = 0) -> dict | None:
        """None until the first reading has ended. Who is at work is read each
        time, since it is one small file each and changes by the minute."""
        self.asked.now(wait)
        return {**self.last, "agents": self.who()} if self.last else None
