"""Ask the harness's agent about one thing on the To do list, and carry the talk.

A press on Triage sends qmcp an instruction: what the thing is, what this
machine and the host know of it, and what to answer. qmcp keeps it with the
project's earlier ones, which the agent is told, and asks a person before
anything runs; the page shows that question, and sends the answer pressed.

**A repository that is not on this machine is not put to a model.** What a
person asks of it are facts: is it empty, what replaces it, what still names
it. qmcp's `repository_triage` tool computes them from the host and this
clone, so the answer comes at once and nobody is asked first. It carries the
act of archiving as a proposal: the command and the page, for a person to
press. Nothing here archives. A message typed after it goes to the agent with
those facts.

**What the agent may do.** Read files, in the clone the thing is about, or in
this one where that is not on this machine. The runtime is qmcp's `local`: the
model on this machine, whose tools cannot write. What it says is a proposal;
the presses that act are the ones already on the page.

**What it may get wrong.** Anything. A small model reads a few files and says
what it made of them, so its answer names what it read.

**Checking an answer.** A press on Check this answer sends the answer back as a
claim, to qmcp's cross-check: several readers, each on its own and each looking
for something else. It is a question of its own to the person. The page shows
where each stands, and one that gave no usable verdict is on neither side. They
are the same small model, so their agreeing is a sign and not a proof.

`triage.json`, beside what the dashboard keeps, says which instructions belong
to which thing. The talk itself is qmcp's record.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import time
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
CHECK = "topology-crosscheck"
FACTS = "repository_triage"     # qmcp's tool: what the host and this clone say of a repository
FACT_SECONDS = 60               # it asks the host twice
HOST_PAGES = "https://github.com/"
ANSWERS = ("approve", "hold")
SAID_BY = "a person, on the QM dashboard"
KNOWN = 1500        # characters of what is known; the model's window is small
LONGEST = 2000      # characters a person may send at once
HEARD = 30          # seconds the harness is given to act on an answer

WORDS = {"recorded": "It did not start.", "unresolved": "It did not start.",
         "asking": "waiting for your answer", "consented": "starting", "acting": "working",
         "refused": "held, so nothing ran", "unanswered": "nobody answered in time, so nothing ran",
         "done": "answered", "failed": "it failed"}
GOING = ("asking", "consented", "acting")


class Unreachable(RuntimeError):
    """The harness did not answer, or refused; the words are for a person."""

    def __init__(self, said: str, code: int = 0) -> None:
        super().__init__(said)
        self.code = code


def ask(path: str, body: dict | None = None) -> dict:
    """One request to the harness."""
    asked = urllib.request.Request(
        HARNESS + path, headers={"Content-Type": "application/json"},
        data=None if body is None else json.dumps(body).encode("utf-8"))
    try:
        with urllib.request.urlopen(
                asked, timeout=FACT_SECONDS if path.startswith("/v1/tools/") else 10) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as error:
        try:
            said = json.load(error).get("detail")
        except (ValueError, AttributeError):
            said = None
        raise Unreachable(said if isinstance(said, str) else
                          f"the harness answered {error.code}", error.code) from error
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


def reader(row: dict) -> str:
    """Which model would read, as the harness's own question names it."""
    model = (row.get("detail") or {}).get("model") or {}
    if not model.get("name"):
        return ""
    whose = model.get("chosen_for")
    return model["name"] + ("" if whose in (None, row.get("project")) else
                            f", standing in as it is the one chosen for {whose}")


def why_not(output: list[str]) -> str:
    """What a run that ended before anybody was asked said of it, without the
    lines that say where it got to or what it spent."""
    kept = [line.strip() for line in output if line.strip() and not re.match(
        r"\s*(\[|summary:|clone:|consent:|This budget|\d+ of \d+ authorised)|.*  stages: ", line)]
    return "\n".join(kept)[-400:]


