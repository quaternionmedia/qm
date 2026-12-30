"""`ci/systems.py` joins what the files state, adds nothing, and draws all of it.

No test here opens a browser: `uv run qm app --walk` moves about the panels by
keyboard in each browser that is here.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import palette  # noqa: E402
import systems  # noqa: E402

HOST = {"generated_at": "2026-01-02T00:00:00Z", "generator": {"org": "org"}, "repositories": [
    {"name": "hub", "description": "The <hub>", "recency": "live",
     "default_branch_commit_at": "2026-01-01T00:00:00Z"},
    {"name": "part", "recency": "cold"},
    {"ref": "private-01", "private": True, "recency": "live", "description": "its name is Sesame"},
    {"name": "stray", "recency": "quiet"}]}
ENTRIES = [{"name": "hub", "family": ["show", "core"], "attention": "active"},
           {"name": "part", "family": "inner", "attention": "active"},
           {"ref": "private-01"}, {"name": "gone", "family": "core"}]
TOOLS = {"layers": ["Editor"], "outside": [{"name": "Elsewhere", "url": "https://example.org"}],
         "tools": [{"id": "ed", "name": "Ed", "url": "https://example.org/ed", "layer": "Editor",
                    "open": "yes", "licence": "MIT", "basis": "evidence"}],
         "links": [{"from": "ed", "to": "hub", "crosses": "a `file`"},
                   {"from": "stray", "to": "Elsewhere", "crosses": "a page"}]}
CONTRACTS = {"surfaces": [{"id": "wire", "publisher": {"repo": "hub"},
                           "implementations": [{"repo": "part"}]}]}


@pytest.fixture
def document():
    return systems.build(HOST, ENTRIES, {"show": "shows", "core": "**core**", "inner": "in it"},
                         {"inner": "show"}, CONTRACTS, TOOLS)


def drawn(document, runs=None):
    return {p.id: p.body for p in systems.panels(document, runs or {}, {"hub": "<p>its clone</p>"})}


def test_the_join_lists_every_repository_once(document):
    """Mutation: stop taking a claim as its row is met, and `hub` is there
    twice; leave out the claims that remain, and `gone` is missing."""
    assert [s["id"] for s in document["systems"]] == ["gone", "hub", "part", "private-01", "stray"]
    one = {s["id"]: s for s in document["systems"]}
    assert one["hub"]["family"] == ["show", "core"] and one["hub"]["last_commit"] == "2026-01-01"
    assert not one["gone"]["on_host"] and not one["stray"]["rostered"]


def test_a_private_repository_is_its_reference_and_nothing_more(document):
    """Mutation: keep a private row's description, or its address."""
    assert "Sesame" not in json.dumps(document)
    one = next(s for s in document["systems"] if s["id"] == "private-01")
    assert one["private"] and one["url"] is None


def test_links_come_from_both_registries(document):
    """Mutation: drop either list, or swap the ends of a pinned contract."""
    assert {(k["from"], k["to"]) for k in document["links"]} == {
        ("ed", "hub"), ("stray", "Elsewhere"), ("hub", "part")}
    assert {(o["id"], o["name"], o["url"]) for o in document["outside"]} == {
        ("ed", "Ed", "https://example.org/ed"), ("Elsewhere", "Elsewhere", "https://example.org")}


def test_who_is_to_join_the_family_is_a_planned_link_until_it_runs():
    """Mutation: plan a link to a member that runs, or to one already linked, or
    list what is planned beside what passes."""
    plan = {"phases": [{"id": "core", "runs": True}, {"id": "next", "runs": False}], "members": [
        {"name": "hub", "phase": "core"}, {"name": "part", "phase": "next", "needs": ["a <test>"]},
        {"name": "joined", "phase": "next"}]}
    link, = systems.planned(plan, [{"from": "hearth", "to": "joined"}])
    assert (link["from"], link["to"], link["planned"], link["needs"]) == (
        "hearth", "part", True, ["a <test>"])
    entries = [{"name": "hearth"}, {"name": "part"}]
    document = systems.build({}, entries, {}, {}, {}, {}, plan)
    panels = drawn(document)
    assert panels["map"].count('class="link planned"') == 1 + 1     # part, and joined is outside
    assert "It still needs a &lt;test&gt;." in panels["system"]
    hub = panels["system"].split('id="system-hearth"')[1].split("</article>")[0]
    assert hub.count("<h4>Planned</h4>") == 1 and "<h4>What passes</h4>" not in hub


def test_what_the_files_disagree_about_is_left_for_a_person(document):
    """Mutation: test the host alone, and `gone` is said to be in no family."""
    why = {s["id"]: s["title"] for s in document["to_settle"]}
    assert set(why) == {"gone", "part", "private-01"}
    assert "not on the host" in why["gone"] and "no family" in why["private-01"]


def test_an_inner_family_is_under_its_outer_one(document):
    """Mutation: keep the record's own order, and `core` parts the two. Draw
    every unplaced repository, and one no roster and no link names is there."""
    found = systems.bands(document)
    assert [(name, inside) for name, inside, _ in found] == [
        ("show", ""), ("inner", "show"), ("core", ""), (systems.NO_FAMILY, ""),
        (systems.OUTSIDE, "")]
    assert found[3][2] == ["private-01", "stray"]
    document["links"] = []
    assert systems.bands(document)[3][2] == ["private-01"]


