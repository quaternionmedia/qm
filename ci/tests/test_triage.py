"""`ci/triage.py` asks an agent about one thing, and never answers for a person."""

from __future__ import annotations

import http.client
import json
import sys
import threading
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import decisions  # noqa: E402
import splash  # noqa: E402
import todo  # noqa: E402
import triage  # noqa: E402

ITEM = {"id": "old-thing", "title": "repositories to archive", "how": "Archive it.", "said": "empty"}


ON_HOST = {"id": "old-thing", "name": "old-thing", "org": "acme", "on_host": True, "path": None}
FOUND = {"suggests": "archive", "says": ["acme/old-thing is empty: it has no commits.",
                                         "acme/old-things has a like name and holds work."],
         "proposal": {"act": "archive", "command": "gh repo archive acme/old-thing", "holds": [],
                      "page": "https://github.com/acme/old-thing/settings"}}


ANSWERED = {"about": "repository", "state": "answered", "answer": "No: it has no commits.",
            "model": {"name": "small:4b", "digest": "a" * 64, "chosen_for": "shop"}, "seconds": 41.6,
            "called": [{"tool": "repository_facts", "input": {"repository": "acme/old-thing"},
                        "invocation_id": "v2", "error": None}],
            "why": None, "beyond": None, "instruction": None, "asked_at": "2026-01-01T00:00:00"}


class Harness:
    """What qmcp answers, as far as a talk asks it."""

    def __init__(self):
        self.asked, self.status, self.run, self.down = [], "recorded", {"running": False}, False
        self.detail, self.old, self.taken = {}, False, False
        self.no_tool, self.fault, self.facts = False, None, FOUND
        self.took, self.gone = [], set()
        self.no_route, self.question, self.refuses = False, dict(ANSWERED), None

    def __call__(self, path, body=None):
        self.asked.append((path, body))
        if self.down:
            raise triage.Unreachable("The harness is not running.")
        if self.old and (body or {}).get("topology"):
            raise triage.Unreachable("the harness answered 422", 422)
        if path.startswith("/v1/tools/"):
            if self.no_tool:
                raise triage.Unreachable("the harness answered 404", 404)
            return {"result": self.facts, "error": self.fault, "invocation_id": "v1"}
        if path.startswith("/v1/invocations/"):
            return {"id": "v1", "result": None if self.fault else self.facts, "error": self.fault}
        if path.startswith("/v1/questions"):
            if self.no_route:
                raise triage.Unreachable("the harness answered 404", 404)
            if self.refuses:
                raise triage.Unreachable(self.refuses, 409)
            if path.endswith("/hand-on"):
                self.question["instruction"] = "i9"
                return {"question": "q1", "instruction": "i9", "text": "Answer this."}
            return {"id": f"q{sum(p == '/v1/questions' for p, _ in self.asked)}", **self.question}
        if path.startswith("/v1/instructions?"):
            return {"instructions": self.took}
        if path.rsplit("/", 1)[-1] in self.gone:
            raise triage.Unreachable("Instruction 'x' not found", 404)
        if path == "/v1/instructions":
            return {"id": f"i{sum(p == path for p, _ in self.asked)}"}
        if self.taken and path.endswith("/act"):
            raise triage.Unreachable("an act is running", 409)
        if path == "/v1/instructions/voice":
            return self.run
        return {"id": path.rsplit("/", 1)[-1], "status": self.status, "outcome_text": "It is empty.",
                "detail": self.detail, "consent_request_id": "instruction-i1"}


@pytest.fixture
def harness():
    return Harness()


@pytest.fixture
def talks(harness, tmp_path):
    return triage.Triage(harness, lambda row: "One commit.", tmp_path / "triage.json")


def sent(harness, path):
    return [body for asked, body in harness.asked if asked == path]


def test_a_press_asks_once_with_what_is_known_and_a_reader_that_cannot_write(harness, talks):
    """Mutation: name another runtime, or ask again at each press."""
    assert talks.press("k", "open", "", ITEM, None) == (200, "")
    assert talks.press("k", "open", "", ITEM, None) == (200, "")
    made, = sent(harness, "/v1/instructions")
    for said in ("old-thing", "Archive it.", "One commit.", "Change nothing", "not on this computer"):
        assert said in made["text"]
    assert sent(harness, "/v1/instructions/i1/act") == [
        {"runtime": "local", "budget": 1, "cwd": str(triage.manage.HERE)}]


