# Handbook — Generated Documents, and How a Dashboard Is Built Here

**Routing.** The convention every generated status document and every view of
one follows. It binds QM's own tooling, not any project's design. Promoting a
clause follows `handbook/public-by-default.md`'s path.

**Audience.** Anyone adding a dashboard, and — more often — the next agent
opening a repository and wondering whether these numbers can be believed.

---

## Read this first, if you are an agent

**Ask a function first; commit an output only when nothing else will do.** A
document whose every fact is already in this tree is built when it is asked for:

```sh
uv run qm docs states              # what state every page is in
uv run qm docs loose-ends          # what is started and not finished
```

Neither has a committed copy. A copy could only repeat the tree or disagree
with it, every branch that changes a page would rewrite it, and any two such
branches would conflict on a file nobody wrote. The *Generated documents* run on
each commit prints both on its summary page, for a reader with no checkout.

**An output is committed for one of three reasons, and says which:**

1. **It holds what a host said at a moment**, which this tree cannot rebuild:
   the documents under `status/` below.
2. **Something reads the file at a fixed path** and cannot call the function:
   `families.json`, the site's pages, a page GitHub shows.
3. **Its diff is the thing a person reviews**, as with a snapshot a record
   requires.

A new generated document starts uncommitted. One that is committed for the
second reason stops being committed when its reader can call the function.

**The status documents hold what a host said.** Read them instead of asking the
host again, and check the age before you quote anything.

**One command regenerates every committed one**, and it is the one to run
before a pull request so drift arrives as an uncommitted diff rather than as
staleness nobody sees:

```sh
uv run qm docs generate            # every committed one
uv run qm docs generate --offline  # skip the three that read other repositories
uv run qm docs check               # CI-safe: has anything drifted?
```

`docs check` is also the `docs-check` gate: it runs on every pull request into
`main` and on every push to it, with no path filter, so a committed document
that has drifted from the tree is a red on the pull request and not a surprise
found later. `uv run qm gates` lists what it cannot see.

The per-document commands below still work and are what CI and a fork invoke —
a workflow that shelled out to `uv run` would need a venv built before any gate
could report, and a fork runs the seed scripts in place without installing
anything. One definition, two entry points; see `pyproject.toml`'s header.

| Document | Holds | Quotable for | Refresh |
|---|---|---|---|
| `status/governance.yaml` | where every project stands: branches, records, adoption artifacts | 168h | `uv run qm docs generate` |
| `status/harness.yaml` | pull request slots, phases claimed, governance evidence, **threads in flight** | 24h | `uv run qm docs generate` |
| `status/gates.yaml` | every automated check, what it refuses, **what it cannot see**, and whether anything blocks a merge | 168h | `uv run qm docs generate` |
| `status/rollout.yaml` | a phased push-through, family by family: for every member of every phase, what a person **claimed** beside what the host **shows**, and the states where they disagree | 168h | `uv run qm rollout --write status/rollout.yaml --source host` |
| `status/inventory.yaml` | every repository the org has, against the roster and this disk, with each one's **activity on three axes** — attention claimed, recency measured, risk machine-scoped and in the gitignored companion | 168h | `uv run qm inventory --write` |

`status/harness.yaml` and `status/governance.yaml` each carry their own refresh
command, staleness budget and `do_not` list in a `reading:` block **inside the
file**, so you do not need this page to read either correctly. `/cowork` prints
both with their current age.

The loose ends **measure nothing**. They are a join over the harness and gate
documents and the document states, so building them reaches no network and they
can hold no fact their sources do not. They also carry the one thing the others
do not: a **claim** layer, read from
`registers/loose-end-claims.yaml` and never written back — because a person's
decision written into a regenerated document survives until the next `qm docs
generate`, which is no time at all.

Its conformance vectors are `project-seed/loose-end-vectors.json`, run by
`python ci/loose_ends.py --vectors`. A consumer that renders an unclaimed item
the same as a dismissed one fails the first case, which is the one the file
exists for.

To read the harness document as prose rather than JSON:

```
uv run qm harness
```

`/status` runs both commands and reports what needs a person.

### Which repository do I run a view in?

Three answers, and confusing them is the most common way to conclude the
dashboard is broken. All of these are run **from the corpus root**, in this
repository:

```
uv run qm harness                                                 # agent view
python ci/harness_dashboard.py status/harness.yaml --out status.html
python ci/governance_render.py status/governance.yaml --out status.html
```

