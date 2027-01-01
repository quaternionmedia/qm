# Handoff — the rest of qm's pull-request queue

**Stamped 2026-10-24.** `qm` `main` at `8a6002b`; `qmcp` `main` at
`a41f9a3`; `vox` `main` at `1721e6f`; `joe` `main` at `d72b65b`. Every figure
on this page was true at those commits and nowhere else. Re-derive each one
with `gh` and the tree before acting on it: the queue moves under other
sessions. Entries that name 2026-10-25 were re-derived later, at `qm`
`7072174` and `qmcp` `82b2d58`, and every `qmcp` entry was read again at `qm`
`222ad7a`, `project/qmcp` `f4786fe` and `qmcp` `8aece3e`. Entries that name
2026-10-26 were re-derived at `qm` `fa376e0`, `qmcp` `8aece3e` and `joe`
`474307f`, and those that name 2026-10-27 from `qmcp`'s remote branches that
day. Entries that name 2026-10-31 were re-derived at `qm` `debf210`, and
those that name 2026-11-01 at `qm` `5126c2e`, and those that name 2026-11-03
from the tree at `qm` `dcc4863`, asking the host nothing. Those that name
2026-11-05 were re-derived at `qm` `27a9d5b`, `project/hearth` `72d8ad5`,
`project/carlos` `8e957a1`, `hearth` `c08b48b` and `carlos` `a5540e7`. Those
that name 2026-11-21 were re-derived at `qm` `5baf779`, `project/qmetronome`
`348e31f` and `qmetronome` `3aaaa28`. Those that name 2026-11-22 were
re-derived at `qm` `2617723`, `project/qmcp` `5c5b0fa` and `qmcp` `bd02434`. Those
that name 2026-11-24 were re-derived at `qm` `63c92f8` and `codecartographer`
`main` `0eb0b72`, with codecartographer#170 at `726634f` and
codecartographer#171 at `0ff746e`. Those that name 2026-11-25 were re-derived
at `qm` `4e6c5e1` and `alfred` `feat/sharing-the-family` `323448b`, with
alfred#169 open on `feat/who-spoke` at `efa270d`. Those that name
2026-11-26 were re-derived at `qm` `303eaea`, `qmcp` `fa657bc`,
`project/qmcp` and `apothecary` `main` `538daf70`. Those that name
2026-11-27 were re-derived at `qm` `fe83a23`, `qmcp` `5e61ec5`,
`project/qmcp` `37d7041` and `codecartographer` `main` `0eb0b72`, with
codecartographer#174 at `8bc613d`, codecartographer#175 at `db46281`,
codecartographer#176 at `07856a9` and codecartographer#177 at `2f9c554`.
Those that name 2026-11-28 were re-derived at `qm` `259d27d`, `qmcp` `main`
`a331984` and `dossier` `main` `414be1c`, with dossier#66 at `287f204`,
codecartographer#180 at `7ddcf0e`, codecartographer#181 at `a5be62f`,
codecartographer#182 at `b49a64f`, codecartographer#183 at `7119296`,
codecartographer#184 at `77a6265`, codecartographer#185 at `ffefb56`,
codecartographer#186 at `81d2a67`, codecartographer#187 at `fb290c3`,
codecartographer#188 at `4f8ef85`, codecartographer#189 at `ef43ace`,
codecartographer#190 at `b15e9f1`, codecartographer#191 at `ab60daa`,
codecartographer#192 at `a5b3973` and codecartographer#193 at `42ba926`.
Those that name 2026-12-08 were re-derived at `qm` `4a0e20a` and `alfred`
`feat/sharing-the-family` `252f1ac`. Those that name 2026-12-13 were
re-derived at `qm` `c9456a6` and `alfred` `feat/sharing-the-family`
`784eedb2`, with `alfred`'s unpushed `fix/the-walks-findings` at
`fb379710`. Those that name 2026-12-28 were re-derived at `qm` `fa4f07b`, on
its branch, `codecartographer` `6914800`, `alfred` `448d3e1` and `qmcp`
`55a6448`, and those that name 2026-12-29 at `qm` `f272c79` and the same three.
Those that name 2026-12-31 come from one walk of the installed dashboard in a
browser, at `qm` `d4f13e1`, at full width and at a phone's; they are reported,
and none was re-derived.
The rest of the page holds at the stamp, which those entries do not move.

The voice set landed on 2026-10-26 and `joe`'s pull requests opened after it,
#35 to #58, on 2026-10-31; what remains of both is in §4.
[`the-voice-loop.md`](the-voice-loop.md) is the loop;
[`apothecary-merge-queue.md`](apothecary-merge-queue.md) is apothecary's stack,
landed on its `main`, and how it keeps landing;
[`the-triplet.md`](the-triplet.md) is the triplet's graph leg, from the pages on;
[`the-single-pane.md`](the-single-pane.md) is the plan for the window as the
harness's one pane, from its stack's head on;
[`the-agentic-layer-across-families.md`](the-agentic-layer-across-families.md)
is the plan for the tests that hold hearth's `family/1` and `qmcp` together in
`irl`, `performing` and `core`. This page is everything else open in `qm`.

## How this page is kept

This is the standing queue. A session keeps it current rather than writing a
handoff page of its own, unless its work needs a brief another session can
pick up alone; that page is then listed in the index and named here.

- **At open**, run `uv run qm queue`. It asks the host about every pull request
  and issue this page names and lists each one that merged or closed after the
  stamp. Every one it lists is a sentence here the host contradicts; read the
  page with that list beside it.
- **At close**, before the handoff's pull request is opened:
  - every pull request the session opened and left open is named here, with
    what clears it;
  - every one it merged or closed comes off, and an item it finished is deleted
    rather than marked done;
  - a decision that binds later sessions goes into §1, dated; a blocker into
    §3, unfinished work into §4, anything it could not verify into §5;
  - every figure the session relied on is re-derived, and only then is the
    stamp moved to the commits it was re-derived against;
  - `uv run qm queue` exits 0.
- **The check cannot see** a pull request this page never names, or whether a
  sentence claims a pull request is open, and a stamp moved without a re-read
  silences it. Those are read by the session.

---

## 1. Decisions in force

1. **A question to a person concerns what a change says or does**: what a
   page, a record, a check or a tool should state, and which of two readings
   of a rule is meant, one question at a time. How the change is delivered
   follows the corpus rules without a question: its branch and base, one pull
   request or two, landing it once every gate is green (`AGENTS.md` item 3),
   generated documents re-run rather than hand-merged, a propagation of `main`
   into a project branch, and deleting a branch whose every commit another
   branch holds. A step that would destroy work nothing else holds, such as
   unpushed commits or a ref `docs/ref/namespaces.md` names, is asked first,
   in terms of the work. (2026-10-18; widened 2026-10-26)
2. **A finding in a pull request's own text is fixed on that pull request**,
   one commit, before its merge is asked. (2026-10-17)
3. **Unsigned commits are rebuilt signed as new pull requests**, cut from the
   current base, and the original is closed with a line naming its
   replacement; nothing is force-pushed. Each rebuild is checked twice: `git
   patch-id --stable` equal for every commit and for the whole change, author,
   date and message unchanged; and every statement the change makes read
   again against the current base. (2026-10-18)
4. **"its minutes are billed"** stays in the workflow headers. (2026-10-17)
5. **Dependabot's updates are grouped per repository**: each repository's
   `dependabot.yml` carries `groups:`, so updates arrive as one pull request
   per ecosystem per interval, and an open ungrouped one is closed once its
   grouped replacement opens. (2026-10-24)
6. **The entry documents' reading budget stays at 1200 lines**, though the
   load is below it: `records/DRAFT-governance-arrives-as-a-mechanism.md` §4's
   ratchet is not lowered to meet it. (2026-10-24)
7. **Work is delivered into a repository, never to a hosted page**: a
   report, a demo, a preview or a handoff is a committed file, and reaches
   a reviewer as a pull request or as a page built and served locally
   (`records/DRAFT-work-is-delivered-into-a-repository.md`, on `main` since
   `d85dd12`). (2026-10-24)
8. **qmcp's adoption record is restated in two steps.** C2, C3 and C7 were
   restated by the pull request merged into `project/qmcp` as `6a4819a`, and
   C1, C4, C5, C6 and C8 by the one merged as `5c5b0fa`. (2026-11-22)

9. **A remembered approval covers runs that spend nothing, and nothing
   else.** Phase 11 of `qmcp`'s roadmap, habits into auto-approvals, is built
   on that reading of `records/DRAFT-no-unattended-spending.md`. (2026-10-31)
10. **`match_option`'s wider reading holds for every closed choice**, the
    approval dialog included: a hyphen is a word break, and of several options
    named the one covering the others wins. (2026-10-31)
11. **Instruct by voice sits in joe's Voice window**, which the dock opens from
    a transport button, a key or the Panels menu and closes after the stream or
    the queue ends, as joe's dock pull request has it. (2026-10-31)