def test_nothing_is_answered_for_a_person(harness, talks):
    """The harness asks before the agent reads. Mutation: approve on opening."""
    harness.status = "asking"
    talks.press("k", "open", "", ITEM, None)
    shown = talks.read("k")
    assert shown["going"] and shown["turns"][0]["offers"] == ["approve", "hold"]
    assert shown["turns"][0]["reader"] == ""
    harness.detail = {"model": {"name": "small:4b", "chosen_for": "rad"}}
    assert talks.read("k")["turns"][0]["reader"].startswith("small:4b, standing in")
    assert not sent(harness, "/v1/human/responses")
    assert not [path for path, _ in harness.asked if path.startswith("/v1/human")]   # reading one expires it
    assert talks.press("k", "hold", "", None, None)[0] == 200
    assert sent(harness, "/v1/human/responses")[0]["response"] == "hold"


def test_an_answer_is_sent_only_while_it_is_waited_for(harness, talks):
    """Mutation: send it whatever the status."""
    talks.press("k", "open", "", ITEM, None)
    harness.status = "done"
    assert talks.press("k", "approve", "", None, None)[0] == 409
    assert not sent(harness, "/v1/human/responses")


def test_a_message_goes_on_with_the_same_talk_in_the_same_place(harness, talks):
    """Mutation: send it to another project, and the agent has lost the talk."""
    talks.press("k", "open", "", ITEM, {"id": "old-thing", "name": "old-thing", "path": "X"})
    harness.status = "acting"
    assert talks.press("k", "say", "Who uses it?", None, None)[0] == 409
    harness.status = "done"
    assert talks.press("k", "say", " ", None, None)[0] == 400
    assert talks.press("k", "say", "Who uses it?", None, None)[0] == 200
    first, second = sent(harness, "/v1/instructions")
    assert first["project"] == second["project"] == "old-thing" and "Who uses it?" in second["text"]
    assert sent(harness, "/v1/instructions/i2/act")[0]["cwd"] == "X"
    turns = talks.read("k")["turns"]
    assert [t["said"] for t in turns] == ["", "Who uses it?"] and turns[1]["answer"] == "It is empty."


def test_a_harness_that_is_down_or_busy_is_said_so(harness, talks):
    """Mutation: say nothing, and a person waits on a talk that never began."""
    harness.down = True
    assert talks.press("k", "open", "", ITEM, None) == (502, "The harness is not running.")
    harness.down, harness.asked = False, []
    talks.press("k", "open", "", ITEM, None)
    harness.run = {"running": True, "request_id": "another"}
    shown = talks.read("k")
    assert "busy" in shown["why"] and shown["turns"][0]["offers"] == ["again"] and not shown["going"]
    harness.run = {"running": True, "request_id": "i1"}
    assert talks.read("k")["going"]
    harness.status = "failed"                        # asked again, and its row not yet written
    assert talks.read("k")["going"] and talks.read("k")["turns"][0]["offers"] == []
    harness.status = "recorded"
    harness.run = {"running": False, "request_id": "i1", "output": [
        "  [asking] x", "  i1  recorded  stages: instruction > clone", "      clone: X  carrying 0",
        "      nothing was asked: no model here", "  0 of 1 authorised call(s) made", "  summary: Held."]}
    shown = talks.read("k")
    assert shown["why"] == "nothing was asked: no model here" and shown["turns"][0]["words"] == "It did not start."


def test_what_the_agent_reads_is_said_while_it_works(harness, talks):
    talks.press("k", "open", "", ITEM, None)
    harness.status = "acting"
    assert "some minutes" in talks.read("k")["turns"][0]["words"]
    harness.run = {"running": True, "output": ["  [started] a model", "  [output] list_files(.)", "  [output] read_file(README.md)"]}
    assert talks.read("k")["turns"][0]["words"] == "working; so far 2 looked at, last README.md"
    harness.run["output"] = ["  [output] cross-checker: read_file(a.md)"]
    assert talks.read("k")["turns"][0]["words"] == "working; so far 1 looked at, last a.md"
    harness.run["output"] += ["  [finished] cross-checker: 0", "  [started] cross-checker: a model"]
    assert talks.read("k")["turns"][0]["words"] == "working; 1 of the readers finished"


