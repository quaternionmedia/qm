"""`ci/readback.py` reads back the notes kept with Note and what sessions left.

qmcp is a fake that answers its notes route and takes what is recorded, and
the close-out records are files a test writes, so no test asks a harness or
reads this machine's own folder.
"""

from __future__ import annotations

import json
import re
import sys
import threading
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import readback  # noqa: E402
import splash  # noqa: E402
import triage  # noqa: E402
from test_splash import collected, estate, press, silent  # noqa: E402, F401

KEY = "archive/old-repo"
RECORD = """# A trial: close-out

## Landed

- Nothing of Ada's is here.

## Ada's

- Archiving `old-repo`. The panel offers the command.
- Whether the **pictures** may go, see [the page](https://example.org/p).

## Left for a session

- Not for a person.

## Decisions for Ada

1. **Test the microphone.** Start it, then run:

   ```
   vox self-report
   ```

2. Merge the second.
"""


class Qmcp:
    """What qmcp answers of its notes, and what it was asked to record."""

    def __init__(self):
        self.notes, self.recorded, self.down, self.old, self.more = [], [], False, False, False

    def keep(self, note, project, text, at, settled=None):
        self.notes.insert(0, {"id": note, "project": project, "text": text, "kept_at": at, "settled_at": settled})

    def __call__(self, path, body=None):
        if self.down:
            raise triage.Unreachable(triage.DOWN)
        if path.startswith("/v1/notes"):
            if self.old:
                raise triage.Unreachable("Not Found", 404)
            return {"notes": self.notes, "count": len(self.notes), "more": self.more, "projects": []}
        assert path == "/v1/instructions", path
        self.recorded.append(body)
        note = re.fullmatch(r"Settled: the note (.+)\.", body["text"]).group(1)
        next(n for n in self.notes if n["id"] == note)["settled_at"] = "2026-06-03T09:00:00Z"
        return {"id": "s1"}


@pytest.fixture
def qmcp():
    return Qmcp()


@pytest.fixture
def talks(tmp_path):
    """The talks as `ci/triage.py` keeps them: one note beside one entry of To do."""
    kept = tmp_path / "triage.json"
    kept.write_text(json.dumps({KEY: {"id": "old-repo", "title": "repositories to archive", "cwd": "x", "turns": [
        {"instruction": "t0", "said": ""},
        {"instruction": "n1", "said": "Archive it after the show.", "note": True}]}}), encoding="utf-8")
    return triage.Triage(kept=kept)


@pytest.fixture
def back(qmcp, talks, tmp_path):
    return readback.Readback(talks, qmcp, tmp_path / "closeout", lambda: "Ada")


def read(back):
    return back.now(None)


def test_a_note_is_read_back_under_its_project_and_its_day_newest_first(qmcp, back):
    """Mutation: group by day before project, or sort a project's days oldest
    first, and the order asserted here changes."""
    qmcp.keep("a1", "alpha", readback.OPENS + "A: alpha. The oldest.", "2026-06-01T12:00:00Z")
    qmcp.keep("b1", "beta", readback.OPENS + "B: beta. Of the other project.", "2026-06-01T13:00:00Z")
    qmcp.keep("a2", "alpha", readback.OPENS + "A: alpha. The day after.", "2026-06-02T12:00:00Z")
    qmcp.keep("a3", "alpha", readback.OPENS + "A: alpha. The newest.", "2026-06-02T12:30:00Z")
    text = readback.panel(read(back))
    heads = re.findall(r"<h4>([^<]+)</h4>", text)
    assert heads == ["alpha", "beta"]
    said = re.findall(r"<div><p>([^<]+)</p>", text)
    assert said == ["A: alpha. The newest.", "A: alpha. The day after.", "A: alpha. The oldest.",
                    "B: beta. Of the other project."]
    days = re.findall(r'<p class="day">([^<]+)</p>', text.split("<h4>beta")[0])
    assert days == ["2 June 2026", "1 June 2026"]


def test_a_note_kept_here_shows_the_words_typed_and_goes_back_to_its_entry(qmcp, back):
    """Mutation: offer the way back whatever To do holds, and a press leads nowhere."""
    qmcp.keep("n1", "old-repo", "A note on the to-do item repositories to archive: old-repo. Archive it after the show.",
              "2026-06-01T12:00:00Z")
    found = read(back)
    assert found["notes"][0]["said"] == "Archive it after the show."
    assert found["notes"][0]["about"] == "repositories to archive: old-repo"
    here = readback.panel(found, {KEY})
    assert f'data-entry="{KEY}"' in here and "Show its entry in To do" in here
    gone = readback.panel(found, {"archive/another"})
    assert "data-entry" not in gone and "Archive it after the show." in gone
    assert "data-entry" not in readback.panel(found, None)