def proposed(result: dict) -> dict | None:
    """The act a person may make, as the page shows it: a command to copy and
    a page on the host to open. None where there is nothing left to do."""
    act = result.get("proposal") or {}
    if result.get("suggests") == "nothing" or not act.get("command"):
        return None
    page = str(act.get("page") or "")
    return {"act": str(act.get("act") or ""), "command": str(act["command"]),
            "page": page if page.startswith(HOST_PAGES) else "",
            "suggested": result.get("suggests") == "archive",
            "holds": [str(one) for one in act.get("holds") or []]}


STANDS = {"yes": "agrees", "no": "disagrees", "none": "not counted"}


def verdicts(row: dict) -> tuple[str, list[dict]]:
    """What a check found: a sentence, and where each checker stands and why.

    A check whose row says failed may still hold answers, since one checker that
    could not finish is enough to fail it."""
    checkers = [{"name": a["name"], "stands": STANDS.get(a["verdict"], STANDS["none"]), "reason": a["reason"]}
                for a in ((row.get("detail") or {}).get("outcome") or {}).get("answers") or []]
    if not checkers:
        return "", []
    count = {stand: sum(c["stands"] == stand for c in checkers) for stand in STANDS.values()}
    counted = count["agrees"] + count["disagrees"]
    left_out = f" {count['not counted']} could not be counted." if count["not counted"] else ""
    if not counted:
        return "No checker gave a verdict that counts, so the answer is not checked.", checkers
    if count["agrees"] and count["disagrees"]:
        return f"The checkers disagree: {count['agrees']} for the answer, {count['disagrees']} against.{left_out}", checkers
    many, verb = ("One checker", "agrees") if counted == 1 else (f"{counted} checkers", "agree")
    return f"{many} {verb if count['agrees'] else 'dis' + verb} with the answer.{left_out}", checkers