def answers(*verdicts):
    return {"outcome": {"answers": [{"name": f"checker {n}", "verdict": v, "reason": f"README.md: {v}", "text": ""}
                                    for n, v in enumerate(verdicts, 1)]}}


def test_an_answer_is_checked_by_several_readers_and_a_person_is_asked_first(harness, talks):
    """Mutation: offer it before there is an answer, or act with the one reader."""
    talks.press("k", "open", "", ITEM, None)
    assert talks.press("k", "check", "", None, None)[0] == 409
    harness.status = "done"
    assert talks.read("k")["turns"][0]["offers"] == ["check"]
    assert talks.press("k", "check", "", None, None) == (200, "")
    first, claim = sent(harness, "/v1/instructions")
    assert "It is empty." in claim["text"] and claim["project"] == first["project"]
    assert sent(harness, "/v1/instructions/i2/act") == [
        {"topology": "topology-crosscheck", "budget": 1, "cwd": str(triage.manage.HERE)}]
    harness.status = "asking"
    asked = talks.read("k")["turns"][1]
    assert asked["checks"] and asked["offers"] == ["approve", "hold"]
    assert not sent(harness, "/v1/human/responses")


@pytest.mark.parametrize("status, given, said", [
    ("done", ("yes", "yes", "yes"), "3 checkers agree with the answer."),
    ("done", ("yes", "no", "yes"), "The checkers disagree: 2 for the answer, 1 against."),
    ("failed", ("no", "none", "none"), "One checker disagrees with the answer. 2 could not be counted."),
    ("failed", ("none", "none", "none"), "No checker gave a verdict that counts, so the answer is not checked."),
])
def test_a_check_says_where_each_stands_even_when_one_did_not_finish(harness, talks, status, given, said):
    """Mutation: count a checker that gave no verdict as one that agrees or
    disagrees, or drop the answers of a check that failed."""
    talks.press("k", "open", "", ITEM, None)
    harness.status = "done"
    talks.press("k", "check", "", None, None)
    harness.status, harness.detail = status, answers(*given)
    first, check = talks.read("k")["turns"]
    assert check["answer"] == said and [c["stands"] for c in check["checkers"]] == [triage.STANDS[g] for g in given]
    assert first["checkers"] == [] and "check" not in check["offers"]
    assert ("again" in check["offers"]) == (status == "failed")
    talks.press("k", "again", "", None, None)
    assert sent(harness, "/v1/instructions/i2/act")[-1]["topology"] == triage.CHECK


def test_a_harness_too_old_to_check_says_to_update_it(harness, talks):
    talks.press("k", "open", "", ITEM, None)
    harness.status, harness.old = "done", True
    status, said = talks.press("k", "check", "", None, None)
    assert status == 200 and "Update it" in said


def test_every_thing_to_do_has_a_key_of_its_own_and_a_press():
    """Mutation: key a step by its title, and the talk is lost when its count moves."""
    row = {"id": "a", "name": "a", "state": "cloned", "dirty": 1, "only_here": 0, "behind": 0, "origin": True,
           "fetched": None, "acts": ["fetch", "open"], "job": None}
    rows = [row, {**row, "id": "b", "name": "b"}]
    proposed = [{"title": "to archive", "how": "Do it.", "items": [{"id": "x", "said": "<b>"}]}]
    steps = todo.steps(rows, 1, [3141], [], proposed=proposed)
    things = todo.things(steps)
    assert {"waiting", "unsaved/a", "unsaved/b", "unfetched", "port-3141", "decide-to archive/x"} == set(things)
    assert things["unsaved/a"]["title"] == "repositories have work only this computer holds"
    text = splash._todo(steps, {r["id"]: r for r in rows}, set())
    assert all(f'data-triage="{key}"' in text for key in things)
    assert 'data-act="settle" data-repository="decide/x"' in text and "&lt;b&gt;" in text


