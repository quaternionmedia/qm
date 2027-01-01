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
press. Nothing here archives.

**A message typed after those facts is a question for a model that holds the
same tools and nothing else.** qmcp's `POST /v1/questions` puts it to the
model on this machine with the tools named `repository_...`, which only read.
It reads no file and cannot act, so nobody is asked first, and the answer
names the model and each tool it called. Where qmcp finds the question more
than that model could answer from its tools, the page offers a press that
hands it to the agent that reads files, which asks first. A qmcp without the
route is sent the message as an instruction for that agent, with the facts.

**A note needs no model.** A press on Keep as a note records what was typed
as an instruction in qmcp, for the thing's project, and acts on nothing: no
question is asked and nothing reads. It can be kept at any time, while an
answer is awaited too. qmcp hands a project's earlier instructions to a later
act, so the agent is told the notes.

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
ABOUT = "repository"            # the tools a typed question about such a repository is answered with
HANDED = "Ask the agent that reads files."
HOST_PAGES = "https://github.com/"
ANSWERS = ("approve", "hold")
SAID_BY = "a person, on the QM dashboard"
KNOWN = 1500        # characters of what is known; the model's window is small
LONGEST = 2000      # characters a person may send at once
HEARD = 30          # seconds the harness is given to act on an answer

WORDS = {"recorded": "It did not start.", "unresolved": "It did not start.",
         "asking": "waiting for your answer", "consented": "starting", "acting": "working",
         "refused": "You pressed Do not, so nothing was read.",
         "unanswered": "Nobody answered the question in time, so nothing was read.",
         "done": "answered", "failed": "It failed.",
         "noted": "Kept as a note in qmcp. No model read it.",
         "lost": "qmcp no longer holds this one, so what was said is gone."}
STARTS = "uv run qm dashboard --start harness"
DOWN = ("qmcp is not running. Press Start beside qmcp under Applications, or run "
        f"`{STARTS}`, then press Ask again.")
# What a run that could not start said, and the one thing that gets past it.
WAYS = (("model service does not answer", "Press Start beside model service under Applications, or run "
                                          "`ollama serve`, then press Ask again."),
        ("is not served here", "Press Download beside model service under Applications, or run the "
                               "`ollama pull` it names, then press Ask again."),
        ("is not ready", "Run `uv run qmcp localmodel check` in qmcp to see why, then press Ask again."))
USUAL_AGE = 120     # seconds a reading of how long an act takes is kept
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
        raise Unreachable(DOWN) from error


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


def looked(asked: dict) -> str:
    """Who answered a question and what it read, as one line under the answer."""
    model = asked.get("model") or {}
    whose = model.get("chosen_for")
    calls = [f"`{call.get('tool')}({', '.join(str(v) for v in (call.get('input') or {}).values())})`"
             + (" (refused)" if call.get("error") else "") for call in asked.get("called") or []]
    took = f" in {asked['seconds']:.0f} s" if asked.get("seconds") else ""
    return (f"{model.get('name') or 'A model'}"
            + ("" if whose in (None, asked.get("about")) else f", the one chosen for {whose},")
            + f" answered{took}. It called "
            + (", ".join(calls) if calls else "no tool") + " and read no file."
            + (f" qmcp marks the question as more than it could answer: {asked['beyond']}."
               if asked.get("beyond") else ""))


def why_not(output: list[str]) -> str:
    """What a run that ended before anybody was asked said of it, without the
    lines that say where it got to or what it spent."""
    kept = [line.strip() for line in output if line.strip() and not re.match(
        r"\s*(\[|summary:|clone:|consent:|This budget|\d+ of \d+ authorised)|.*\bstages: ", line)]
    said = "\n".join(kept)[-400:]
    way = next((to for words, to in WAYS if words in said), "")
    return f"{said}\n{way}" if way else said


def lasting(seconds: float) -> str:
    """A length of time, as a person says it."""
    minutes = round(seconds / 60)
    return ("under a minute" if seconds < 45 else "about a minute" if minutes <= 1 else
            f"about {minutes} minutes")


