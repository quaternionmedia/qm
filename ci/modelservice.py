#!/usr/bin/env python3
"""The model service on this computer, as an application the dashboard lists.

Triage's agent runs on a model that a service on this computer serves. qmcp
says which model that is and whether the service holds it, at
`GET /v1/model-ready`; this reads the answer, finds the service's program, and
gives the page one row: its state in words, and the one press or command that
moves it on.

| State | What the row offers |
|---|---|
| not installed | the command that installs it |
| installed and stopped | Start, where the program is found here; its command too |
| running without the model | Download, named with the model and its size; the command where no size is known |
| ready | nothing |
| running | what says whether it holds the model: qmcp, started or updated |

Start runs the service's own program and waits for its port. Download runs its
pull for the model qmcp names, and is offered only with a size to name. Each is
one press; neither happens on a reading. Nothing here stops the service.

`docs/ref/ci/demos.md` describes the row.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import instances  # noqa: E402

KEY = "model-service"       # what a press on it names in place of a repository
NAME = "model service"
WHAT = "Serves the model that Triage's agent answers with, on this computer"
PORT = 11434                # where qmcp's `localmodel.ENDPOINT` expects it
PROGRAM = "ollama"
READY_AT = "/v1/model-ready"
PATIENCE = 8.0              # seconds qmcp is given: it dials the service, and a closed port is slow to refuse
WAIT = 30.0                 # seconds a start is given before its port answers
SETTLE = 10.0               # seconds a started service is given to list what it holds
LONGEST = 3 * 60 * 60       # seconds a download is given

NOT_INSTALLED, STOPPED, NO_MODEL, READY, RUNNING = (
    "not installed", "stopped", "running without the model", "ready", "running")
WORDS = {NOT_INSTALLED: "not installed", STOPPED: "installed and stopped",
         NO_MODEL: "running without the model", READY: "ready", RUNNING: "running"}
LABELS = {"start": "Start", "pull": "Download"}
DOING = {"start": "starting", "pull": "downloading"}
PLAN = "uv run qmcp localmodel plan"
CHECK = "uv run qmcp localmodel check"


def size(count: int) -> str:
    return f"{count / 1e9:.1f} GB"


def find(environ=None, which=shutil.which) -> str | None:
    """The service's program on this computer, or None: by name, then in the
    folder its Windows installer uses."""
    environ = os.environ if environ is None else environ
    named = which(PROGRAM, path=environ.get("PATH", ""))
    if named:
        return named
    local = environ.get("LOCALAPPDATA")
    usual = Path(local) / "Programs" / "Ollama" / f"{PROGRAM}.exe" if local else None
    return str(usual) if usual is not None and usual.is_file() else None


def ask(url: str) -> tuple[int, object]:
    """(status, body) as `instances.fetch` gives it, with `PATIENCE`."""
    try:
        with urllib.request.urlopen(url, timeout=PATIENCE) as response:
            return response.status, json.loads(response.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as error:
        return error.code, None
    except Exception:                                # noqa: BLE001
        return 0, None


def read(harness_up: bool, fetch=ask, listening=instances.listening,
         program=None) -> dict:
    """The service as the page shows it. `harness_up` is whether qmcp runs.

    `acts` holds what may be pressed, `command` and `where` what a person runs
    where nothing may, `said` the sentence between. `wanted` is the model a
    download fetches and its bytes. `known` is whether qmcp said what it holds.
    """
    path = (program or find)()
    answers = bool(listening(PORT))
    status, told = fetch(f"http://{instances.HOST}:{dashboard.BY_NAME['harness'].port}{READY_AT}"
                         ) if harness_up else (0, None)
    told = told if status == 200 and isinstance(told, dict) and told.get("state") else None
    fix = (told or {}).get("fix") or {}
    wanted = (told or {}).get("wanted") or {}
    entry = {"name": NAME, "what": WHAT, "port": PORT, "program": path, "known": bool(told),
             "acts": [], "command": None, "where": None, "label": "",
             "old": harness_up and status == 404 and answers,
             "wanted": {"name": wanted.get("name"), "bytes": wanted.get("bytes")}}
    state = told["state"] if told else (RUNNING if answers else STOPPED if path else NOT_INSTALLED)
    if state not in WORDS:
        state = RUNNING if answers else STOPPED if path else NOT_INSTALLED
    entry["state"] = state
    if state == NOT_INSTALLED:
        entry["said"] = ("No model service is installed on this computer. "
                         + (fix.get("says") + ":" if fix.get("says") else
                            "This prints the commands that install one, and runs none:"))
        entry["command"], entry["where"] = fix.get("command") or PLAN, "qmcp"
    elif state == STOPPED:
        run = f"{PROGRAM} serve"
        if path:
            entry["acts"] = ["start"]
            entry["said"] = (f"Nothing answers on {PORT}. Start runs the program installed here, "
                             "and downloads nothing. Or, in a terminal:")
        else:
            entry["said"] = (f"Nothing answers on {PORT}, and this page does not find the "
                             "program to start. In a terminal:")
        entry["command"], entry["where"] = fix.get("command") or run, "a terminal"
    elif state == NO_MODEL:
        name, count = wanted.get("name") or "the model", wanted.get("bytes")
        entry["command"], entry["where"] = fix.get("command") or f"{PROGRAM} pull {name}", "a terminal"
        if count and path and wanted.get("name"):
            entry["acts"], entry["label"] = ["pull"], f"Download {name}, {size(count)}"
            entry["said"] = (f"It answers on {PORT} and does not hold {name}, which Triage's agent "
                             f"runs on. Download fetches {size(count)}, once. Or, in a terminal:")
        else:
            entry["said"] = (f"It answers on {PORT} and does not hold {name}, which Triage's agent "
                             "runs on. This page names no size for it, so it downloads nothing. "
                             "In a terminal:")
    elif state == READY:
        model = told.get("model") or {}
        entry["said"] = (f"It holds {model.get('name')}, which Triage's agent runs on"
                         + (f". That model is chosen for {model.get('chosen_for')} and stands in"
                            if model.get("stands_in") else "") + ".")
    elif harness_up and status == 404:
        entry["said"] = (f"It answers on {PORT}. The qmcp running here does not say whether it "
                         "holds the model. Update qmcp and start it again, or run:")
        entry["command"], entry["where"] = CHECK, "qmcp"
    elif harness_up:
        entry["said"] = (f"It answers on {PORT}. qmcp has not yet said whether it holds the "
                         "model; this page asks again.")
    else:
        entry["said"] = (f"It answers on {PORT}. qmcp says whether it holds the model, "
                         "and qmcp is not running: start it above.")
    return entry


def met(entry: dict | None) -> bool:
    """Whether Triage's set-up path has nothing left to say of the service:
    it is ready, or it answers and the qmcp here has no way to say more."""
    return bool(entry) and (entry["state"] == READY or bool(entry.get("old")))


def acts(entry: dict, job: dict | None, button, run, place: str) -> str:
    """The row's press or command, and how the last press ended."""
    import html

    said = ""
    if job and job["state"] == "running":
        said = f'<p class="job" data-running>{html.escape(job.get("doing") or DOING[job["act"]])}</p>'
    elif job:
        said = (f'<p class="job {html.escape(job["state"])}" data-said="{KEY}" '
                f'data-name="{html.escape(NAME)}">{html.escape(job["said"])}</p>')
    buttons = "" if job and job["state"] == "running" else "".join(
        button(KEY, act, entry["label"] if act == "pull" else LABELS[act], place, NAME)
        for act in entry["acts"])
    return ((f'<div class="acts">{buttons}</div>' if buttons else "")
            + run(entry["command"], entry["where"]) + said)


