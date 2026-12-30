"""A document read once for as long as its file stands."""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import documents  # noqa: E402
import splash  # noqa: E402


def test_a_document_is_read_again_only_when_its_file_changes(tmp_path, monkeypatch):
    """Mutation: keep it whatever the file says, or read it every time."""
    path = tmp_path / "a.yaml"
    path.write_text("a: 1\n", encoding="utf-8")
    first = documents.load(path)
    assert first == {"a": 1} and documents.load(path) is first
    path.write_text("a: 2\n", encoding="utf-8")
    os.utime(path, ns=(1, 1))
    assert documents.load(path) == {"a": 2}
    path.write_text('{"a": 3, "b": []}', encoding="utf-8")
    assert documents.load(path) == {"a": 3, "b": []}
    path.unlink()
    with pytest.raises(FileNotFoundError):
        documents.load(path)


def test_a_second_reading_of_this_machine_parses_nothing(monkeypatch):
    """What makes an open page cheap on a small computer. Mutation: parse the
    family's file in `performing` or in `reserved_ports`."""
    splash.performing()
    splash.instances.reserved_ports()

    def parsed(*_, **__):
        raise AssertionError("parsed again")
    monkeypatch.setattr(documents.yaml, "load", parsed)
    monkeypatch.setattr(documents.yaml, "safe_load", parsed)
    splash.performing()
    assert any("family demo" in why for why in splash.instances.reserved_ports().values())