def asked(talk: dict) -> dict | None:
    """The last turn that asks something. A note asks nothing."""
    return next((turn for turn in reversed(talk["turns"]) if not turn.get("note")), None)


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
        self.usually: tuple[float, str] = (float("-inf"), "")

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

    def usual(self) -> str:
        """How long the agent's last few answers took, in a sentence, or nothing
        where none is on record. Asked for once in a while, not at each reading."""
        at, said = self.usually
        if time.monotonic() - at < USUAL_AGE:
            return said
        took = sorted(
            seconds for row in self.ask("/v1/instructions?limit=50").get("instructions") or []
            if row.get("status") == "done" and row.get("runtime") == RUNTIME
            and (seconds := ((row.get("detail") or {}).get("outcome") or {}).get("elapsed_seconds")))
        said = f"The last {len(took)} took {lasting(took[len(took) // 2])} each." if len(took) > 1 else (
            f"The last one took {lasting(took[0])}." if took else "")
        self.usually = (time.monotonic(), said)
        return said

    def _note(self, key: str, item: dict, row: dict | None, text: str) -> None:
        """Keep what was typed in qmcp, against the thing's project. Nothing acts on it."""
        made = self.ask("/v1/instructions", {
            "text": f"A note on the to-do item {item['title']}: {item['id']}. {text}",
            "source": "page", "project": (row or {}).get("name") or item["id"] or "qm"})
        with self.lock:
            talks = self._load()
            talk = talks.setdefault(key, {"turns": []})
            talk.update(id=item["id"], title=item["title"],
                        cwd=talk.get("cwd") or str((row or {}).get("path") or manage.HERE))
            talk["turns"].append({"instruction": made["id"], "said": text, "note": True})
            self.kept.parent.mkdir(parents=True, exist_ok=True)
            self.kept.write_text(json.dumps(talks, indent=2), encoding="utf-8")

    def _forget(self, key: str) -> None:
        with self.lock:
            talks = self._load()
            talks.pop(key, None)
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

    def _question(self, key: str, talk: dict, text: str, again: bool = False) -> str:
        """Put what was typed to the model that holds the repository tools and
        nothing else, and keep the question as the talk's turn. It cannot act
        and reads no file, so nobody is asked first."""
        facts = next(turn for turn in talk["turns"] if turn.get("invocation"))["input"]
        # The clone is named, or the model makes up a path to search.
        made = self.ask("/v1/questions", {"about": ABOUT, "question": (
            f"About the repository {facts['repository']}: {text}\nThe clone on this machine to search"
            f" for files that name it, as `where`: {facts['where']}")})
        with self.lock:
            talks = self._load()
            turns = talks[key]["turns"]
            turn = {"question": made["id"], "said": text}
            at = next((at for at in reversed(range(len(turns))) if not turns[at].get("note")), None)
            if again and at is not None:
                turns[at] = turn
            else:
                turns.append(turn)
            self.kept.write_text(json.dumps(talks, indent=2), encoding="utf-8")
        return ""

    def _asked(self, turn: dict, blank: dict) -> tuple[dict, dict]:
        """A question's turn as the page draws it, and what qmcp holds for it."""
        held = self.ask(f"/v1/questions/{turn['question']}")
        state = held.get("state")
        status = {"running": "acting", "answered": "done"}.get(state, "failed")
        ended = state != "running"
        return {**blank, "status": status,
                "words": ("working; the model reads what qmcp's repository tools say" if not ended else
                          WORDS["done"] if status == "done" else str(held.get("why") or WORDS["failed"])[:400]),
                "answer": str(held.get("answer") or ""), "busy": not ended,
                "offers": ((["hand"] if held.get("beyond") and not held.get("instruction") else [])
                           + (["again"] if status == "failed" else [])) if ended else [],
                "tools": looked(held) if status == "done" else "",
                "at": held.get("asked_at") or ""}, held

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
        if act not in ("open", "say", "check", "note", "forget", "hand"):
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
            if act == "note":
                text = text.strip()
                if not text or len(text) > LONGEST:
                    return 400, f"a note has from 1 to {LONGEST} characters"
                if not (talk or item):
                    return 404, "that is no longer on the list"
                self._note(key, talk or item, row, text)
                return 200, ""
            if act == "forget":
                if talk and not any(turn["status"] == "lost" for turn in self.read(key)["turns"]):
                    return 409, "qmcp still holds this talk"
                self._forget(key)
                talk, act = None, "open"
            last = asked(talk) if talk else None
            if act == "open":
                if last:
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
            elif not last:
                return 404, "nothing has been asked about that yet"
            elif act == "say":
                text = text.strip()
                if not text or len(text) > LONGEST:
                    return 400, f"a message has from 1 to {LONGEST} characters"
                if self.read(key)["going"]:
                    return 409, "it is still on the last one"
                if any(turn.get("invocation") for turn in talk["turns"]):
                    try:
                        return 200, self._question(key, talk, text)
                    except Unreachable as error:
                        if error.code != 404:       # a qmcp without the route asks the agent
                            raise
                return 200, self._send(
                    key, talk, {"path": talk["cwd"], "name": (row or {}).get("name")},
                    f"About the to-do item {talk['title']}: {talk['id']}.{self._known(talk)} {text}",
                    text)
            elif act == "check":
                shown = self.read(key)
                if shown["why"] and len(shown["turns"]) < len(talk["turns"]):
                    return 502, shown["why"]
                answer = next(turn for turn in reversed(shown["turns"]) if turn["status"] != "noted")
                if "check" not in answer["offers"]:
                    return 409, "there is no answer to check"
                return 200, self._send(
                    key, talk, {"path": talk["cwd"], "name": (row or {}).get("name")},
                    f"About {talk['id'] or talk['title']}: {answer['answer'][:LONGEST]}",
                    "Check this answer.", checks=True)
            elif act == "hand":
                shown = next(turn for turn in reversed(self.read(key)["turns"]) if turn["status"] != "noted")
                if "hand" not in shown["offers"]:
                    return 409, "there is nothing to hand on"
                made = self.ask(f"/v1/questions/{last['question']}/hand-on", {
                    "source": "page", "project": (row or {}).get("name") or talk["id"] or "qm"})
                self._add(key, talk, talk["cwd"], made["instruction"], HANDED, False)
                try:
                    self._act(made["instruction"], talk["cwd"], False)
                except Unreachable as error:
                    return 200, str(error)
            elif act == "again" and last.get("question"):
                return 200, self._question(key, talk, last["said"], again=True)
            elif act == "again" and last.get("invocation"):
                return 200, self._facts(key, talk, last["input"], again=True)
            elif act == "again":
                self._act(last["instruction"], talk["cwd"], last.get("checks", False))
            elif act in ANSWERS:
                if "instruction" not in last:
                    return 409, "nothing is waiting for that answer"
                held = self.ask(f"/v1/instructions/{last['instruction']}")
                if held["status"] != "asking" or not held.get("consent_request_id"):
                    return 409, "nothing is waiting for that answer"
                self.ask("/v1/human/responses", {"request_id": held["consent_request_id"],
                                                 "response": act, "responded_by": SAID_BY})
                self.answered[held["consent_request_id"]] = time.monotonic()
            else:
                return 404, "that is not something to press here"
        except Unreachable as error:
            return 502, str(error)
        return 200, ""

    def _turn(self, turn: dict) -> tuple[dict, dict]:
        """One turn as the page draws it, and the row qmcp holds for it."""
        blank = {"said": turn.get("said", ""), "checks": False, "checkers": [], "answer": "",
                 "offers": [], "reader": "", "busy": False, "at": "", "usual": ""}
        try:
            if turn.get("invocation"):
                call = self.ask(f"/v1/invocations/{turn['invocation']}")
                result, failed = call.get("result") or {}, bool(call.get("error"))
                return {**blank, "status": "failed" if failed else "done",
                        "words": str(call.get("error") or "")[:400] if failed else WORDS["done"],
                        "answer": "\n".join(result.get("says") or []),
                        "offers": ["again"] if failed else [], "at": call.get("completed_at") or "",
                        "proposal": None if failed else proposed(result)}, call
            if turn.get("question"):
                return self._asked(turn, blank)
            row = self.ask(f"/v1/instructions/{turn['instruction']}")
        except Unreachable as error:
            if error.code != 404:
                raise
            return {**blank, "status": "lost", "words": WORDS["lost"]}, {}
        if turn.get("note"):
            return {**blank, "status": "noted", "words": WORDS["noted"],
                    "at": row.get("created_at") or ""}, row
        status = row["status"]
        offers = (list(ANSWERS) if status == "asking" else
                  ["check"] if status == "done" and row.get("outcome_text") and not turn.get("checks") else
                  ["again"] if status in ("recorded", "unresolved", "unanswered", "failed",
                                          "refused") else [])
        ended = status in ("done", "failed")
        summary, checkers = verdicts(row) if ended and turn.get("checks") else ("", [])
        return {**blank, "status": status, "words": WORDS.get(status, status),
                "checks": turn.get("checks", False), "checkers": checkers,
                "answer": summary or (row.get("outcome_text") or "") if ended else "", "offers": offers,
                "reader": reader(row) if status == "asking" else "",
                "busy": status in ("consented", "acting"), "at": row.get("updated_at") or ""}, row

    def read(self, key: str) -> dict:
        """The talk as the page draws it. It never reads a request itself:
        that would expire it."""
        talk = self._load().get(key)
        if not talk:
            return {"key": key, "title": "", "id": "", "turns": [], "going": key in self.sending, "why": ""}
        found = {"key": key, "title": talk["title"], "id": talk["id"], "turns": [], "going": False,
                 "why": "", "where": Path(talk["cwd"]).name
                 if any(turn.get("instruction") and not turn.get("note") for turn in talk["turns"]) else "",
                 "asked": any(turn.get("question") for turn in talk["turns"])}
        try:
            row: dict = {}
            for turn in talk["turns"]:
                shown, held = self._turn(turn)
                found["turns"].append(shown)
                if not turn.get("note"):
                    row = held
            # The last turn that asks something is the one a press answers; a
            # note after it leaves its presses where they are.
            asks = [at for at, turn in enumerate(talk["turns"]) if not turn.get("note")]
            for at, shown in enumerate(found["turns"]):
                if at != (asks[-1] if asks else -1):
                    shown["offers"] = []
            if any(shown["status"] == "lost" for shown in found["turns"]):
                found["turns"][-1]["offers"] = ["forget"]
                return found
            if not asks or "instruction" not in talk["turns"][asks[-1]]:
                found["going"] = bool(asks) and found["turns"][asks[-1]]["busy"]
                return found
            last, asking = found["turns"][asks[-1]], talk["turns"][asks[-1]]
            if last["status"] == "asking" and (
                    time.monotonic() - self.answered.get(row.get("consent_request_id"), -HEARD) < HEARD):
                # Answered, and the harness has not said so on its row yet.
                last.update(status="consented", words="your answer is sent", offers=[], busy=True)
            found["going"] = last["status"] in GOING
            if last["status"] in GOING and not last["checks"]:
                last["usual"] = self.usual()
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
                mine = run.get("request_id") == asking["instruction"]
                if run.get("running") and mine:         # started, and not yet on its row
                    found["going"], last["offers"], last["words"], last["busy"] = True, [], "starting", True
                elif run.get("running") and new:
                    found["why"] = "qmcp is busy with something else, and does one at a time. Press Ask again when it is done."
                elif new:
                    found["why"] = why_not(run.get("output") or []) if mine else ""
        except Unreachable as error:
            found["why"] = str(error)
        return found
