"""Ask the harness's agent about one thing on the To do list, and carry the talk.

A press on Triage sends qmcp an instruction: what the thing is, what this
machine and the host know of it, and what to answer. qmcp keeps it with the
project's earlier ones, which the agent is told, and asks a person before
anything runs; the page shows that question, and sends the answer pressed.

**What the agent may do.** Read files, in the clone the thing is about, or in
this one where that is not on this machine. The runtime is qmcp's `local`: the
model on this machine, whose tools cannot write. What it says is a proposal;
the presses that act are the ones already on the page.

**What it may get wrong.** Anything. A small model reads a few files and says
what it made of them, so its answer names what it read.

`triage.json`, beside what the dashboard keeps, says which instructions belong
to which thing. The talk itself is qmcp's record.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import instances  # noqa: E402
import manage  # noqa: E402

HARNESS = f"http://{instances.HOST}:{dashboard.BY_NAME['harness'].port}"
KEPT = dashboard.STATE.parent / "triage.json"
RUNTIME = "local"
ANSWERS = ("approve", "hold")
SAID_BY = "a person, on the QM dashboard"
KNOWN = 1500        # characters of what is known; the model's window is small
LONGEST = 2000      # characters a person may send at once

WORDS = {"recorded": "waiting to start", "unresolved": "waiting to start",
         "asking": "waiting for your answer", "consented": "starting", "acting": "working",
         "refused": "held, so nothing ran", "unanswered": "nobody answered in time, so nothing ran",
         "done": "answered", "failed": "it failed"}
GOING = ("asking", "consented", "acting")


class Unreachable(RuntimeError):
    """The harness did not answer, or refused; the words are for a person."""


def ask(path: str, body: dict | None = None) -> dict:
    """One request to the harness."""
    asked = urllib.request.Request(
        HARNESS + path, headers={"Content-Type": "application/json"},
        data=None if body is None else json.dumps(body).encode("utf-8"))
    try:
        with urllib.request.urlopen(asked, timeout=10) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as error:
        try:
            said = json.load(error).get("detail")
        except (ValueError, AttributeError):
            said = None
        raise Unreachable(said if isinstance(said, str) else
                          f"the harness answered {error.code}") from error
    except (OSError, ValueError) as error:
        raise Unreachable("The harness is not running. Start qmcp under Applications, "
                          "then try again.") from error


def known(row: dict | None) -> str:
    """What git here, or the host, says of a repository. Read when pressed."""
    if not row:
        return ""
    if row.get("path"):
        path, found = Path(row["path"]), []
        for title, command in (("Commits on no remote", manage.UNPUSHED),
                               ("Files not committed", ("status", "--porcelain=v2", "--branch"))):
            status, out, _ = manage.git(path, *command)
            # A changed file's line is eight fields and its path; a new one's, a mark.
            lines = [x.split(" ", 8)[-1] if x[:2] in ("1 ", "2 ") else x.removeprefix("? ")
                     for x in out.splitlines() if not x.startswith("# ")]
            if status == 0 and lines:
                found.append(f"{title}:\n" + "\n".join(lines[:15]))
        return "\n".join(found)[:KNOWN]
    if not (row.get("on_host") and row.get("name")):
        return ""
    status, out, _ = manage.run(
        ["gh", "repo", "view", f"{row['org']}/{row['name']}", "--json",
         "description,isFork,isEmpty,pushedAt,stargazerCount,licenseInfo"], 20)
    status_readme, readme, _ = manage.run(
        ["gh", "api", f"repos/{row['org']}/{row['name']}/readme",
         "-H", "Accept: application/vnd.github.raw"], 20)
    return ("The host says: " + out.strip() if status == 0 else "") + (
        "\nIts README begins:\n" + readme[:900] if status_readme == 0 else "")[:KNOWN]


def wording(item: dict, facts: str, here: bool) -> str:
    where = ("Read this project's files before you answer." if here else
             f"{item['id']} is not on this computer. The files you can read are another "
             f"project's, qm: search them for its name to see what still uses it.")
    return "\n".join(filter(None, [
        "Triage one item on a to-do list. Change nothing.",
        (f"The item: {item['id']}, on the list of {item['title']}" if item["id"] else f"The item: {item['title']}")
        + (f". It says: {item['said']}" if item["said"] else "") + ".",
        f"What is suggested: {item['how']}", facts, where,
        "Then say in a few plain sentences: what this is, what would be lost by doing it, "
        "and what you suggest. Name the files you read."]))


class Triage:
    """The talks, by the key of the thing each is about."""

    def __init__(self, ask=ask, known=known, kept: Path | None = None) -> None:
        self.ask, self.known, self.kept = ask, known, kept or KEPT
        self.lock = threading.Lock()

    def _load(self) -> dict[str, dict]:
        try:
            return json.loads(self.kept.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _add(self, key: str, item: dict, cwd: str, instruction: str, said: str) -> None:
        with self.lock:
            talks = self._load()
            talk = talks.setdefault(key, {"turns": []})
            talk.update(id=item["id"], title=item["title"], cwd=cwd)
            talk["turns"].append({"instruction": instruction, "said": said})
            self.kept.parent.mkdir(parents=True, exist_ok=True)
            self.kept.write_text(json.dumps(talks, indent=2), encoding="utf-8")

    def _send(self, key: str, item: dict, row: dict | None, text: str, said: str) -> None:
        cwd = str((row or {}).get("path") or manage.HERE)
        made = self.ask("/v1/instructions", {
            "text": text, "source": "page", "project": (row or {}).get("name") or item["id"] or "qm"})
        self._add(key, item, cwd, made["id"], said)
        self._act(made["id"], cwd)

    def _act(self, instruction: str, cwd: str) -> None:
        self.ask(f"/v1/instructions/{instruction}/act", {"runtime": RUNTIME, "budget": 1, "cwd": cwd})

    def press(self, key: str, act: str, text: str, item: dict | None,
              row: dict | None) -> tuple[int, str]:
        """An HTTP status and a sentence, empty where the talk says it."""
        try:
            talk = self._load().get(key)
            if act == "open":
                if talk:
                    return 200, ""
                if not item:
                    return 404, "that is no longer on the list"
                here = bool(row and row.get("path"))
                self._send(key, item, row, wording(item, self.known(row), here), "")
            elif not talk:
                return 404, "nothing has been asked about that yet"
            elif act == "say":
                text = text.strip()
                if not text or len(text) > LONGEST:
                    return 400, f"a message has from 1 to {LONGEST} characters"
                if self.read(key)["going"]:
                    return 409, "it is still on the last one"
                self._send(key, talk, {"path": talk["cwd"], "name": (row or {}).get("name")},
                           f"About the to-do item {talk['title']}: {talk['id']}. {text}", text)
            elif act == "again":
                self._act(talk["turns"][-1]["instruction"], talk["cwd"])
            elif act in ANSWERS:
                last = self.ask(f"/v1/instructions/{talk['turns'][-1]['instruction']}")
                if last["status"] != "asking" or not last.get("consent_request_id"):
                    return 409, "nothing is waiting for that answer"
                self.ask("/v1/human/responses", {"request_id": last["consent_request_id"],
                                                 "response": act, "responded_by": SAID_BY})
            else:
                return 404, "that is not something to press here"
        except Unreachable as error:
            return 502, str(error)
        return 200, ""

    def read(self, key: str) -> dict:
        """The talk as the page draws it. It never reads a request itself:
        that would expire it."""
        talk = self._load().get(key)
        if not talk:
            return {"key": key, "title": "", "id": "", "turns": [], "going": False, "why": ""}
        found = {"key": key, "title": talk["title"], "id": talk["id"], "turns": [], "going": False,
                 "why": "", "where": Path(talk["cwd"]).name}
        try:
            for turn in talk["turns"]:
                row = self.ask(f"/v1/instructions/{turn['instruction']}")
                status = row["status"]
                offers = (list(ANSWERS) if status == "asking" else
                          ["again"] if status in ("recorded", "unresolved", "unanswered", "failed",
                                                  "refused") else [])
                found["turns"].append({
                    "said": turn["said"], "status": status, "words": WORDS.get(status, status),
                    "answer": (row.get("outcome_text") or "") if status in ("done", "failed") else "", "offers": offers})
            last = found["turns"][-1]
            for earlier in found["turns"][:-1]:
                earlier["offers"] = []
            found["going"] = last["status"] in GOING
            if last["status"] == "acting":
                # What it did last, as its run prints it: `[output] read_file(README.md)`.
                done = re.findall(r"^\s*\[output\] (\w+)\((.*)\)$",
                                  "\n".join(self.ask("/v1/instructions/voice").get("output") or []), re.M)
                last["words"] = (f"working; so far {len(done)} looked at, last {done[-1][1]}" if done else
                                 "working; a small model can take some minutes")
            if last["status"] not in (*GOING, "done"):
                run, new = self.ask("/v1/instructions/voice"), last["status"] in ("recorded", "unresolved")
                mine = run.get("request_id") == talk["turns"][-1]["instruction"]
                if run.get("running") and mine:         # started, and not yet on its row
                    found["going"], last["offers"], last["words"] = True, [], "starting"
                elif run.get("running") and new:
                    found["why"] = "The harness is busy with something else, and does one at a time."
                elif mine and new:
                    found["why"] = "\n".join(run.get("output") or [])[-400:]
        except Unreachable as error:
            found["why"] = str(error)
        return found