def test_a_note_kept_elsewhere_is_listed_without_a_way_back(qmcp, back):
    """Mutation: list only the notes a talk here holds, and one kept from another page is lost."""
    qmcp.keep("x9", "alpha", readback.OPENS + "Review: alpha. Said at the meeting.", "2026-06-01T12:00:00Z")
    text = readback.panel(read(back), {KEY})
    assert "Review: alpha. Said at the meeting." in text and "data-entry" not in text


def test_a_settled_note_is_folded_away_and_has_no_press(qmcp, back):
    """Mutation: draw Settled on a note that is settled already."""
    qmcp.keep("a1", "alpha", readback.OPENS + "A: alpha. Open.", "2026-06-01T12:00:00Z")
    qmcp.keep("a2", "alpha", readback.OPENS + "A: alpha. Closed.", "2026-06-02T12:00:00Z", "2026-06-03T09:00:00Z")
    text = readback.panel(read(back))
    live, folded = text.split("<details")
    assert "Open." in live and "Closed." not in live
    assert "<summary>Settled notes</summary>" in folded and "Closed." in folded
    assert "settled on 3 June 2026" in folded
    assert text.count('data-act="settle"') == 1 and 'data-repository="note/a1"' in live


def test_settling_a_note_records_it_in_qmcp_for_the_notes_project(qmcp, back):
    """The text is the one qmcp's notes route reads as a settling. Mutation:
    record it with no project, or keep the old reading, and the note stays open."""
    qmcp.keep("a1", "alpha", readback.OPENS + "A: alpha. Open.", "2026-06-01T12:00:00Z")
    assert read(back)["notes"][0]["settled_at"] == ""
    assert back.settle("a1") == (200, "That note is settled. It is under Settled notes.")
    assert qmcp.recorded == [{"text": "Settled: the note a1.", "source": "page", "project": "alpha"}]
    assert back.now(0)["notes"][0]["settled_at"]
    assert back.settle("a1") == (409, "that note is settled already")
    assert back.settle("never")[0] == 404
    assert len(qmcp.recorded) == 1


def test_with_no_note_the_panel_says_how_to_keep_one(back):
    text = readback.panel(read(back))
    assert "Press Note beside an entry in To do" in text and "<details" not in text


def test_a_qmcp_that_is_down_or_too_old_says_what_to_do_and_the_records_are_still_read(qmcp, back, tmp_path):
    """Mutation: draw a harness that did not answer as one that holds no note."""
    (tmp_path / "closeout").mkdir()
    (tmp_path / "closeout" / "trial.md").write_text(RECORD, encoding="utf-8")
    qmcp.down = True
    down = readback.panel(read(back))
    assert "qmcp is not running" in down and "Press Start beside qmcp" in down
    assert "No note waits" not in down and "Archiving" in down
    assert back.settle("a1")[0] == 404
    qmcp.down, qmcp.old = False, True
    back.asked.at = None
    assert "cannot list the notes it keeps. Update qmcp" in readback.panel(read(back))


def test_older_notes_than_the_ones_asked_for_are_said_to_exist(qmcp, back):
    qmcp.keep("a1", "alpha", readback.OPENS + "A: alpha. Open.", "2026-06-01T12:00:00Z")
    qmcp.more = True
    assert "qmcp holds older notes than these" in readback.panel(read(back))


def test_a_time_with_no_zone_is_qmcps_and_is_utc():
    assert readback._stamp("2026-06-01T12:00:00") == readback._stamp("2026-06-01T12:00:00Z")
    assert readback._stamp("") is None and readback._stamp("soon") is None


def test_a_close_out_record_gives_the_sections_that_name_the_person(tmp_path):
    """Mutation: take every section of the second level, and what a session
    left for another session is put to a person."""
    (tmp_path / "trial.md").write_text(RECORD, encoding="utf-8")
    (tmp_path / "none.md").write_text("# Another\n\n## Landed\n\n- Ada's name in a line is no heading.\n",
                                      encoding="utf-8")
    found = readback.left(tmp_path, "Ada")
    assert [one["file"] for one in found] == ["trial.md"]
    assert found[0]["title"] == "A trial: close-out"
    assert [s["heading"] for s in found[0]["sections"]] == ["Ada's", "Decisions for Ada"]
    assert found[0]["sections"][0]["items"] == [
        "Archiving `old-repo`. The panel offers the command.",
        "Whether the **pictures** may go, see [the page](https://example.org/p)."]
    assert found[0]["sections"][1]["items"] == [
        "**Test the microphone.** Start it, then run: `vox self-report`", "Merge the second."]
    assert readback.left(tmp_path, "Adam") == [] and readback.left(tmp_path, "") is None


