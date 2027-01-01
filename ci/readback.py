"""What has been decided and what waits on a person, read back in one panel.

The dashboard's Decided panel is drawn from one reading here, of two records
that nothing else puts side by side:

    the notes kept with Note    qmcp holds each against a project; `GET /v1/notes`
                                lists them with when each was settled
    what sessions left          the close-out records in one folder, and of each
                                the sections whose heading names the person

**A note is settled through qmcp.** A press on Settled records the settling
qmcp's notes route reads, as an instruction for the note's project. Nothing is
edited and no model is asked. A settling is not undone here.

**A close-out record is read and never written.** The folder is
`QM_CLOSEOUTS`, or `.int/notes/closeout` beside this clone. Where it does not
exist, that half of the panel is not drawn. The person is whoever git commits
as on this machine, by first name; a heading of the second level that holds
the name is theirs.

A note goes back to its entry in To do by the talk `ci/triage.py` keeps for
that entry, so a note kept from another dashboard, or one whose talk was
started again, is listed without that way back.

What it cannot see: a decision nobody wrote down, a note in a qmcp on another
machine, and whether a line a session left has been dealt with since.
The answer is kept in this process and written nowhere, because a note or a
close-out record may name private repositories.
"""

from __future__ import annotations

import html
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kept  # noqa: E402
import manage  # noqa: E402
import roster  # noqa: E402
import triage  # noqa: E402

FRESH = 15                          # seconds a reading stands
MOST = 500                          # notes asked for; qmcp says whether older ones were left out
FOLDER = Path(os.environ.get("QM_CLOSEOUTS") or roster.CLONE.parent / ".int" / "notes" / "closeout")
OPENS = "A note on the to-do item "     # how `triage.Triage._note` opens one
SETTLE = "note/"                        # what a press on Settled begins with
LONGEST = 64                            # characters of a note's id
DOWN = ("qmcp is not running, so the notes it keeps cannot be read. Press Start beside qmcp "
        f"under Applications, or run `{triage.STARTS}`.")
OLD = ("This qmcp cannot list the notes it keeps. Update qmcp under Repositories, then stop "
       "and start it under Applications.")


def person() -> str:
    """The first name git commits under on this machine, or nothing."""
    status, out, _ = manage.run(["git", "config", "user.name"], 10)
    return out.split()[0] if status == 0 and out.split() else ""


