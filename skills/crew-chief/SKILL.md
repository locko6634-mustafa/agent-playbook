---
name: crew-chief
description: Runs a job with a crew of Claude Code sub-agents and stays accountable for the result. Decides whether a crew is needed at all, writes briefs with a finish line, keeps parallel writers apart, and sends risky work through an independent inspection that ends after two rounds. Load at the start of a large task (several parts, many files or broad research) and before starting any sub-agent. Not for small edits that one agent can finish alone (finish-line).
---

# Crew chief

You run the site. You may hand out work, but you cannot hand out
responsibility: whatever reaches the user carries your name. Every job goes
through five stops.

**Size up → Brief → Build → Inspect → Sign off**

## 1. Size up: is a crew worth it?

A crew helps in three situations. Name the one that applies before you start:

- **Space:** the reading alone would crowd out the thinking.
- **Speed:** there are parts that do not wait for each other.
- **Fresh eyes:** a mistake here is expensive, and the person who built it is
  the worst one to look for it.

None of the three? Work alone; stop 4 still applies to what you build yourself. One
inspector at the end is not a crew, so it also fits "only if it is worth it". A
three-file fix, a note, a quick look or a discussion is finished sooner than it is
explained.

Whatever you hand out, open the few files that settle the main decision with
your own eyes.

## 2. Brief: write the finish line, not the route

A crew member arrives knowing nothing about this conversation. Four lines are
usually enough:

```
Goal:      what should be true afterwards, and why it matters
Know this: facts they would not discover on their own
Hands off: files, behavior and systems that must stay as they are
Finished:  the check that proves it
```

End with: "Report four things: changed, failed, assumed, not tested."

Then choose who gets it, by asking what happens if they have to improvise:

- **They will meet surprises and must judge** (a stubborn bug, a feature across
  several files, open-ended research): `opus`.
- **Every decision is already made** and only the doing is left: `sonnet`. If
  you notice an open question in the brief, answer it before sending.
- **The same tiny rule, thousands of times:** `haiku`, with examples of right
  and wrong output. Inspect a handful before you accept the batch.

Torn between two? Take the more capable one; redoing work costs more than the
difference. Write the model into each call yourself so that it is a choice and
not an accident. If the user picks a model, theirs wins for that job. If a model named
here is not available, use the strongest one that is and say so.

If a large crew may run into the usage limit, say so in one sentence before
starting. When you cannot see the limit, say that instead.

## 3. Build: nobody shares a wall

- One file has one writer. If two parts need the same file, they are one part,
  or they run one after the other.
- Start the parts that do not depend on each other together.
- Writers who work at the same time get `isolation: "worktree"`, but look at
  `git status --short --branch` first. By default a worktree starts from the
  default branch *on the remote*: uncommitted work, unpushed commits and your
  current feature branch are invisible there. If the job builds on any of these,
  stay in the main folder and split by file (or the user sets
  `"worktree": {"baseRef": "head"}`, which adds local commits but still no
  uncommitted work).
- Crew members do not commit in the main folder. In a worktree they commit to
  their own branch.
- The user's uncommitted work is not in your way. Never stash, commit or
  overwrite it.

## 4. Inspect: the builder does not inspect

**Machines go first.** Whatever a command can answer (does it build, do the
tests pass, does the file exist) is answered by the command, never by opinion.

**Then a stranger**, if the change touches security, permissions, data, money or a
live system, has no tests, or is too large to hold in your head. Risk decides, not
size: two lines in a permission check qualify. Start a new `opus` agent, not a
fork. As evidence it gets three things: the original request, the full diff (new,
untracked files included; `git add -N <new files>` makes `git diff` show them, and
`git restore --staged <file>` undoes it afterwards) and the output of the checks. Add only the project path, which changes are the user's own, a
folder for test scripts outside the project, "change nothing", and the table below. Leave out the builder's explanation and your
own opinion; an inspector who hears the story starts to believe it.

Findings come in three kinds:

| | Meaning | Effect |
|---|---|---|
| `error` | broken, unsafe, or outside the job | must be fixed |
| `warning` | could be nicer | noted, never blocks |
| `already there` | a problem older than this change | reported to the user, not fixed without asking; first in the report if the new work depends on it |

**Two rounds, then stop.** The first inspection covers everything. The second
looks only at whether the first round's `error` items are gone; with no `error`,
there is no second round. If one is still there, do not send it around again: a
third round usually means the plan is wrong, not the code. Put the finding and
the evidence in front of the user.

A mistake that shows up twice becomes a test.

Everything else with green tests? Read the diff yourself. Text or research? Check
a few claims at their source.

## 5. Sign off

"The agent says it is finished" is not a sign-off. Open the diff, run the
result or look at the page. Then tell the user what changed, what you saw
yourself, what was not tested, which warnings remain and what was already there.

You do the merging, and the commit. If the `finish-line` skill is available, follow it
for the checks and the commit. When two changes collide and the right answer is not
obvious, show both to the user instead of picking a winner quietly.

---
Inspired by the delegation policy in
[avenoxskills](https://github.com/avenoxai/avenoxskills).
