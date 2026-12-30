"""A YAML or JSON document, read again only once its file has changed.

The splash page reads the same few files every few seconds, and reading YAML is
most of what a reading costs. What `load` returns is shared by everyone who asks,
so it is read and never written to.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

# libyaml's reader where PyYAML was built with it, and its own where it was not.
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_KEPT: dict[Path, tuple[tuple[int, int], object]] = {}


def load(path: Path):
    """The document, or {} for an empty file. Raises what reading it raises."""
    about = path.stat()
    stamp = (about.st_mtime_ns, about.st_size)
    kept = _KEPT.get(path)
    if kept is None or kept[0] != stamp:
        text = path.read_text(encoding="utf-8")
        try:
            document = json.loads(text)     # some are JSON under a .yaml name
        except ValueError:
            document = yaml.load(text, Loader=LOADER) or {}
        kept = _KEPT[path] = (stamp, document)
    return kept[1]
