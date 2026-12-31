#!/usr/bin/env python3
"""`qm` — one entry point for every governance operation in this corpus.

    uv run qm --help

It dispatches, and refuses to be anything else.

Every subcommand calls the `main(argv)` of the module that owns the rule and
implements nothing itself. A subcommand that recomputed a verdict, prettied up
an exit code, or defaulted a flag would be a second definition of a governance
rule, and two definitions drift the first time one is fixed.

So: no verdicts are formed in this file, and `qm <anything>` exits with exactly
the status its module returned. If a command's output reads wrongly, the fix is
in that module.

What it does decide is whether a command can run here at all, before the
module is reached, and it says why when it cannot: outside the corpus it
refuses, because every path the generators take is corpus-relative; a command
whose prerequisite is not installed is refused with the command that installs
it, because the module's own failure names the missing import and not the
extra. Neither is a verdict about the corpus, and each exits 2, the status of a
command that did not run.

The scripts still run without it. Forks execute `project-seed/ci/*.py` out
of the governance submodule with a plain interpreter and never install this
package; the workflows invoke scripts directly so a gate cannot fail for want
of a venv. See the header of `pyproject.toml`. One definition, two entry points.

It runs at the corpus root. Relative paths in the generators are
corpus-relative, so this locates the corpus root (by marker, walking up from
the working directory) and refuses to run anywhere else rather than writing
`status/gates.yaml` into whatever directory it was started in.

The help screen is grouped: the commands `AGENTS.md`'s opening tells a reader
to run come first, under their own heading, and everything else follows.
"""

from __future__ import annotations

import argparse
import importlib.util
import inspect
import os
import sys
from pathlib import Path

# Run as a script -- `python ci/cli.py`, which is how CI and anyone without the
# package installed invokes it -- `ci` is not importable, because the directory
# holding it is not on the path. `uv run qm` installs the package first and
# hides that, so the path is set here for the runner that installs nothing.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# A directory is the corpus if it holds the charter and the records. Checking
# one of them would match a fork that copied only the seed.
MARKERS = ("PRINCIPLES.md", "records")


def corpus_root(start: Path | None = None) -> Path | None:
    """The corpus root at or above `start`, or None if there is none."""
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if all((candidate / marker).exists() for marker in MARKERS):
            return candidate
    return None


def call_main(module, argv: list[str]) -> int:
    """Call a module's `main`, whichever of the two shapes it has.

    Most entry points here take `main(argv=None)`. Two seed scripts take
    `main()` and read `sys.argv` themselves. Adapting is the wrapper's job:
    changing those signatures would edit files that every project runs out of
    the submodule, to fix a problem none of them has.
    """
    if inspect.signature(module.main).parameters:
        return int(module.main(argv))
    saved = sys.argv
    try:
        sys.argv = [getattr(module, "__name__", "qm"), *argv]
        return int(module.main())
    finally:
        sys.argv = saved


def dispatch(module_name: str, argv: list[str]) -> int:
    """Hand off to a module's own entry point, unchanged."""
    return call_main(__import__(f"ci.{module_name}", fromlist=["main"]), argv)


def seed_script(name: str, argv: list[str]) -> int:
    """Run a seed script in place, the way a fork runs it.

    Imported rather than spawned, so the exit status is the module's own and not
    a child process's. Loaded out of `project-seed/ci/` rather than a copy,
    because a copy is a fork of the constitution that nothing reports.
    """
    root = corpus_root()
    assert root is not None  # checked in main() before any command runs
    seed = root / "project-seed" / "ci"
    sys.path.insert(0, str(seed))
    return call_main(__import__(name, fromlist=["main"]), argv)