def row(entry: dict, job: dict | None, button, run) -> str:
    """The service's line under Applications."""
    import html

    e, state = html.escape, entry["state"]
    words = WORDS[state] + (f" on {PORT}" if state in (NO_MODEL, READY, RUNNING) else "")
    return (f'<li data-model-service="{e(state)}"><div class="line"><span class="name">{e(NAME)}</span>'
            f'<span class="lead"></span><span class="state {"up" if state == READY else ""}">'
            f'{e(words)}</span></div><p>{e(entry["what"])}</p>'
            f'<p class="note">{e(entry["said"])}</p>'
            + acts(entry, job, button, run, "application") + "</li>")


class Service:
    """The presses on the service, one at a time, and how the last one ended."""

    def __init__(self, take=None, popen=subprocess.Popen, listening=instances.listening,
                 log: Path | None = None, wait: float = WAIT) -> None:
        self.take = take or (lambda: read(bool(listening(dashboard.BY_NAME["harness"].port))))
        self.popen, self.listening, self.wait = popen, listening, wait
        self.log = log or dashboard.STATE.parent / f"{KEY}.log"
        self.lock = threading.Lock()
        self.job: dict | None = None
        self.after: tuple[float, dict] | None = None

    def latest(self, entry: dict | None, within: float = 10.0) -> dict | None:
        """`entry`, or what was read when the last press ended where that is
        newer than a reading the page keeps."""
        with self.lock:
            if self.after and time.monotonic() - self.after[0] < within:
                return self.after[1]
        return entry

    def now(self) -> dict | None:
        with self.lock:
            return dict(self.job) if self.job else None

    def press(self, act: str) -> tuple[int, str]:
        """An HTTP status and a sentence. Only what the row offers as it
        stands now; the request supplies no program, no model and no size."""
        if act not in LABELS:
            return 400, "the model service takes Start and Download"
        with self.lock:
            if self.job and self.job["state"] == "running":
                return 409, "something is already under way on it"
        entry = self.take()
        if act not in entry["acts"]:
            return 409, "that is not offered for it as it stands"
        doing = DOING[act] + (f' {entry["wanted"]["name"]}, {size(entry["wanted"]["bytes"])}'
                              if act == "pull" else "")
        with self.lock:
            if self.job and self.job["state"] == "running":
                return 409, "something is already under way on it"
            self.job = {"act": act, "state": "running", "said": "", "doing": doing}
        threading.Thread(target=self._carry_out, args=(act, entry), daemon=True).start()
        return 202, "started"

    def _carry_out(self, act: str, entry: dict) -> None:
        try:
            ok, said = (self._start if act == "start" else self._pull)(entry)
        except Exception as error:                   # noqa: BLE001
            ok, said = False, f"it failed: {error}"
        try:
            # A port answers before the service lists what it holds.
            until = time.monotonic() + (SETTLE if ok and act == "start" else 0)
            while (found := self.take())["state"] == STOPPED and time.monotonic() < until:
                time.sleep(0.5)
            after = (time.monotonic(), found)
        except Exception:                            # noqa: BLE001
            after = None                             # the next reading says
        with self.lock:
            self.after = after
            self.job = {"act": act, "state": "done" if ok else "failed", "said": said}

    def _child(self, argv: list[str], handle) -> subprocess.Popen:
        return self.popen(
            argv, stdout=handle, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            creationflags=(getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                           | getattr(subprocess, "CREATE_NO_WINDOW", 0)),
            start_new_session=sys.platform != "win32")

    def _start(self, entry: dict) -> tuple[bool, str]:
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open("a", encoding="utf-8") as handle:
            offset = handle.tell()
            child = self._child([entry["program"], "serve"], handle)
        deadline = time.monotonic() + self.wait
        while time.monotonic() < deadline:
            if self.listening(PORT):
                return True, f"It answers on {PORT}."
            if child.poll() is not None:
                break
            time.sleep(0.25)
        how = (f"ended with status {child.returncode}" if child.poll() is not None else
               f"did not answer on {PORT} within {self.wait:g} seconds")
        return False, f"It {how}. The end of {self.log}:\n{dashboard.tail(self.log, offset)}"

    def _pull(self, entry: dict) -> tuple[bool, str]:
        name = entry["wanted"]["name"]
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open("a", encoding="utf-8") as handle:
            offset = handle.tell()
            child = self._child([entry["program"], "pull", name], handle)
            try:
                ended = child.wait(timeout=LONGEST)
            except subprocess.TimeoutExpired:
                child.kill()
                ended = None
        if ended == 0:
            return True, f"{name} is downloaded."
        return False, (f"{name} was not downloaded. The end of {self.log}:\n"
                       f"{dashboard.tail(self.log, offset)}")
