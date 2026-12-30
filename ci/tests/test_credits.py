"""The credits list is complete and printed, and the scan finds what it lacks.

The scan is advisory, so nothing else notices when it goes quiet. These tests
put a tool or a credit in a repository and require the scan to name it, and
state the cases it is meant to stay silent on.
"""

from __future__ import annotations

import copy
import subprocess
import sys
from pathlib import Path

import pytest

CI_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CI_DIR))

import credits  # noqa: E402

TOOL = {"id": "tool", "name": "Tool", "url": "https://github.com/maker/tool",
        "layer": "Editor", "open": "yes", "licence": "MIT", "basis": "evidence",
        "finds": {"packages": ["tool"], "files": [".tool/*", "tool.lock"]}}


def registry(**changes) -> dict:
    return {"layers": ["Editor"], "tools": [{**copy.deepcopy(TOOL), **changes}],
            "passed_over": []}


@pytest.fixture
def clone(tmp_path):
    """Build a committed repository from a mapping of path to text."""
    def build(files: dict[str, str]) -> Path:
        for name, text in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        run = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.org",
               "-c", "commit.gpgsign=false"]
        subprocess.run([*run, "init", "-q"], check=True)
        subprocess.run([*run, "add", "-Af"], check=True)
        subprocess.run([*run, "commit", "-qm", "files"], check=True)
        return tmp_path
    return build


def candidates(document: dict, held: dict, at_least: int = 1) -> set[tuple[str, str]]:
    return {(kind, value) for kind, value, _ in
            credits.unlisted(document, {"r": held}, at_least)}


# -- the committed list -------------------------------------------------------

def test_the_committed_registry_and_page_agree():
    assert credits.main(["--check"]) == 0


@pytest.mark.parametrize("changes, says", [
    ({"licence": ""}, "missing licence"),
    ({"layer": "Nowhere"}, "not one of `layers`"),
    ({"open": "maybe"}, "open is 'maybe'"),
    ({"open": "partly"}, "no note says which part"),
    ({"basis": "rumour"}, "basis is 'rumour'"),
    ({"finds": {"pakages": ["tool"]}}, "no kind pakages"),
])
def test_an_unusable_entry_is_refused(changes, says):
    assert credits.problems(registry()) == []
    assert says in "\n".join(credits.problems(registry(**changes)))


def test_a_duplicate_an_empty_list_and_a_reasonless_omission_are_refused():
    twice = registry()
    twice["tools"].append(copy.deepcopy(TOOL))
    assert "listed twice" in credits.problems(twice)[0]
    assert credits.problems({"layers": [], "tools": []})
    silent = registry()
    silent["passed_over"] = [{"names": ["x"]}]
    assert "needs names and why" in credits.problems(silent)[0]


@pytest.mark.parametrize("link, says", [
    ({"from": "tool", "to": "nowhere", "crosses": "a file"}, "'nowhere' is no repository"),
    ({"from": "nowhere", "to": "tool", "crosses": "a file"}, "'nowhere' is no repository"),
    ({"from": "tool", "to": "Elsewhere"}, "needs from, to and crosses"),
])
def test_a_link_with_an_end_nobody_lists_is_refused(link, says):
    """Mutation: check `to` alone, or drop the check for a missing word."""
    whole = {"from": "tool", "to": "Elsewhere", "crosses": "a file"}
    assert credits.problems({**registry(), "outside": [{"name": "Elsewhere"}], "links": [whole]}) == []
    found = credits.problems({**registry(), "outside": [{"name": "Elsewhere"}], "links": [link]})
    assert len(found) == 1 and says in found[0]


def test_a_link_is_a_row_under_the_names_a_reader_knows():
    """Mutation: print the id, draw a planned link as one that is there, or
    leave out what it still needs."""
    text = credits.links({"outside": [{"id": "tool", "name": "Tool"}], "links": [
        {"from": "tool", "to": "qmcp", "what": "a file"},
        {"from": "tool", "to": "later", "what": "x", "planned": True, "needs": ["a test", "a port"]}]})
    assert "| Tool | qmcp | a file |" in text and "| Tool | later | a test; a port |" in text
    assert 'n0["Tool"] --> n1["qmcp"]' in text and 'n0 -.-> n2["later"]' in text


def test_the_table_is_replaced_and_the_prose_around_it_is_kept():
    page = (f"before\n{credits.BEGIN}\nold\n{credits.END}\nbetween\n"
            f"{credits.LINKS_BEGIN}\nstale\n{credits.LINKS_END}\nafter\n")
    fresh = credits.with_table(page, registry())
    assert "[Tool](https://github.com/maker/tool)" in fresh and "old" not in fresh
    assert "stale" not in fresh and "\nbetween\n" in fresh
    assert fresh.startswith("before\n") and fresh.endswith("\nafter\n")
    assert credits.with_table(fresh, registry()) == fresh
    assert credits.with_table(fresh, registry(licence="GPL-3.0")) != fresh