# Every listed command and its one-line help, in the order the help screen
# shows them within each group. `docs` carries subcommands of its own, below.
COMMANDS: tuple[tuple[str, str], ...] = (
    ("docs", "generate, check and read the generated documents"),
    ("gates", "what each check refuses, and what it cannot see"),
    ("tags", "check every version tag in the organisation against the rule for tags"),
    ("review", "review every record together: what enforces it, and what cites it"),
    ("restatements", "check that a page repeating a record says so, and that the record names it"),
    ("edges", "check that every principle says how it relates to the others"),
    ("glossary-links", "link the first use of each glossary term on every docs page"),
    ("stacks", "your open pull requests, and the stack each one sits in"),
    ("pins", "check that somebody else could fetch every submodule commit"),
    ("leaks", "find a person, a machine or a conversation named in a committed file"),
    ("timeless", "find text that shouts or tells its own history; --all reads every line"),
    ("harness", "print the harness's status document as sentences"),
    ("branch", "what a branch adds to its base"),
    ("branches", "every branch, and what deleting it would cost"),
    ("inbound", "what the projects are waiting for this organisation to do"),
    ("merge", "your open pull requests, and merge one when its checks are green"),
    ("queue", "what has changed since the queue page was written"),
    ("assigned", "what the host says is waiting on you: reviews, assignments, issues"),
    ("references", "what still names a branch, to read before deleting it"),
    ("estate", "every repository, and the work only this computer holds"),
    ("tidy", "what there is to tidy in each family"),
    ("project", "compare one project with the decisions it follows"),
    ("rulesets", "compare the branch rules written here with the ones the host applies"),
    ("lanes", "the lanes this work is divided into"),
    ("families", "which repositories work together as one system"),
    ("interop", "check that every repository on a shared contract uses the same version"),
    ("credits", "the tools this work stands on, and any that are missing from the list"),
    ("cookbook", "write a page to start from for each family"),
    ("timeline", "a project's history by date"),
    ("family-suite", "run the tests of every member of a family"),
    ("orchestrator", "check that this machine can hand work to others, and connect one"),
    ("rollout", "bring each family up to date, one at a time"),
    ("family-demo", "start the performing family, and check each member alone and together"),
    ("protocols", "the procedures people run by hand, and when each last ran"),
    ("capabilities", "how far along each thing this organisation can do is"),
    ("prose", "the opening lines of every page a newcomer meets, side by side"),
    ("addresses", "what one thing is called in every system that holds it"),
    ("divergence", "where two systems disagree about the same thing"),
    ("two-views", "where git and the status document disagree"),
    ("curriculum", "the order to read this corpus in"),
    ("private-names", "check that no tracked file names a private repository"),
    ("workspace", "write the multi-root workspace from the roster"),
    ("devloop", "check that this computer has what development needs"),
    ("policies", "what enforces each policy"),
    ("exceptions", "what is deliberately not enforced, and why"),
    ("config", "check that data files follow the standard; --migrate repairs them"),
    ("inventory", "every repository on the host, and what is known of it"),
    ("ledger", "what each automated action was expected to do, and what it did"),
    ("test", "run the suites CI runs, with CI's arguments"),
    ("mutate", "break a module on purpose, to see whether its tests notice"),
    ("posture", "how long the tests take, and what they catch"),
    ("preflight", "run every workflow's steps on this computer"),
    ("brief", "print what a new session here needs to know"),
    ("dashboard", "what is running here, and how to start the rest"),
    ("instances", "every server running on this machine, and what it is"),
    ("splash", "open one page with what needs doing here, and every repository and demo"),
    ("app", "open the dashboard in a window of its own, full screen"),
    ("service", "keep the dashboard running, with a shortcut called QM that opens it"),
    ("systems", "print the map of every system and what passes between them"),
    ("scene", "print a map as the document the 3D views read"),
    ("demo", "show one graph in every front end, and check that they agree"),
    ("journey-pictures", "take the pictures the journeys use from what is running"),
    ("mathematics", "check that every use of mathematics says what it has not proved"),
    ("patterns", "check that every common mistake has a check of its own"),
    ("session", "record a break in a session"),
)
HELP = dict(COMMANDS)

DOCS_COMMANDS: tuple[tuple[str, str], ...] = (
    ("generate", "regenerate every generated document (the manual dev pass)"),
    ("check", "have any generated documents drifted? CI-safe"),
    ("audit", "does the published site rebuild, and does it match the corpus"),
    ("states", "what state every governed document is in; --state to filter"),
    ("loose-ends", "what is started and not finished; --format json for a consumer"),
)

# The commands `AGENTS.md` tells a reader to run, listed first on the help
# screen so a stranger finds them without reading the rest. The group is
# defined by that page, not by taste: `ci/tests/test_cli.py` reads the page
# and holds the two sets equal.
FIRST_HOUR = ("stacks", "estate", "queue", "gates", "preflight", "test", "branch",
              "leaks", "timeless", "docs", "merge", "brief", "harness", "tags")
FIRST_HOUR_HEADING = "the first hour (the commands AGENTS.md names):"
THE_REST_HEADING = "everything else:"

