"""What on this machine needs a person, and how each is done.

The splash page's first panel. A step is here only where leaving it costs
something and there is a press or a command that settles it. What is merely
true is on the panel of what it is true of. `steps` reads nothing itself:
it is given what the page has already read.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

YOURS, ROSTER = "yours", "roster"

SEVERAL = {"a port to identify": "ports to identify"}
"""A group's name in the header where more than one step is in it."""

OLD = timedelta(days=7)
"""How long a clone goes without asking the host before that is worth saying."""


def _many(n: int, one: str, more: str) -> str:
    return f"{n} {one if n == 1 else more}"


def unsaved(row: dict) -> list[str]:
    """The work in a clone that no other machine holds."""
    return [words for n, words in (
        (row.get("only_here"), _many(row.get("only_here") or 0, "commit", "commits") + " not pushed"),
        (row.get("dirty"), _many(row.get("dirty") or 0, "file", "files") + " not committed")) if n]


def _stale(row: dict, now: datetime) -> bool:
    if not row["fetched"]:
        return True
    return now - datetime.fromisoformat(row["fetched"].replace("Z", "+00:00")) > OLD


def _step(title: str, how: str, items: list[dict] = (), *, act: str | None = None,
          every: str | None = None, command: str | None = None, where: str = "qm",
          key: str = "", decide: bool = False, whose: str = YOURS, group: str = "") -> dict:
    """`act` is the press each item offers, and `every` the words of one press
    that does it to them all. `key` names the kind of step, whatever its count
    says today, and `decide` marks a list a person takes items off. `whose`
    is `ROSTER` for upkeep of the organisation's list of repositories, which is
    settled in the corpus and not on this computer. `group` is what the header
    calls the step, short and with no count."""
    return {"key": key, "decide": decide, "whose": whose, "group": group, "title": title, "how": how, "items": list(items), "act": act, "every": every,
            "command": command, "where": where}


def steps(rows: list[dict], waiting: int, unknown: list[int], settle: list[dict],
          now: datetime | None = None, proposed: list[dict] = (), pulls: dict | None = None) -> list[dict]:
    """In the order they could cost something: somebody waiting, work that one
    disk holds, then what is only out of date or undecided. A host that cannot
    be read comes before what it would have listed."""
    now = now or datetime.now(timezone.utc)
    found = []
    if waiting:
        found.append(_step(
            f'{_many(waiting, "request waits", "requests wait")} for your answer',
            "Whatever asked has stopped until then.",
            command="uv run qmcp human", where="qmcp", key="waiting", group="requests waiting"))
    pulls = pulls or {"reviews": [], "drafts": []}
    if pulls.get("why") and not pulls.get("as_of"):
        signed_out = "gh auth login" in pulls["why"]
        found.append(_step(
            "Sign this computer in to GitHub" if signed_out else "GitHub cannot be read from this computer",
            "Pull requests that wait for you are listed here once it is."
            + ("" if signed_out else f' It said: {pulls["why"]}'),
            command="gh auth login" if signed_out else "gh auth status", where="a terminal", key="host",
            group="GitHub sign-in" if signed_out else "GitHub not read"))
    if asked := pulls["reviews"]:
        found.append(_step(
            f'{_many(len(asked), "repository has", "repositories have")} pull requests waiting for your review',
            "Whoever opened one is waiting for you. Read it on GitHub, and approve it or say what to change.",
            asked, key="reviews", group="reviews waiting"))
    if broken := [r for r in rows if r["state"] == "unreadable"]:
        found.append(_step(
            f'{_many(len(broken), "clone", "clones")} git cannot read',
            "Open the folder and run `git status`, which says what is wrong.",
            [{"id": r["id"], "said": r.get("why") or ""} for r in broken], act="open", key="unreadable",
            group="clones git cannot read"))
    alone = sorted((r for r in rows if unsaved(r)),
                   key=lambda r: (-(r.get("only_here") or 0), -r["dirty"], r["id"].lower()))
    if alone:
        found.append(_step(
            f'{_many(len(alone), "repository has", "repositories have")} work only this computer holds',
            "Open the folder, commit what is worth keeping, and push its branch.",
            [{"id": r["id"], "said": ", ".join(unsaved(r))
              + ("" if r.get("origin", True) else ", and no remote to push to")} for r in alone],
            act="open", key="unsaved", group="work not pushed"))
    late = [r for r in rows if "update" in r["acts"]]
    if late:
        found.append(_step(
            f'{_many(len(late), "repository is", "repositories are")} out of date',
            "There is newer work to bring here, and nothing of yours in its way.",
            [{"id": r["id"], "said": _many(r["behind"], "commit", "commits") + " behind"}
             for r in late], act="update", every="Update all" if len(late) > 1 else None, key="behind",
            group="repositories out of date"))
    old = [r for r in rows if "fetch" in r["acts"] and _stale(r, now)]
    if old:
        found.append(_step(
            f'{_many(len(old), "repository has", "repositories have")} not been checked for a week',
            "Fetching asks for what is new, and changes none of your files.", every="Fetch every clone", act="fetch", key="unfetched",
            group="clones not checked"))
    for port in unknown:
        found.append(_step(f"Something unknown holds port {port}",
                           "An application here needs that port. This names the program holding it.",
                           command=f"uv run qm instances --port {port}", key=f"port-{port}",
                           group="a port to identify"))
    kinds: dict[tuple[str, str], list[dict]] = {}
    for one in settle:
        kinds.setdefault((one["title"], one["how"]), []).append(one)
    for (title, how), some in kinds.items():
        found.append(_step(f'{_many(len(some), "repository", "repositories")} {title}', how,
                           [{"id": s["id"], "said": ""} for s in some], key=f"settle-{title}", whose=ROSTER,
                           group="roster upkeep"))
    if drafted := pulls["drafts"]:
        found.append(_step(
            f'{_many(len(drafted), "repository has", "repositories have")} draft pull requests',
            "Mark a draft ready once it is finished, or close it if nobody will finish it.",
            drafted, key="drafts", group="draft pull requests"))
    for one in proposed:
        found.append(_step(f'{_many(len(one["items"]), "repository", "repositories")} {one["title"]}',
                           one["how"], one["items"], key=f'decide-{one["title"]}', decide=True,
                           group="repositories to decide"))
    return found


def own(steps: list[dict]) -> list[dict]:
    """What is this person's to do on this computer, in the same order."""
    return [s for s in steps if s["whose"] == YOURS]


def groups(steps: list[dict]) -> list[dict]:
    """What the header names: each group of this person's steps once, in the
    list's order, with the key of its first step."""
    found: dict[str, dict] = {}
    for step in own(steps):
        one = found.setdefault(step["group"], {"name": step["group"], "key": step["key"], "steps": 0})
        one["steps"] += 1
    return [{"name": SEVERAL.get(g["name"], g["name"]) if g["steps"] > 1 else g["name"], "key": g["key"]}
            for g in found.values()]


def things(steps: list[dict]) -> dict[str, dict]:
    """Each entry on the list by a key of its own, for a talk about it: every
    item of a step that has some, and otherwise the step."""
    return {f'{s["key"]}/{i["id"]}' if i["id"] else s["key"]:
            {"title": s["title"].split(" ", 1)[1] if s["items"] else s["title"],
             "how": s["how"], **i,
             "said": "; ".join(filter(None, [*(x["said"] for x in i.get("links") or []), i["said"]]))}
            for s in steps for i in (s["items"] or [{"id": "", "said": ""}])}
