---
name: handoff
description: Moves work to a fresh session without losing context. It first writes the state down (done, left, open decisions, next step), then produces a two-to-five line opening prompt. "blind" mode writes a neutral prompt that tests whether a skill, hook or rule works on its own. Use for "hand this off", "I will continue in a new chat", "give me the prompt for a new session", "write a blind test prompt". Not for briefing sub-agents in the same session.
argument-hint: "[blind]"
---

# Handoff

A long chat gets slow and starts to forget. The usual fix is a giant summary
pasted into a new chat, and it is outdated a day later. Here the context lives
in a file, and the prompt only points to it.

## Default mode: continue in a new session

**1. Write the record first.** No prompt before the record is saved.

Use the place the project already has: the one named in `CLAUDE.md`, or an
existing `HANDOFF.md`, `TODO.md` or task note. If there is none, create
`HANDOFF.md` in the project root and tell the user. A sprint or roadmap file is
not the place for it; if this work made one outdated, mention that. Update your
own section and do not delete what others wrote.

```
## <task>, <date>
Done: <finished, with evidence such as a test result; say if it is not committed>
Left: <remaining, in order>
Found on the way: <problems outside this task>
Open decisions: <what only the user can answer>
Not verified: <what looks finished but was not checked>
Next step: <one concrete action>
```

Check it against reality before saving: look at `git status` and the last test
run, not only at your memory of the chat. Never write secrets into it.

**2. Write the prompt, two to five lines:**

- what the task is and which file to read first,
- the next step or the open decision, in one line,
- one constraint, only if it matters ("do not deploy").

Leave out the history, the rules and the names of skills. The new session loads
those by itself. If the user wants it shorter, one line is enough.

```
Continue <task>: read HANDOFF.md first. Next: <one line>.
```

**3. Deliver it.** Give the prompt in a code block and name the folder the new
session must be opened in. If this environment has a tool that starts sessions
and the user asked for a new one, open it with a fresh context.

## Blind mode: does it work without help?

Use this to find out whether a skill, hook or rule fires on its own. A prompt
that says "test the audit skill" proves nothing, because it gives the answer away.

- **The prompt** reads like an ordinary request: only the job and the subject.
  No skill name, no "test", no mention of what changed. To compare with an
  earlier run, use the same subject and the same input.
- **Outside the prompt**, give the user a short checklist: which skill should
  load, what to look for in the output, and what failure looks like.
- The new session must not carry over this conversation. Say so in one line.
- Before handing it over, read the skill being tested, so the checklist names its
  real output, and check that it is installed where the trial will run. Otherwise
  a failure says nothing.
- Look for files that give the answer away, such as an earlier `HANDOFF.md`. If
  there is one, suggest a clean copy of the project.
- Blind mode writes no record. Remove notes or files the trial created only after the user agrees.
