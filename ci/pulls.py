"""The pull requests To do lists: whose review is asked for, and what is a draft.

`ci/assigned.py` asks the host, with three searches of its own here: the third
counts the open pull requests the person asking opened, and says who that is. The answer
is kept in this process and written nowhere, because it may name private
repositories. A row leaves by itself once its pull request is reviewed, merged,
closed or marked ready, at the next reading.

The page never waits for this. Until the host has answered, and when it cannot
be read, To do says so and gives no figure.
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assigned  # noqa: E402
import kept  # noqa: E402
import manage  # noqa: E402

FRESH = 300         # seconds an answer stands
AGAIN = 60          # and a failure, before the host is asked again
WAIT = 60           # seconds one request may take
SEARCHES = {"reviews": assigned.SEARCHES["reviews"], "drafts": "is:pr draft:true",
            "own": "is:pr author:@me"}
NOBODY = {"reviews": [], "drafts": [], "own": 0, "login": "", "as_of": None, "why": ""}


def _gh(*args: str) -> SimpleNamespace:
    """`gh` as `manage` runs a command: no window, no prompt, and an end."""
    _, out, err = manage.run(["gh", *args], WAIT)
    return SimpleNamespace(stdout=out, stderr=err)


def _by_repository(items: list[assigned.Item]) -> dict[str, list[assigned.Item]]:
    found: dict[str, list[assigned.Item]] = {}
    for item in sorted(items, key=lambda i: (i.repo.lower(), i.number)):
        found.setdefault(item.repo, []).append(item)
    return found


def _listed(repo: str, search: str) -> str:
    return f"https://github.com/{repo}/pulls?q={quote('is:open ' + search)}"


def reviews(items: list[assigned.Item]) -> list[dict]:
    """A repository, and a link to each pull request that asks for a review."""
    return [{"id": repo.split("/")[-1],
             "said": "by " + ", ".join(sorted({i.author or "a deleted account" for i in some})),
             "links": [{"said": f"{i.number} {i.title}" + (" (draft)" if i.draft else ""),
                        "url": f"https://github.com/{repo}/pull/{i.number}"} for i in some]}
            for repo, some in _by_repository(items).items()]


def drafts(items: list[assigned.Item]) -> list[dict]:
    """A repository, and one link to its drafts, the most of them first."""
    return [{"id": repo.split("/")[-1],
             "said": f"{'the oldest ' if len(some) > 1 else ''}last changed {min(i.updated for i in some)}",
             "links": [{"said": f"{len(some)} draft{'s' if len(some) > 1 else ''}",
                        "url": _listed(repo, SEARCHES["drafts"])}]}
            for repo, some in sorted(_by_repository(items).items(), key=lambda pair: -len(pair[1]))]


class Pulls:
    """The last answer from the host, asked for again behind the page."""

    def __init__(self, org: str = assigned.DEFAULT_ORG, ask=_gh) -> None:
        self.org, self.ask = org, ask
        self.last: dict = dict(NOBODY)
        self.asked = kept.Kept(self._take, lambda: AGAIN if self.last["why"] else FRESH)

    def _take(self) -> dict:
        try:
            reading = assigned.read(self.org, SEARCHES, self.ask)
            found = reading.found
        except (assigned.HostUnavailable, assigned.Unreadable, ValueError, TypeError) as error:
            self.last = {**self.last, "why": (str(error).splitlines() or ["nothing"])[0][:200]}
        else:
            self.last = {"reviews": reviews(found["reviews"]), "drafts": drafts(found["drafts"]),
                         "own": reading.totals.get("own", 0), "login": reading.login,
                         "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"), "why": ""}
        return self.last

    def now(self, wait: float | None = 0) -> dict:
        """What the host last said. `as_of` is None until it has answered, and
        `why` says what went wrong when it was last asked. `login` is who asked,
        and `own` how many open pull requests that person opened."""
        self.asked.now(wait)
        return self.last
