# AGENTS.md — Quaternion Media Constitution

## The first rule: the logic lives in the product

**Whatever a working session works out (the steps, the choices, the numbers)
goes into the program's own code, deterministically: the same input gives the
same output.** A person then runs the next case by hand, through the program's
own interface, with no assistant, script or command line.

- **Work that takes the session again to repeat it is not finished.** Whoever
  did it says which part still does.
- **The test is one more case.** Before work is called done, someone takes one
  more case, which the work was not prepared on, through the interface by
  hand, start to finish. The pull request's verification section names those
  steps.
- It covers work whose next instance a person will want. A pinned trained
  model inside a product is allowed, and a one-off repository chore is not
  covered.
- **Where another standing rule or habit pulls the other way, this one wins.**

Charter `the-logic-lives-in-the-product`, record
`records/DRAFT-the-logic-lives-in-the-product.md`.

## What this repository is

This repository **is** the QM constitution: the org-level decision corpus
every QM project adopts by reference. If you are an AI coding agent opening
this repo with no other briefing, read this file fully before your first
commit or edit — it is short on purpose.

## Before you do anything

**Establish four facts about this session before you write anything**, by
asking the repository rather than inheriting a previous session's belief.
Each says what it needs.

- **A. The commit you are working against**, and the branch. Every number in a
  page here is true at some commit, and not necessarily at yours. `git log -1`
  and `git status` answer it, and need nothing but the clone.
- **B. Which pull requests you already hold open, and how they stack.** Small,
  atomic pull requests; a dependent one is stacked on its parent.
  One active stack at a time is the habit to aim for, never a limit.
  `uv run qm stacks --repo <owner/name>` lists them. It asks the host, so it
  needs a signed-in `gh`; without one it says `gh auth login` and stops, and
  with no account the answer is none.
- **C. What else is in flight in this clone** — a dirty tree you did not dirty,
  a sibling branch, an unpushed commit. Other sessions are very likely running
  right now, in other repositories, for the same reviewer.
  `uv run qm estate` reports it across every rostered repository. It reads
  sibling clones laid out as `ci/workspace.yaml` names them, two directories
  above this clone unless `--search-root` says where; with no clone there it
  says so and exits non-zero, and `git status` and `git branch -vv` answer for
  this clone alone. `handbook/async-contract.md` is the short set of rules for
  working alongside the other sessions.
- **D. Which gates exist**, and what each one cannot see.
  `uv run qm gates` lists them with what each one misses, from the registry in
  this clone and nothing else; `uv run --extra preflight qm preflight` runs
  their real steps, and needs that extra, with a signed-in `gh` and an
  `origin` for the steps that read the host.

**`uv run qm --help` is the whole surface**, and its first group is exactly
the commands this page names. It dispatches to the scripts in `ci/` and
`project-seed/ci/` and decides nothing itself, so a command's output is that
script's output and its exit status is that script's status. Three commands
run pytest, which the `dev` extra installs: `uv run --extra dev qm test`, and
the same for `posture` and `mutate`; without the extra each says so and stops.
**In a project repository the CLI does not exist**: a fork runs the seed
scripts in place, out of `governance/qm/project-seed/ci/`, and installs
nothing. `project-seed/ide/AGENTS.md` is written that way.

Those are the invariants. **How** you gather them is yours to choose: read the
repository, run the CLI or the scripts directly (`uv run qm brief` writes the
four into one opening brief), or use an adapter if one exists for your
tooling. `adapters/` holds any that do, each named for the product it targets
and none of them required — this corpus states what must be true and does not
name a vendor to get there. See `handbook/async-contract.md` §1 for the
reasoning, and the seams doctrine in `records/` for why a governance document
that mandated a particular product would be violating its own charter.

**Read the committed status documents before re-deriving what they hold.**
`status/governance.yaml` and `status/harness.yaml` sit at the root, and each
carries its own refresh command, staleness budget and `do_not` list in a
`reading:` block inside the file. `handbook/generated-documents.md` indexes
both, and `uv run qm harness` renders the second as prose. Check the age
before quoting a figure — a stale number delivered
with a date looks checked. `uv run qm docs check` says whether any generated
document has drifted from the repository it describes.

**Read the standing queue at open, and leave it true at close.**
`handbook/handoffs/qm-queue.md` holds what is open, blocked and unfinished
across sessions; `uv run qm queue` lists what the host says merged or closed
since its stamp, and needs a signed-in `gh` to ask. Its first section says
how a session keeps it.