def test_a_decision_leaves_the_list_when_it_is_made(tmp_path):
    """Mutation: keep one the host says is archived."""
    kept = tmp_path / "d.json"
    assert decisions.still_open([], kept) == [] and decisions.settle("a", kept)[0] == 404
    kept.write_text(json.dumps([{"title": "t", "how": "h", "items": [{"id": "a"}, {"id": "b"}]}]), encoding="utf-8")
    left = decisions.still_open([{"id": "private-1", "name": "a", "archived": True}], kept)
    assert [i["id"] for i in left[0]["items"]] == ["b"]
    assert decisions.settle("a", kept)[0] == 200 and decisions.settle("b", kept)[0] == 200
    assert decisions.still_open([], kept) == []
    kept.write_text("not json", encoding="utf-8")
    assert decisions.still_open([], kept) == []


def test_the_page_names_a_thing_and_supplies_nothing_else(tmp_path, monkeypatch, harness):
    """What is asked comes from this machine's list. Mutation: take the item
    from the request, or drop the Origin comparison."""
    monkeypatch.setattr(decisions, "KEPT", tmp_path / "d.json")
    decisions.KEPT.write_text(json.dumps([{"title": "t", "how": "h", "items": [{"id": "a"}]}]), encoding="utf-8")
    pressed = []

    class Talks:
        def press(self, *asked):
            pressed.append(asked)
            return 200, ""

        def read(self, key):
            return {"key": key}

    class Estate:
        def now(self):
            return []

    document = {"waiting": 0, "others": []}
    server = splash.Server(("127.0.0.1", 0), splash.handler(
        type("R", (), {"now": lambda self: document})(), {}, Estate(), None, Talks()))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_port

    def post(path, body, origin=None):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
        connection.request("POST", path, json.dumps(body), {"Origin": origin or f"http://127.0.0.1:{port}"})
        return connection.getresponse().status

    try:
        assert post("/triage", {"key": "decide-t/a", "act": "open", "item": {"id": "mine"}}) == 200
        assert pressed[0][3]["id"] == "a"
        assert post("/triage", {"key": "decide-t/a", "act": "open"}, "http://elsewhere.example") == 403
        assert post("/triage", {"key": 1, "act": "open"}) == post("/triage", []) == 400
        assert post("/act", {"repository": "decide/a", "act": "settle"}) == 200
        assert decisions.still_open([]) == [] and len(pressed) == 1
    finally:
        server.shutdown()
        server.server_close()


def test_two_presses_at_once_start_one_talk(harness, tmp_path):
    """What is known can take the host a while. Mutation: look for the talk
    before the first press has recorded it, and two questions wait."""
    looking, go_on = threading.Event(), threading.Event()

    def slow(_row):
        looking.set()
        assert go_on.wait(10)
        return ""

    talks = triage.Triage(harness, slow, tmp_path / "triage.json")
    first = threading.Thread(target=talks.press, args=("k", "open", "", ITEM, None))
    first.start()
    assert looking.wait(10)
    assert talks.press("k", "open", "", ITEM, None) == (200, "")
    assert talks.read("k")["going"] and talks.read("k")["turns"] == []
    go_on.set()
    first.join()
    assert len(sent(harness, "/v1/instructions")) == 1 and not talks.sending


def test_a_message_that_was_recorded_is_not_said_to_be_unsent(harness, talks):
    """Mutation: answer that it failed, and the page offers it to be sent twice."""
    talks.press("k", "open", "", ITEM, None)
    harness.status, harness.taken = "done", True
    assert talks.press("k", "say", "Who uses it?", None, None) == (200, "an act is running")
    assert talks.read("k")["turns"][-1]["said"] == "Who uses it?"


def test_an_answer_just_given_is_not_asked_for_again(harness, talks, monkeypatch):
    """The harness takes a moment to notice. Mutation: offer both buttons, and
    Do not is pressed on a run that goes ahead."""
    harness.status = "asking"
    talks.press("k", "open", "", ITEM, None)
    talks.press("k", "approve", "", None, None)
    shown = talks.read("k")
    assert shown["going"] and shown["turns"][0]["offers"] == [] and shown["turns"][0]["busy"]
    monkeypatch.setattr(triage, "HEARD", 0)
    assert talks.read("k")["turns"][0]["offers"] == ["approve", "hold"]


def test_checking_while_the_harness_is_down_says_so(harness, talks):
    """Mutation: take the last turn of none."""
    talks.press("k", "open", "", ITEM, None)
    harness.down = True
    assert talks.press("k", "check", "", None, None) == (502, "The harness is not running.")


