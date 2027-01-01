"""`docs/ref/windows.md` has every repository on the roster, once.

What a row says was read by a person or a session and is not checked here.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import yaml

CI_DIR = Path(__file__).resolve().parent.parent
PAGE = CI_DIR.parent / "docs" / "ref" / "windows.md"
ROSTER = CI_DIR / "workspace.yaml"


def rostered() -> set[str]:
    entries = yaml.safe_load(ROSTER.read_text(encoding="utf-8"))["repositories"]
    return {entry.get("name") or entry["ref"] for entry in entries}


def placed(text: str) -> Counter:
    """The repositories the page places: a table's first cell, or a name in a
    paragraph that lists nothing else."""
    rows = [name for name in re.findall(r"^\| ([\w-]+) \|", text, flags=re.M) if name != "Repository"]
    listed = []
    for paragraph in text.split("\n\n"):
        flat = " ".join(paragraph.split())
        names = flat.removeprefix("No repository by either name is on the host: ")
        if re.fullmatch(r"[\w-]+(, [\w-]+)+\.", names):
            listed += names.rstrip(".").split(", ")
    return Counter(rows + listed)


def test_every_rostered_repository_is_placed_once():
    """Mutation: drop a row, name a repository twice, or name one the roster
    lacks, and this says which."""
    counts = placed(PAGE.read_text(encoding="utf-8"))
    assert set(counts) == rostered()
    assert [name for name, n in counts.items() if n > 1] == []