# Commands that run pytest, which the `dev` extra installs. Refused with the
# command that installs it rather than left to fail inside the module, whose
# own failure names the missing import and nothing else.
NEEDS_PYTEST = frozenset({"test", "posture", "mutate"})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qm",
        description="Governance operations for the Quaternion Media constitution.",
        epilog=(
            "Every subcommand dispatches to the module that owns the rule and "
            "exits with its status. Run `uv run qm <command> --help` for that "
            "module's own options."
        ),
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    for name, help_line in COMMANDS:
        if name == "docs":
            docs = sub.add_parser(name, help=help_line).add_subparsers(
                dest="docs_command", metavar="<subcommand>")
            for subcommand, sub_help in DOCS_COMMANDS:
                docs.add_parser(subcommand, help=sub_help, add_help=False)
            continue
        sub.add_parser(name, help=help_line, add_help=False)
    # The earlier name for `stacks`, still accepted and left out of the listing.
    sub.add_parser("slot", add_help=False)
    return parser


def help_text(parser: argparse.ArgumentParser) -> str:
    """The help screen: usage, the first hour's commands, then the rest.

    argparse lists every subcommand in one block, in the order added, and has
    no way to group them. This renders the same strings under two headings and
    leaves `qm <command> --help` to the module, so a command's own options
    are still its own.
    """
    width = max(len(name) for name, _ in COMMANDS) + 2

    def block(names) -> str:
        return "\n".join(f"  {name:<{width}}{HELP[name]}" for name in names)

    rest = [name for name, _ in COMMANDS if name not in FIRST_HOUR]
    return "\n".join([
        parser.format_usage().rstrip(),
        "",
        parser.description,
        "",
        FIRST_HOUR_HEADING,
        block(FIRST_HOUR),
        "",
        THE_REST_HEADING,
        block(rest),
        "",
        "options:",
        "  -h, --help  show this help message and exit",
        "",
        parser.epilog,
        "",
    ])


# Commands that read and write only machine-scoped paths, outside every
# repository, and so run from any directory: a session serving another
# repository calls them from that repository's checkout.
ANYWHERE = frozenset({"instances"})

# command -> (module, is_seed_script, argv transform)
ROUTES: dict[str, tuple[str, bool, list[str]]] = {
    "gates": ("gate_dashboard", False, ["status/gates.yaml", "--format", "md"]),
    "tags": ("tag_audit", False, []),
    "restatements": ("check_restatements", False, []),
    "edges": ("check_principle_edges", False, []),
    "glossary-links": ("glossary_links", False, []),
    "review": ("record_review", False, []),
    "stacks": ("check_one_pr", True, []),
    "slot": ("check_one_pr", True, []),
    "pins": ("check_submodule_pins", True, []),
    "leaks": ("check_leaks", True, []),
    "timeless": ("check_timeless", True, []),
    "harness": ("harness_dashboard", False,
                ["status/harness.yaml", "--format", "md"]),
    "branch": ("check_pr_base", True, []),
    "branches": ("branch_census", True, []),
    "inbound": ("inbound", False, []),
    "merge": ("merge_review", False, []),
    "queue": ("queue_page", False, []),
    "assigned": ("assigned", False, []),
    "references": ("branch_references", False, []),
    "estate": ("estate", False, []),
    "tidy": ("tidy", False, []),
    "project": ("project_review", False, []),
    "rulesets": ("rulesets", False, []),
    "lanes": ("lanes", False, []),
    "families": ("families", False, []),
    "interop": ("interop", False, []),
    "credits": ("credits", False, []),
    "cookbook": ("cookbook", False, []),
    "timeline": ("timeline", False, []),
    "family-suite": ("family_suite", False, []),
    "orchestrator": ("orchestrator", False, []),
    "rollout": ("rollout", False, []),
    "family-demo": ("family_demo", False, []),
    "protocols": ("protocols", False, []),
    "capabilities": ("capabilities", False, []),
    "prose": ("prose", False, []),
    "addresses": ("addresses", False, []),
    "divergence": ("divergence", False, []),
    "two-views": ("two_views", False, []),
    "curriculum": ("curriculum", False, []),
    "private-names": ("check_private_names", False, []),
    "workspace": ("make_workspace", False, []),
    "devloop": ("devloop", False, []),
    "policies": ("policies", False, []),
    "exceptions": ("exceptions", False, []),
    "config": ("config_standard", False, []),
    "inventory": ("inventory", False, []),
    "ledger": ("ledger", False, []),
    "test": ("run_tests", False, []),
    "mutate": ("mutate", False, []),
    "posture": ("test_posture", False, []),
    "preflight": ("run_workflows_locally", True, []),
    "brief": ("cowork_context", True, []),
    # A module with a `main` and no route is reachable only by a path somebody
    # has to have been told; `ci/tests/test_cli.py` refuses one.
    "dashboard": ("dashboard", False, []),
    "instances": ("instances", False, []),
    "splash": ("splash", False, []),
    "app": ("app", False, []),
    "service": ("service", False, []),
    "systems": ("systems", False, []),
    "scene": ("scene", False, []),
    "demo": ("trio_demo", False, []),
    "journey-pictures": ("journey_pictures", False, []),
    "mathematics": ("check_mathematics", False, []),
    "patterns": ("check_pattern_coverage", False, []),
    "session": ("session_record", False, []),
}

