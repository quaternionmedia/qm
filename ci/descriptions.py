"""Every description a reader meets beside a name, and what is wrong with each.

`handbook/style-guide.md`, *A description*, is the rule. `shown` gathers them
from where they are written; `wrong` says which rule one breaks. The test over
both is `ci/tests/test_descriptions.py`.

What this cannot see: whether a description is true, or clear.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli  # noqa: E402
import dashboard  # noqa: E402
import documents  # noqa: E402
import splash  # noqa: E402
import systems  # noqa: E402

LONGEST = 170       # characters: two or three short sentences

RULES = (
    ("cites a record or a section", re.compile(r"\brecords/|\bDRAFT-|\bADR-|\u00a7")),
    ("argues for its place", re.compile(r"\bplaced in\b|\bborder test\b|\brather than\b|\bper its\b", re.I)),
    ("says where the words came from", re.compile(r"\bby its own description\b|\bnamed? (?:itself|as)\b", re.I)),
    ("uses this corpus's shorthand", re.compile(r"\bseams?\b|\bexemplar\b|\bconstitution\b", re.I)),
)


def wrong(text: str) -> list[str]:
    """What the rule refuses in one description. A word in backticks is the name
    of something on a screen, so it is no shorthand."""
    said = " ".join(text.split())
    found = [why for why, shape in RULES if shape.search(re.sub("`[^`]*`", "", said) if why.startswith("uses") else said)]
    if len(said) > LONGEST:
        found.append(f"is {len(said)} characters, and {LONGEST} is the most")
    return found


def shown() -> Iterator[tuple[str, str]]:
    """(where it is written, the text)."""
    for entry in documents.load(systems.ROSTER)["repositories"]:
        if entry.get("note"):
            yield f"ci/workspace.yaml, {entry.get('name') or entry['ref']}", entry["note"]
    for link in systems.read()["links"]:
        for text in (link["what"], *link.get("needs", ())):
            yield f"{link['source']}, {link['from']} to {link['to']}", text
    for tool in systems.read()["tools"]:
        if tool["note"]:
            yield f"ci/credits-registry.yaml, {tool['id']}", tool["note"]
    for surface in dashboard.SURFACES:
        for text in (surface.role, surface.look, surface.note, *surface.also.values()):
            if text:
                yield f"ci/dashboard.py, {surface.name}", text
    for command in splash.COMMANDS:
        yield f"ci/splash.py, {command['name']}", command["what"]
    for name, text in cli.COMMANDS:
        yield f"ci/cli.py, {name}", text
