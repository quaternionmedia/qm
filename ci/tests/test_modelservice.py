"""The model service's row under Applications: its state in words, the one
press or command that moves it on, and what a press does.

qmcp's answer is a document of the test's own and the program is a name the
test makes up, so nothing here reads this machine, starts a service or
downloads a model.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import modelservice  # noqa: E402
import splash  # noqa: E402
import welcome  # noqa: E402
from test_splash import collected, press, row  # noqa: E402, F401
from test_welcome import a_state_folder_of_its_own, panel  # noqa: E402, F401

MODEL, BYTES = "small:7b", 4_700_000_000
PROGRAM = "/opt/model/ollama"
FIND = modelservice.find      # the fixture stands in for it


def qmcp(state, fix=None, wanted_bytes=BYTES, model=None):
    """qmcp's `GET /v1/model-ready`, as `fetch` gives it."""
    said = {"project": None, "state": state, "why": "", "model": model, "fix": fix,
            "wanted": {"name": MODEL, "digest": "a" * 64, "bytes": wanted_bytes, "chosen_for": None},
            "service": {}}
    return lambda url: (200, said) if url.endswith(modelservice.READY_AT) else (200, {"requests": []})


def silent(url):
    return 0, None


def read(fetch=silent, answers=False, program=PROGRAM, harness=True):
    return modelservice.read(harness, fetch, lambda port: answers, lambda: program)


PULL = {"act": "pull", "command": f"ollama pull {MODEL}", "bytes": BYTES, "says": "Downloads it"}


def test_each_state_is_said_in_words_with_its_one_press_or_command():
    """Mutation: offer Start where no program is found -- red. Offer Download
    with no size to name -- red."""
    away = read(qmcp("not installed", {"act": "install", "command": "winget install x", "says": "Installs the model service"}),
                program=None)
    assert (modelservice.WORDS[away["state"]], away["acts"]) == ("not installed", [])
    assert (away["command"], away["where"]) == ("winget install x", "qmcp") and "Installs the model service:" in away["said"]

    stopped = read(qmcp("stopped", {"act": "start", "command": '& "C:\\x\\ollama.exe" serve'}))
    assert (modelservice.WORDS[stopped["state"]], stopped["acts"]) == ("installed and stopped", ["start"])
    assert stopped["command"] == '& "C:\\x\\ollama.exe" serve' and "downloads nothing" in stopped["said"]

    unfound = read(qmcp("stopped", {"act": "start", "command": "ollama serve"}), program=None)
    assert unfound["acts"] == [] and unfound["command"] == "ollama serve" and "does not find the program" in unfound["said"]

    empty = read(qmcp("running without the model", PULL), answers=True)
    assert (empty["state"], empty["acts"], empty["label"]) == (
        "running without the model", ["pull"], f"Download {MODEL}, 4.7 GB")
    assert empty["command"] == f"ollama pull {MODEL}" and "4.7 GB" in empty["said"]

    unsized = read(qmcp("running without the model", {**PULL, "bytes": None}, wanted_bytes=None), answers=True)
    assert unsized["acts"] == [] and unsized["command"] == f"ollama pull {MODEL}"
    assert "downloads nothing" in unsized["said"]

    ready = read(qmcp("ready", model={"name": MODEL, "chosen_for": "rad", "stands_in": True}), answers=True)
    assert (ready["state"], ready["acts"], ready["command"]) == ("ready", [], None)
    assert f"It holds {MODEL}" in ready["said"] and "chosen for rad and stands in" in ready["said"]