def test_a_repository_on_the_host_alone_is_answered_at_once_and_no_model_is_asked(harness, talks):
    """Mutation: send it to the agent as before, or offer a press that archives."""
    assert talks.press("k", "open", "", ITEM, ON_HOST) == (200, "")
    assert sent(harness, "/v1/tools/repository_triage") == [
        {"input": {"repository": "acme/old-thing", "where": str(triage.manage.HERE)}}]
    assert not any(path.startswith("/v1/instructions") for path, _ in harness.asked)
    shown = talks.read("k")
    turn, = shown["turns"]
    assert turn["status"] == "done" and "is empty" in turn["answer"] and "old-things" in turn["answer"]
    assert turn["offers"] == [] and not shown["going"] and shown["where"] == ""
    assert turn["proposal"] == {
        "act": "archive", "command": "gh repo archive acme/old-thing", "suggested": True, "holds": [],
        "page": "https://github.com/acme/old-thing/settings"}
    for answer in triage.ANSWERS:
        assert talks.press("k", answer, "", ITEM, ON_HOST) == (409, "nothing is waiting for that answer")
    assert not sent(harness, "/v1/human/responses")


def test_nothing_is_proposed_for_one_archived_already_and_a_page_elsewhere_is_not_linked(harness, talks):
    assert triage.proposed({**FOUND, "suggests": "nothing"}) is None
    elsewhere = {**FOUND, "proposal": {**FOUND["proposal"], "page": "https://elsewhere.example/x"}}
    assert triage.proposed(elsewhere)["page"] == ""
    held = {**FOUND, "suggests": "read", "proposal": {**FOUND["proposal"], "holds": ["2 open"]}}
    assert triage.proposed(held)["suggested"] is False and triage.proposed(held)["holds"] == ["2 open"]


def test_a_message_after_the_facts_is_a_question_for_a_model_that_only_holds_the_tools(harness, talks):
    """Mutation: send it as an instruction to act on, as a message on any other talk is."""
    talks.press("k", "open", "", ITEM, ON_HOST)
    harness.question["state"], harness.question["answer"] = "running", None
    assert talks.press("k", "say", "Does anything still use it?", ITEM, ON_HOST) == (200, "")
    assert sent(harness, "/v1/questions") == [
        {"about": "repository", "question": "About the repository acme/old-thing: Does anything still use it?\n"
         f"The clone on this machine to search for files that name it, as `where`: {triage.manage.HERE}"}]
    assert not any(path.startswith(("/v1/instructions", "/v1/human")) for path, _ in harness.asked)
    shown = talks.read("k")
    assert shown["going"] and shown["where"] == "" and shown["asked"] and shown["turns"][-1]["busy"]
    assert talks.press("k", "say", "And now?", ITEM, ON_HOST) == (409, "it is still on the last one")

    harness.question.update(ANSWERED)
    shown = talks.read("k")
    facts, turn = shown["turns"]
    assert not shown["going"] and turn["said"] == "Does anything still use it?"
    assert turn["status"] == "done" and turn["answer"] == "No: it has no commits." and turn["offers"] == []
    assert turn["tools"] == ("small:4b, the one chosen for shop, answered in 42 s. It called "
                             "`repository_facts(acme/old-thing)` and read no file.")
    for answer in triage.ANSWERS:
        assert talks.press("k", answer, "", ITEM, ON_HOST) == (409, "nothing is waiting for that answer")


def test_a_question_that_was_not_answered_says_why_and_can_be_asked_again(harness, talks):
    talks.press("k", "open", "", ITEM, ON_HOST)
    harness.refuses = "A conversation, an act or a question is already running, for 'x'. One at a time."
    assert talks.press("k", "say", "Is it empty?", ITEM, ON_HOST) == (502, harness.refuses)
    assert len(talks.read("k")["turns"]) == 1
    harness.refuses = None
    harness.question.update(state="failed", answer=None, why="the model service did not answer", called=[])
    talks.press("k", "say", "Is it empty?", ITEM, ON_HOST)
    talks.press("k", "note", "It was a typo of ShowEos.", ITEM, ON_HOST)
    turn = talks.read("k")["turns"][1]
    assert (turn["status"], turn["words"], turn["offers"]) == ("failed", "the model service did not answer", ["again"])
    harness.question.update(ANSWERED)
    assert talks.press("k", "again", "", ITEM, ON_HOST) == (200, "")
    shown = talks.read("k")
    assert [t["status"] for t in shown["turns"]] == ["done", "done", "noted"]
    assert [body["question"].splitlines()[0] for body in sent(harness, "/v1/questions")] == [
        "About the repository acme/old-thing: Is it empty?"] * 3


