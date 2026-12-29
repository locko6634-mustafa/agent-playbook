---
name: finish-line
description: Takes a code change from "it should work" to a verified, clean commit. It protects the user's own uncommitted work, reproduces a bug before fixing it, runs the project's real checks, commits only the files and lines that belong to the job, and reports what was not checked. Load before the first edit of a bug fix or feature in a git project, and for "fix this", "make the tests pass", "finish this", "commit this", "is this really done?". Not for read-only questions, reviewing someone else's change, or auditing a whole project (audit).
---

# Finish line

"Done" is a line you can point at, not a feeling. A change has crossed it when
the project's own checks ran and passed, the commit holds this job and nothing
else, and the user knows what nobody looked at.

## 1. Before the first edit

- Run `git status --short --branch` and remember the result. Everything already
  changed or untracked at this moment **belongs to the user**. Do not edit away,
  stash, format, revert or commit it.
- If your change needs the very lines the user is in the middle of editing, stop
  and ask. The same file but other lines is fine; step 4 keeps the two apart.
- Find the project's real commands in its manifest, lockfile, CI file and
  `CLAUDE.md`. Do not assume a script exists because other projects have it.
- Run the tests once before changing anything. Without that you cannot tell later
  whether a failure is yours. If the full run is slow, run the part you are about
  to touch.
- If a push is part of the job, `git fetch` now. If the branch is only behind and the
  new commits leave the user's changed files alone, `git merge --ff-only` is fine. If
  it has diverged, tell the user what is on the other side and ask.
- Find who calls the code you will change. Their expectations are part of the job.

## 2. Change it

- **A bug gets a test first.** Write the test, watch it fail for the right reason,
  then fix the code. If an existing test already covers it, or no test is
  possible, say which and why. New behavior gets a test in the same job.
- If the behavior changes on purpose, change its test in the same job.
- If the bug has already written wrong data, fixing the code does not repair it.
  Say so, and let the user decide about the old data.
- Stay inside the request. If a neighbouring flaw makes the requested result untrue (a
  second way around the same rule), it belongs to the job. Other problems you notice go
  into the report, marked as confirmed or only suspected.

## 3. Check it

Go from narrow to wide: the test for this change, then the tests around it, then
everything the project asks for before a release (build, lint, types, full suite).
Look at the result itself too: call the endpoint, open the page, read the file.

When a check fails, name the kind before you touch anything:

| Kind | What to do |
|---|---|
| Your change broke it | Fix the change |
| The test describes the old, now unwanted behavior | Change the test and say so |
| It failed before you started | Report it, leave it |
| The environment (network, port, missing tool) | Prove it, then report the check as **not run** |

**Never buy a green result.** No deleted or skipped test, no weaker assertion, no
swallowed error, no longer timeout or extra retry in place of a cause. A check
that did not run did not pass.

If the change touches permissions, money, stored data or a live system, somebody who did
not write it should look before the commit. With the `crew-chief` skill, use its stop 4;
otherwise write under "Not checked" that nobody else looked.

## 4. Commit it

Commit when the checks pass, unless the user or the project says otherwise.

- A failure that was there before you started, and is still the same, does not stop
  the commit. Name it in the report.
- If a check fails because of your change, or a check that covers your change could not
  run, do not commit; explain and let the user decide.

1. Add files by name. Never `git add .`, `git add -A` or `git commit -a`.
2. If a file also holds the user's edits, stage only your own lines: write a patch
   with just your lines and use `git apply --cached <patch>`. Edits close together
   share one hunk in `git diff`, so remove the user's lines from the patch by hand.
   If they cannot be separated safely, leave the commit to the user and say why.
3. Read `git diff --cached` in full and run `git diff --cached --check`. Look for
   the user's lines, secrets, personal data, debug output, and generated files
   such as build output, coverage or caches.
4. If you left some of the user's edits out, what you tested is not exactly what
   you commit. Test the staged version on its own, in a temporary copy outside the
   project (`git checkout-index -a --prefix=<folder>/`; install its dependencies there if
   it has any), or say that you did not. A file marked with `git add -N` comes out empty
   there; run `git restore --staged <file>` on it first.
5. One purpose, one commit. The message says what changed and why.
6. Compare `git status --short` with step 1. The user's work must still be there,
   unchanged and uncommitted.

Do not skip hooks, and do not amend, rebase, reset or force-push to make a problem
disappear.

**Pushing is publishing.** Push only if the user asked for it or the project's
rules say so. If a push is rejected, look at what is on the other side, tell the
user and ask how to combine the two. When a push was part of the job and it failed, the
job is not finished.

## 5. Report it

Start with a decision the user has to make, if there is one. Then these points, short
and in this order. The layout is up to you:

```
Result:      <what is different now, in one or two sentences>
Files:       <only the ones you changed>
Checked:     <command: passed / failed / not run; "failed as before: <test>" for old failures>
Commit:      <hash and branch, pushed or not; or why there is none>
Not checked: <what nobody looked at, or "nothing known">
Noticed:     <problems outside this job and the user's work you left alone, if any>
```

If one of these lines would be embarrassing to write, the job has not crossed the
line yet.