def test_without_qmcps_answer_the_row_says_what_this_computer_shows_and_no_more():
    """Mutation: read `ready` off a port that answers -- red."""
    assert read(harness=False, program=None)["state"] == "not installed"
    assert read(harness=False, program=None)["command"] == modelservice.PLAN
    down = read(harness=False)
    assert (down["state"], down["acts"], down["command"]) == ("stopped", ["start"], "ollama serve")
    up = read(harness=False, answers=True)
    assert (up["state"], up["acts"], up["known"]) == ("running", [], False) and "qmcp is not running" in up["said"]
    old = read(lambda url: (404, None), answers=True)       # a qmcp that is up and has no such route
    assert old["state"] == "running" and old["command"] == modelservice.CHECK and "Update qmcp" in old["said"]
    slow = read(answers=True)                               # one that did not answer in time
    assert slow["state"] == "running" and slow["command"] is None and "asks again" in slow["said"]
    assert modelservice.met(old) and not any(map(modelservice.met, (up, slow, down)))


def document(fetch, answers=False, program=PROGRAM, **more):
    rows = collected(row("qmcp", 3141))
    return {**splash.read(rows, fetch, listening=lambda port: answers, program=lambda: program),
            "repositories": [], **more}


def test_the_row_stands_under_applications_after_qmcp_with_its_press():
    """Mutation: leave the row out of `_applications` -- red."""
    found = document(qmcp("stopped", {"act": "start", "command": "ollama serve"}))
    shown = panel(splash.page(found), "applications")
    line = shown.split("data-model-service=")[1].split("</li>")[0]
    assert shown.index(">qmcp<") < shown.index("data-model-service=")
    assert "installed and stopped" in line and "<code>ollama serve</code>" in line
    assert f'data-act="start" data-repository="{modelservice.KEY}"' in line and ">Start</button>" in line

    found = document(qmcp("running without the model", PULL), answers=True)
    line = panel(splash.page(found), "applications").split("data-model-service=")[1].split("</li>")[0]
    assert f">Download {MODEL}, 4.7 GB</button>" in line and 'data-act="pull"' in line
    going = {**found, "model_job": {"act": "pull", "state": "running", "said": "", "doing": f"downloading {MODEL}, 4.7 GB"}}
    line = panel(splash.page(going), "applications").split("data-model-service=")[1].split("</li>")[0]
    assert "data-running" in line and "<button" not in line and f"downloading {MODEL}, 4.7 GB" in line

    ready = document(qmcp("ready", model={"name": MODEL, "chosen_for": None, "stands_in": False}), answers=True)
    line = panel(splash.page(ready), "applications").split("data-model-service=")[1].split("</li>")[0]
    assert '<span class="state up">ready on 11434</span>' in line and "<button" not in line


def test_triages_set_up_path_reads_the_same_and_goes_once_the_model_is_held():
    """Mutation: call the path met once a port answers -- red."""
    empty = document(qmcp("running without the model", PULL), answers=True)
    second = welcome.needs(empty, {})[1]
    assert (second["met"], second["state"]) == (False, "running without the model")
    home = panel(splash.page(empty), "home")
    assert "data-triage-needs" in home and f">Download {MODEL}, 4.7 GB</button>" in home
    stopped = panel(splash.page(document(qmcp("stopped", {"act": "start", "command": "ollama serve"}))), "home")
    assert f'data-act="start" data-repository="{modelservice.KEY}"' in stopped
    ready = document(qmcp("ready", model={"name": MODEL}), answers=True)
    assert welcome.needs(ready, {}) == [] and "data-triage-needs" not in panel(splash.page(ready), "home")


class Child:
    returncode = 0

    def __init__(self, ended=None):
        self.ended = ended

    def poll(self):
        return self.ended

    def wait(self, timeout=None):
        return self.returncode

    def kill(self):
        pass


def ended(service):
    until = time.monotonic() + 10
    while time.monotonic() < until and (service.now() or {}).get("state") == "running":
        time.sleep(0.01)
    return service.now()