12. **joe adopts the corpus after its open set has landed**: a joe pull request
    adds `governance/qm` by its HTTPS URL, the seed's `AGENTS.md` and
    workflows, and `project/joe` takes its propagation; nothing opens before
    the set is in. joe's README pull request (#56) and its lane-pages pull request
    (#52) stand for the README and cookbook pull requests that were to follow
    the voice set. (2026-10-31)
13. **`openai-whisper` becomes an optional `voice` extra of joe**, in a pull
    request after the set lands: joe without it serves the media API and the
    page, and says so where a voice route is asked. (2026-10-31)
14. **joe's open set landed one pull request at a time, merged by the session
    that readied each** once its gates were green and the finding recorded
    against it was fixed on it; the checklist in `joe-manual-validation.md` is
    walked against `main` afterwards, and a finding becomes a fix pull
    request. (2026-10-31)
15. **`status/governance.yaml`'s open questions are settled**: records on
    project branches are listed per project and do not count in the corpus's
    figure; CI holds no credential for private repositories, and whoever opens
    a pull request touching the status documents regenerates them, the owner
    weekly otherwise; gap detail about a private project is published by
    reference; a committed status document and the refusal to commit a gate's
    output square as `handbook/generated-documents.md` states; a project's
    vendored copy is true at its pin, which is its stamp. (2026-10-31)
16. **loopwall is public and is rostered by name.** The repository rostered
    as `private-34` was made public on 2026-10-31; its roster row carries its
    name once private references have a ledger (§4), and the pages and
    fixtures that name it by reference are renamed in a sweep of their own.
    (2026-10-31)
17. **benchmark's `main` requires no status check for now**: the three
    contexts its protection named came from a matrix its workflow no longer
    has, and the workflow runs on pushes to `main` alone. A pull request gives
    `deploy.yml` a `pull_request` trigger, after which the protection requires
    `test`. (2026-10-31)
18. **The design review of this corpus runs from its handoff page**, Part 1
    only, with the owner's charge: a stranger's first hour before the alpha.
    The consent request that waited on the harness since 2026-09-28 is
    superseded by that start. (2026-10-31)
19. **A shared workflow is exercised from a consumer before it merges**:
    the organisation's shared Python workflows, moved to Node 24 actions with a
    Python version, submodules and pip arguments as inputs, were taken on
    holophonor's run of the black and ruff workflows at the branch, and merged.
    (2026-10-31)
20. **A project's docs are timeless, and its dated history lives here**, at
    `docs/projects/<name>/` beside its page: its retrospectives, its round log
    with each round's branch, pull request and dates, the counts each round
    measured, and a timeline `uv run qm timeline` draws from git and the round
    log. Each project adopts the boundary by a record of its own, alfred
    first. `records/DRAFT-a-projects-history-lives-in-the-corpus.md`, on
    `main`, is the boundary. (2026-10-31)
21. **The instruction pointer files are one-line imports, not symlinks.**
    `CLAUDE.md` holds the single line `@AGENTS.md`; `AGENTS.md` is the one
    document every tool reads, and no `.github/copilot-instructions.md` is
    carried, since the agent, review and VS Code chat surfaces read a root
    `AGENTS.md` and the record names the chat surfaces that do not. The
    `.vscode/` and `.claude/` configuration pointers stay symlinks to their
    seed copies, since they have no import syntax, and the symlink-integrity
    gate holds those alone.
    `records/DRAFT-ide-integrated-governance-discovery.md` is the decision,
    on `main`. (2026-11-01)
22. **The trailer and author check is on `main`, and reads new commits only.**
    `check_attribution.py` refuses a commit trailer or author field naming a
    tool or standing on an address nobody reads, and the seed's `adr-lint.yml`
    runs it, so a project takes it at its next seed re-copy. It moved from
    `project/carlos` with what it refuses unchanged. On a pull request the
    corpus's own workflow passes `--merged-ref origin/main`, so a propagation
    does not read commits already on `main`, 48 of which carried such a trailer
    at `1d8ae63`. **A new commit whose `Tools:` trailer names a product is refused
    on its pull request**, so a commit's `Tools:` line names no product; a note
    naming one sits on the artifact that calls for it, such as a perspective.
    (2026-11-05)
23. **qmcp's lock is read against published advisories on every pull
    request, and the check blocks**: a locked version inside an advisory's
    range fails the pull request whether or not it touched a dependency, and
    Dependabot's grouped security update is the way back to green
    (`.github/workflows/advisories.yml` in `qmcp`, qmcp#134). (2026-11-22)
24. **qmcp's architecture page follows its control-plane record**: the server
    starts a process only for a person at the machine, on a loopback route,
    after consent; and tools keep no state but a client's credentials, as the
    `alfred_*` tools keep alfred's token. (2026-11-22)
25. **A family's development state is shared by one standing share on one
    host**, reached only from devices enrolled in a private network whose
    controller is a host the organisation holds, signed in with the
    application's own login, serving commits a machine-scoped manifest names,
    with state of its own snapshotted by name
    (`records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md`).
    alfred's is `./al share` (alfred#169), and `docs/join.md` there is the
    page an invited person with no technical background follows. A session
    uses the standing share rather than starting a second, and moves it with
    `./al share move`. (2026-11-25)

## 2. `qm`'s open pull requests, and what clears each

Every pull request this page names is into a project branch. `uv run qm
stacks --repo quaternionmedia/qm` lists them. Two causes account for most of the red: a
project branch that took `main` before the stack rule carries the old `slot`
check, which refuses every pull request into it after the first; and commits
made on 2026-10-13 that the host reads as unsigned.
`git log --format=%G?` here reads `N` or `E` for commits the host verifies, so
ask the host: `gh api repos/<owner>/<repo>/commits/<sha> --jq
.commit.verification`.

| Pull requests | Into | State at the stamp | Done when |
|---|---|---|---|
| #147, #148, #149, #150, #151, #156 | six project branches | `slot` red, their branches on the old rule; otherwise green and conflict-free | `main` propagated into each branch (`propagate/<name>-<date>`, a merge, never a rebase), each pull request brought level, merged |
| #144 | `project/alfred` | `slot` red on the old rule; `project/alfred` carries `main` since its propagation of 2026-10-31 (`d324759`) | brought level with `project/alfred`, merged |
| #121, #145, #171, then #172 on #171, and #154 on #121 | `project/apothecary` | `slot` red; #121 has 33 of its 34 commits unsigned and #171 its one; #172 is the propagation, stacked on #171; #154 conflicts in `adr/README.md` | #171 and #172 closed; a propagation of current `main` straight onto the branch; #171 and #121 rebuilt signed per decision 3; #154 restacked on #121's rebuild |
| #146, #155, then #163 to #185 in order | `project/codecartographer` | the branch has the stack rule since #174; #155 `CLEAN`, its record stating its constraint and choices as its own; each later one carries the ones before it | each brought level and merged in order |

A propagation's own `slot` check passes, because the merge brings the new
script; a pull request into the branch passes only once brought level after
it. The codecartographer propagation (#174) showed both. On 2026-10-26
`project/codecartographer` took `main` at `2c4cb11` again, at merge `4084965`, so
each pull request into it is behind its base until brought level.

## 3. Blocked on a person

- **qmcp's control-plane record**, `adr/DRAFT-control-plane-and-engine-boundary.md`
  on `project/qmcp` (2026-10-25), is `Proposed` and pends on two inputs: (a)
  whether the clients `qmcp` ships beside its seam, the cookbook's flows and
  the agent library, stay in its repository; (b) whether `vox` gains a
  release line, which decides whether it is an engine `qmcp` consumes or seam
  code.
- **What `qmcp` records of who and where** (2026-11-27). The web window's
  interactions view names no machine and no checked person, because
  `qmcp`'s rows hold neither: an instruction carries its way in and, for a
  protocol turn, the id the client gave; an answer carries `responded_by`
  as free text; a tool run carries no caller; the health answer names a
  pid, a port and a database and no machine; a caller's address is logged
  and stored on no row. Whether `qmcp` records a person, a machine or an
  address on its rows, and whether the window reads more than one harness,
  are not decided.
- **Who answered a consent that a client relayed over the Agent Host
  Protocol** (2026-11-26), the input
  `adr/DRAFT-qmcp-speaks-the-agent-host-protocol-in-both-roles.md` on
  `project/qmcp` pends on; the record is `Proposed`. `qmcp` serves the
  protocol's clients at `/v1/ahp`. A turn is issued against one run, its
  consent is shown in the chat, and a client attached from the machine `qmcp`
  runs on relays a person's answer through the queue's own route. The
  response row names `agent-host-protocol` as the surface the answer came
  through and names no person.
- **Whether a protocol client's `decline` or `cancel` is an answer**
  (2026-11-27). `qmcp` refuses both, because the queue takes one of its
  options and neither is one; a person who means no chooses `hold`. Reading
  either as `hold` is the other course, and nobody has chosen between them.
- **qmcp's licence class**, the adoption record's C1 and its `Pends on`, is
  held by the person (2026-11-22). The stated intent is a licence under which
  a derivative stays open, with Creative Commons named; the outbound-licensing
  record (`records/DRAFT-outbound-licensing.md`) puts a QM service under
  AGPL-3.0-or-later (§4) and prose under CC-BY-SA-4.0 (§1). `REUSE.toml`
  records MIT as the current state and says it does not ratify it. Done is the
  class chosen, then a root `LICENSE`, the `license` key in `pyproject.toml`
  and `REUSE.toml`'s default block stating it.
- **Applying the rulesets.** `.github/rulesets/README.md` sets out the staged
  path and shows the host at stage 0, no ruleset applied. Stage 1 is a person
  running `apply.sh`; an agent never does.
- **A shared-conversation link in `main`'s history**, named in
  `views-declare-what-they-need.md`: recoverable from commit `0c1ac0b`, and it
  still answers. Removing it from the working tree did not remove it from
  history; revoking it where it was shared is the one act that closes this,
  and it is the owner's.
- **cathy's real-export demo** waits on the owner's download of the site's
  export, placed as `export.xml` beside a `cathy.toml` in a folder that
  belongs to the site and never in cathy's repository.
- **alfred #113**, a configuration change of 2023 by another contributor,
  is left as it is for now, with alfred's branches that exist on one disk
  alone and titanharvest's design branch.
- **The decisions in `hil-review-2026-10-31.md` §4**: alfred's and
  titanharvest's branches that exist on one disk alone; the worktrees only a
  person may remove.
- **codecartographer#170, the Lean reader** (2026-11-24), is ready against
  `main`, every check on the host green, and is merged by a person:
  codecartographer's `AGENTS.md` item 3 keeps that click for one. It reads
  `.lean` files at the declaration level, joins Lean to the construct
  vocabulary and a lexicon, and bundles `examples/lean-proofs`.
- **Whether a symbol's node id keeps its file's absolute key** in
  codecartographer (2026-11-24). A file node's id is its path from the root; a
  Rust or Lean symbol's id carries the file's key, which for a local
  repository is the absolute path on the machine that read it, so that path
  travels with every graph, bookmark and cache entry made there. Changing it
  moves every such id, which bookmarks and cached graphs name. The question is
  whether symbol ids are re-keyed from the root as file ids are.

- **One rule for counts on the dashboard** (2026-12-31). The header and the
  Pull requests tab state no count, by the person's choice for each. Home's
  family doors, To do's headings and rows, and Monitor's tiles state them.
  Whether no count is the page's rule or those two places' is the person's to
  say; §4's dashboard entry holds what follows from the answer.

## 4. Unfinished, and what done looks like

- **The design review of qm, phases 4 to 7.** Phases 0, 1 and 3 ran at
  `debf210`, read-only, scoped to a stranger's first hour; the review's pull request carries Part 1
  of `design-review-of-the-estate.md` with the leads as hypotheses and the
  skeptic verdicts, and the retrospective, and stays open for the owner to
  read. Done is the review's pull request merged, then the triage, the owner's decisions asked in
  the session, and the workstreams landed from `evolve/design-review-<date>`.
  (2026-10-31)
- **`project/apothecary`'s unsigned history.** #121's 33 commits are unsigned,
  dated 2026-09-18 to 2026-10-13. `project/apothecary` is one of eight project
  branches without `signature-check.yml`, so nothing on a pull request into it
  refuses them. Done is #121 rebuilt signed per decision 3, and #154 restacked
  on the rebuild.
- **Dependabot's updates, grouped** (decision 5). At the stamp Dependabot holds
  125 of the org's 312 open pull requests. Done is every repository's
  `dependabot.yml` carrying `groups:`, and no ungrouped Dependabot pull request
  open. `qmcp` carries `groups:` since qmcp#131 (2026-11-22), and its first
  grouped pull request, qmcp#133, takes sqlmodel to the version qmcp#136
  adapts qmcp to. Done is qmcp#133 brought level with `main` by Dependabot,
  green, and merged.
- **The signature gate reads an SSH signature as none.** `check_signatures`
  runs `git` with no allowed-signers file, so a commit the host verifies by an
  SSH key reads `N` and fails the gate; #198's and #202's did, and landed as
  their rebuilds #229 and #230. Done is the gate reading the host's
  verification, or an allowed-signers file it is given.
- **The status generator names private repositories without the companion.**
  `uv run qm docs generate` in a checkout without `ci/workspace-private.yaml`
  writes a private project's branch name into `status/harness.yaml`;
  `uv run qm private-names --source host --strict`
  catches it before a commit, and runs in no workflow, so only a local run
  does. Done is the generator refusing to write, or redacting from the host,
  when the companion is absent.
- **The merge guard fails closed on a host hiccup.** `qm merge` reads the
  base's workflows from the host before it will merge; one read failing reports
  the gates as unknown and refuses, which happened once on #188 and merged on
  the retry. Done is a bounded retry inside the read, with the refusal kept for
  a read that keeps failing.
- **No gate refuses a conflict marker.** A cherry-pick continued past an
  unresolved index conflict committed `<<<<<<<` lines on a local branch; a
  count before pushing caught it. Done is a check, run on the lines a change
  adds, that refuses a conflict marker.
- **codecartographer's `adr/TEMPLATE.md`** keeps five drafting-rule headings
  in capitals that the seed's template sets in plain case. Done is the copy
  re-made in a pull request into `project/codecartographer`.
- **alfred's detail page shows its pictures.** Its seven screenshots are on
  alfred's stack from alfred #126, `integrate/wave-6`, up, and not on its
  `main` (2026-10-29), so its page on the site shows each as waiting. Done is
  alfred's stack merged, then
  `uv run qm inventory --write` and `uv run qm cookbook docs/families --site
  --write` in a pull request here.
- **alfred adopts the record on a project's dated history.**
  `docs/projects/alfred/` holds alfred's round log through round 14, its
  measured counts and its two retrospectives, and its `git.yaml` is read from
  alfred's `main` at `7fff7ae`, which predates alfred's stack. The adopting
  record is open as #310 into `project/alfred`. Done is #310 merged; alfred's
  `CHANGELOG.md` and `docs/` without the rounds, the counts and the
  retrospectives; and, once alfred's stack has merged, `uv run qm timeline
  alfred --write` in a pull request here. (2026-11-01)
- **hearth and carlos carry the one-line import.** `hearth/CLAUDE.md` and
  `carlos/CLAUDE.md` hold the bare text `AGENTS.md` until each moves its pin.
  quaternionmedia/hearth#6 pins `project/hearth` at `72d8ad5` and
  quaternionmedia/carlos#23 pins `project/carlos` at `8e957a1`, each left for the
  owner's merge. carlos#23's `reuse` stays red, as carlos's `GOVERNANCE.md`
  records, since its licensing pass waits on the outbound licence class. Done is
  both merged. (2026-11-05)
- **The seed's leak and timeless workflows fire on a branch named `main` only.**
  carlos's default branch is `they`, so its re-copy leaves both out, and its
  `GOVERNANCE.md` says so. `check_leaks.py` run by hand at `carlos` `a5540e7` finds
  six home-path hits in `tests/test_walkthrough.py`. The `push` filter in the
  seed's `adr-lint.yml` and `reuse-lint.yml` names `main` the same way. Done is the
  seed's filters reaching a project's default branch under any name, and carlos
  carrying both, clean. (2026-11-05)
- **The local runner stops on the seed's lint workflow.**
  `run_workflows_locally.py` has no substitution for
  `github.event.repository.name`, which the seed's placeholder step uses, so a
  run in a project stops at `adr-lint.yml` and runs nothing after it. Done is the
  runner substituting it. Beside it, the voice step writes to `$RUNNER_TEMP`,
  which a local run leaves unset, so it fails on `/pr-body.md`. (2026-11-05)
- **hearth's lint is red on its `main`.** `uv run ruff check .` at `hearth`
  `c08b48b` reports an import order at `tests/test_coordinator.py:9`, and no
  workflow runs ruff. Done is the imports sorted in a hearth pull request.
  (2026-11-05)
- **The first page assumes `uv` is installed.** `AGENTS.md` names
  `uv run qm` for every one of the four facts and nowhere says where `uv`
  comes from or what a reader without it does. Done is one sentence on the
  page, before the four facts, naming the install and the no-`uv` route (the
  scripts in `ci/` and `project-seed/ci/` run under any Python with the
  dependencies `pyproject.toml` lists). (2026-11-01)
- **`qm estate`'s default search root from a worktree is the clone's
  `.claude` folder.** The default is the grandparent of the running checkout
  (`ci/estate.py`); for a worktree under `.claude/worktrees/` that is the
  clone's `.claude`, so every roster row reads MISSING there, and the refusal
  names the root it searched and `--search-root`. Done is a default that
  resolves from a worktree to the same root as from the clone, with a test
  that runs the command from a worktree. (2026-11-01)
- **The namespaces are declared by hand, in several places.**
  `docs/ref/namespaces.md` is canonical; `AGENTS.md` item 3, `README.md` and
  `.github/rulesets/E-naming.json` each restate it, and
  `project-seed/ci/check_pr_base.py` carries its own prefixes. A copy in
  `handbook/governance-rollout.md` had drifted before it became a pointer.
  Done is one declaration from which the table and the ruleset are generated
  and which the base check reads. The design is in
  `handbook/handoffs/exploration-namespace.md`'s "Decisions taken, 2026-08-15"
  on `evolve/exploration-branch-namespace` at `22d7319`.
- **Nothing checks that `AGENTS.md`'s verification discipline reaches a
  project.** `project-seed/ide/AGENTS.md` is a real file in adapted wording, so
  a rule added to the root page reaches forks only when someone copies it.
  Done is a check that fails when a discipline rule in the root page has no
  counterpart in the seed's. `ci/check_discipline_parity.py` on
  `evolve/exploration-branch-namespace` at `22d7319` is a draft of one.
- **`qm references` overstates what retiring a merged branch loses.** For a
  branch whose tip is on `main`, it says a reference left behind points at
  nothing; the cited commit and pull request survive, and only the name stops
  resolving. Done is the report saying so when the tip is an ancestor of the
  base. (2026-10-26)
- **A pushed branch ahead of its copy is not checked for a holder.** `qm
  estate`'s *ahead* and the census's *stranded* count unpushed commits against
  the branch's own remote copy only, so commits another remote branch holds
  read as on this disk alone. Done is the held reading, confirmed by the host,
  applied to those classes too, with a fixture case for each. (2026-10-26)
- **`qm estate` run from a worktree surveys a different estate.** Its default
  search root is two directories above the module, and the private companion
  is read beside the module; from a sibling worktree the first is a level too
  deep and the second is absent, and on 2026-10-26 it found 22 of the 39
  clones a run from the clone finds. Done is a run from a worktree finding the
  same clones as a run from the clone.
- **The private-name check fails on `main`.** At `fa376e0`, `uv run qm
  private-names --source host --strict` finds 25 occurrences, most of them in
  `docs/show/`, where a file path or a word in a public repository equals a
  private repository's name. Done is the check clean, by redaction in the
  show generator or by an allowance with a stated reason. (2026-10-26)

- **benchmark's workflow runs on pull requests.** `deploy.yml`'s `test` job
  runs on pushes to `main` alone, so no pull request into benchmark produces
  a check its protection could require. Done is a `pull_request` trigger for
  the `test` job, `deploy` kept to pushes to `main`, and the protection
  requiring `test` again. (2026-10-31)
- **loopwall by name.** The roster row carries the name; the pages and
  fixtures that name it by reference, `private-34-simultaneous-run.md`,
  `ci/family-demo.yaml`, two tests and the show documents under `docs/show/`,
  still read `private-34`. Done is every tracked file naming it, the show
  documents regenerated, and `git grep private-34` empty. (2026-10-31)
- **joe's voice extra and joe's adoption** follow the set's landing
  (decisions 12 and 13). Done is each as its own joe pull request, and
  `project/joe` level with `main`.
- **cathy's stack lands.** cathy#1 moves its governance pin to
  `project/cathy`'s tip and merges; #2 is retargeted onto `main` before the
  adopt branch is deleted, readied, merged; #3, then #4 brought level with
  `tests/test_convert.py` keeping both sides. Done is no open pull request in
  cathy and its suite passing on `main`. Beside it, the independent bypass
  pass on `tests/test_network_boundary.py` that cathy's `AGENTS.md` item 12
  asks for, with a narrower brief than the one a safety classifier stopped.
  (2026-10-31)
- **The governance generator's `undefined` block is static text**, and its
  entry on the `propagate/*` namespace is stale: `docs/ref/namespaces.md`
  declares that namespace. Done is the entry removed or computed from the
  namespaces page, and `fix/*` checked the same way. (2026-10-31)
- **The checklist is walked.** `joe-manual-validation.md` against joe's
  `main` now the set is in; a finding becomes a fix pull request. (2026-10-31)
- **joe's API moves to port 1059.** #59 (`feat/constant-port`) is open: the
  twelfth root of two, qm's allocation for joe (`docs/ref/ci/demos.md`).
  Whatever in joe still names 8000 as its address takes 1059 with it. Done is
  #59 merged and `git grep 8000` in joe naming only what is not joe's API.
  (2026-10-31)
- **The voice set's branches are deleted by a person.**
  `demo/voice-loop-2026-10-04` stands in `vox`, `joe` and `qm`, and
  `integrate/open-prs` in `joe`. `qmcp`'s demo branch was deleted on 2026-10-25. Before
  each deletion, `check_pr_base.py --base main --head <branch>` lists the
  commits no other branch holds. (2026-10-31)
- **joe's recorded choices wait for a design.** Below 1024 pixels with a take
  and its note showing, the transport's playback group runs under the window
  buttons; the specs hold the bar at 1024 and 1280 pixels only. `LABEL_W` is
  defined in three files and `capture.py` has no test, and one `LABEL_W`
  changes `src/index.js`'s imports. A take's audio route sends no
  `Cache-Control`, so a recording deleted by hand stays in a browser's cache.
  A panel told it is shown a frame after its window opens has no spec that
  fails without it. Done is each decided in a joe pull request or left as it
  is in `joe`'s docs. (2026-10-31)

- **A repository leaving the private set renumbers every later reference.**
  `ci/inventory.py`'s `assign_references` numbers the repositories that are
  private now, by creation order, so when loopwall went public the regenerated
  documents named the repository the roster carries as `private-36` as
  `private-35`, and `private-38` as `private-37`, while the roster rows, the
  handoffs and the show documents keep the old numbers; the roster test caught
  it on the loopwall pull request, which is a draft until this is done. The
  references were meant to be append-only, so that a document six months old
  keeps pointing where it did. Done is a committed ledger of assigned
  references, kept when a repository leaves the set, that the inventory and
  the status generators read before numbering anything new, with a test that
  removes a private repository and sees every other reference unmoved.
  (2026-10-31)
- **codecartographer#171, a dragged node's edges** (2026-11-24), is a draft
  stacked on codecartographer#170, every check on the host green. It escapes a
  node id before the id goes into a selector, so a node whose id holds a
  backslash or a quote takes its edges and label with it when dragged. Done is
  codecartographer#170 merged, this one retargeted onto `main` before the
  merged branch is deleted, marked ready, and merged by a person. Two sibling worktrees of
  codecartographer, `lean-reader` and `edges-follow`, hold the two branches;
  each goes when its pull request lands.
- **alfred#169, the shared family** (2026-12-08), is ready on `feat/labeller`
  at the top of one line: the pull requests stacked on `feat/who-spoke`,
  alfred#157 up, are each based on the one before, each branch carrying its
  base by a merge, and alfred#169 merges last in the stack's order, once
  alfred's `main` takes approved merges. It rebuilds alfred#168,
  closed, whose `feat/family-share` branch differs from it only in one commit's
  author and can be deleted once alfred#169 lands. Done is alfred#169 merged.
  What it leaves, each its own piece of work:
  - `./al share` writes no run-file, so `qm instances` reads the share's ports
    as undeclared. Done is the share declaring each member as
    `handbook/running-several-repositories.md` has a server declare itself.
  - alfred's login page offers Create an account and Forgot password on a
    server that takes no registrations and sends no mail. Done is the page
    offering only what the server does, which needs the server to say so.
  - looksatwords keeps its `data.json` in its clone, outside the share's
    directory, so no snapshot holds it. Done is looksatwords taking a state
    directory, as `qm family-demo`'s contract asks of a member.
- **alfred's fixes for its walk** (2026-12-13) stand on
  `fix/the-walks-findings`, cut from `feat/sharing-the-family` at `784eedb2`,
  in one clone, unpushed and with no pull request: a person keeps it local
  while it is tested (§6). It holds one commit per fix, which
  `git log feat/sharing-the-family..fix/the-walks-findings` lists, each
  answering a finding of [`alfred-user-walk.md`](alfred-user-walk.md) §6 or
  a decision of its §3. Read from the commits' diffs, not tested finding by
  finding: of the workstreams F to I it answers only
  `newcomer:failed-render-reason-truncated`,
  `keyboard:failed-render-shows-raw-exception-and-server-path`,
  `newcomer:no-rename-no-delete-project` and
  `newcomer:guide-says-four-stages`. Of A to E it leaves open
  `keyboard:save-indicator-says-saved-before-it-saves`,
  `keyboard:leaving-mid-upload-is-silent`, `newcomer:move-drop-lands-second`,
  `keyboard:invalid-duration-reverts-silently`,
  `keyboard:clips-invisible-to-assistive-technology`,
  `keyboard:focus-falls-to-body`, `keyboard:toasts-not-announced`,
  `captioner:named-by-sound-still-unknown`,
  `captioner:revealed-word-splits-paragraph`,
  `captioner:orphan-caption-no-merge`, `phone:transcript-hint-is-desktop`,
  `producer:labeller-run-shows-no-progress`,
  `producer:tall-draft-previews-wide`,
  `producer:transcribe-is-hidden-behind-go-to-edit` and
  `producer:opened-draft-does-not-say-which`, and answers two in part:
  `keyboard:unnamed-icon-buttons-and-identical-download-buttons`, whose
  render buttons and draft toggle keep their names, and
  `captioner:transcript-below-the-fold`, whose hint and save indicator no
  longer sit above the words. The Text lane's captions and words are not yet
  edited from the keyboard. Done is the branch
  split into one pull request per change, stacked on alfred#169 and each
  ready, once the person says it leaves that clone; a row of the walk's page
  comes off as its pull request lands.
- **The tidy of the core family** (2026-11-28, at `qm` `4a6bcff`, `qmcp`
  `a331984`, `dossier` `414be1c`, `codecartographer` `0eb0b72` and
  `looksatwords` `01da481`). `uv run qm tidy` reads, per family, what each
  default branch holds to prune, and `handbook/consolidation-runbook.md`
  Step 1 names it. `qmcp`'s and `qm`'s unused names are removed on each
  `main`; what `qm tidy` still counts for `qm` is one fixture, `corpus`,
  that `ci/tests/test_governance_status.py` takes by name. What is open:
  - dossier#64 removes dossier's unused names, is ready with every host
    check green, and is merged by a person, as dossier's `AGENTS.md` item 3
    has it. Done is it merged.
  - looksatwords' removal stands on the pushed branch
    `chore/unused-names-are-removed` at `ab99e53` with no pull request,
    because looksatwords' check takes one open pull request for each
    contributor and looksatwords#25 holds it. Done is looksatwords#25
    merged, then the branch opened as a pull request and merged.
  - codecartographer#179 removes codecartographer's unused names, is ready
    with every host check green, and is merged by a person. It keeps
    `import os` in `python_language_parser.py`, which `main` does not use
    and the stack from codecartographer#159 up does. Done is it merged.
  - dossier#65 and codecartographer#178 each add a `.github/dependabot.yml`
    that groups updates as `qmcp`'s does, ready with every host check green
    and merged by a person. Neither repository carries the file on its
    `main`, and its automation pull requests are the host's security
    updates; the file also starts weekly version updates, which neither
    receives now. Done is each merged, a grouped pull request seen to open,
    and each ungrouped one closed after its replacement.
  - Nine of codecartographer's remote branches have a tip its `main` holds
    and are checked out in a worktree on one disk. Done is each worktree
    removed and its branch deleted, by a person: the repository's ruleset
    forbids deleting a branch, and the person's account bypasses it.
  - codecartographer keeps a head branch after its merge
    (`delete_branch_on_merge` is off), so merged branches gather there.
  - rad and vox are not read for a tidy beyond `qm tidy`'s row.
  - `qmcp selfcheck` reports `tag-claims` red at `5e61ec5` and at
    `a331984` alike; the cause is not established.

- **The dashboard's usability** (2026-12-31, reported at `qm` `d4f13e1`), in
  the order it is taken. Each is its own pull request, and those that edit
  the same file are stacked (`handbook/async-contract.md` §1).
  - *Under way in another session.* A panel new to the page opens itself on
    an arrangement kept before it existed. Progress, Decided and Show read as
    closed in the Panels menu on such an arrangement, and the page says
    nowhere that they exist. Done is the reference dock meeting §4 of
    `records/DRAFT-a-persons-window-is-one-dock.md` on this, with a test that
    fails without it.
  - One rule for counts across the page, once the person has given it (§3).
    Done is Home, To do and Monitor following the rule, and a test that holds
    it where a test already holds the Pull requests tab.
  - *Under way in another session.* A browser test that opens every panel
    (`handbook/test-posture.md` §3, practice 9). No test in the tooling suite
    opens a browser, and each panel was walked by hand at the commit that
    added it. Done is the test in the suite, seen to fail on a panel that
    draws nothing.
  - Progress says that it is reading, and offers one scale across spans. Its
    first reading after a start takes most of a minute with nothing on the
    page, and each span is drawn to its own tallest bar, so a week and a year
    look equally busy. Done is both on the page.
  - The panels are grouped by what a person came to do. The tab strip holds
    more panels than it shows, with the rest behind an arrow. Done is the
    grouping in the Panels menu and the strip, its names approved one text at
    a time (`handbook/style-guide.md`, *Text a person approves*).
  - The header's height on a narrow screen: at a phone's width it wraps to
    several lines. Done is the header in a stated share of that screen.
  - Show's page names run together while the show is down, with nothing
    between them. Done is each name told apart on the page. Beside it, not
    tried: Show's Start runs the checkouts the dashboard finds, which may be
    a member's base clone where a family's work sits in worktrees.

### Carried from retired pages

Re-derived on 2026-10-24 unless marked *carried*; a carried item was not
re-checked and is re-derived before anyone acts on it.

- **`one-pr-check.yml` in every project.** On four projects' default
  branches; absent on alfred, apothecary, datum, dossier, factorio-sysops
  and rad, and not read for the private projects. qmetronome's default
  branch carries the seed's file besides (2026-11-21). Done is the
  workflow on every project's default branch, which follows the propagations
  in §2 and a copy in each project. alfred's copy is the seed's file
  verbatim, and passes on its stack as it stands on 2026-10-29: every stacked
  pull request is a draft, and alfred #117, the bottom one, is ready on
  `main`. alfred's `main` has no governance submodule yet, and its stack
  pins `e76827d`, where neither script the workflow runs exists;
  `project/alfred` carries both since its propagation of 2026-10-31, voice
  step exempting automation accounts included. The copy
  goes onto alfred's stack with a pin bump, and reaches its `main` when the
  stack lands.
- **Unsubstituted placeholders.** Five project branches' `adr/README.md`
  still reads `project/<name>`: apothecary, factorio-sysops,
  `private-32`, `private-33` and `private-34`. qmetronome's is substituted (2026-11-21).
  `project-seed/ci/check_placeholders.py` refuses it at each branch's next
  propagation, so the propagation substitutes it, as alfred's did on
  2026-10-29. Done is that check clean on every project branch.
- **`handbook/async-contract.md` names an adapter's command** (`/cowork`), where
  a governance page names no tool. Done is the page stating the rule and
  pointing at `adapters/` for any mechanism.
- **rad.** Its numpad record (`adr/DRAFT-the-menu-addresses-nine-cells.md` in
  rad) is `Proposed`. Its records live in its own tree (`RECORDS_DIR: adr`)
  while `project/rad`'s `adr/` holds the template, and whether they move is
  undecided. Its conformance vectors carry no modality tag, so a keyboard-only
  host can run them only by curating a subset; that is a proposal to rad, not a
  local subset. The menu's cells (placement order, the empty centre,
  reachability by direction, the chord window) are not in the vectors.
- **A project record relaxes a QM record.** qmetronome's glyph-matrix draft on
  `project/qmetronome` still calls itself "a real, accepted departure" from
  the QM record it relaxes. Done is the draft tightened, or the departure
  taken to the org as an amendment.
- **No gate measures how far a project's pin lags `main`.** On 2026-10-25,
  until the propagation merged into `project/qmcp` as `777a275`, `qmcp`'s pin
  was two commits behind that branch and the branch 343 behind `main`. Most
  of the drift a `qmcp` session read at its open was that lag. `status/governance.yaml` carries
  `behind_corpus`, and nothing gates on it. Done is a check that goes red past
  a stated lag, seen to fail.
- **A host-sourced check meets an unpushed commit.** Run locally,
  `signature-check.yml` reports a signed commit the host has not seen as
  unverifiable, where `check_signatures.py --source git` reports it good.
  Done is the runner saying which source answered. (2026-10-25)
- **The local runner says nothing of an uncommitted tree.** It runs in the
  checkout, and on 2026-10-25 a run over edits not yet committed measured the
  commit before them; the same run after the commit measured the edits. The
  inference is that the steps reading what a change adds read `git diff`
  against the base, which sees commits only, while the steps reading files
  see the tree. Done is the runner refusing, or naming the dirty paths, when
  the tree has uncommitted changes, seen to fire. (2026-10-26)
- **`qm branches` read landed work as held by this clone alone.** On
  2026-10-25 it listed `adr/qmcp-control-plane`,
  `fix/qmcp-seed-refresh-2026-10-25` and `propagate/qmcp-2026-10-25` so, and
  `git merge-base --is-ancestor` then found each tip in `project/qmcp`. Which
  path through `project-seed/ci/branch_census.py` produced it was not traced:
  its patch comparison reads the default branch alone, which fits, and its
  holder search reads every remote branch, which should have found
  `project/qmcp`. Done is the case reproduced in a test and the census
  reading it as held. (2026-10-26)
- **Only qmcp says which server it is.** `qm instances` identifies a server
  whose health answer names its pid and port; on 2026-10-29 qmcp's did, and
  codecartographer's checkout served no health route, and looksatwords'
  health named no pid. Every other server reads as `answering`, attributed by
  its run-file alone. Done is each serving repository's health route naming
  its pid and port, as `qmcp/instance.py` does, and `qm instances` reading it
  as `identified`. (2026-10-29)
- **No server says which commit it serves.** `qmcp`'s health answer names its
  pid, its port, its database and when it started, and names no commit, so a
  harness started before a merge reads as healthy while it serves none of
  what the merge added. Done is the health answer naming the commit of the
  checkout it runs from, and `qm dashboard` printing it beside the state.
  (2026-11-27)
- **The family demo declares nothing.** `qm family-demo` keeps its members in
  a manifest, so while it runs every member reads as a listener nobody
  declared in its range, and a member this machine registers reads as
  `missing`. Done is the demo writing a run-file for each member it starts,
  with the run's name as its session. (2026-10-29)
- **qmcp's open pull requests** (2026-11-27). qmcp#129 and qmcp#130, which is
  stacked on it and ready, alfred's excerpt and drafts flows, land in the cross-repository order #345
  records. qmcp#125, `qmcp tour`, is a draft until the tour's records land in
  the corpus (#331, #332).
- **The web window's Phase 2** (2026-11-24). codecartographer#172, the
  read-only Harness panel and the run-state marks on the canvas, is open with
  every local gate green and waits on a person's merge, as that repository's
  `AGENTS.md` item 3 has it. Done is it merged, and then
  [`the-web-window.md`](the-web-window.md) §2 moved into its §0. The harness
  gives a subject its address whenever the corpus's roster names it, since
  qmcp#143; a subject the roster does not name is drawn with no address, and
  its state is listed as naming no box.
- **codecartographer's unfetched corpus** (2026-11-26). codecartographer#173
  has a corpus checkout that holds nothing say it was not fetched and name
  the command that fetches it, where it blamed the pin. It is open with every
  local gate green and waits on a person's merge, as #172 does. Done is it
  merged.
- **The web window's interactions view** (2026-11-27). codecartographer#174,
  stacked on #172, is a draft with every host check green:
  `/harness/interactions` and an Interactions panel that list the harness's
  instructions, questions, answers and tool runs by the way in and the name
  each row carries, for the one harness the window reads. It is a draft
  because the check `codecartographer` pins refuses a ready pull request
  stacked on another; the corpus's current check takes one. Done is #172
  merged, #174 retargeted onto `main`, marked ready and merged by a person.
- **The web window's interactions graph** (2026-11-27). codecartographer#175,
  stacked on #174, is a draft with every host check green: `/harness/gjgf`
  and a *draw as a graph* control that put the harness's instructions,
  questions, answers and tool runs on the canvas as nodes and edges, a
  protocol turn reading as client, instruction, consent question and whoever
  answered. It names no machine and no checked person. Under the layouts it
  can ask for, the picture cannot be read; #176 gives it one of its own.
- **The interactions graph, in reading order** (2026-11-27).
  codecartographer#176, stacked on #175, is a draft with every host check
  green: the graph is laid out left to right as who, instruction, question,
  answerer, with every name drawn and no setting to change, and unnamed rows
  that belong to no turn drawn as counted nodes. Seen in a browser on a
  seeded harness, both protocol turns read as straight rows; the lines to
  sources and projects still cross names. On a harness of many rows it is a
  column taller than it is wide, with the lines to projects crossing the
  rows and their names; #177 draws such a harness as rows.
- **The interactions graph, as rows** (2026-11-27). codecartographer#177,
  stacked on #176, is a draft: the button draws the reading alone, with the
  way an instruction came in written in its name and its project, session
  and chat on its hover, rows set close and wrapped into blocks side by
  side; a checkbox draws every node as #176 does. Seen in a browser, a
  harness of a few dozen rows is on one canvas with every name drawn. Not
  seen: a canvas smaller than 1440 by 900, and a harness of hundreds of rows.
  Done is #172, #174, #175, #176 and #177 merged in order by a person, each
  retargeted onto `main` before the branch beneath it is deleted.
- **An instruction from the web window** (2026-11-28). codecartographer#180,
  stacked on #177, is a draft: a form in the Harness panel sends what a
  person typed to the harness, which records it with `page` as its way in
  and runs nothing. The window relays only for a request from the machine it
  runs on to that machine, with no forwarding header and no page origin on
  another host. Acting on an instruction and answering its consent stay in a
  terminal. No record on `project/codecartographer` states that the window
  writes an instruction to the harness;
  `adr/DRAFT-the-web-window-carries-a-persons-answer.md` presumes it. Not
  seen: the window served to another device, and a proxy in front of it.
  Done is #180 merged after #177 by a person, and a record drafted for the
  write, or a decision that the answer record covers it.
- **The add menu, by whose data** (2026-11-28). codecartographer#181,
  stacked on #180, is a draft: the `+` menu lists panels under Canvas, Code,
  Harness and Organisation, each with a sentence for what it answers, and
  Estate, Show, Overview and Capabilities are told apart by source. No panel
  is renamed. Done is #181 merged after #180 by a person.
- **The Designer panel's gallery, designed** (2026-11-28).
  codecartographer#182, stacked on #181, is a draft that adds
  `docs/roadmap/the-designer-gallery.md`: every shape the harness's plane
  declares, what each needs, and which could run, read and drawn, with
  nothing authored or run. Nothing is built. Open in the page: whether the
  harness's account of what could run takes a hand other than its own, and
  whether saved designs are listed before authoring exists. Done is #182
  merged by a person, the panel built, and the page deleted.
- **The Designer panel's gallery, built** (2026-11-28).
  codecartographer#183, stacked on #182, is a draft: a Designer panel under
  the Harness heading lists every shape the harness's plane declares beside
  the harness's account of whether it could run, and draws shapes against
  the needs they state, dashed where a need is unmet. It reads and sends
  nothing, the plane is a row of the window's seam table, and it deletes the
  design page. Both questions the page left open stay open: the panel has no
  control for another hand and lists no saved design. Not seen outside the
  tests' stand-in: a harness that reports a shape able to run, and one that
  serves the plane without the second document. Done is #183 merged after
  #182 by a person.
- **A design composed and saved from the web window** (2026-11-28).
  codecartographer#184, stacked on #183, is a draft: a Compose panel builds
  its form from the harness's schema for a kind, relays one design to the
  harness, and shows the harness's row and verdict, or its refusal beside
  each field. Each reference ticked is drawn as a line before anything is
  saved, and the harness panels link to one another. A save is relayed only
  for a request from the machine the window runs on, as an instruction is.
  Nothing changes, deletes or runs a design, no component is saved, and
  nothing is composed on the canvas: the plan's authored verbs wait on a
  record naming `rad`. No record on `project/codecartographer` states that
  the window writes a design to the harness; this is its second write after
  the instruction above. The harness refuses a design with no description,
  with a message about its type. Not seen outside the tests' stand-in: a
  saved component, a reference to something the harness does not hold, and
  the window served to another machine. Done is #184 merged after #183 by a
  person, and a record drafted for the window's writes, or a decision that
  the answer record covers them.
- **The harness's graphs drawn live in the web window** (2026-11-28). Three
  drafts, stacked on #184 in this order. codecartographer#185: while the
  Interactions graph is on the canvas and its panel is open, it is drawn
  again when the rows the harness lists change, so an instruction typed in
  the Harness panel, the question it raises and its answer arrive as they
  are read. codecartographer#186: a splitter beside a stack of many tabs is
  bounded by the widest tab, where the layout library adds every tab's least
  width up and a drag then moves the splitter away from the pointer; one
  window more in the menu makes a dock test fail without it.
  codecartographer#187: a Threads panel lists the conversations the
  harness's archive holds, draws one by its turns, and draws it again when
  a reading holds other turns. The window polls; the harness serves no
  event stream. Not seen outside the tests' stand-in: the Interactions graph
  following a running harness, and a conversation growing in the archive,
  which holds what was exported and indexed and grows on an import. A
  conversation's topics are not drawn; the prose reader holds them. Done is
  the three merged in that order after #184 by a person.
- **The web window as the harness's main front end in a browser**
  (2026-11-28). codecartographer is where the harness is read and worked in
  a browser, and each change to the window is measured against that. What
  the harness serves and the window does not yet show or do, read from the
  route list of the harness running on that day: answering a question
  held for a person, which waits on who is answering; acting on an
  instruction; listing and running a tool; changing a saved design and
  saving a component; importing or indexing the archive, a conversation's
  deltas and the conversations that diverged; the voice routes; and the
  metrics. The window's writes to the harness have no record, as the entry
  on a design composed here says. codecartographer#188, a draft stacked on
  #187, draws this in the window: a Coverage panel reads the harness's own
  document of its routes, sets each beside a table of the routes the
  window's backend reads or writes, and draws a route the window does not
  use as a row that stops at the route. The list above is then read from
  that graph against the harness running, and not from this page. The
  table says that a route is used, not how much of its answer a panel
  shows, and what the harness does that no route serves is not on the
  graph: an event stream in place of the window's polling is one.
  codecartographer#189, a draft stacked on #188, draws the same for each
  other surface: the routes of the harness the terminal front end, the
  prose reader and the speech engine's page call, each set beside what the
  window uses, a route a surface calls and the window does not drawn as a
  row that stops. The parts bench and the editor call none of the harness's
  routes and stand apart on that graph. What each surface calls is a table
  in the window's backend, read from that repository's sources at a commit
  it names and held against none of them; a surface saying what it calls
  would replace its part of the table. What a surface shows that is not
  the harness's, the prose reader's topics among it, is not on the graph.
  Done is each of these shown or done in the window, or named here as not
  the window's, with a record for what it writes; each route another
  surface calls used by the window or named here as that surface's alone;
  and #188 and #189 merged in that order after #187 by a person.
  codecartographer#190, a draft stacked on #189, takes the first of those
  routes: the Threads panel lists what the harness says a conversation
  settled, its deltas and how they compose, read from the route the
  terminal front end and the prose reader call. The deltas are not drawn on
  the canvas. Done for it is #190 merged after #189 by a person; the routes
  left are the ones `/harness/surfaces` then lists.
  codecartographer#191, a draft stacked on #190, takes the next: the Harness
  panel lists the tools the harness offers and what each takes, and runs
  none. Done for it is #191 merged after #190 by a person. Every route then
  left is a write or a voice route: answering a held question, running a
  tool, importing and indexing the archive again, and the speech engine's
  four. Whether the window takes one of those writes before the record for
  what it writes exists is not settled.
  codecartographer#192, a draft stacked on #191, gives the window a tour,
  the mechanism apothecary's: journeys under the group of people who take
  each, a stage bringing its windows forward and drawing what it needs,
  stepped in one box. Done for it is #192 merged after #191 by a person.
  codecartographer#193, a draft stacked on #192, takes the first write: a
  question the harness holds for a person is answered from the Harness
  panel, one press a question, under a name typed and never filled in.
  The record for what the window writes does not exist; which of the two
  merges first is a person's. Done for it is #193 merged after #192 by a
  person.
  [`the-single-pane.md`](the-single-pane.md) orders what is left: the
  writes, the tour's next slices, and the window mirroring the status page
  dossier builds first.
- **A test that times a live harness** (2026-11-28).
  `ci/tests/test_trio_demo.py::test_the_deployed_front_ends_agree` asks the
  servers running on the machine. With a thread archive, the harness takes
  about three seconds to answer what the archive says of one project, and
  the web window gives it six; inside the whole suite the window then
  reports the harness unreachable and the test fails, while alone it passes.
  Done is the test not depending on how busy the machine is.
- **Two faults met on the way** (2026-11-28). dossier's overview counts a
  project record made for one pull request as a repository never synced;
  done is the count reading repositories alone. codecartographer's
  `demo-graph.spec.ts` fails when `MONGODB_URI` is set and no database
  listens, on the console errors the mounted database routes then make;
  done is the test passing either way, or the suite unsetting the variable.
- **dossier's sync, by change** (2026-11-28). dossier#66 is ready and green:
  `sync-org` and `sync-user` skip a repository whose listing shows no push
  and no settings change since its sync, and `sync-org --repo NAME` syncs
  named repositories. Measured against the host, a repository fetched costs
  about forty calls and one skipped costs none beyond the listing. The whole
  organization was synced from the branch on 2026-11-28: every repository
  the listing showed changed was fetched and none failed. dossier's overview
  counts some projects as never synced after that run; which they are was
  not read. Not done: what one repository's sync costs, and seeing an issue
  opened with no push. Done is #66 merged by a person.
- **A surface from a named checkout** (2026-11-28). `uv run qm dashboard
  --start NAME --from NAME=PATH` runs a surface from a worktree, and the
  report names it. A web front end started that way reads dossier's overview
  only when `DOSSIER_OVERVIEW_SEAM` names the file `dossier overview --json`
  wrote; nothing in the dashboard writes that file or sets that variable.
  Done is the dashboard writing the seam and pointing the web front end at
  it, or a decision that a person does.
- **The shop assistant** (2026-11-26).
  [`plans/the-shop-assistant.md`](../../plans/the-shop-assistant.md) is the
  plan: a local model that answers for the workshop through tools `qmcp`
  serves. The read tools are on `qmcp`'s `main`. Nothing joins a model to
  them as a command, and the plan's comparison of three models ran from a
  script kept in no repository. Next is `apothecary` starting on Windows,
  which its `main` does not under Python 3.13, then the assistant as a `qmcp`
  command with the plan's question set as its test. Done is the plan's first
  job: a typed question about the workshop answered from a command a reader
  can run.
- **Every model named carries an open license** (2026-12-29). Peter's ruling:
  license governance applies to models. The open-license record §1 says so of
  a model a machine pulls as of one that ships, and
  `docs/journeys/use-a-model-with-an-application.md` lists which may be used.
  looksatwords#26 makes `looksatwords`' default one that may. `qmcp`'s `main`
  offers `llama3:70b` and `llama3:8b`, and its council flow's help names
  `llama3.2`; the branch that removes them is stacked on qmcp#172. Nothing checks a model's license by machine. Done
  is no repository on the roster naming a restricted model as a default, a
  choice or an instruction, and a check that fails when one does.
- **Two lightweight tags**, `alfred@v0.2.0` and `datum@v0.0.1`, assert what
  `records/DRAFT-version-tags-are-claims.md` §6 says a lightweight tag cannot.
  Done is each replaced by an annotated tag or removed, by a person.
- **The governance document's `undefined:` block is partly stale.** Its
  `adopted` entry is answered by the phase-ladder record, and its
  `propagate/*` half by the namespaces page; `fix/*` stays outside the
  namespaces. Done is `UNDEFINED` in `ci/governance_status.py` saying so.
- **`qm estate --trial-merge`** does not exist. Done is the survey trial-merging
  each one-copy branch and reporting conflicts per file.
- **`check_signatures` on a commit the host has not seen** says "could not be
  checked", the words it uses for a keyring gap. Done is "not on the host".
- **Two views of one dataset.** dossier's and qmcp's dashboards showing the same
  rows by address: dossier runs the shared address vectors in its suite (its
  autolinker still slugs); pre-grammar dossier rows are migrated, or declared
  re-synced; qmcp's delta payload, which emits addresses through
  `qmcp/addresses.py`, moves its `SCHEMA` to 2; then each dashboard renders the
  other's rows.
- **The governance loop's Phases 2–4** are unbuilt: dossier's storage, API and
  Loop tab, and qmcp's coverage tools and human-in-the-loop gate. Their design
  is in `perspectives/2026-08-13-the-mechanical-governance-loop.md`.
- *Carried.* **dossier reaches every language model through qmcp** (decided
  2026-08-23), and nothing is built: dossier reads qmcp only through its schema
  seam. A conversation started from dossier needs a writable thread source in
  qmcp, and every send passes the budget gate in `qmcp/spend.py`.
- *Carried.* **The qmcp–dossier pair reconciles rather than connects**: a
  payload crosses as a file a person names. Done is one side reading the
  other's state with no filename on a command line, every figure keeping its
  age.
- *Carried.* **qmcp cannot cut a tag** while its suite skips tests on missing
  optional dependencies. Done is `check_tag_claims.py --test-output` accepting a
  captured run.
- *Carried.* **The public demo corpus**: the warm-up on demand, and the
  narrowing to public non-fork repositories at fetch rather than after.
- *Carried.* **dossier's `tests/ui` fixtures**: two duplicate `test_session`
  in the parent `conftest`, and three different fixtures sharing a name.
- *Carried.* **Two README structures**: the corpus README's routing table needs
  vocabulary a newcomer lacks, and dossier's opens with badges, screenshots and
  a quickstart before any prose. Each is a judgement about what matters most.
- *Carried.* **qmcp's work planned as dossier deltas**, one per work item:
  topology runtime execution, a CI pipeline, the human-in-the-loop API, an
  async runner, authentication, webhooks, storage backends, Kubernetes
  manifests, and the cookbook and runner.
- **Branches across the estate**: each repository's leftover one-copy
  branches landed or retired, and merged branches pruned, until `uv run qm
  estate` reports none. On 2026-10-26 `uv run qm estate --offline` reports
  one-copy work in codecartographer (one branch, one commit) and `private-38`
  (one branch, 60 commits), each checked out by a session at work that day.
  alfred's seven feature branches are *held*, every commit on a pushed
  branch, so deleting them loses only the names. `qmcp`'s were pruned on
  2026-10-25 at the person's word. On 2026-11-22 its remote also holds
  `fix/flows-extra-names-what-it-needs`, a branch with no pull request whose
  one change merged as qmcp#132 under another commit; deleting it loses only
  the name.
- *Carried.* **A guard for dossier's threaded UI workers**: a test that fails
  when a worker that can reach the network is missing from
  `tests/ui/conftest.py`'s stub list.
- *Carried.* **A check that every `project/<name>` branch has a roster entry**,
  treating an unmatched private branch as unknown where the companion is
  absent.
- **`status/rollout.yaml`'s private rows read unverifiable until it is
  regenerated where the companion is.** The document is written from the
  host, and a clone without `ci/workspace-private.yaml` cannot name a private
  repository, so each of their file steps carries that reason in place of a
  verdict. Done is `uv run qm rollout --write status/rollout.yaml --source
  host` run where the companion is, landed by a pull request of its own.
  (2026-11-03)

## 5. Not verified

- alfred's `fix/the-walks-findings` on alfred's own CI, which has never run
  it. Its unit and database suites, and the browser specs its fixes touch,
  ran on one development stack started from its clone, red only where the
  base's runs there are red; the whole browser suite was not run at its tip.
  (2026-12-13)
- `qmcp`'s Agent Host Protocol client role against a host somebody else
  wrote. It has run against a stand-in host and against `qmcp`'s own host
  role, and both were read from the same type definitions. The protocol's
  repository publishes clients and no host. (2026-11-27)
- `qmcp`'s host role against the protocol's JSON schemas in a test.
  `tests/test_agents_host_published_client.py` in `qmcp` holds the host to
  the protocol's published TypeScript client, whose reducers must hold the
  state the host's snapshots do; the workflow installs Node and the package
  and fails the tests where either is missing. The package carries no
  schemas, and the host's messages were held to them once, by hand. A
  session's `inputNeeded` list and the root's notifications of sessions are
  not sent. (2026-11-27)
- The web window's interactions view against a harness that holds a
  person's rows, or one a second machine reaches. codecartographer#174 was
  seen in a browser against a harness started for the purpose and seeded
  through its own routes. (2026-11-27)
- A turn over the protocol on a harness started by `qm dashboard`. The turns
  that ran, one approved from the client and one held, ran on a server
  started for the purpose with a database of its own. Asked on 2026-11-27,
  the harness on 3141 answered at `/v1/ahp` and listed the workshop tools;
  no turn was started on it.
- That the queue's refusal of a relayed answer reaches a client where `qmcp`
  runs as a server. The tests raise the refusal through a test client, whose
  error is another class than the one the server's own client raises;
  `ServerActs.answer` reads either by its response, and no run has shown the
  second. (2026-11-27)
- The example on `qmcp`'s `docs/integrations/agent-host-protocol.md` against
  a running server, since a turn asks for one run. A test holds what it
  prints. (2026-11-27)
- The figures in `plans/the-shop-assistant.md`, *Measured*: one run per
  model, by a script no repository holds. (2026-11-26)
- A device other than a share's host reaching the share over its private
  network: the share's own address was reached from the host, at a phone's
  width, and no other device had joined. The two tests that establish it,
  and who runs each step, are [`share-connection-test.md`](share-connection-test.md).
  (2026-11-25)
- That a propagation clears `slot` on the eight branches in §2: established on
  `project/codecartographer` only.
- Tier 3 of the voice demonstration, a person at the microphone.
- `qmcp`'s provider SDKs as locked at `82b2d58` (anthropic 2.3.0, google-genai
  2.33.0, logfire 5.3.0) against their services. `-m live_anthropic` and the
  `--live` cookbook checks were not run. The offline suite, the local-model
  tests and the preflight passed.
- The figures in `perspectives/2026-10-25-what-whisper-heard.md` on a
  person's voice: they come from synthesized speech only.
- A holder the host has deleted or moved, as `qm estate` and the branch census
  read it online: exercised against a local bare remote only. Against the
  host, only holders whose tip equals the tracking ref have been read.
- That `joe`'s transcript lane was tested by hand before it merged on
  2026-10-26 (`joe` `c7dccf4`): its pull request carries no comment or review
  saying so. The session that asked for its merge records Peter's test, by
  step 4 of `joe`'s `docs/paths/voice-loop.md` §4.
- Tiers 2 and 3 of the voice demonstration, the local model and a microphone,
  were not run on any `main` during the landing. No test drives joe's
  microphone, a live recording, `GET /api/results/latest` or
  `POST /api/voice/transcribe`.
- That `docs-audit.yml`'s second step, *the pages match the corpus*, is green
  on `main`: every local run on 2026-10-31 skipped it, because the families
  step before it failed first (§4).
- That qmetronome's unit suite is stable (2026-11-21, at `39c1beb`).
  `MetronomeEngineTest` drives the engine on real threads against the wall
  clock, and the body of the pull request merged as `a591c00` measures it red
  on the host intermittently. `MidiActionSenderTest` collects what its fake
  destination receives in a plain list while its sender delivers on a
  background dispatcher; it has not been seen to fail.
- That codecartographer's Lean reader agrees with Lean (2026-11-24, at
  codecartographer#170's `726634f`). It was written and tested with no Lean
  toolchain installed: its tests hold it to sources written for them, not to
  what Lean reports of the same sources, and it has not read Mathlib. Done is
  its declarations and `uses` edges for one real library compared with what
  Lean itself lists.
- That `examples/lean-proofs` in codecartographer#170 compiles. Done is `lake
  build` in that directory exiting zero, with the one `sorry` its README names
  as the only warning of its kind.
- That `ci/tests/test_trio_demo.py::test_the_deployed_front_ends_agree` is
  stable where its servers run (2026-11-24, at `63c92f8`). It asks the
  harness on 3141 and the codecartographer and dossier front ends that
  happen to be running. In full local runs of the tooling suite it failed in
  three of four, codecartographer's front end answering without a rendering,
  and it passed alone each time, at the base commit as well. Once
  `test_dashboard.py`'s started-server test failed beside it. Nothing
  established which server was slow or why.

## 6. Standing constraints

- *Keep everything local* is in force for one branch only: alfred's
  `fix/the-walks-findings` (§4) stays in its clone, without a pull request,
  until a person says otherwise. Its unpushed commits are deliberate.
- Besides it, `uv run qm estate` finds commits no remote holds on alfred's
  `round/sculpting-together`, a merge of the open line made for testing; on
  joe's `docs/manual-validation-checklist` (2026-10-31) and
  `docs/what-the-words-are-for` (2026-11-19); on benchmark's
  `fix/ci-empty-regions-dir`; and on holophonor's
  `probe/shared-workflows-on-node-24`. Whose each is, and whether it is to be
  pushed, is not established. (2026-12-13)
- The standard window lands in an order. The pull request from `qm`'s
  `evolve/a-splash-page-for-the-demos` carries the record, the reference and
  the dashboard that manages every repository, and lands first: the other two
  windows name `qm`'s `ci/palette.py`, and `docs/ref/windows.md` calls both
  *Written, not merged* until they are. codecartographer#201 is stacked on
  codecartographer#200, and alfred#188 on alfred#187. qmcp#172 is on another
  subject and waits on none of them. (2026-12-29)
- alfred#188 carries two repairs to alfred's browser suite that the stack
  beneath it wants too: the shared cut fixtures state the counts `cutRanges`
  returns, and the transcript's drags have room on a phone. Until it lands,
  each pull request of that stack from alfred#180 up fails those tests.
- The governance pin moves in alfred#189, beneath alfred#188, and in
  looksatwords#27, beneath looksatwords#26, which clears `slot` on all four.
  #433 merges before looksatwords#27, with a merge commit, because
  looksatwords pins its head. The rest of alfred's stack keeps the old pin,
  and a red `slot`, until it carries alfred#189's change. (2026-12-29)
- codecartographer's `copilot/frontend-integration-golden-layout` (2026-06-29)
  is on no remote, and its pull request, codecartographer#70, was closed
  unmerged. Whether it is kept is not established. (2026-12-29)
- On 2026-12-28 `uv run qm estate` also finds commits no remote holds on
  `feat/family-hearth` in carlos, ShowStopper and joe, on leo's
  `feat/family-stream`, on ShowRunner's `restack/family-on-layers` and on `qm`'s
  `stack/performing-family`; the family's handoff there is the live one.
- `main` is never pushed directly; everything arrives by a pull request.
- Project branches take changes in and never out: records reach them on a pull
  request based on `project/<name>`, and `main` reaches them as a
  `propagate/<name>-<date>` merge, never rebased.
- `qm` and `joe` delete a head branch on merge (`delete_branch_on_merge`), so
  `qm merge` reports a branch it could not delete after the host has already
  deleted it; read the stacked pull request's base, not the message. It refuses
  a pull request whose `slot` run is pending, which a body edit starts.
- The host's own retarget, when a merged branch is deleted, starts no
  `pull_request` workflow: #217, #220 and #139 ran nothing at theirs. A body
  edit fires `edited`. `qm merge` refuses a pull request whose `main`-only
  gates never ran, and a push to its branch starts them.
- A `qmcp` pull request that pins `vendor/vox` at a `vox` branch head gets
  one commit moving it to that branch's merge commit
  (`git update-index --cacheinfo 160000,<merge>,vendor/vox`); merging `main`
  then conflicts on the pin, and the merge commit is the resolution. A pull
  request merged by hand is run locally as well: `qmcp` with
  `governance/qm/project-seed/ci/run_workflows_locally.py --event pull_request
  --base-ref origin/main` from Git Bash, `joe` with `uv run pytest tests/`,
  `npx playwright test` and `npm run build`. In a `joe` worktree a page spec
  runs on a free port with `reuseExistingServer: false`, as
  `handbook/running-several-repositories.md` asks.
- `uv run qm docs check` runs as the `docs-check` gate on every pull request
  into `main` and every push to it, and so in the preflight; run it before a
  pull request is ready, since a stale index document is a red.
- A propagation pull request goes red on `namespace` once `main` moves past
  the commit it merged: the guard compares every file the merge brings with
  `main`'s tip. Merging `main` into the `propagate/*` branch again clears it;
  alfred's propagation took it so on 2026-10-29.