1. Read `PRINCIPLES.md` (the charter) in full and the opening points of `README.md`. For depth, see `docs/ref/namespaces.md`, `docs/ref/precedence.md`, and `docs/ref/ratification.md` on the docs site.
2. This corpus governs its own drafting. Records live in `records/` as
   `DRAFT-*.md` until a human ratifies them (flips Status, assigns a QM
   number, updates the index) — you draft, you never ratify.
3. **Everything you produce arrives as a pull request, and the pull request is
   an audit record rather than a request for anyone's attention.** Work on a
   branch — `evolve/<slug>` for org-level work and, cut from `project/<name>`,
   for one project's records; `perspective/<date>-<slug>` for a perspective;
   `math/<slug>`, cut from `workspace/<slug>` and opened against it, for an
   exploration — open a PR, and **merge it yourself once every gate is
   green.** Your output is a `main` that is clean and working, entered through
   a pull request so the gates ran and the diff stays readable. That route is
   a maintainer's. An outsider with a project's records to change opens an
   issue or a pull request in that project's repository, and a maintainer
   pushes its `project/<name>` branch here on their behalf. An outside
   tester's pull request here is merged by its assignee, a maintainer.

   **Never push `main` directly**, however small or obviously correct the change
   looks. That is the one act that destroys the audit record.

   **`main` is not a claim, so merging into it is not a release.**
   `records/DRAFT-version-tags-are-claims.md` §4: `main`, a pull request, a
   branch and a local build are all drafts — they may be perfectly good and they
   assert nothing. **There are exactly two human gates**, and the pull request is
   neither: *ratification* for what this corpus says, and the *version tag* for
   what a project ships. Keeping `main` clean is what makes cutting a tag cheap,
   and `uv run qm tags` audits every tag in the org against the tag record.

   The traps that recur:

   - **Never request a review**; assign the person who asked for the work.
     Reviewers are named at the tag. `handbook/async-contract.md` §2.
   - **The pull request body speaks as the contributor, to the world.** It is
     posted under a human's account; it addresses nobody. What a session has
     to say to the person who asked — who merges, what is deferred, a question
     — is said in the session, never written into the body. `check_pr_voice.py`
     refuses the second person. `handbook/async-contract.md` §3, and clause 5
     of `records/DRAFT-human-only-contributorship.md`.
   - **Draft means incomplete, and nothing else.** A stacked PR whose work is
     finished is marked ready like any other. A draft is not a holding pen for
     finished work: nobody is waiting at the far end of that queue, so a green
     PR left in draft is a change that never reached its base.
   - **Closing a pull request is a git operation.** Pushing a PR's head onto its
     base *merges* it — GitHub records the merge, and a later `gh pr close` is a
     silent no-op. **Close the PR first, then push**, or retarget it. The order
     is the whole safeguard.
   - **A pull request states decisions, not questions.** Settle your own
     uncertainties before opening it; ask in the session and wait.
     `handbook/async-contract.md` §3. A record's `Pends on` row is different —
     that names something *the organisation* has not settled.
   - **Never open a pull request from `project/<name>` into `main`.** That branch
     takes changes in, never out; merging it would move one project's `adr/` into
     the org namespace, where a local decision reads as binding every project.
     Records go in on a PR *based on* `project/<name>`; `main` reaches it as a
     `propagate/<name>-<date>` PR, merged and never rebased, because a downstream
     submodule pins the tip. `project-seed/ci/check_pr_base.py` refuses the wrong
     direction and `docs/ref/namespaces.md` is the canonical branch naming.
   - **One change per PR; parallel when independent, stacked when dependent.**
     Two changes that could land alone are two PRs, each ready against its
     base. A PR that needs another's work is cut from that branch, targets it
     as its base, is ready when finished, and merges after the one beneath it.
     When that one merges, retarget the next PR onto the target *before*
     deleting the merged branch — deleting it first closes every PR based on
     it; `uv run qm merge` keeps that order. Never close a PR in favour of one
     that contains it. `handbook/async-contract.md` §1.

4. **Check what your branch actually carries, before opening the PR.**
   `uv run qm branch --base <base> --head <branch>` reports the merge-base,
   the commit and file counts, the authors, and any
   commits that also live on another branch. A branch cut from the wrong parent
   passes every other check — its tests are green and its lint is clean,
   because those measure the branch and not where it came from. Paste the
   output into the description.
5. **Run the CI locally before you call a pull request ready.**
   `uv run --extra preflight qm preflight` executes the workflows' actual
   steps. Reading a workflow and running the commands you think it
   contains is not the same thing, and the difference is where false "CI is
   green" claims come from. Report what you ran and
   what it said, including which steps the runner cannot reproduce. A local
   failure may be a defect or an environment difference — say which you
   established, rather than reporting the exit code.
