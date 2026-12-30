<p class="qm-eyebrow">usage · newcomer questions</p>

# Questions a new developer asks

If you have just been handed several repositories and a login, this page is the
short version. Every question below is one a newcomer asks, written the way
they ask it, with the command or file that settles it.
{ .qm-lede }

This page is a map rather than the rules themselves. Where it summarises a rule
it names the document that owns it, and that document wins.

## Where to run the commands

**Every `uv run qm …` command on this page runs in the `qm` clone and nowhere
else.** In a project repository the CLI does not exist — a project runs the seed
scripts in place, out of its mounted copy of the corpus, and installs nothing.
So `uv run qm gates` inside `qmcp` fails with `program not found`, and that is
the design rather than a broken setup.

The project-repository equivalent is the seed runner:

```
python governance/qm/project-seed/ci/run_workflows_locally.py
```

Some projects mount the corpus somewhere other than `governance/qm`; check
`.gitmodules` if that path is not there.

## The repositories

| Repository | Calls itself | Its part in the demo |
|---|---|---|
| [`qm`](../projects/qm.md) | the decisions, and the checks that keep them honest | governance, the gates, the CLI |
| [`qmcp`](../projects/qmcp.md) | a Model Context [Protocol](../ref/glossary.md#protocol){ .glossary-term } server | the harness: it measures work and answers over HTTP |
| [`dossier`](../projects/dossier.md) | the control panel | draws the harness's answer in a terminal |
| [`codecartographer`](../projects/codecartographer.md) | a tool for mapping source code as graphs | draws the same answer in a browser |
| [`looksatwords`](../projects/looksatwords.md) | reads natural language and says what was in it | the second act: reads the turns of one thread the harness served, and names what they were about |

The middle column matters, because each repository's README introduces it on its
own terms and none of them opens by describing the demo. Each name opens the
project's page, with its pictures and a link to the repository. `dossier` and `qmcp` do
not import each other; what crosses between them is a document.

The roster in `ci/workspace.yaml` is the authority on which repositories are
active, and it lists others — [`rad`](../projects/rad.md) among them.
`uv run qm inventory` prints it, and [the families](../families/index.md) place
every one of them by what it drives.

## Getting started

**"I just cloned this. What do I run first?"**

`uv run qm devloop` measures your local environment against what the [loop](../ref/glossary.md#loop){ .glossary-term } needs,
and `uv run qm brief` builds the opening brief for a session. Then read
[Getting started](getting-started.md) and the worked example in
[walkthrough/](https://github.com/quaternionmedia/qm/tree/main/walkthrough).

`uv run qm workspace` writes the multi-root [workspace](../ref/glossary.md#workspace){ .glossary-term } file from the roster,
which is what actually puts the repositories in front of you. `--family
<name>`, repeatable, narrows it to one working system — `uv run qm families`
lists them — so the members of a family open together without the rest of the
estate. A family brings the families within it: `--family performing` opens
`instruments`, `performer-display` and `show-control` too, and a repository in
two of them opens once. A family the record does not declare is refused rather
than resolved to an empty window. `--include qm` puts the corpus first beside a family, so
the harness, the handoffs and the estate reader open with it.

**"Will my commits be rejected for anything I have not set up?"**

Signing, most likely. There is a `commit-signatures` gate, and it refuses a
branch carrying a commit with no verifiable signature. Set signing up before
your first commit rather than after. `uv run qm gates` lists it with the rest.

**"How do I see everything running at once?"**

`uv run qm dashboard` shows what is up, prints each service's fixed port, and
gives the command to start whatever is not. `uv run qm dashboard --start
harness` takes the name of one surface. It will not start the terminal front
end, on purpose: a detached terminal draws where nobody is looking. That one you
run yourself, in the terminal you want to watch.

To say once which repositories your machine runs, name a family or a selection
of your own: `uv run qm instances register --family core`, or `--repo` once
for each repository. `uv run qm dashboard --start-registered` then brings up
the surfaces in it, and `uv run qm instances` says which of them is up.
[Bring your set up](../journeys/bring-your-set-up.md) walks it, with where
to look in each front end.

**"Do I need Docker?"**

No. Every application the dashboard lists runs as a process on your machine.
alfred's editor uses containers where Docker answers and has a command for
where it does not, and the dashboard prints the one that will work.
[Without Docker](../ref/ci/demos.md#without-docker) says what that one needs.

**"How do I see the same data in both front ends, side by side?"**

`uv run qm demo --side-by-side` runs one topology through every window and checks
that they agree, rather than showing you two pictures and leaving the comparison
to your eye. `uv run qm demo --over-http --side-by-side` does it against the
running services instead, which is a different and stronger claim.

The demo has a second act. After the windows agree, the harness serves **one
thread** and three readers take it under their own interpreters: `looksatwords`
reports the topics the turns carried and which tangents never resolved;
`dossier` reports which of its views could answer with that subject selected
and what the rest are waiting on; `codecartographer`, when its checkout carries
the derived system monitor, derives the subject's system from its clone. The
readers are held to the [seam](../ref/glossary.md#seam){ .glossary-term } rather than to a picture — every one must report
the harness's own turn counts, and `looksatwords` must emit no decision, which
is the border its adoption record draws.

**"How do I see the performing family play a show together?"**

`uv run qm family-demo --stage` checks out each core member of the performing
family on the branch its roster entry names, starts them on reserved ports, and
puts the roster's show on ShowRunner, the hub. It presses GO through the hub's
programmer for each cue, and the hub delivers the cue's `family` block to the
members itself; the demo only watches. It then asserts, per member, what the
member says about itself and what the hub says it delivered, and records a
picture of the stage after every cue. `--hold --open` keeps it up in your
browser to play by hand. `uv run qm family-demo` without `--stage` runs each
member's own check instead, alone and then together. `ci/family-demo.yaml` is
the roster, and `protocols/local-demo.md` the protocol it follows.

## Making a change

**"What is going to stop me merging something bad?"**

Nothing, mechanically — and you should know that before you rely on it.
`uv run qm gates` opens by saying so: the host reports no rulesets and no branch
protection on `main`, so every gate is advisory. They are worth running because
they are right, not because they are enforced. The command also lists, for each
gate, **what it cannot see**, which is the more informative column.

`uv run --extra preflight qm preflight` runs the workflows' real steps locally.

**"Why is my pull request red when the tests passed locally?"**

Check the governance submodule first. Each project pins a specific commit of
`qm`, and your working copy may be checked out at a different one — your tests
then ran against a corpus your pull request does not pin. `git submodule update
--init` returns it to the pinned commit.

The seed runner runs the workflows' steps against your working tree, so it finds
this only once the submodule is where the pull request says it is. Its own
docstring is explicit that a workflow depending on checkout options is only
partly exercised locally, and that a local pass is evidence rather than proof.

**"Do I open a pull request for this?"**

Yes, and you merge it yourself once the gates are green. Never push `main`
directly. Draft means incomplete — a finished pull request left in draft is a
change that never arrives.

**"How many pull requests can I have open?"**

As many as you have independent changes. Each pull request carries one change;
independent ones sit side by side, each ready against its base. One that needs
another's work is cut from that branch, based on it, and marked ready when it
is finished; it merges after the one beneath it. `uv run qm stacks --repo
<owner>/<name>` lists yours and the stack each sits in, and `uv run qm merge`
refuses a stacked one until the one beneath it merges — [handbook/async-contract.md](https://github.com/quaternionmedia/qm/blob/main/handbook/async-contract.md)
§1 has the reasoning.

**"Who has to approve it?"**

Nobody, to merge. `main` is not a claim and merging is not a release. There are
exactly two moments a human decides: *[ratifying](../ref/glossary.md#ratification)*
a [record](../ref/glossary.md#record), and cutting a version tag. Assign the
person who asked for the work; do not request a review.

## Trusting what you are looking at

**"The suite is green. Does that mean the tests are any good?"**

Not on its own — a passing test may be asserting nothing. `uv run --extra dev
qm mutate <module>` breaks a module on purpose and reports whether its tests
noticed. `uv run --extra dev qm posture` reports what the suite costs and what
it catches together, because either number alone flatters; both run pytest,
which that extra installs. This is charter principle `a-check-is-evidence-after-it-fails`.

**"This says zero. Does that mean nobody looked?"**

No, and the distinction is built into every window. Zero means somebody measured
and found nothing. Unmeasured is a separate value with its own channel: the
terminal front end draws it with a distinct arrow glyph and the word
`unmeasured`, and the browser draws the edge dashed with the reason on hover.
Neither renders it as `0%`. If you ever find the two collapsed into one, that is
the defect the design exists to prevent.

**"Two tools are telling me different things about the same repository."**

`uv run qm divergence --left <one.json> --right <other.json>` reports where two
views of one address disagree, as differences rather than two lists to compare by
hand. `uv run qm two-views` does the same for git against the committed status
documents, and produces its own inputs.

The word doing the work is **address**. `uv run qm addresses` prints the grammar
— `<owner>/<repo>/<kind>/<id>` — and every kind it covers. An address is what
lets two systems say they are talking about the same thing; when something is
named differently in two places they cannot be compared, and that is usually the
real bug.

**"Where do these numbers come from, and are they current?"**

`status/governance.yaml` and `status/harness.yaml`, both at the root of the `qm`
clone. Read them rather than recomputing — a figure you derive yourself is a
second number nothing keeps up to date.

They are not symmetrical. `status/harness.yaml` carries its own refresh command
and staleness budget in a `reading:` block inside the file.
`status/governance.yaml` has no such block, and its refresh command and its
168-hour budget live only in
[handbook/generated-documents.md](https://github.com/quaternionmedia/qm/blob/main/handbook/generated-documents.md).
Check the age before quoting either.

## Reading the code

**"I can see a box in the diagram. How do I get to the code it stands for?"**

Click it, in either window. A node that names a repository carries both the
address the harness gave it and a link to where that content is read. A node that
is not a place — a gate, a stage — deliberately carries no link, because a link
to nowhere looks like it goes somewhere.

The two windows reach it differently: the browser opens a detail panel, and the
terminal binds a click action that exists only inside the running application.
Rendered to a file or a pull request body, the terminal view writes the address
out as text instead.

**"Where is the documentation for how X works?"**

In one place, deliberately. Comments carry facts about the code, `README.md` is a
shallow onramp, `docs/` is reference, and the reasoning behind a decision lives
in a retrospective in
[perspectives/](https://github.com/quaternionmedia/qm/tree/main/perspectives).
If you find the same explanation in two places, one of them will go stale.

## Working alongside other people and other sessions

**"Somebody else's changes are in my working tree. What happened?"**

Several sessions often run at once across these repositories for the same
reviewer. [handbook/async-contract.md](https://github.com/quaternionmedia/qm/blob/main/handbook/async-contract.md)
is the short set of rules that exists only because of that. Before you write
anything, check what is already in flight in your clone: a dirty tree you did not
dirty, a sibling branch, an unpushed commit.

**"How do I start a new project that follows all of this?"**

[Forking a new project](first-project.md) and
[handbook/forking-a-project.md](https://github.com/quaternionmedia/qm/blob/main/handbook/forking-a-project.md).
A fork runs the [seed](../ref/glossary.md#seed) scripts in place out of the
governance submodule and installs nothing — do not improvise a lighter version.

**"Something here is wrong. Where do I report it?"**

The same way as any other change: a branch, a pull request, and merge it yourself
once the gates are green. There is no separate queue.

---

## What this page does not answer

Whether any of the above is a good idea. That argument lives in
[records/](https://github.com/quaternionmedia/qm/tree/main/records), where each
decision states what it rejected and why, and in the retrospectives in
`perspectives/`. [The glossary](../ref/glossary.md) defines the house words this
page uses — [corpus](../ref/glossary.md#corpus),
[harness](../ref/glossary.md#harness), [gate](../ref/glossary.md#gate),
[record](../ref/glossary.md#record), and the rest.