In **`quaternionmedia/dossier`** — one command does refresh, load and launch:
`dossier governance dashboard --corpus-dir <this corpus> --refresh`. With
`--refresh` it runs the two commands above in this checkout, so the "refreshing
is a human or agent action" rule still holds — a person asked for it, and the
diff it leaves in this repository is theirs to review. Its refresh path is
deliberately outside its renderer, so the no-commands-in-a-view rule holds
there too.
Its `docs/governance.md` carries the prep. **Both documents are on `main`**, and
on every `project/*` branch that has taken a propagation since; a reader pinned
to a branch that is behind still needs pointing at a corpus checkout, and a
propagation fixes it.

In **every other project** — nothing. The documents describe all of them and
are generated and stored only here. Looking for a dashboard in `alfred` or
`apothecary` finds nothing because there is nothing to find, not because
something is misconfigured.

The budgets differ because the things differ. Pull request slots turn over in
hours, so a figure from yesterday
describes an organisation that no longer exists. Adoption artifacts move when
somebody merges a propagation, which is weekly at best.

**A stale document is not a useless one.** It says true things about the commit
it names, and it names it. Read it for shape at any age; re-derive any figure
you are about to act on.

## The shape every dashboard here takes

Three artifacts, and the separation is the whole design:

1. **A document.** Generated and `schema`-versioned, and committed only for a
   reason given above. Its generator talks to git, the host and the filesystem,
   and is the only thing that does.
2. **A human view.** HTML, rendered from the document and nothing else.
3. **An agent view.** Markdown, rendered from the same document and nothing
   else.

`ci/harness_status.py` → `ci/harness_dashboard.py --format html|md` is the
worked example; `ci/governance_status.py` → `ci/governance_render.py` is the
second. `ci/disk_status.py` → `ci/disk_dashboard.py` is the third, and
it carries a fourth artifact the other two do not — see below.

**A renderer may not run a command.** A view that can shell out is a second
place a governance rule gets defined, and two definitions drift. If a fact is
not in the document, the fix is a change to the generator. Both renderers here
are tested for it — the assertion is that the word `subprocess` does not appear
in their source.

**A view may not write to its document.** A renderer that edits its own input
creates a second source of truth for one fact.

## The rules a document follows

**`unknown` is a value, and it is not a synonym for fine.** Any fact the
generator could not establish is written `{"unknown": "<reason>"}` — never
omitted, never defaulted. A repository whose pull requests could not be read
must not render like a repository with none: one is an absence of evidence and
the other reads as compliance. Both documents use the same spelling, so one
parser shape reads both.

**Every view carries three states, not two.** `ok`, `warn`, `unknown`. A view
with only the first two must render a thing it could not measure as one of
them, and it always picks the reassuring one.

**State is carried in form as well as colour**, so a row needing attention
survives being printed, read in monochrome, or parsed.

**The generation time is shown at the top, not in a footer.** A dashboard that
looks live and is three days old is worse than one that admits its age, because
the first stops people checking.

**A state is not a percentage.** The thread stages — `local`, `pushed`,
`draft`, `ready` — are observable states of a branch. Nothing estimates
completion, because the corpus has no definition of done a tool could read, and
a number that looks like progress is the most confidently wrong thing a
dashboard can print. A view that showed 60% would be believed.

**`main` is readiness; a `v` tag is governance.** These are different claims
and the documents keep them apart. Merging to a default branch asserts the work
is ready to build on and nothing more. A `v` tag asserts what the version-tags
record's §2 requires: a human reviewed it, a human manually tested it against
its real runtime, and its automated validation passed and is deterministic.

So `status/harness.yaml` carries a `release` layer per repository, and the gap
between the two is the fact worth reading — commits carried on the default
branch that no tag has asserted. Three states that must not be collapsed:

| State | Means |
|---|---|
| `unreleased` | no `v` tag has ever existed; nothing has ever been asserted |
| `current` | a tag exists and the default branch carries nothing beyond it |
| `ahead` | N commits of readiness are waiting on governance |

`unreleased` and `current` both have nothing outstanding and mean opposite
things, which is why one is never rendered as the other. And a **lightweight
tag is reported as a finding, not as a release**: §6 requires annotated tags
because a lightweight one carries no annotation, so it can name neither the
reviewer nor the manual test. It is a claim with nothing behind it.