def test_a_question_too_hard_for_that_model_is_handed_on_by_a_press_and_a_person_is_asked(harness, talks):
    """Mutation: hand it on as soon as it is marked -- the act would start unpressed."""
    talks.press("k", "open", "", ITEM, ON_HOST)
    assert talks.press("k", "hand", "", ITEM, ON_HOST) == (409, "there is nothing to hand on")
    harness.question.update(beyond="it answered without reading anything", called=[])
    talks.press("k", "say", "Why was it made?", ITEM, ON_HOST)
    turn = talks.read("k")["turns"][-1]
    assert turn["offers"] == ["hand"] and "more than it could answer" in turn["tools"]
    assert "called no tool" in turn["tools"]
    assert not any(path.startswith("/v1/instructions") for path, _ in harness.asked)

    assert talks.press("k", "hand", "", ITEM, ON_HOST) == (200, "")
    assert sent(harness, "/v1/questions/q1/hand-on") == [{"source": "page", "project": "old-thing"}]
    assert sent(harness, "/v1/instructions/i9/act") == [
        {"runtime": "local", "budget": 1, "cwd": str(triage.manage.HERE)}]
    harness.status = "asking"
    shown = talks.read("k")
    assert [t["said"] for t in shown["turns"]] == ["", "Why was it made?", triage.HANDED]
    assert shown["turns"][-1]["offers"] == list(triage.ANSWERS) and shown["turns"][1]["offers"] == []
    assert shown["where"] == triage.manage.HERE.name


def test_a_qmcp_without_the_question_route_is_sent_the_message_with_the_facts(harness, talks):
    """Mutation: send the message alone, so the agent searches for what is known."""
    harness.no_route = True
    talks.press("k", "open", "", ITEM, ON_HOST)
    assert talks.press("k", "say", "Ready to archive, please proceed", ITEM, ON_HOST) == (200, "")
    made, = sent(harness, "/v1/instructions")
    for said in ("is empty", "old-things has a like name", "You cannot archive", "please proceed"):
        assert said in made["text"]
    assert [turn["said"] for turn in talks.read("k")["turns"]] == ["", "Ready to archive, please proceed"]


def test_facts_that_could_not_be_read_say_why_and_can_be_asked_again(harness, talks):
    harness.fault = "Tool execution failed: gh is not installed here, so nothing was asked"
    talks.press("k", "open", "", ITEM, ON_HOST)
    turn, = talks.read("k")["turns"]
    assert turn["status"] == "failed" and "gh is not installed" in turn["words"]
    assert turn["offers"] == ["again"] and turn["proposal"] is None
    harness.fault = None
    assert talks.press("k", "again", "", ITEM, ON_HOST) == (200, "")
    turn, = talks.read("k")["turns"]
    assert turn["status"] == "done" and len(sent(harness, "/v1/tools/repository_triage")) == 2


def test_a_qmcp_without_the_tool_asks_the_agent_as_before(harness, talks):
    harness.no_tool = True
    assert talks.press("k", "open", "", ITEM, ON_HOST) == (200, "")
    assert len(sent(harness, "/v1/instructions")) == 1 and sent(harness, "/v1/instructions/i1/act")


def test_a_repository_on_this_machine_is_still_read_by_the_agent(harness, talks):
    here = {**ON_HOST, "path": str(triage.manage.HERE)}
    talks.press("k", "open", "", ITEM, here)
    assert not sent(harness, "/v1/tools/repository_triage") and len(sent(harness, "/v1/instructions")) == 1


