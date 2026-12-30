# Rosters and registries

The roster, the inventory and the registries are the files where a person
states a claim and a tool reads it. A tool reads a claim; it never infers one.

## The roster

`ci/workspace.yaml` lists the repositories the [corpus](../../ref/glossary.md#corpus){ .glossary-term } works with, and
`ci/roster.py` loads it for every other tool. A private repository is rostered
as `ref: private-NN` with no `name`, so a public file never carries its name;
the loader guarantees `name`, filling in the real name from the uncommitted
companion where it exists and the reference itself where it does not. A
committed artifact writes the `ref`, the redacted form, never the name.

## The inventory

`uv run qm inventory` lists every repository the org has against what the
corpus knows, because a roster that omits a repository makes it invisible to
planning in a way that looks like a decision. It writes three files, split by
what may leave the machine:

| File | Holds | Committed |
|---|---|---|
| `status/inventory.yaml` | Public repositories by name, counts, and references standing in for the rest | Yes |
| `ci/private-references.yaml` | The ledger: each assigned reference against its repository's creation date, no name | Yes |
| inventory-private.json | Reference to private repository name | Never |
| inventory-local.json | What is cloned on this disk, and where | Never |

The split is the control, not a redaction: a public file that never receives
private names cannot leak them however broken the code is. Nor does it say
which repositories are cloned, a fact of one machine. Private repositories
are counted and referenced, never dropped. A reference is
looked up in the ledger by the repository's creation date. A repository that
leaves the private set keeps its entry, so no later reference moves; one the
ledger does not hold takes the next number after the highest, in creation order,
and `uv run qm inventory --write` appends it. `private-03` therefore means the
same repository in every document that cites it. `uv run qm inventory --resolve
private-03` reads the mapping back on a machine that has it.

**Recency** comes from the default branch's last commit date, not `updatedAt`
(which moves on a description edit and lags a push) or `pushedAt` (which moves
on a push to any ref, so a dormant repository reads as active). An archived
repository is `archived` whatever its dates. **Risk** comes from a clone:
commits on no remote (`--all --not --remotes`, asserted only after the clone's
remote-tracking refs exist), broken down by the ref that holds them, with tags
walked so the breakdown agrees with its own total. An unreadable repository is
not a clean one. **What a human said** about a repository is `unstated` until
somebody says it, never `dormant` by default.

Where the roster's claim and the measurement disagree, both are reported and
neither is corrected (`records/DRAFT-a-disagreement-is-a-delta.md`). It cannot
see a repository the credential cannot read, a clone outside its search roots,
or another machine; those are unknown, never absent.

## Tools and credits

`ci/credits-registry.yaml` lists the tools the work stands on: the operating
systems, editors, agent harnesses, build tools, hosts and programs, each with
its licence, whether it is open source, and how it is known. A person writes
it. Its `links:` say what passes between two systems. Each end is a rostered
repository, a tool in the list, or a name under `outside:` for what is neither.
`uv run qm credits --write` writes both tables in the
[systems map](../../catalogue/systems-map.md) from it, and `--check` refuses an
incomplete entry, a link with an end nobody lists, or a table that differs. The
[splash page](demos.md#the-splash-page) draws the links.

`uv run qm credits` reads the clones beside this repository, or in a folder
named with `--org-folder`, and prints two lists: the evidence for each listed
tool, and the packages, workflow actions, container images, credits and
settings folders that no entry covers. It never adds an entry. A name left out
on purpose goes under `passed_over` with its reason, so the scan stops
repeating it.

It cannot find a tool that leaves no file behind, tell that an installed
dependency is used, or check that a licence is stated correctly. It reads
public repositories only, and it names any that has no clone.

## Families

`uv run qm families` reports which repositories the org has claimed are one
working system. The set of families is read from §3 of
`records/DRAFT-a-family-is-bordered-by-what-it-drives.md`, bounded to that
section's table, so a family renamed there is a claim that stops resolving and
a table elsewhere in the [record](../../ref/glossary.md#record){ .glossary-term } declares nothing. A family is stated by a person
in `ci/workspace.yaml`, as one name or a list: a repository that drives two
things is in both families. The table's `within` column nests one family inside
another, and a member of the inner family is a member of the outer one. A
repository with no family is `unstated`, reported and never refused. `--check`
refuses a claim naming a family the record does not declare, naming a family
twice, or naming a family beside one it sits within, and a `within` that names
no declared family or circles back on itself.

`families.json` is the [seam](../../ref/glossary.md#seam){ .glossary-term }: `dossier` and `codecartographer` read the families
as JSON at a stable path rather than importing this corpus
(`records/DRAFT-seams-on-standard-protocols.md`). Each family carries
`within`, its `subfamilies`, its own `members` and its `all_members`, which adds
everyone in the families within it. `unstated` is a member of its shape, so a
consumer never has to infer `none`. `--check` also refuses a stale
`families.json`, which is how the registries workflow keeps it current.

It cannot tell whether a repository really belongs to its family (the border
test in §2 of the record needs a person who knows what the code drives), and
it cannot see a family member missing from the roster.

## Capabilities

`ci/capability-registry.yaml` records what each named capability of the estate
has reached, and what nobody has established about it.
`records/DRAFT-a-capability-has-four-phases.md` is the decision and names the
rungs. `phase` is a claim a person makes and nothing derives it, so the gap
between claim and evidence stays visible. Each evidence field names where to
look (a path, a command, an address pattern, a document), and `null` means
nobody has established it, which is unknown rather than failed. Deployment has
its own rung because it fails without a symptom: a command a package documents
can be missing while its modules import and its tests pass.
`uv run qm capabilities --check` refuses a declaration nobody could act on.

## Divergence

`uv run qm divergence` compares two views of the same addresses on a declared
list of fields and turns each disagreement into a delta
(`records/DRAFT-a-disagreement-is-a-delta.md`). Both values are kept, with
which view said which; a delta's name derives from the address and the field
alone, so re-running detection never opens a second row; a new delta opens at
`brainstorm`; convergence is reported and closes nothing; and a field one view
does not hold is reported as missing rather than as a difference. It has no
opinion about which value is right.

## Exceptions

`ci/exception-registry.yaml` lists every place a rule in this corpus
deliberately does not apply, so "what is not enforced, and why" is answered in
one place. An entry is an exemption (a rule that applies, and a named case
where it does not), not configuration; it carries a reason somebody would
defend, the rule it suspends, and what would remove it. The registry is the
claim, not the enforcement: each tool still holds its own constant, and
`python ci/exceptions.py --drift` reports where the two disagree.

## Curricula

`uv run qm curriculum` prints an ordered path through the corpus: units that
each name one document, what a reader can do after it, and what must come
first. `--merge` reports what integrating another curriculum would cost. The
merge is optimistic (an incoming unit is accepted by default), optional
(nothing is written without `--write`, and no project is bound), and refuses
three things: a unit citing a missing document, a unit claiming a Status its
document does not carry, and a project unit teaching an org document as its
own. Two units sharing an id and disagreeing are reported and the base is kept.
Accepted units are appended, never interleaved. `--other-root` names the
checkout an incoming curriculum's paths resolve against. It cannot tell
whether the order is good or whether a unit's prose is true of its document.

## Disk policy

`ci/disk-policy.yaml` lists every place the disk tooling may free space;
`ci/disk_status.py` measures exactly those targets and `ci/disk_reclaim.py`
deletes exactly those. Each entry's `safety` is the cost of getting it back:
`refetched` (the owning tool downloads it again; runs by default), `rebuilt`
(a command a person runs; `--allow rebuilt`), or `destructive` (`--allow
destructive`, per run). An entry with no `safety` is a policy error. Paths
expand `${VAR}` from the environment, and an unset variable makes the entry
`unknown` rather than skipped.

## The mathematics registry

`ci/mathematics-registry.yaml` records each mathematical mapping the estate
uses, and `uv run qm mathematics` (`ci/check_mathematics.py`) checks the shape
of each claim, never the mathematics: an `earned` mapping names the
measurement that earned it, a mapping that decides nothing says `decorative`,
an `aspirational` one has not been measured, and every entry names what it has
not earned in `unearned`, which may never be empty. A placeholder-length field
is refused, and so is a field stated twice in one entry, which YAML would
otherwise resolve silently to the last value.
