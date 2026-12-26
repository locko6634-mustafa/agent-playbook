---
name: audit
description: Read-only project audit with independently verified findings. Default mode reports the ten most critical security, error-handling and type-safety problems with file and line evidence. "live" mode scores production readiness out of 10 across code, server, automations, integrations, CI, backups and product. Use for "audit this project", "find the critical problems", "is this ready for production", "score it again". Not for reviewing a single diff or one file.
argument-hint: "[live] [path]"
---

# Audit

Finding problems is easy; finding *real* ones is the job. One group of agents
looks for problems, a different agent with a clean context tries to prove them
wrong, and only what survives reaches the report.

## Rules for every audit

- **Target:** the current project, or the path the user gives. Read its
  `CLAUDE.md` first.
- **Read only.** Do not change project files, servers or services. The only
  file you may write is the history file described below. Reproducing a problem
  is welcome, but only on throwaway data outside the project (a temporary copy,
  an in-memory database), never against a live system.
- **Agents:** run every scanner and verifier with `model: 'opus'`. If the
  `crew-chief` skill is available, load it first.
- **Nothing invented.** A finding that cannot be verified is not reported. If
  there are only four real findings, report four.
- **Severity:** `critical`: data leak, broken authorization, or a crash that
  anyone can cause. `high`: data loss, wrong results that look right, or a crash
  that needs a sign-in. `medium`: real, but limited or unlikely. `low`: worth
  knowing. If scanner and verifier disagree, use the one with better evidence.
- **Owner:** label each finding `Agent` (code, workflow, server; still needs
  approval) or `Human` (sign-ins, external accounts, DNS, legal text, payments).
- **Out of scope:** what the user asks to ignore is listed as out of scope and
  does not lower the score.
- **Never print a secret.** If you find one, give its location and type only.
- **Previous findings:** if a history file exists, give scanners the open
  findings but never the previous score. A known score pulls the new one.

## Default mode: the critical ten

1. **Scan.** Split the project into layers (for example API, database,
   frontend, scripts). Send one scanner per layer, in parallel. Each looks for
   security, error-handling and type-safety risks and returns file and line,
   the risk and the severity. Look closely at recent commits (`git log -15`). For
   a project you can read in one go, scan it yourself; the verifier in step 3 is
   never skipped.
2. **Select.** Merge duplicates and pick at most ten, worst first.
3. **Verify.** Start one new agent. Give it only the list of claims, not the
   scanners' reasoning. It opens the code for each claim and answers `true`,
   `false` or `partly`, with evidence. Drop the false ones and rewrite the partly
   true ones to what was really confirmed.
4. **Report.**

```
## Audit: <project>, <date>
| # | Severity | Finding | Evidence (file:line) | Suggested fix | Owner |
Dropped as false: <n> (one-line reason)
Not shown because of the limit: <n> (one line)
Summary: <2-3 sentences>
```

## Live mode: production readiness

Send one agent per area, in parallel. Use only read access you already have. If
you cannot reach an area, write "not checked"; never guess a score.

| Area | Weight | What a 10 looks like |
|---|---|---|
| Code security | 25 | No critical or high finding in the default mode |
| Server | 15 | Up to date, no unneeded open port, valid TLS, healthy services, clean logs |
| Automations | 15 | Scheduled jobs and workflows run without errors, failures raise an alert |
| Integrations | 15 | External services connected, tokens valid, the full path works end to end |
| CI/CD | 10 | Last pipeline green, tests and lint block a bad release |
| Backups and monitoring | 10 | Automatic off-site backup, a restore that was really tried, uptime alerts |
| Product | 10 | Legal and privacy pages, error pages, mobile layout |

- An area the project does not have, or that was not checked, is left out and
  its weight is shared among the others. The report always lists what was left
  out, so a high score never hides a blind spot.
- **Code security is calculated.** Start at 10 and subtract for each verified
  finding: critical 3, high 1.5, medium 0.5, low 0.1. The minimum is 0.
- For the other areas the agent scores against the table and gives a reason for
  each missing point.
- The total is the weighted average with one decimal.

```
## Production readiness: <project>, <date>: <score>/10 (previous: <score>, <date>)
| Area | Score | Change | Reason (one line, with evidence) |
Not checked: <areas and why>
Blocks release: <critical findings with owner>
Fastest way up: <the three jobs that add the most points, with owner>
```

## After the report

1. **History.** Offer to save the result in `docs/audit-history.md`, or in the
   place `CLAUDE.md` names: date, mode, score, open findings (`[ ]`) and closed
   ones (`[x]`), newest first. Create the file only after the user agrees. An
   open security hole does not belong in a public repository. If this is one, or
   you cannot tell, say so and suggest a private place.
2. **Fixing.** Ask which findings to fix: critical and high, everything the
   agent can do, a selection, or none. List the `Human` items separately with
   what the person has to do. Do not start fixing before the answer.
3. **Scoring again.** Rerun only the areas that changed. Copy the others from
   the last record and mark them "kept". Show the difference to the previous
   score. A full rerun happens when the user asks for it.