6. **Human-only contributorship applies to every commit you make here**
   (see `records/DRAFT-human-only-contributorship.md`): do not add
   yourself, your model name, or any co-author trailer naming an unmonitored
   address (e.g. a vendor `noreply@` address) to any commit. If your default
   tooling normally appends a `Co-Authored-By:` trailer, suppress it for
   this repo. Tool involvement is disclosed as a `Tools:` note where the
   artifact calls for one (see `perspectives/README.md`'s Attribution row),
   never as a byline.
7. **A record here is drafted from the root `TEMPLATE.md`**, whose header
   comment carries the drafting rules, and gets its row in the index at the
   end of `README.md`. The drafting-session contract in
   `project-seed/adr/README.md` — plan first, squash continuously, never
   number, say what pends — holds here as it does in the project that page
   addresses.
8. **Put explanation in one place**, per `handbook/style-guide.md`: inline
   comments carry clarifying facts about the code, `README.md` is a shallow
   onramp to the docs site, `docs/` is reference, and **every why goes to a
   retrospective in `perspectives/`**. A record's Context and Alternatives are
   the one exception, and they answer *why this decision* rather than *why it
   went that way*.
9. Banned in any pre-ratification `records/DRAFT-*.md` document:
   "previously", "originally", "earlier draft", "re-review", "renumber",
   "retroactive", "supersedes the ... (stance|finding)", "corrected".
   Drafts are rewritten in place, not narrated.
10. **Check a signal before reading it, and establish a fact before asserting
    it** — `records/DRAFT-decision-record-discipline.md` §7. Every assertion
    that something is broken or behaves a certain way carries the command and
    its output. Before reporting what a result means, name one other thing
    that would produce the same output: a tool version, a flag's semantics,
    stale local state, the working directory, a substring matching prose. An
    unexpected *uniform* result is a tooling fault until shown otherwise.
11. **A claim about what facts *mean* names what else could produce them** —
    the same record's §8, and a different failure: every fact true, the
    sentence wrong. Name the ordinary cause before the interesting one, state
    direction and date, and give a correction the same scrutiny as the claim
    it replaces. An overclaim is caught by a reader who knows the provenance;
    a deflation reads as rigour, closes the topic, and can delete something
    real. Recurrence by one practitioner is evidence, not its absence.
12. **The scaffolding you measure with is part of the measurement** — the same
    record's §9. Where item 10 is the tool answering a different question, this
    is the tool being fine and the setup not: nothing errors, and the result
    describes your own scaffolding. Its shapes: a diff against files a redirect
    never wrote; a working tree read after a merge that exited non-zero; copies
    written through a text API that converts every line ending; a mutation test
    whose baseline is already red, so it proves nothing either way; and a
    verdict recomputed from raw fields when the document carries its own.
    **Prefer the artefact you did not create.** Read a document's own answer
    rather than rebuilding one, and assert the intermediate — non-empty, exit
    zero, baseline green — because each of those shapes is one assertion from
    being caught.
13. **A guard is not finished until someone has tried to route around it** — the
    same record's §10. Breaking it and watching it go red proves it fires on the
    case you thought of; it cannot find the case you did not. The holes are of
    this kind: a guard keyed on the default branch, which an intermediate base
    walks past; a guard matching a branch *name*, which identical content
    renamed passes; a guard run in CI in a mode that fails every legitimate
    case. Ask for a pass whose brief is to satisfy the check while doing the
    thing it forbids. A guard with a hole is worse than none — a green check
    standing where a reader believes something is enforced.

    **This item, item 10 and item 12 are one rule**, and charter `a-check-is-evidence-after-it-fails` states
    it once — record `records/DRAFT-a-check-is-evidence-only-after-it-has-failed.md`.
    A check is evidence only after it has been seen to fail. The tool
    answering a different question, the setup describing itself, and the
    guard with a hole are three faces of one fact: reading a check tells you
    what its author meant rather than what it checks. Break it, watch it go
    red, restore it, and write the mutation down beside the guard. A skip is
    not a pass and an empty assertion is not a pass; both report green.

14. **Durable text carries as few integers as it can** — record
    `records/DRAFT-few-integers-in-durable-text.md`. A number in prose is a
    claim with an expiry date, and the prose does not carry the date. Records,
    handbook pages, this file, docstrings and pull request bodies are all read
    long after they are written: prefer the relation to the count ("every
    synced repository", not a total), and where a figure is the point, name the
    command and the commit that produced it. Never restate a figure a generated
    document already holds — `status/governance.yaml` and `status/harness.yaml`
    carry their own, and a copy is a second number nothing updates. A
    verification section is the one place a bare count belongs, because its
    subject is one run at one commit. This is about text, not code: an
    assertion that goes stale fails, which is the property prose lacks.

15. **Show it by running it** — charter `show-it-by-running-it`, record
    `records/DRAFT-one-executable-walkthrough.md`. A worked example lives in
    `walkthrough/`, executed by the ordinary test command, and nothing describes
    a behaviour in a second place beside the code. What prose cannot hold is
    emitted by the test that asserts the behaviour, and **recorded rather than
    compared**. Regeneration rides the command run before a pull request,
    because an artifact that needs a remembered command goes stale.

16. **This page is read first, so it restates decisions it does not own** —
    record `records/DRAFT-the-read-document-governs.md`. Precedence says which
    document wins; readership says which document is read, and a decision that
    wins on precedence and loses on readership does not govern. So where a
    passage here summarizes a record, it names that record's path, and the
    record names this page back in its `Restated in` row.
    **When those two disagree, the record is what the organisation decided**
    and the summary is repaired — never the other way round. A summary and its
    record can disagree at the same commit while each looks right alone, and a
    reader of this page then holds a model of the organisation the record
    contradicts. `python ci/check_restatements.py` verifies the declarations pair up. It
    cannot tell that a summary and its record disagree, and it cannot find a
    restatement nobody declared — the declaration is yours to make.

17. **The workstation, the agent and the conversation are not the
    organisation** — record `records/DRAFT-what-is-not-the-organisation.md`,
    with `handbook/what-is-not-the-organisation.md` as the thing to do. A
    committed file states what is true of the organisation: not where a clone
    sits on one disk, which editor held it, what the tool driving a session
    did with its shell, or what anybody said. A decision enters as a decision,
    never as reported speech; a commit message describes the change and not
    the conversation behind it. `uv run qm leaks` refuses the mechanical part
    — a home path, a personal folder, a scratch path, a shared link — and runs
    as the `leak-check.yml` gate; the rest is yours to read for before you
    push.

18. **Durable text states what is true now, for a reader who was not there**
    — record `records/DRAFT-durable-text-states-what-is-true.md`, with
    `handbook/style-guide.md` as the procedure. A docstring, a page or a record
    says what the thing is, what it does, what it cannot do and what to do with
    it, in the present tense. It does not tell how it came to be: what it
    replaced, what was found, when, or by whom — the commit, the pull request
    and `perspectives/` hold that. No phrase set in capitals, no "the one that
    matters", no check described by what it caught. `uv run qm timeless`
    refuses the mechanical part on the lines a change adds and runs as the
    `timeless-check.yml` gate; `--all --summary` measures what the sweep has
    left. A sweep sorts every passage it touches: a short fact stays inline,
    an explanation moves to `docs/`, a narrative to a dated retrospective in
    `perspectives/`.

19. **Work is delivered into a repository, never to a hosted page** — record
    `records/DRAFT-work-is-delivered-into-a-repository.md`. A report, a demo, a
    preview or a handoff is a committed file, and reaches a reviewer as a pull
    request or as a page the reviewer builds and serves locally. Nothing goes to
    a page an assistant's host keeps outside the org's repositories, such as a
    chat product's shareable artifact or canvas: it is not versioned with the
    code, cannot be reviewed as a diff, and goes stale unseen.

20. **A shared allowance is drawn on politely** — record
    `records/DRAFT-a-shared-allowance-is-drawn-on-politely.md`. Before many calls to one
    service, read what remains of its allowance and state the count; past a tenth, ask
    first. Sample for an estimate, keep each response as it arrives, send a few at a
    time, and stop at the first refusal that names a limit, saying when it resets.

## If you're forking this corpus into a new project

See `docs/usage/first-project.md` and `handbook/forking-a-project.md` — do not improvise a lighter
version of `adr/`, `ci/`, or this file's own seed copy in
`project-seed/ide/`.

## One-time setup on a fresh clone (Windows)

`CLAUDE.md` is a regular file holding the one line `@AGENTS.md`: an import
the tool that reads it expands into this page, on every platform, with no
setup. This repo's own `.vscode/settings.json`/`extensions.json`, and the
other pointers `.github/workflows/symlink-integrity.yml` lists, are real
symlinks to their canonical copies, not copies — POSIX checkouts resolve
them with no setup. On Windows, enable Developer Mode (Settings → For
developers) and run `git config core.symlinks true` once per clone, then
`git checkout -- .` if the files were already checked out before that; the
checkout then resolves them as a POSIX one does. Without that setting, each
checks out as a one-line file holding the relative path to its target. A
person can follow it, but a tool that reads only that file gets the path,
and the `.vscode` files carry none of their configuration.
`records/DRAFT-ide-integrated-governance-discovery.md` is the decision
behind these files.