def _stamp(said: str | None) -> datetime | None:
    """A time as qmcp writes it. One without a zone is UTC: its database keeps none."""
    try:
        at = datetime.fromisoformat((said or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    return at if at.tzinfo else at.replace(tzinfo=timezone.utc)


# --- what sessions left


def _items(lines: list[str]) -> list[str]:
    """A section's lines as its items: each bullet or numbered line with what
    continues it, and a paragraph that is neither as an item of its own."""
    items: list[list[str]] = []
    fenced = listed = gap = False
    for line in lines:
        bare = line.strip()
        if bare.startswith("```"):
            fenced = not fenced
        elif fenced:
            if items and bare:
                items[-1].append(f"`{bare}`")
        elif starts := re.match(r"\s{0,3}(?:[-*]|\d+[.)])\s+(.*)", line):
            items.append([starts.group(1).strip()])
            listed, gap = True, False
        elif not bare:
            gap = True
        elif items and (listed and line[:1].isspace() or not gap):
            items[-1].append(bare)      # an indented line stays with its list item past a blank one
            gap = False
        else:
            items.append([bare])
            listed = gap = False
    return [" ".join(item) for item in items]


def left(folder: Path, name: str) -> list[dict] | None:
    """Each close-out record that leaves something for `name`, newest first,
    or None where there is no such folder or nobody to read it for."""
    if not name or not folder.is_dir():
        return None
    theirs = re.compile(rf"(?<![A-Za-z]){re.escape(name)}(?![A-Za-z])", re.I)
    found = []
    for path in folder.glob("*.md"):
        try:
            text, changed = path.read_text(encoding="utf-8"), path.stat().st_mtime
        except (OSError, ValueError):
            continue
        title, sections, at = path.stem, [], None
        for line in text.splitlines():
            head = re.match(r"(#{1,6})\s+(.*)", line)
            if head and len(head.group(1)) == 1 and title == path.stem:
                title = head.group(2).strip()
            if head and len(head.group(1)) <= 2:
                at = None
                if len(head.group(1)) == 2 and theirs.search(head.group(2)):
                    at = {"heading": head.group(2).strip(), "lines": []}
                    sections.append(at)
            elif at is not None:
                at["lines"].append(line)
        sections = [{"heading": s["heading"], "items": _items(s["lines"])} for s in sections]
        if any(s["items"] for s in sections):
            found.append({"file": path.name, "title": title, "changed": changed,
                          "sections": [s for s in sections if s["items"]]})
    return sorted(found, key=lambda one: (-one["changed"], one["file"]))


# --- the reading


class Readback:
    """The last reading, taken again behind the page."""

    def __init__(self, talks: triage.Triage | None = None, ask=None, folder: Path | None = None,
                 name=person) -> None:
        self.talks, self.ask, self.folder, self.name = talks, ask or triage.ask, folder or FOLDER, name
        self.asked = kept.Kept(self._take, lambda: FRESH)

    def _entries(self) -> dict[str, dict]:
        """By the instruction that holds a note: the key of its entry in To do,
        what the entry is, and the words as they were typed."""
        talks = self.talks._load() if self.talks else {}
        return {turn["instruction"]: {"key": key, "said": turn.get("said") or "",
                                      "about": ": ".join(filter(None, [talk.get("title"), talk.get("id")]))}
                for key, talk in talks.items() for turn in talk.get("turns") or []
                if turn.get("note") and turn.get("instruction")}

    def _take(self) -> dict:
        name = self.name()
        found = {"notes": None, "more": False, "why": "", "name": name,
                 "left": left(self.folder, name), "folder": str(self.folder)}
        try:
            said = self.ask(f"/v1/notes?limit={MOST}")
        except triage.Unreachable as error:
            found["why"] = OLD if error.code == 404 else DOWN if not error.code else str(error)
            return found
        entries = self._entries()
        found["more"] = bool(said.get("more"))
        found["notes"] = [
            {"id": str(note["id"]), "project": str(note.get("project") or ""),
             "kept_at": note.get("kept_at") or "", "settled_at": note.get("settled_at") or "",
             **(entries.get(note["id"]) or {"key": "", "about": "", "said": str(
                 note.get("text") or "").removeprefix(OPENS)})}
            for note in said.get("notes") or []]
        return found

    def now(self, wait: float | None = 0) -> dict | None:
        return self.asked.now(wait)

    def settle(self, note: str) -> tuple[int, str]:
        """Record that a note is settled: an HTTP status and a sentence."""
        found = self.now(None) or {}
        one = next((n for n in found.get("notes") or [] if n["id"] == note), None)
        if not one:
            return 404, found.get("why") or "that note is not one qmcp lists"
        if one["settled_at"]:
            return 409, "that note is settled already"
        try:
            self.ask("/v1/instructions", {"text": f"Settled: the note {note}.", "source": "page",
                                          "project": one["project"] or "qm"})
        except triage.Unreachable as error:
            return 502, str(error)
        with self.asked.lock:
            self.asked.at = None
        self.now(None)                      # read again, so the page drawn next holds it
        return 200, "That note is settled. It is under Settled notes."


# --- drawing it


def _prose(text: str) -> str:
    """A line of a record, escaped: code between backticks, a link to a page on
    the web, and what the record set in bold."""
    said = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))
    said = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', said)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", said)


def _day(at: datetime) -> str:
    return f"{at.astimezone():%d %B %Y}".lstrip("0")