def test_a_note_is_recorded_in_qmcp_and_nothing_acts_on_it(harness, talks):
    """Mutation: act on the note, or refuse one until something was asked."""
    assert talks.press("k", "note", " Decided 12 May: keep it. ", ITEM, ON_HOST) == (200, "")
    made, = sent(harness, "/v1/instructions")
    assert made["project"] == "old-thing" and made["source"] == "page"
    assert "A note on the to-do item" in made["text"] and "Decided 12 May: keep it." in made["text"]
    assert not any(path.endswith("/act") or path.startswith("/v1/tools/") for path, _ in harness.asked)
    shown = talks.read("k")
    turn, = shown["turns"]
    assert (turn["status"], turn["said"], turn["offers"]) == ("noted", "Decided 12 May: keep it.", [])
    assert "No model read it" in turn["words"] and not shown["going"] and shown["where"] == ""
    assert talks.press("k", "note", "  ", ITEM, ON_HOST)[0] == 400
    assert talks.press("k", "say", "and then?", ITEM, ON_HOST) == (404, "nothing has been asked about that yet")


def test_a_note_while_a_question_waits_leaves_the_question_to_answer(harness, talks):
    """Mutation: treat the note as the last turn, so the answer has nowhere to go."""
    harness.status = "asking"
    talks.press("k", "open", "", ITEM, None)
    assert talks.press("k", "note", "Harpo said yes", ITEM, None) == (200, "")
    first, note = talks.read("k")["turns"]
    assert first["offers"] == list(triage.ANSWERS) and note["status"] == "noted"
    assert talks.read("k")["going"]
    assert talks.press("k", "approve", "", ITEM, None) == (200, "")
    assert sent(harness, "/v1/human/responses")[0]["response"] == "approve"
    assert talks.press("k", "open", "", ITEM, None) == (200, "") and len(sent(harness, "/v1/instructions")) == 2


def test_triage_after_a_note_still_asks(harness, talks):
    talks.press("k", "note", "first a note", ITEM, ON_HOST)
    assert talks.press("k", "open", "", ITEM, ON_HOST) == (200, "")
    assert [turn["status"] for turn in talks.read("k")["turns"]] == ["noted", "done"]
    assert len(sent(harness, "/v1/tools/repository_triage")) == 1


def test_a_talk_qmcp_no_longer_holds_says_so_and_starts_again(harness, talks):
    """Mutation: show qmcp's own refusal, or keep the lost talk at a new press."""
    talks.press("k", "open", "", ITEM, None)
    assert talks.press("k", "forget", "", ITEM, None) == (409, "qmcp still holds this talk")
    harness.gone = {"i1"}
    shown = talks.read("k")
    turn, = shown["turns"]
    assert turn["status"] == "lost" and "no longer holds" in turn["words"]
    assert turn["offers"] == ["forget"] and shown["why"] == "" and not shown["going"]
    assert talks.press("k", "forget", "", ITEM, None) == (200, "")
    assert len(sent(harness, "/v1/instructions")) == 2 and len(talks.read("k")["turns"]) == 1
    assert talks.read("k")["turns"][0]["status"] == "recorded"


def test_a_wait_says_how_long_the_last_ones_took(harness, talks):
    """Mutation: count a check or a run that failed, or say nothing."""
    def ran(seconds, status="done", runtime="local"):
        return {"status": status, "runtime": runtime, "detail": {"outcome": {"elapsed_seconds": seconds}}}

    harness.took = [ran(118), ran(143), ran(150), ran(9000, "failed"), ran(4000, runtime=None)]
    harness.status = "asking"
    talks.press("k", "open", "", ITEM, None)
    assert talks.read("k")["turns"][0]["usual"] == "The last 3 took about 2 minutes each."
    assert triage.lasting(30) == "under a minute" and triage.lasting(70) == "about a minute"
    harness.status = "done"
    assert talks.read("k")["turns"][0]["usual"] == ""


def test_what_stopped_a_start_comes_with_the_way_past_it(harness, talks):
    """Mutation: say only that it is down."""
    assert "uv run qm dashboard --start harness" in triage.DOWN and "Start beside qmcp" in triage.DOWN
    said = triage.why_not(["  [asking] x", "  i1  unresolved  stages: instruction > clone",
                           "the local model service does not answer at http://127.0.0.1:11434"])
    assert "stages" not in said and said.endswith("Press Start beside model service under Applications, "
                                                 "or run `ollama serve`, then press Ask again.")
    assert "stages" not in triage.why_not(["i1 failed stages: instruction > clone > budget", "it stopped"])
    for status in ("refused", "unanswered"):
        assert "nothing was read" in triage.WORDS[status]