def test_start_runs_the_program_found_here_and_waits_for_its_port(tmp_path):
    """Mutation: say started as soon as the process exists -- red."""
    ran, up = [], []
    entry = read(qmcp("stopped", {"act": "start", "command": "ollama serve"}))

    def popen(argv, **how):
        ran.append(argv)
        up.append(True)
        return Child()

    # The port answers before the service lists what it holds: it is asked again.
    after = read(qmcp("running without the model", PULL), answers=True)
    reads = iter([entry, entry, entry, after])
    service = modelservice.Service(lambda: next(reads), popen, lambda port: bool(up), tmp_path / "log", wait=2)
    assert service.press("start") == (202, "started")
    assert ended(service)["state"] == "done" and ended(service)["said"] == "It answers on 11434."
    assert ran == [[PROGRAM, "serve"]]
    # What the press left is shown at once, ahead of a reading taken before it.
    assert service.latest({"state": "older"}) is after and service.latest({"state": "older"}, within=0)["state"] == "older"

    dead = modelservice.Service(lambda: entry, lambda argv, **how: Child(ended=1), lambda port: False,
                                tmp_path / "log", wait=2)
    dead.press("start")
    assert ended(dead)["state"] == "failed" and "ended with status" in ended(dead)["said"]


def test_a_download_is_one_press_that_names_the_size_and_takes_nothing_from_the_request(tmp_path):
    """Mutation: run a pull the row does not offer -- red, twice."""
    ran = []
    offered = read(qmcp("running without the model", PULL), answers=True)

    def popen(argv, **how):
        ran.append(argv)
        return Child()

    service = modelservice.Service(lambda: offered, popen, lambda port: True, tmp_path / "log")
    assert service.press("pull") == (202, "started")
    assert ended(service) == {"act": "pull", "state": "done", "said": f"{MODEL} is downloaded."}
    assert ran == [[PROGRAM, "pull", MODEL]]

    for entry in (read(qmcp("running without the model", {**PULL, "bytes": None}, wanted_bytes=None), answers=True),
                  read(qmcp("ready", model={"name": MODEL}), answers=True),
                  read(qmcp("stopped", {"act": "start", "command": "ollama serve"}))):
        refused = modelservice.Service(lambda entry=entry: entry, popen, lambda port: True, tmp_path / "log")
        assert refused.press("pull")[0] == 409
    assert service.press("remove")[0] == 400 and len(ran) == 1


def test_a_press_from_the_page_reaches_the_service_and_a_reading_never_does(tmp_path):
    """Mutation: hand the press to the clones, which hold no such name -- red."""
    import threading

    class Pressed:
        def __init__(self):
            self.asked = []

        def press(self, act):
            self.asked.append(act)
            return 202, "started"

        def now(self):
            return None

        def latest(self, entry):
            return entry

    service, estate = Pressed(), type("E", (), {"now": lambda self, wait=None: [], "press": lambda *a: (404, "no"),
                                               "age": lambda self: 0})()
    reading = splash.Reading(lambda: splash.read(collected(), silent, listening=lambda port: False,
                                                 program=lambda: PROGRAM))
    server = splash.Server(("127.0.0.1", 0), splash.handler(reading, {"pid": 7}, estate, service=service))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_port
        import urllib.request
        for path in ("/", "/status.json"):
            urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=10).read()
        assert service.asked == []
        assert press(port, json.dumps({"repository": modelservice.KEY, "act": "start"})) == 202
        assert service.asked == ["start"]
    finally:
        server.shutdown()
        server.server_close()


def test_the_program_is_found_by_name_and_then_where_its_installer_puts_it(tmp_path):
    usual = tmp_path / "Programs" / "Ollama" / "ollama.exe"
    usual.parent.mkdir(parents=True)
    usual.write_text("", encoding="utf-8")
    nowhere = lambda name, path=None: None          # noqa: E731
    assert FIND({"PATH": "x"}, lambda name, path=None: "/bin/ollama") == "/bin/ollama"
    assert FIND({"LOCALAPPDATA": str(tmp_path)}, nowhere) == str(usual)
    assert FIND({}, nowhere) is None