class Triage:
    """The talks, by the key of the thing each is about."""

    def __init__(self, ask=ask, known=known, kept: Path | None = None) -> None:
        self.ask, self.known, self.kept = ask, known, kept or KEPT
        self.lock = threading.Lock()
        self.sending: set[str] = set()          # the talks a turn is being added to
        self.answered: dict[str, float] = {}    # the questions answered here, and when

    def _load(self) -> dict[str, dict]:
        try:
            return json.loads(self.kept.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _add(self, key: str, item: dict, cwd: str, instruction: str, said: str,
             checks: bool) -> None:
        with self.lock:
            talks = self._load()
            talk = talks.setdefault(key, {"turns": []})
            talk.update(id=item["id"], title=item["title"], cwd=cwd)
            talk["turns"].append({"instruction": instruction, "said": said, "checks": checks})
            self.kept.parent.mkdir(parents=True, exist_ok=True)
            self.kept.write_text(json.dumps(talks, indent=2), encoding="utf-8")

    def _send(self, key: str, item: dict, row: dict | None, text: str, said: str,
              checks: bool = False) -> str:
        """Record a turn and start it. What stopped it from starting is returned:
        the turn is in the talk by then, so it was sent, and can be asked again."""
        cwd = str((row or {}).get("path") or manage.HERE)
        made = self.ask("/v1/instructions", {
            "text": text, "source": "page", "project": (row or {}).get("name") or item["id"] or "qm"})
        self._add(key, item, cwd, made["id"], said, checks)
        try:
            self._act(made["id"], cwd, checks)
        except Unreachable as error:
            return str(error)
        return ""

    def _facts(self, key: str, item: dict, asked: dict, again: bool = False) -> str:
        """Have qmcp compute what is known of a repository, and keep the call
        as the talk's turn. No model runs, so nobody is asked first."""
        made = self.ask(f"/v1/tools/{FACTS}", {"input": asked})
        with self.lock:
            talks = self._load()
            talk = talks.setdefault(key, {"turns": []})
            talk.update(id=item["id"], title=item["title"], cwd=asked["where"])
            turn = {"invocation": made["invocation_id"], "input": asked, "said": ""}
            if again and talk["turns"]:
                talk["turns"][-1] = turn
            else:
                talk["turns"].append(turn)
            self.kept.parent.mkdir(parents=True, exist_ok=True)
            self.kept.write_text(json.dumps(talks, indent=2), encoding="utf-8")
        return ""

    def _known(self, talk: dict) -> str:
        """What the talk's facts turn found, for a message that follows it."""
        for turn in talk["turns"]:
            if turn.get("invocation"):
                try:
                    result = self.ask(f"/v1/invocations/{turn['invocation']}").get("result") or {}
                except Unreachable:
                    return ""
                says = " ".join(result.get("says") or [])[:KNOWN]
                return (f" What is known, from the host and this clone: {says} You cannot archive"
                        " or change anything; if asked to, say that it is the person's to do."
                        if says else "")
        return ""

    def _act(self, instruction: str, cwd: str, checks: bool) -> None:
        carrier = {"topology": CHECK} if checks else {"runtime": RUNTIME}
        try:
            self.ask(f"/v1/instructions/{instruction}/act", {**carrier, "budget": 1, "cwd": cwd})
        except Unreachable as error:
            if checks and error.code == 422:
                raise Unreachable("This qmcp is too old to check an answer. Update it under Repositories, "
                                  "stop and start it under Applications, then press Ask again.") from error
            raise

    def press(self, key: str, act: str, text: str, item: dict | None,
              row: dict | None) -> tuple[int, str]:
        """An HTTP status and a sentence, empty where the talk says it.

        One press at a time adds to a talk: a second would find the first not
        there yet, and start another beside it."""
        if act not in ("open", "say", "check"):
            return self._press(key, act, text, item, row)
        with self.lock:
            if key in self.sending:
                return (200, "") if act == "open" else (409, "it is still on the last one")
            self.sending.add(key)
        try:
            return self._press(key, act, text, item, row)
        finally:
            with self.lock:
                self.sending.discard(key)

    def _press(self, key: str, act: str, text: str, item: dict | None,
               row: dict | None) -> tuple[int, str]:
        try:
            talk = self._load().get(key)
            if act == "open":
                if talk:
                    return 200, ""
                if not item:
                    return 404, "that is no longer on the list"
                here = bool(row and row.get("path"))
                if row and not here and row.get("on_host") and row.get("name") and row.get("org"):
                    try:
                        return 200, self._facts(key, item, {
                            "repository": f"{row['org']}/{row['name']}", "where": str(manage.HERE)})
                    except Unreachable as error:
                        if error.code != 404:       # a qmcp without the tool asks the agent
                            raise
                return 200, self._send(key, item, row, wording(item, self.known(row), here), "")
            elif not talk:
                return 404, "nothing has been asked about that yet"
            elif act == "say":
                text = text.strip()
                if not text or len(text) > LONGEST:
                    return 400, f"a message has from 1 to {LONGEST} characters"
                if self.read(key)["going"]:
                    return 409, "it is still on the last one"
                return 200, self._send(
                    key, talk, {"path": talk["cwd"], "name": (row or {}).get("name")},
                    f"About the to-do item {talk['title']}: {talk['id']}.{self._known(talk)} {text}",
                    text)
            elif act == "check":
                shown = self.read(key)
                if shown["why"] and len(shown["turns"]) < len(talk["turns"]):
                    return 502, shown["why"]
                last = shown["turns"][-1]
                if "check" not in last["offers"]:
                    return 409, "there is no answer to check"
                return 200, self._send(
                    key, talk, {"path": talk["cwd"], "name": (row or {}).get("name")},
                    f"About {talk['id'] or talk['title']}: {last['answer'][:LONGEST]}",
                    "Check this answer.", checks=True)
            elif act == "again" and talk["turns"][-1].get("invocation"):
                return 200, self._facts(key, talk, talk["turns"][-1]["input"], again=True)
            elif act == "again":
                self._act(talk["turns"][-1]["instruction"], talk["cwd"], talk["turns"][-1].get("checks", False))
            elif act in ANSWERS:
                if talk["turns"][-1].get("invocation"):
                    return 409, "nothing is waiting for that answer"
                last = self.ask(f"/v1/instructions/{talk['turns'][-1]['instruction']}")
                if last["status"] != "asking" or not last.get("consent_request_id"):
                    return 409, "nothing is waiting for that answer"
                self.ask("/v1/human/responses", {"request_id": last["consent_request_id"],
                                                 "response": act, "responded_by": SAID_BY})
                self.answered[last["consent_request_id"]] = time.monotonic()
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
            return {"key": key, "title": "", "id": "", "turns": [], "going": key in self.sending, "why": ""}
        found = {"key": key, "title": talk["title"], "id": talk["id"], "turns": [], "going": False,
                 "why": "", "where": Path(talk["cwd"]).name
                 if any(not turn.get("invocation") for turn in talk["turns"]) else ""}
        try:
            row: dict = {}
            for turn in talk["turns"]:
                if turn.get("invocation"):
                    call = self.ask(f"/v1/invocations/{turn['invocation']}")
                    result, failed = call.get("result") or {}, bool(call.get("error"))
                    found["turns"].append({
                        "said": "", "status": "failed" if failed else "done", "checks": False,
                        "words": str(call.get("error") or "")[:400] if failed else WORDS["done"],
                        "checkers": [], "answer": "\n".join(result.get("says") or []),
                        "offers": ["again"] if failed else [], "reader": "", "busy": False,
                        "at": call.get("completed_at") or "",
                        "proposal": None if failed else proposed(result)})
                    continue
                row = self.ask(f"/v1/instructions/{turn['instruction']}")
                status = row["status"]
                offers = (list(ANSWERS) if status == "asking" else
                          ["check"] if status == "done" and row.get("outcome_text") and not turn.get("checks") else
                          ["again"] if status in ("recorded", "unresolved", "unanswered", "failed",
                                                  "refused") else [])
                ended = status in ("done", "failed")
                summary, checkers = verdicts(row) if ended and turn.get("checks") else ("", [])
                found["turns"].append({
                    "said": turn["said"], "status": status, "words": WORDS.get(status, status),
                    "checks": turn.get("checks", False), "checkers": checkers,
                    "answer": summary or (row.get("outcome_text") or "") if ended else "", "offers": offers,
                    "reader": reader(row) if status == "asking" else "",
                    "busy": status in ("consented", "acting"), "at": row.get("updated_at") or ""})
            last = found["turns"][-1]
            if talk["turns"][-1].get("invocation"):
                for earlier in found["turns"][:-1]:
                    earlier["offers"] = []
                return found
            if last["status"] == "asking" and (
                    time.monotonic() - self.answered.get(row.get("consent_request_id"), -HEARD) < HEARD):
                # Answered, and the harness has not said so on its row yet.
                last.update(status="consented", words="your answer is sent", offers=[], busy=True)
            for earlier in found["turns"][:-1]:
                earlier["offers"] = []
            found["going"] = last["status"] in GOING
            if last["status"] == "acting":
                # What it did last, as its run prints it: `[output] read_file(README.md)`.
                printed = "\n".join(self.ask("/v1/instructions/voice").get("output") or [])
                done = re.findall(r"^\s*\[output\] (?:cross-checker: )?(\w+)\((.*)\)$", printed, re.M)
                ended = len(re.findall(r"^\s*\[finished\] cross-checker:", printed, re.M))
                last["words"] = "working; " + (
                    f"{ended} of the readers finished" if ended else
                    f"so far {len(done)} looked at, last {done[-1][1]}" if done else
                    "three readers, one after another, can take many minutes" if last["checks"] else
                    "a small model can take some minutes")
            if last["status"] not in (*GOING, "done"):
                run, new = self.ask("/v1/instructions/voice"), last["status"] in ("recorded", "unresolved")
                mine = run.get("request_id") == talk["turns"][-1]["instruction"]
                if run.get("running") and mine:         # started, and not yet on its row
                    found["going"], last["offers"], last["words"], last["busy"] = True, [], "starting", True
                elif run.get("running") and new:
                    found["why"] = "The harness is busy with something else, and does one at a time."
                elif new:
                    found["why"] = why_not(run.get("output") or []) if mine else ""
        except Unreachable as error:
            found["why"] = str(error)
        return found
