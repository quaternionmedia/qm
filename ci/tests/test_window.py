"""The ring the QM window opens on any page. `qm app --walk` drives it in a browser."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import app  # noqa: E402

CHROMIUM = app.BY_NAME["ungoogled-chromium"]
REPLAY = """
const fs = require('fs'), vm = require('vm'), held = vm.createContext({})
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') + ';globalThis.rad = rad', held)
const said = held.rad.runConformanceWith(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')))
console.log(JSON.stringify(said))
"""


@pytest.mark.skipif(not shutil.which("node"), reason="rad's core is JavaScript, and node is not here")
def test_rads_own_vectors_hold_on_the_copy():
    """rad asks this of whoever takes its core. Mutation: change `r0`."""
    said = json.loads(subprocess.run(
        ["node", "-e", REPLAY, str(app.WINDOW / "vendor" / "rad.js"), str(app.WINDOW / "vectors.json")],
        capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    cases = json.loads((app.WINDOW / "vectors.json").read_text(encoding="utf-8"))["cases"]
    assert len(said) == len(cases) > 50
    assert [case for case in said if not case["pass"]] == []


def test_the_window_is_given_a_ring_that_leads_back_to_its_own_page(tmp_path):
    """Mutation: a fixed address, and a page on another port leads to nothing."""
    app.prepare(CHROMIUM, tmp_path, "http://127.0.0.1:9/")
    app.prepare(CHROMIUM, tmp_path, "http://127.0.0.1:7/")      # again, over the first
    folder = tmp_path / "window"
    assert f"--load-extension={tmp_path}/window" in app.command(CHROMIUM, Path("p"), tmp_path, "u")
    told = json.loads((folder / "settings.js").read_text(encoding="utf-8").split("const qm = ")[1].rstrip(";\n"))
    assert told["home"] == "http://127.0.0.1:7/"
    used = set(re.findall(r"var\((--qm-[a-z]+)\)", "".join(
        (folder / name).read_text(encoding="utf-8") for name in ("ring.js", "lost.css"))))
    assert used and used <= set(told["colours"])
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    named = [*manifest["content_scripts"][0]["js"], manifest["background"]["service_worker"]]
    assert all((folder / name).is_file() for name in named)
    # It reads no page and calls no one: only where a page failed to answer.
    assert manifest["permissions"] == ["webNavigation"] and "host_permissions" not in manifest
