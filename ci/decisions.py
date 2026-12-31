"""What was proposed for a person to decide, kept on this machine alone.

A review names repositories to archive or join, and the calls are a person's.
`qm-decisions.json`, beside what the dashboard keeps, holds the ones still
open, and To do lists them. It may name private repositories, so nothing here
writes it anywhere else, and no tracked file is read or written.

    [{"title": "to archive", "how": "What to do about it.",
      "items": [{"id": "a-repository", "said": "why"}]}]

One leaves the list when a person presses Done, or once the host's inventory
says the repository is archived. Nothing here archives anything.
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402

KEPT = dashboard.STATE.parent / "qm-decisions.json"
_LOCK = threading.Lock()


def _read(path: Path) -> list[dict]:
    try:
        said = json.loads(path.read_text(encoding="utf-8"))
        return [{"title": str(g["title"]), "how": str(g["how"]),
                 "items": [{"id": str(i["id"]), "said": str(i.get("said") or "")} for i in g["items"]]}
                for g in said]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def still_open(rows: list[dict], path: Path | None = None) -> list[dict]:
    """Every group with something left to decide."""
    gone = {r["name"] or r["id"] for r in rows if r.get("archived")}
    found = [{**g, "items": [i for i in g["items"] if i["id"] not in gone]}
             for g in _read(path or KEPT)]
    return [g for g in found if g["items"]]


def settle(name: str, path: Path | None = None) -> tuple[int, str]:
    """Take one off the list: an HTTP status and a sentence."""
    path = path or KEPT
    with _LOCK:
        groups = _read(path)
        if not any(i["id"] == name for g in groups for i in g["items"]):
            return 404, "that is no longer on the list"
        for group in groups:
            group["items"] = [i for i in group["items"] if i["id"] != name]
        path.write_text(json.dumps([g for g in groups if g["items"]], indent=2), encoding="utf-8")
    return 200, "taken off the list"
