"""The talk's script keeps what is typed, and draws only what is newest."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


@pytest.mark.skipif(not shutil.which("node"), reason="the page's script is JavaScript, and node is not here")
def test_the_talk_loses_nothing_whatever_the_order_answers_come_in():
    """Each step says what it holds to. Mutation: store the draft after the
    message is taken, or leave the last talk's timer running."""
    ran = subprocess.run(
        ["node", str(HERE / "triage_page.mjs"), str(HERE.parent / "assets" / "triage.js")],
        capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert ran.returncode == 0, ran.stdout + ran.stderr