**A claim and its evidence are separate, and neither derives from the other.**
The phase in `ci/workspace.yaml` is what a human stated; the governance column
is what has landed on a default branch. A view shows both and shows the gap.
Nothing rewrites a claim to match its evidence, and nothing infers a claim from
artifacts — see the phase-ladder record for why that second one is the tempting
mistake.

**Machine-scoped facts are labelled and never committed.** `harness_status.py`
can collect a `local` layer — branch names, uncommitted counts, unpushed work —
which is true for whoever ran it and nobody else. The committed copy omits it,
and the tool **refuses** to write it to a path inside the repository rather
than trusting anyone to remember.

## The document that is never committed, and the policy that is

`status/disk.yaml` is the exception this page needs, because it breaks the rule
above and is right to.

The other two documents are mostly organisation facts with a machine-scoped
`local` layer bolted on, so each has a `--no-local` flag and a committed copy.
The disk document has no such half. Free space on a volume, the size of
somebody's Docker disk, a path under a home directory — **every fact in it is
one machine at one moment**, and there is nothing left once you remove that. So
`ci/disk_status.py` refuses to write anywhere inside the corpus. Not by default,
and not unless a flag is passed: always. There is no `--no-local`, because there
is no document without it.

What is committed instead is **`ci/disk-policy.yaml`** — the fourth artifact,
and the one worth reviewing. It names every place the tooling may free space and
what it costs to get each one back, and it is identical on every machine. The
generator measures exactly what it lists and the reclaimer deletes exactly what
it lists, so adding a target is an edit to a reviewed YAML file and never a code
change.

**Safety is the cost of recovery, not a guess at risk.** Three tiers:
`refetched` (the owning tool downloads it again, unprompted), `rebuilt` (a
command a human runs), `destructive` (nothing comes back). An entry with no tier
is a policy error and both tools refuse the file rather than assuming one. The
tiers are a **ratchet**: `--allow rebuilt` permits refetched too, so there is no
invocation that empties the recycle bin while sparing a download cache, which
is the shape a cleanup script otherwise grows into.

**A third tool acts, and it is the smallest.** `ci/disk_reclaim.py` is a dry run
unless `--apply` is passed, and no policy key, environment variable or config
file changes that. It deliberately **does not read the status document**: that
document has a six-hour staleness budget and deletion has none, so it resolves
the same policy against the filesystem now. The two tools agree because they
share a policy, never because one trusts the other's output.

```
python ci/disk_status.py --check                        # exit 2 critical, 1 low
python ci/disk_status.py --write ~/disk-status.json --search-root ~/repos
python ci/disk_dashboard.py ~/disk-status.json --format md
python ci/disk_reclaim.py                               # dry run, always
python ci/disk_reclaim.py --allow rebuilt --apply
```

**One run per branch per workflow.** Every workflow here declares
`concurrency` keyed on workflow and ref, so a second push supersedes the first
rather than both running to completion. Cancellation is scoped to pull requests
with `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`: on the
default branch and on a `project/**` branch **the run is the record** of what
that commit reported, and cancelling it to start a newer one destroys the only
evidence the earlier commit was ever checked.

What this buys is billed minutes, not run count -- a cancelled run still appears
in the list, it just stops early. Reducing the *count* is a matter of triggers,
and the push triggers here are already scoped to `main` and `project/**`, with
`submodule-check.yml` deliberately broad because a stale pointer can be
introduced on any branch.

**Documents are not regenerated in CI.** Both read other repositories, so an
unrelated pull request elsewhere would make the committed copy "stale" with no
commit here to explain it, and every pull request would go red for a reason its
author cannot fix. What CI checks is that the committed document parses,
matches its schema, and renders. Refreshing is a human or agent action.

## The failure this convention is written against

A governance dashboard does not report the wrong answer. It draws a reassuring
picture of one, and the picture stops people checking. Each rule above answers
one way it does so: an absent document rendered as an empty page, an unknown
rendered as a blank cell, a stale document rendered as a current one, and a
repository with drift rendered identically to one without.

So: **every signal needs a fixture in which it reports bad**, and after writing
that fixture, break the renderer in the way it names and confirm the test
fails. A test that matches a phrase a *different section of the same page* also
produces passes against a renderer with the check removed entirely, and only
breaking the renderer shows it.