def _note(note: dict, shown: set[str]) -> str:
    e, at, done = html.escape, _stamp(note["kept_at"]), _stamp(note["settled_at"])
    entry = (f'<button type="button" data-entry="{e(note["key"])}" data-hold="decided entry {e(note["id"])}"'
             f' aria-label="Show its entry in To do: {e(note["about"])}">Show its entry in To do</button>'
             if note["key"] in shown else "")
    settle = "" if done else (
        f'<button type="button" data-act="settle" data-repository="{e(SETTLE + note["id"])}"'
        f' data-hold="decided settle {e(note["id"])}" aria-label="Settled: {e(note["said"][:80])}">Settled</button>')
    about = (f'<span class="note">{e(note["about"])}</span>' if note["about"] else "")
    when = f'<time datetime="{e(note["kept_at"])}">{at.astimezone():%H:%M}</time>' if at else ""
    ended = f'<span class="note">settled on {_day(done)}</span>' if done else ""
    acts = f'<span class="acts">{entry}{settle}</span>' if entry or settle else ""
    return (f'<li><span class="when">{when}</span><div><p>{e(note["said"])}</p>{about}{ended}</div>{acts}</li>')


def _notes(notes: list[dict], shown: set[str]) -> str:
    """By project, then by day, the newest of each first."""
    projects: dict[str, dict[str, list[dict]]] = {}
    for note in notes:                      # qmcp gives them newest first
        at = _stamp(note["kept_at"])
        day = _day(at) if at else "On a day qmcp did not give"
        projects.setdefault(note["project"] or "No project", {}).setdefault(day, []).append(note)
    return "".join(
        f"<h4>{html.escape(project)}</h4>" + "".join(
            f'<p class="day">{html.escape(day)}</p><ul class="kept">'
            + "".join(_note(note, shown) for note in some) + "</ul>" for day, some in days.items())
        for project, days in projects.items())


def _left(found: dict) -> str:
    e = html.escape
    out = [f"<h3>Left for {e(found['name'])} by sessions</h3>"
           "<p>What each session's close-out record leaves for a person to decide or do. They are "
           f"files in <code>{e(found['folder'])}</code>, and this page changes none of them. Answer "
           "one in a session, or keep the decision with Note beside its entry in To do. A line "
           "leaves this list when its file no longer holds it.</p>"]
    if not found["left"]:
        out.append(f'<p class="note">No close-out record there leaves anything for {e(found["name"])}.</p>')
    for one in found["left"]:
        written = _day(datetime.fromtimestamp(one["changed"], timezone.utc))
        out.append(f'<h4>{_prose(one["title"])}</h4><p class="note"><code>{e(one["file"])}</code>, '
                   f'changed on {written}</p>')
        for section in one["sections"]:
            out.append('<ul class="left">' + "".join(f"<li>{_prose(item)}</li>" for item in section["items"])
                       + "</ul>")
    return "".join(out)


def panel(found: dict | None, entries: set[str] | None = None) -> str:
    """The panel. `entries` is the key of each entry To do holds now."""
    if found is None:
        return '<p class="note">Reading what was decided.</p>'
    shown = entries or set()
    out = ["<h3>Notes kept</h3><p>A decision or a meeting note, kept with Note beside an entry in "
           "To do. qmcp holds each for the entry's project. Press Settled on one that needs "
           "nothing more from anybody.</p>"]
    if found["notes"] is None:
        out.append(f'<p class="job failed">{_why(found["why"])}</p>')
    else:
        open_, settled = ([n for n in found["notes"] if not n["settled_at"]],
                          [n for n in found["notes"] if n["settled_at"]])
        out.append(_notes(open_, shown) if open_ else
                   '<p class="note">No note waits to be settled. Press Note beside an entry in To do '
                   "to keep one.</p>")
        if settled:
            out.append(f'<details data-fold="decided settled"><summary>Settled notes</summary>'
                       f"{_notes(settled, shown)}</details>")
        if found["more"]:
            out.append('<p class="note">qmcp holds older notes than these. '
                       "<code>uv run qmcp instructions list</code> in qmcp lists every one.</p>")
    if found["left"] is not None:
        out.append(_left(found))
    return "".join(out)


def _why(why: str) -> str:
    """Why the notes could not be read, with its commands set as code."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(why))