def test_a_page_without_its_markers_is_refused():
    with pytest.raises(SystemExit):
        credits.with_table("no markers\n", registry())


# -- the scan -----------------------------------------------------------------

def test_an_unlisted_tool_is_named_from_every_place_the_scan_reads(clone):
    held = credits.read_repository(clone({
        "pyproject.toml": '[project]\ndependencies = ["new-lib>=2", "tool"]\n'
                          '[dependency-groups]\ndev = ["dev_lib"]\n',
        "web/package.json": '{"devDependencies": {"bundler": "1"}}',
        ".github/workflows/x.yml": "steps:\n  - uses: maker/action@v1\n",
        "Dockerfile": "FROM maker/base:3 AS build\nFROM build\n",
        "README.md": "# r\n\n## Credits\n\n[Thing](https://github.com/maker/thing/wiki)\n",
        ".harness/settings.json": "{}",
    }))
    assert candidates(registry(), held) == {
        ("packages", "new-lib"), ("packages", "dev-lib"), ("packages", "bundler"),
        ("actions", "maker/action"), ("images", "maker/base"),
        ("credits", "github.com/maker/thing"),
        ("settings", ".harness"), ("settings", ".github"),
    }


def test_a_credits_file_is_read_whole_and_other_prose_is_not(clone):
    held = credits.read_repository(clone({
        "NOTICE": "Thing: https://github.com/maker/noticed\n",
        "docs/page.md": "# Page\n\nSee https://github.com/maker/mentioned\n\n"
                        "## Thanks\n\nhttps://github.com/maker/thanked\n\n"
                        "## Next\n\nhttps://github.com/maker/after\n",
    }))
    assert held["credits"] == {"github.com/maker/noticed", "github.com/maker/thanked"}


def test_carried_files_are_not_what_the_repository_chose(clone):
    held = credits.read_repository(clone({
        "node_modules/x/package.json": '{"dependencies": {"carried": "1"}}',
        "vendor/NOTICE": "https://github.com/maker/carried\n",
    }))
    assert candidates(registry(), held) == set()


def test_a_service_built_in_place_is_not_an_outside_image(clone):
    held = credits.read_repository(clone({
        "docker-compose.yml": "services:\n  web:\n    build: .\n    image: our_web\n"
                              "  db:\n    image: maker/db:4\n",
    }))
    assert held["images"] == {"maker/db"}


def test_a_listed_and_a_passed_over_name_are_not_candidates(clone):
    held = credits.read_repository(clone({
        "requirements.txt": "tool==1\n# note\n-r other.txt\nleft-out\n", ".tool/x": "",
    }))
    assert candidates(registry(), held) == {("packages", "left-out")}
    document = registry()
    document["passed_over"] = [{"names": ["left-*"], "why": "a reason"}]
    assert candidates(document, held) == set()


def test_a_package_needs_several_repositories_and_a_credit_needs_one(clone):
    held = credits.read_repository(clone({
        "requirements.txt": "lone\n", "AUTHORS": "https://github.com/maker/thing\n",
    }))
    assert candidates(registry(), held, at_least=2) == {("credits", "github.com/maker/thing")}


def test_evidence_is_reported_by_kind_and_its_absence_is_said(clone):
    held = credits.read_repository(clone({
        "sub/tool.lock": "", "README.md": "Uses https://github.com/maker/tool.\n",
    }))
    assert credits.evidence(TOOL, held) == ["files", "credits"]
    empty = {kind: set() for kind in credits.KINDS} | {"credited_words": set()}
    assert credits.evidence(TOOL, empty) == []
    assert "NO EVIDENCE" in credits.report(registry(), {"r": empty}, ["gone"], 3)


def test_an_unread_repository_is_named_and_never_called_clean():
    said = credits.report(registry(), {}, ["gone"], 3)
    assert "1 have no clone here: gone" in said


def test_a_private_repository_and_a_fork_are_never_asked_for(tmp_path):
    inventory = tmp_path / "inventory.yaml"
    inventory.write_text(
        "repositories:\n- {name: shown}\n- {ref: private-01, private: true}\n"
        "- {name: hidden, private: true}\n- {name: copy, fork: true}\n", encoding="utf-8")
    assert credits.public_repositories(inventory) == ["shown"]