DOCS_ROUTES: dict[str, tuple[str, list[str]]] = {
    "generate": ("generate_docs", []),
    "check": ("generate_docs", ["--check"]),
    "states": ("doc_dashboard", []),
    "loose-ends": ("loose_ends", ["--format", "md"]),
    "audit": ("docs_audit", []),
}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    # The registries and pages carry dashes outside ASCII, and Python writes
    # with the console's code page unless told otherwise, so on a Windows
    # console a title reached its reader with a replacement character where
    # the dash was. Set once, here, before any module prints.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = build_parser()

    if not argv or argv[0] in ("-h", "--help"):
        sys.stdout.write(help_text(parser))
        return 0

    command, rest = argv[0], argv[1:]

    if command in ANYWHERE:
        # Read and written outside every repository, and `run` starts its
        # command where it was asked to: neither refused outside the corpus nor
        # moved into it.
        return dispatch(ROUTES[command][0], rest)

    root = corpus_root()
    if root is None:
        print(
            "qm: not inside the QM corpus. Every path these tools read is "
            "corpus-relative, so running here would write documents into the "
            "wrong directory.\nExpected a parent holding "
            + " and ".join(MARKERS) + ".",
            file=sys.stderr,
        )
        return 2
    # The generators take corpus-relative paths. Changing here rather than
    # passing a root to each one keeps the scripts' own interfaces unchanged,
    # which is what lets a fork keep running them in place.
    os.chdir(root)

    if command == "docs":
        if not rest or rest[0] not in DOCS_ROUTES:
            # Printed rather than routed through argparse's own help, which
            # exits 0 on its way out, so an unknown subcommand would report
            # success while doing nothing.
            known = ", ".join(DOCS_ROUTES)
            stream = sys.stdout if not rest else sys.stderr
            print(f"usage: qm docs <{known}>", file=stream)
            if rest:
                print(f"\nqm: unknown docs subcommand {rest[0]!r}", file=sys.stderr)
                return 2
            return 0
        module, prefix = DOCS_ROUTES[rest[0]]
        return dispatch(module, prefix + rest[1:])

    if command == "preflight" and importlib.util.find_spec("pip") is None:
        # Said before the run, not diagnosed after it. The workflows install
        # their tools with `python -m pip install`, and a uv environment has no
        # pip, so the steps that use it fail with "No module named pip" and
        # read as gate failures when the gates are fine. A local failure is a
        # question, not a verdict, and this answers it up front.
        print(
            "qm: this environment has no pip, so every workflow step that installs\n"
            "    its own tools will fail for a reason that is not a gate failure.\n"
            "    Run `uv run --extra preflight qm preflight` instead, or run the\n"
            "    script directly with an interpreter that has pip.\n",
            file=sys.stderr,
        )

    if command in NEEDS_PYTEST and importlib.util.find_spec("pytest") is None:
        # The same shape, and a stop rather than a warning: without pytest
        # these three have nothing to run, and the module's own failure is
        # `No module named pytest`, which names the symptom and not the extra.
        print(
            f"qm: `{command}` runs pytest, which the `dev` extra installs and this\n"
            "    environment does not have. Run it with the extra:\n"
            f"    uv run --extra dev qm {' '.join([command, *rest])}",
            file=sys.stderr,
        )
        return 2

    if command in ROUTES:
        module, is_seed, prefix = ROUTES[command]
        args = prefix + rest
        return seed_script(module, args) if is_seed else dispatch(module, args)

    parser.print_help(sys.stderr)
    print(f"\nqm: unknown command {command!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
