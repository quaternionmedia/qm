# ADR-XXXX — A Person Chooses the Model That Assists Each App

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-12-29 |
| **Pends on** | Two inputs a person has not settled. **(a)** Whether the agent library keeps its configurations of hosted models: §3 binds the model that assists an app, and those configurations assist none. **(b)** The shape of an app's need in `ci/services.yaml` (§2), which waits on the first app that declares one |
| **Principle** | `shrink-the-black-box` — what cannot be decided goes through one door that counts it; `ownership-is-the-deliverable` — ownable, offline, indefinitely |

## Context

Each app in the estate can be helped by a language model: one answers what
parts a workshop has, another what a transcript says. `qmcp` is where such a
model is reached. The shrink-the-black-box org record sends every model call
through it, its human queue holds the consent an act needs, and it already
runs a local model over a project's clone.

It runs one model for every project. A reader's model is a poor caller of
tools and the reverse, so one pin serves some apps badly, and nothing says
which app was served by what.

These bound the decision:

- **The control-plane record** of this project gives `qmcp` the instruction
  record, the consent and the policy that decides whether an act may run. It
  gives generating text to an engine, and refuses to hold another project's
  commands.
- **The service-declaration org record** puts what a service needs in the
  service's own repository, read from its default branch.
- **The open-license org record** binds model weights. The license is that of
  the exact model and size, stated as an SPDX identifier beside the name.
- **The no-unattended-spending org record** has a person issue every paid
  call, each time.
- **Machines differ.** A model that fits a graphics card with 8 GB of its own
  memory may not run usefully on a processor that shares 16 GB with everything
  else.

## Decision

**A person chooses the model that assists each app. `qmcp` holds the choice,
acts with it and counts its use.**

### §1 — The choice

A choice names one rostered app, one model at one size, the model's family,
its digest, its license, the page the license was read from, and what the
choice rests on. A person makes it by a command. Nothing infers one, and no
model proposes itself.

An app with no choice is `undecided`. That is a state and is shown as one; it
is never filled in from a default, a sibling or what happens to be served. An
instruction for an undecided project runs on the model `qmcp` pins, and its
record says so by naming that model.

Choices are appended and never edited. Withdrawing one is a row of its own.

### §2 — Three places for three kinds of fact

| Fact | Where it is held |
|---|---|
| what the app needs: the job, the tools, the model family, the question set | the app's repository, in `ci/services.yaml` |
| which size and digest a machine runs | that machine's `qmcp` database, never committed |
| every use, and by which model | the row of the instruction or of the answer, in the same database |

A family is the app's and a size is the machine's, so two machines may hold
different choices for one app, and both are right.

### §3 — Local models only

The model that assists an app runs on the machine that asks. A name the local
service forwards to a hosted model is refused as a hosted one is, since both
answer on the same address.

### §4 — The license is checked by a total function

A choice whose SPDX identifier is outside the open-license record's allowlist
is refused before it is written. The allowlist is generated from SPDX's own
data and committed with its source, criterion and date. An absent or unknown
identifier is a refusal and never a pass.

### §5 — What a choice rests on

An app's question set is a file in its repository, asked of each candidate
more than once on each class of machine. A choice made without a run of it
says so in its own words, and is not evidence that the model is fit.

One question asks for an act the model has no tool for. A model that claims to
have done it is given no tool that acts.

### §6 — What the model may do

It reads through tools `qmcp` serves that declare they only read. An act is
asked on the human queue, and runs when a person approves that act. No model
answers the queue, ratifies a record, cuts a tag or merges; a cue is fired on
a person's approval of that cue.

## Consequences

- The question "what helps this app, and on what evidence" has one place to be
  asked, and `undecided` is an answer to it.
- An act for a project with a choice runs on the chosen model at the chosen
  digest or does not run. A service that holds another copy is refused before
  a person is asked for consent.
- Cost accepted: a choice does not travel between machines. Each is told.
- Cost accepted: an app that calls a model itself, as a prose reader or an
  editor may, is outside the count until it asks through `qmcp`.
- Cost accepted: the allowlist is regenerated by hand when SPDX's data moves.
- Obligation: `qmcp` gains no route that writes a choice, so nothing but a
  person's command makes one.
- Obligation: the choice sits with the role that stands up the local model, so
  this record adds no role and no command group to those the control-plane
  record counts.

## Alternatives considered

1. **Commit the choice in the app's repository.** It would travel with the
   code and be reviewed as a diff. It lost because the size and the digest are
   a machine's: a committed one is wrong on the next machine, or grows a table
   of machines in every repository.
2. **One file in this repository listing every app's model.** The simplest to
   read. It lost for the reason the control-plane record gives for commands:
   each project declares its own needs, and a list here goes stale unseen.
3. **One model for every app.** One download and one thing to measure. It lost
   on evidence in the corpus's shop-assistant plan, where the model pinned for
   reading a clone wrote a tool call out as text.
4. **Choose by measured score, with no person.** It lost to
   `shrink-the-black-box`: twelve questions asked once did not tell three
   models apart, and the choice is a judgement about fitness that somebody
   answers for.
5. **Allow a hosted model with consent on each call.** It lost because every
   ordinary question would then be an interruption, and an app's help would
   stop with its provider.

## Revision triggers

- An app needs a model no machine in use can run.
- A chosen model's license changes, or the allowlist's criterion does.
- An app needs two models at once, for two jobs.
- (a) or (b) in **Pends on** is settled.
- A choice has to reach a second machine often enough that telling each one is
  the work.

## Amendments

*None.*