def test_no_chip_overlaps_another_or_leaves_the_map(document):
    """Over the committed files. Mutation: never start a second row, or
    start it GAP lower instead of ROW."""
    for each in (document, systems.read()):
        bands, chips, tall = systems.place(each)
        for chip in chips:
            assert systems.LABEL <= chip["x"] and chip["x"] + chip["width"] <= systems.WIDE
            assert chip["y"] + systems.CHIP < tall
        for a, b in ((a, b) for i, a in enumerate(chips) for b in chips[i + 1:]):
            assert (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"]
                    or abs(a["y"] - b["y"]) >= systems.CHIP), (a["id"], b["id"])
        assert all(a["y"] + a["height"] <= b["y"] for a, b in zip(bands, bands[1:]))


def test_every_chip_and_every_name_leads_to_a_page_of_its_own():
    """Over the committed files. Mutation: draw no article for what is made
    elsewhere, or give the chip its bare name where it holds a space."""
    body = "".join(drawn(systems.read()).values())
    ids = re.findall(r'<article id="([^"]+)"', body)
    assert len(ids) == len(set(ids))
    assert set(re.findall(r'href="#([^"]+)"', body)) <= set(ids)
    assert body.count('class="link') == len(systems.read()["links"]) > 0


def test_every_family_has_a_colour_of_its_own():
    """A family joins in the record, and its two rules are written by hand.
    Mutation: rename one of them in splash.css."""
    sheet = (CI_DIR / "assets" / "splash.css").read_text(encoding="utf-8")
    for family in (f["name"] for f in systems.read()["families"]):
        assert f"--qm-family-{family}" in palette.variables(palette.DARK)
        for part in (f'.chip[data-family="{family}"] rect {{ stroke',
                     f'.band[data-family="{family}"] text {{ fill'):
            assert f"{part}: var(--qm-family-{family})" in sheet


def test_what_a_file_says_is_escaped(document):
    """Mutation: drop the escape from a description, ."""
    panels = drawn(document)
    assert "The &lt;hub&gt;" in panels["system"]
    assert "<hub>" not in "".join(panels.values())


def test_a_systems_page_has_its_clone_and_leaves_out_what_nobody_said(document):
    """Mutation: write a fact whose value is empty or `unstated`."""
    body = drawn(document)["system"]
    assert body.count("<p>its clone</p>") == 1
    assert "unstated" not in body and "<dd></dd>" not in body and "No link is" not in body


def test_what_a_file_puts_in_backticks_is_code_and_nothing_else():
    """Mutation: set the code before the escape."""
    assert systems.code("a `b<c`") == "a <code>b&lt;c</code>"


def test_a_dot_is_drawn_only_for_what_is_up_and_is_said_in_words(document):
    """Mutation: take the first run's words whatever its state."""
    run = {"name": "Hub", "words": "up", "state": "up", "port": 1, "what": "it", "url": "http://x"}
    assert "<circle" in drawn(document, {"hub": [run]})["map"]
    assert 'aria-label="hub, show, up"' in drawn(document, {"hub": [run]})["map"]
    assert "<circle" not in drawn(document, {"hub": [{**run, "state": "down"}]})["map"]


def test_the_inventory_can_be_narrowed_by_what_its_rows_carry(document):
    """Each choice offered is a value some rule of a row can hold. Mutation:
    write a row's families with a comma, or offer `None`."""
    body = drawn(document)["inventory"]
    rows = re.findall(r'<tr data-row data-family="([^"]*)" data-activity="([^"]*)"', body)
    assert ("show core", "live") in rows and ("core", "not on the host") in rows
    offered = set(re.findall(r"<option>([^<]*)</option>", body))
    assert {f for held, _ in rows for f in held.split(" ")} <= offered
    assert {a for _, a in rows} <= offered


def test_the_join_is_read_again_when_a_file_changes(tmp_path, monkeypatch):
    """Mutation: keep the first reading, whatever its stamp."""
    copy = tmp_path / "inventory.yaml"
    copy.write_text(json.dumps(HOST), encoding="utf-8")
    monkeypatch.setattr(systems, "INVENTORY", copy)
    monkeypatch.setattr(systems, "SOURCES", (copy, *systems.SOURCES[1:]))
    monkeypatch.setattr(systems, "_KEPT", {})
    assert systems.read() is systems.read() and systems.read()["org"] == "org"
    copy.write_text(json.dumps({**HOST, "generator": {"org": "another"}}) + " ", encoding="utf-8")
    import os
    os.utime(copy, ns=(1, 1))
    assert systems.read()["org"] == "another"


def test_the_map_is_printed_in_utf_8_and_names_what_it_was_read_from():
    """Mutation: print it as text, and a console's own encoding reaches the reader."""
    import os
    import subprocess
    done = subprocess.run([sys.executable, str(CI_DIR / "systems.py")], capture_output=True, check=True,
                          env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
    said = json.loads(done.stdout.decode("utf-8"))
    assert said["schema"] == "systems/1" and "\u2014" in json.dumps(said, ensure_ascii=False)
    assert all((CI_DIR.parent / path).is_file() for path in said["read_from"])
