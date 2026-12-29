---
name: sprint
description: Turns the project's own notes into a short sprint overview with finished work, open work, what is waiting on someone else and the three things the user should do next. Reads SPRINT.md or the file named in CLAUDE.md and never invents progress. Use only when the user asks for it with "/sprint", "sprint status", "where are we", "what is left to do", "what did we finish". It does not change notes without approval. Not for several chats at once (manager) or for judging whether a release is safe (audit).
---

# Sprint overview

The user should understand where everything stands in under a minute.

## Where to read

1. The file or folder the user names.
2. The sprint or task file named in `CLAUDE.md`.
3. Otherwise `SPRINT.md`, `TODO.md` or `ROADMAP.md` in the project root or in
   `docs/`.

If there is none, say so and offer to create `SPRINT.md` in this format. Do not
build a sprint out of commit messages on your own.

```
# Sprint
Period: <start> to <end, or "open">
Updated: <date>

## <Project>
Status: <one sentence>
- [x] <finished>
- [ ] <open> (due: <date>) (owner: <who>)

## Waiting
- <what>: <who or which date>
```

If two sources disagree, the newer date wins. If there is no date or it is still
unclear, show both and say that they disagree.

## Rules

- A check mark needs the source to say the work is finished. "Almost" and
  "should work" are open.
- Write nothing that is not in the source.
- Order open work: overdue first, then by due date, then in the order of the source.
  Show the due date when there is one, mark items `(overdue)` or `(postponed)`, and
  name the owner when it is not the user.
- Leave shelved projects out.
- "Waiting" holds only what depends on another person or a date. Do not repeat
  it in the project's list.
- The next steps are at most three things the *user* has to do: the items they
  own, or a decision or approval that only they can give. Overdue first, then the
  ones that unblock other work. If there are fewer, list fewer.
- If the notes contradict each other, are more than a week old, or are behind what
  this chat already did, say it in one line at the end and ask whether to update
  them. The list still shows what the notes say. Do not write before the answer.

## Output

Short and plain, in the user's language. No file paths, commit hashes or
technical detail.

```
**Sprint: since <start>, <end or "no end date">**

**<Project>**: <status in one sentence>
- ✅ <finished>
- ⬜ <open> (due <date>) (overdue)

**Waiting**
- **<topic>**: <what it is waiting for>

Your next steps: <1>, <2> and <3>.
```
