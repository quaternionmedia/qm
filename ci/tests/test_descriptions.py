"""What a reader meets beside a name is short, plain and argues nothing."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import descriptions  # noqa: E402


def test_every_description_shown_keeps_the_rule():
    """Mutation: give any roster note its old length."""
    found = [f"{where}: {why}: {text!r}" for where, text in descriptions.shown()
             for why in descriptions.wrong(text)]
    assert not found, "\n" + "\n".join(found)


def test_every_kind_of_place_is_read():
    """Mutation: stop gathering from one of them."""
    read = {where.split(",")[0] for where, _ in descriptions.shown()}
    assert read == {"ci/workspace.yaml", "ci/credits-registry.yaml", "ci/interop-registry.yaml",
                    "ci/family-demo.yaml", "ci/dashboard.py", "ci/splash.py", "ci/cli.py"}


@pytest.mark.parametrize("text", [
    "Placed in core by the border test.", "Decided in records/DRAFT-a-thing.md.",
    "A live looper, by its own description.", "The voice-interaction seam.", "word " * 60])
def test_each_rule_refuses_what_it_is_for(text):
    """Mutation: drop a rule, and its line here passes."""
    assert descriptions.wrong(text)


def test_a_plain_one_passes():
    assert descriptions.wrong("Asks a question aloud and hears the answer.") == []