def test_with_no_folder_of_records_that_half_of_the_panel_is_not_drawn(back, tmp_path):
    """Mutation: draw the heading with nothing under it on a machine that keeps no such folder."""
    assert read(back)["left"] is None
    assert "by sessions" not in readback.panel(read(back))
    (tmp_path / "closeout").mkdir()
    back.asked.at = None
    text = readback.panel(read(back))
    assert "Left for Ada by sessions" in text and "No close-out record there leaves anything for Ada" in text


def test_what_a_session_left_is_drawn_with_its_file_and_no_press(back, tmp_path):
    (tmp_path / "closeout").mkdir()
    (tmp_path / "closeout" / "trial.md").write_text(RECORD, encoding="utf-8")
    text = readback.panel(read(back)).split("by sessions</h3>")[1]
    assert "<h4>A trial: close-out</h4>" in text and "<code>trial.md</code>" in text
    assert "<code>old-repo</code>" in text and "<b>pictures</b>" in text
    assert '<a href="https://example.org/p">the page</a>' in text
    assert "Not for a person" not in text and "<button" not in text


def test_what_a_note_or_a_record_says_is_escaped(qmcp, back, tmp_path):
    """A note is typed by anybody and a record written by a session. Mutation:
    drop an escape and the script is on the page."""
    bad = "<script>alert(1)</script>"
    (tmp_path / "closeout").mkdir()
    (tmp_path / "closeout" / "trial.md").write_text(
        f"# {bad}\n\n## Ada's {bad}\n\n- {bad} [x](javascript:alert(1)) `{bad}`\n", encoding="utf-8")
    qmcp.keep(bad, bad, readback.OPENS + bad, "2026-06-01T12:00:00Z")
    text = readback.panel(read(back), {bad})
    assert "<script>" not in text and "&lt;script&gt;" in text and 'href="javascript' not in text


def test_the_panel_states_no_count(qmcp, back, tmp_path):
    """Mutation: head a group with how many it holds."""
    (tmp_path / "closeout").mkdir()
    (tmp_path / "closeout" / "trial.md").write_text("# T\n\n## Ada's\n\n- One.\n- Two.\n", encoding="utf-8")
    for n in range(3):
        qmcp.keep(f"a{n}", "alpha", readback.OPENS + "A: alpha. Said.", "2026-06-01T12:00:00Z",
                  "2026-06-03T09:00:00Z" if n else None)
    text = re.sub(r"<code>[^<]*</code>|<time[^>]*>[^<]*</time>|<p class=\"day\">[^<]*</p>|settled on [^<]*|changed on [^<]*|<[^>]+>", " ",
                  readback.panel(read(back)))
    assert not re.findall(r"\d", text), text


def test_the_page_has_the_panel_and_a_press_on_settled_reaches_qmcp(qmcp, back, estate):  # noqa: F811
    """Mutation: pass the press to the clones, which hold no repository by that name."""
    qmcp.keep("a1", "alpha", readback.OPENS + "A: alpha. Open.", "2026-06-01T12:00:00Z")
    reading = splash.Reading(lambda: splash.read(collected(), silent))
    server = splash.Server(("127.0.0.1", 0), splash.handler(reading, {"pid": 7}, estate, back=back))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        read(back)
        document = splash.at_once(reading, estate, None, back=back)
        text = splash.page({**document, "repositories": []})
        assert '<section data-panel="decided"' in text and "A: alpha. Open." in text
        assert press(server.server_port, json.dumps({"repository": "note/a1", "act": "settle"})) == 200
        assert [body["text"] for body in qmcp.recorded] == ["Settled: the note a1."] and estate.asked == []
        assert press(server.server_port, json.dumps({"repository": "note/a1", "act": "settle"})) == 409
    finally:
        server.shutdown()
        server.server_close()


def test_a_page_with_no_reading_of_it_says_it_is_being_read():
    assert "Reading what was decided" in readback.panel(None)
