"""The regeneration command, which is the `show-it-by-running-it` mechanism.

"Regeneration rides the command people already run": this is that command, so
drift arrives as an uncommitted diff. Each document's own tests check its
output; these check the three things only this module decides: the order of
the steps, the `--check` mode, and what it reports as moved. A renderer runs
after the document it reads, and `status/documents.yaml` runs last because it
reports on the files the others just wrote.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

CI = Path(__file__).resolve().parent.parent
CORPUS = CI.parent


def _module():
    spec = importlib.util.spec_from_file_location(
        "generate_docs", CI / "generate_docs.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


generate_docs = _module()


def _loose_ends():
    spec = importlib.util.spec_from_file_location("loose_ends", CI / "loose_ends.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


loose_ends = _loose_ends()


# One `--check` run for the module. **MEMOISED, NOT MERGED** -- two tests assert
# two different properties of one invocation, and each spawning its own cost ten
# seconds because `--check` runs every document's checker as a subprocess.
# Merging them would buy the same seconds and cost the failure message.
#
# `--check` writes nothing by contract, which is what makes sharing it safe: a
# second run can only produce the same answer.
_CHECKED: dict[str, subprocess.CompletedProcess] = {}


def checked() -> subprocess.CompletedProcess:
    if "run" not in _CHECKED:
        _CHECKED["run"] = subprocess.run(
            [sys.executable, str(CI / "generate_docs.py"), "--check"],
            cwd=CORPUS, capture_output=True, text=True, timeout=600,
            encoding="utf-8", errors="replace")
    return _CHECKED["run"]


# --- the ordering the module's own comment says matters -----------------------


def test_the_state_document_is_written_last():
    """`status/documents.yaml` reports on the files the other steps just
    wrote. Run earlier, it would describe the previous run.

    Mutation: move the `doc status` step earlier and this fails; move the
    loose-ends join above it and `test_a_renderer_runs_after_the_document_it_reads`'s
    sibling below catches the join reading a stale page.
    """
    writes = [out for _, _, out, _, _ in generate_docs.STEPS]

    assert "status/documents.yaml" in writes, writes
    at = writes.index("status/documents.yaml")
    later = [w for w in writes[at + 1:] if w != "status/documents.yaml"]
    # Two things may follow the state page: a renderer of it, and a join that
    # takes it as a *source* -- which therefore cannot run before it -- provided
    # the page does not describe that join's output. `ci/doc_status.py`
    # inventories the governed prose, never a generated `.json`, so the join's
    # document is not one the page reports on. The exemption is tied to the
    # fact that earns it: if the join stops reading the state page, it no
    # longer needs to follow it, and this fails until it is moved back.
    joins_reading_the_state_page = {"loose-ends.json"}
    assert "status/documents.yaml" in loose_ends.SOURCES.values(), (
        "loose-ends.json is exempted as a join that reads the state page, "
        "but it no longer does")
    assert all(w.endswith(".md") or w in joins_reading_the_state_page
               for w in later), (
        f"these write after the state document and would not be described by "
        f"it: {later}")
    assert at >= len(writes) - 3, (
        f"status/documents.yaml is step {at + 1} of {len(writes)}; it reports on what "
        f"the others wrote and must come after them")


def test_a_renderer_runs_after_the_document_it_reads():
    """`handbook/gates.md` is rendered from `status/gates.yaml`. Rendering first
    would produce a page describing the previous run.

    Mutation: swap a renderer above its source and this fails.
    """
    order = {out: n for n, (_, _, out, _, _) in enumerate(generate_docs.STEPS)}
    for renderer, source in (("handbook/gates.md", "status/gates.yaml"),
                             ("handbook/document-states.md", "status/documents.yaml")):
        if renderer in order and source in order:
            assert order[source] < order[renderer], (
                f"{renderer} is rendered before {source}, which it reads")


def test_every_step_names_a_script_that_exists():
    """A step naming a script nobody wrote fails at the prompt, in the middle
    of a regeneration, after some documents have already been rewritten."""
    for label, argv, _, _, check_argv in generate_docs.STEPS:
        script = CORPUS / argv[0]
        assert script.is_file(), f"{label}: no such script {argv[0]}"
        if check_argv:
            assert (CORPUS / check_argv[0]).is_file(), (
                f"{label}: check mode names a script that is not there")


def test_every_step_declares_whether_it_reaches_the_network():
    """`--offline` skips network steps. A step that lied about being offline
    would reach out during a run somebody asked not to.

    Mutation: drop the flag from a step and this fails.
    """
    for label, _, _, network, _ in generate_docs.STEPS:
        assert isinstance(network, bool), f"{label}: network is not stated"


# --- check mode is the CI-safe half -------------------------------------------


def test_check_mode_writes_nothing():
    """`--check` runs on a runner against a
    checked-out tree; writing there would turn a verification into a change.

    Mutation: let `--check` fall through to the writing branch and this fails.
    """
    before = {
        path: path.read_bytes()
        for path in (CORPUS / "status/governance.yaml",
                     CORPUS / "status/gates.yaml",
                     CORPUS / "status/documents.yaml")
        if path.is_file()
    }
    assert before, "nothing to compare; the documents are absent"

    checked()

    for path, was in before.items():
        assert path.read_bytes() == was, f"--check rewrote {path.name}"


def test_check_mode_says_which_documents_it_cannot_check():
    """A step with no check mode is skipped, and saying so is the difference
    between "verified" and "verified what it could".

    Mutation: silently skip them and this fails.
    """
    done = checked()
    said = done.stdout + done.stderr

    uncheckable = [label for label, _, _, _, check in generate_docs.STEPS
                   if check is None]
    if uncheckable:
        assert "no check mode" in said, said
    assert "Checking generated documents" in said


def test_check_mode_names_what_drifted_rather_than_only_counting():
    """A count sends somebody to diff twelve files. The failing step's own
    output is what says which line moved."""
    import inspect

    source = inspect.getsource(generate_docs.main)
    assert 'f"--- {label}' in source, (
        "a failing check does not print the step's own output")
    assert "have drifted" in source
    assert "Run: python ci/generate_docs.py" in source, (
        "the remedy is not named")


# --- what it reports ----------------------------------------------------------


def test_it_distinguishes_wrote_from_unchanged_from_skipped():
    """Three different outcomes. Collapsing them would make a run that skipped
    everything look like a run that found nothing to change.

    Mutation: report skipped steps as unchanged and this fails.
    """
    import inspect

    source = inspect.getsource(generate_docs.main)
    for bucket in ("skipped", "wrote", "unchanged", "failed"):
        assert f"{bucket}" in source, f"{bucket} is not tracked separately"


def test_offline_mode_is_offered_and_says_what_it_skipped():
    """A regeneration on a machine with no network must be possible and must
    not pretend it did the network steps."""
    done = subprocess.run(
        [sys.executable, str(CI / "generate_docs.py"), "--help"],
        cwd=CORPUS, capture_output=True, text=True, timeout=120,
        encoding="utf-8", errors="replace")
    assert "--offline" in done.stdout
    assert "skip anything that reaches" in done.stdout


# --- the page indexes alone ------------------------------------------------

def _ran(monkeypatch, *argv: str) -> list[str]:
    """The scripts one invocation would run, in order, with none of them run."""
    ran: list[str] = []
    monkeypatch.setattr(generate_docs, "run",
                        lambda step: (ran.append(step[0]) or (0, "")))
    assert generate_docs.main(list(argv)) == 0
    return ran


def test_indexes_mode_writes_the_page_indexes_in_order_and_nothing_else(monkeypatch):
    """Broken by dropping the filter on STEPS: every generator runs, the ones
    that read the host included."""
    assert _ran(monkeypatch, "--indexes") == [
        "ci/doc_status.py", "ci/doc_dashboard.py", "ci/loose_ends.py"]


def test_every_index_is_a_step_that_reads_no_network():
    """A renamed step would leave its label in INDEXES matching nothing, and
    the mode would write one document fewer and exit zero."""
    network = {label: reaches for label, _, _, reaches, _ in generate_docs.STEPS}
    assert [label for label in generate_docs.INDEXES if network.get(label, True)] == []


def test_indexes_mode_overwrites_conflict_markers(tmp_path, monkeypatch):
    """The generators read pages and not their own output, so a conflicted
    index is replaced whole. Run on a copy; the corpus is not written."""
    for name in subprocess.run(["git", "ls-files", "*.md", "*.yaml", "*.json", "ci/*.py"],
                               cwd=CORPUS, capture_output=True, text=True,
                               check=True).stdout.splitlines():
        if name.startswith("docs/show/") or not (CORPUS / name).is_file():
            continue
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((CORPUS / name).read_bytes())
    outputs = [out for label, _, out, _, _ in generate_docs.STEPS
               if label in generate_docs.INDEXES]
    for out in outputs:
        (tmp_path / out).write_text("<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> main\n",
                                    encoding="utf-8")
    monkeypatch.setattr(generate_docs, "ROOT", tmp_path)
    assert generate_docs.main(["--indexes"]) == 0
    for out in outputs:
        text = (tmp_path / out).read_text(encoding="utf-8")
        assert "<<<<<<<" not in text and len(text) > 1000, out
