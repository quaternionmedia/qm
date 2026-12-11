# QM-XXXX — The Logic Lives in the Product

| | |
|---|---|
| **Status** | Draft |
| **Date** | 2026-12-11 |
| **Principle** | `the-logic-lives-in-the-product` — the logic lives in the product |
| **Restated in** | `PRINCIPLES.md` `the-logic-lives-in-the-product`; `AGENTS.md`, its first section; `project-seed/ide/AGENTS.md`, its first section |

## Context

A working session can do a piece of work well and leave nothing that does it
again. It reads the input, tries some settings, keeps the one that fits and
delivers a result. The result is committed. The steps and the choices behind
it are in a conversation, a scratch script or a list of commands, so the next
input of that kind needs a session again, and that session chooses
differently.

To the person who wanted the result, that is a service somebody performs
rather than a program they own. `ownership-is-the-deliverable` asks that a
thing be run, rebuilt and changed without anyone's permission, and a result
only a session can repeat fails the first of those.

Two records stop short of this.
`records/DRAFT-clis-are-for-machines-and-debugging.md` implements a workflow a
person walks rather than documenting it, and
`records/DRAFT-a-route-is-an-address.md` §5 has a change made by typing record
an item of interface work. Neither says where a session's choices have to end
up, or that the work is unfinished until they are there.

## Decision

**The logic lives in the product. Whatever a working session works out goes
into the program's own code, and a person runs the next case by hand, through
the program's own interface.**

1. **In the code, deterministically.** The steps, the choices and the numbers
   a session works out are the program's. The same input gives the same
   output.

2. **By hand, through the interface.** A person runs the next case with no
   assistant, script or command line.

3. **Unfinished until then.** Work that takes the session again to repeat it
   is not finished, and whoever did it says which part still does.

4. **The test is one more case.** Before work is called done, someone takes
   one more case, which the work was not prepared on, through the interface by
   hand, start to finish. The pull request's verification section names those
   steps.

5. **It comes first.** Where another standing rule or habit pulls the other
   way, this one wins.

### What this does not mean

- **A pinned trained model inside a product is allowed.** A transcriber that
  carries its model at a fixed version is the product's own.
- **A one-off repository chore is not covered.** The rule is about work whose
  next instance a person will want.
- **A command line may exist.** Automation and diagnosis need one; a person's
  ordinary run does not.

## Enforcement, and its edge

**No gate checks this rule.** `ci/policy-registry.yaml` lists it as one that
has no detector, and two things a person reads carry it instead:

- **The verification section of a pull request**, which names the steps §4
  took. A reader who finds none knows the test was not run.
  `project-seed/ci/check_pr_voice.py` reads a body for its voice and does not
  look for them.
- **The executable walkthrough**,
  `records/DRAFT-one-executable-walkthrough.md`. Where a test can drive the
  interface, the steps §4 took are a page the ordinary test command runs, and
  a step that stops working fails there. It shows that the case on the page
  still works, and nothing about a case it was never given.

A product's own tests can check §1's second sentence by running one input
twice and comparing what comes out. Nothing can see a choice that was left in
a conversation.

## Consequences

- **The first case costs more.** The interface that repeats the work is built
  with it, and a program that has no interface gains one. That cost is
  accepted: the next case costs nobody a session.
- **A choice that cannot be made a rule becomes a control.** Where a session
  used judgement, the interface offers the choice with a default, and the
  person makes it.
- **It adds no human gate.** §4 is part of doing the work. Ratification and
  the version tag stay the only two.

## Alternatives considered

1. **Write the steps down.** A page of steps, or instructions for the next
   session to follow, costs far less. It lost because the page is right only
   while its reader is careful, and a session that follows instructions still
   chooses for itself.
2. **Deliver a script.** It is deterministic, and automation wants one. It
   lost because it is run by somebody with a shell, a checkout and the right
   flags, and the person who wants the next case has the program.
3. **Leave it to the two records the Context names.** They count the steps a
   person types and record the gap. It lost because they let work be called
   done with the gap still open.
4. **Refuse a pull request whose body names no steps.** It is mechanical. It
   lost because a section can be filled in by somebody who walked nothing, and
   each one-off chore would have to declare itself. A green check would stand
   where a reader believes the walk happened.
5. **Rank it with the other principles.** It lost because what pulls against
   it is usually another rule, such as the smallest change that delivers the
   result, and a rule that yields to each of those governs nothing.

## Revision triggers

- Work is called done under this rule and its next case needs a session.
- A product's next case cannot be run by hand for a reason in the thing
  itself, such as hardware with no controls.
- The same one-off chore comes round often enough that a person wants it.
- A check is found that can see a choice left out of the code.

## Amendments

*None.*
