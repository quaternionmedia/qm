# The integration checklist: a stack, before it is pulled

A stack is pulled into `main` once, from its head. The head carries every level beneath
it, so the suite runs there and on no level below it
(`governance/qm/adr/DRAFT-review-the-integrated-whole.md`, its second decision). A pull
request on its own is its own head. This page is that run, box by box, and what it
leaves for a person.

- [CONTRIBUTING.md](../../../CONTRIBUTING.md#the-loop) holds the rules behind each box and
  what CI runs.
- [The bench checklist](bench-checklist.md) is what only the real machines show.
- [The models checklist](models-checklist.md) is what only qmcp's image models show.

The rows of either checklist that a stack changes are boxes here.

Tick each box on the tree that will land. When one fails:

1. Fix it in the level that wrote the line.
2. Rebase the levels above onto that level.
3. Tick every box from the suite down again on the new head.

## The tree that will land

- [ ] Run `git fetch`, then merge the head onto `origin/main`'s tip with
      `git merge-tree --write-tree origin/main <head>`. It exits 0. Every box below
      runs on that tree: the head checked out in its own worktree, with `origin/main`
      merged in.
- [ ] Merge every other stack open beside it with it too, with
      `git merge-tree --write-tree <head> <other head>`. Two stacks that each add a
      line at one place, in `CHANGELOG.md` or the docs index, conflict there. The
      stack that lands second takes the other's lines in the level that wrote its
      own.
- [ ] Run the tests that list the repository's files on the two merged:
      `uv run pytest tests/test_groups.py tests/test_areas.py tests/test_docs_site.py`.
      They pass. A clean merge still fails them when one stack adds or deletes a file
      that the other's groups, areas or index name. The stack that lands second names
      it.
- [ ] Run
      `uv run python governance/qm/project-seed/ci/check_signatures.py --base-ref origin/main`,
      then `check_attribution.py --base-ref origin/main` from the same folder. Every
      commit is signed and names no tool or model as its author.

## The suite, once, on that tree

- [ ] Run `uv run apothecary test all`, or `test all --workers 2` for both parts on two
      workers. Run it again whenever the tree changes.
- [ ] Check that the unit part of that run is one process, as `test all` runs it. The
      full run in one process finds what parallel runs do not: state an earlier test
      leaves in the same process, a module imported first, a universe already built.
      Fix a test that passes alone and fails there in what it depends on. The parallel
      runs of the loop (`test run`, `test changed`) are not that evidence.
- [ ] Fix each failure in the level that owns it. Name a test that fails under load
      and passes alone with both runs. No bound is raised to pass it.
- [ ] List each skip with its reason. A skip counts for nothing. Name a test that
      needs what the repository does not hold, a venue's files or a board, with what
      it needs.

## Pictures and words

- [ ] Run `uv run python tests/e2e/picture_drift.py --sheets .cache/picture-drift`, and
      look at every sheet.
  - Commit a picture whose marked change is a page's (a row, a word, a control a level
    adds or moves) in the level that changed the page.
  - Put the rest back with `git checkout -- walkthrough/screenshots`. The rest is a
    run's noise (a log's scroll, a focus ring, a line of text drawn a pixel over) and
    every picture under the tolerance.
  - A change and noise often share one picture, which is then the page's.
- [ ] Make a picture that moves by itself still in its test, and never commit it as it
      fell. Such a picture is one that a second run of its test rewrites with nothing
      of the page changed. The ways are a folder at a fixed name for a server whose
      state a picture names, a clock the test controls, and the varying words or
      region blanked as the other captures do. Run its file twice. The second run
      rewrites no picture. `tests/e2e/moves_by_itself.json` lists what stays unstill,
      each with its test and why, and is empty when every picture is still.
- [ ] Commit the words a run rewrites in a walkthrough page in the level whose test
      writes them.
- [ ] Read the docs the levels touch together, against each other and against the code
      on the head. Levels written apart can each be true alone and contradict one
      another once stacked. Fix a line found wrong in the level that wrote it.
- [ ] Check that a change a user would notice has its line in `CHANGELOG.md`.
- [ ] Check an edit made by pattern (a substitution over the changelog or the docs) for
      every line it changed, read from the diff, and not only for the lines it was
      meant for. A pattern matches what its author did not think of.

## The gates, run here

- [ ] Run `uv run --group preflight apothecary preflight`. Every step it can answer
      here passes. The steps only the host answers, the pull request's voice and the
      host's signature check, are named as not run
      ([walkthrough page 15](../../../walkthrough/15-preflight.md)).

## What only a person sees

- [ ] Walk each row of the README's map, *What it does, and how to see it*, that the
      stack changes, on the head under `apothecary serve --simulated`.
- [ ] Walk each row of [the bench checklist](bench-checklist.md) or
      [the models checklist](models-checklist.md) that the stack changes, or name it
      open with what it needs. Simulated machines show none of those rows.

## The pull requests

- [ ] Price the push: the jobs its workflows start and their recorded minutes. Push
      once a person has authorised that number.
- [ ] Run
      `uv run python governance/qm/project-seed/ci/check_one_pr.py --repo quaternionmedia/apothecary`
      before anything opens. Open one pull request per level: the bottom ready against
      `main`, each level above a draft on the branch beneath it. The person who asked
      is the assignee, and no review is requested.
- [ ] Check each body with `check_pr_voice.py --body-file`. It speaks as the
      contributor and addresses nobody. The head's body says which tree each box ran
      on and what it said: the suite with its skips, the pictures, the docs read,
      preflight, the rows walked.

## Landing

- [ ] Retarget each level beneath the head onto `main`, still a draft. Then retarget
      the head onto `main` and mark it ready. Its checks run there: the governance
      checks, lint and the walkthrough's hermetic pages.
- [ ] Make the tree again when `main` has moved since the suite ran, and tick every
      box from the suite down again.
- [ ] Merge the head with a merge commit that says what ran on the tree that landed.
      The levels beneath are merged with it, since their commits are in `main`. No
      pull request is closed in favour of one that contains it.
- [ ] Delete a merged branch only once no open pull request is based on it.
- [ ] Watch the merge's push to `main` run its checks again. A merge skips none.

## At a version tag

- [ ] Annotate the tag. It names the review, the manual test against the real runtime
      (the bench checklist's run), and what the automated gate did not cover
      (`tag-claims.yml`). The rest of the tests run in CI at the tag.
