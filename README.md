# Agent Playbook

[Türkçe](README.tr.md)

![Agent Playbook. On the left, demo-shop with two passing tests. On the right, the ten problems the audit confirmed in it.](docs/images/hero.png)

**Seven skills for [Claude Code](https://claude.com/claude-code) that make "it is
finished" mean something.**

An AI model writes code quickly and reports success just as quickly. These skills are
the working habits I put around it: when to use more than one agent, who checks the
work, what counts as evidence, how to continue tomorrow, and which decisions stay with
me. They grew out of my own products. This is the version for everyone.

## See it work first

[`examples/demo-shop`](examples/demo-shop) is a small order API that is broken on
purpose. Both of its tests pass. An agent that knew nothing about it ran `/audit`:

> Do not release this yet. Customers can see each other's orders in two ways, and four
> separate requests can stop the server, one of them without signing in. […] The two
> existing tests pass and cover none of these problems.

Ten findings, each with file and line, each confirmed by a second agent. Some were
planted. Others, such as the crash without a sign-in, nobody had put there on purpose.
**[Read the full report](examples/audit-report.md)** or
[all four example runs](examples/README.md).

## The seven skills

<table>
  <tr>
    <td width="25%" valign="top"><a href="#crew-chief"><img src="docs/images/skills/en/crew-chief.svg" width="100%" alt="A foreman's hard hat above a crew of three; the third one signs the work off"></a><br><b><a href="#crew-chief">crew-chief</a></b><br>A crew does the work, someone else inspects it</td>
    <td width="25%" valign="top"><a href="#audit"><img src="docs/images/skills/en/audit.svg" width="100%" alt="A magnifying glass over a faulty line of code"></a><br><b><a href="#audit">audit</a></b><br>Finds the real problems, with proof</td>
    <td width="25%" valign="top"><a href="#handoff"><img src="docs/images/skills/en/handoff.svg" width="100%" alt="A note passing from an old chat to a new one"></a><br><b><a href="#handoff">handoff</a></b><br>A new chat continues where the old one stopped</td>
    <td width="25%" valign="top"><a href="#manager"><img src="docs/images/skills/en/manager.svg" width="100%" alt="A list of chats with one row marked Waiting for you"></a><br><b><a href="#manager">manager</a></b><br>Shows which chat is waiting for you</td>
  </tr>
  <tr>
    <td width="25%" valign="top"><a href="#sprint"><img src="docs/images/skills/en/sprint.svg" width="100%" alt="A to-do list: Design and Payment are done, Release is next"></a><br><b><a href="#sprint">sprint</a></b><br>What is done, what is left, what is next</td>
    <td width="25%" valign="top"><a href="#sound-check"><img src="docs/images/skills/en/sound-check.svg" width="100%" alt="A sound wave inside headphones, the faulty part in red"></a><br><b><a href="#sound-check">sound-check</a></b><br>Finds the fault in the audio and measures it</td>
    <td width="25%" valign="top"><a href="#sound-finder"><img src="docs/images/skills/en/sound-finder.svg" width="100%" alt="A search for a click sound and the chosen CC0 recording"></a><br><b><a href="#sound-finder">sound-finder</a></b><br>Finds a sound with a clean license</td>
    <td width="25%" valign="top"><a href="#install"><img src="docs/images/skills/en/install.svg" width="100%" alt="A terminal that installs the plugin and reports seven skills"></a><br><b><a href="#install">Install</a></b><br>One install brings all seven</td>
  </tr>
</table>

| You say | Skill | You get |
|---|---|---|
| "Build this, it is a big one" | [crew-chief](#crew-chief) | Work split sensibly and inspected by someone who did not write it |
| "What is wrong with this project?" | [audit](#audit) | At most ten real problems, or a readiness score out of 10 |
| "I will continue tomorrow" | [handoff](#handoff) | A saved state and a prompt of two to five lines |
| "What is waiting for me?" | [manager](#manager) | All your sessions and their open questions in one chat |
| "Where are we?" | [sprint](#sprint) | Done, open, waiting, and your next steps |
| "Is the audio right?" | [sound-check](#sound-check) | Complaints from a listening model, checked by measurement |
| "I need a click sound" | [sound-finder](#sound-finder) | A recording with a clean license, documented |

## Install

In Claude Code:

```
/plugin marketplace add locko6634-mustafa/agent-playbook
/plugin install playbook@agent-playbook
```

Claude loads a skill when your request fits. You can also call one yourself:
`/playbook:audit`, `/playbook:handoff` and so on.

**Only want one?** Copy its folder. Its name is then simply `/audit`.

```bash
git clone https://github.com/locko6634-mustafa/agent-playbook.git
mkdir -p ~/.claude/skills
cp -r agent-playbook/skills/audit ~/.claude/skills/
```

| Skill | Needs, besides Claude Code |
|---|---|
| crew-chief, audit, handoff, sprint | nothing |
| manager | Python 3.10+; the Claude desktop app for opening and messaging sessions |
| sound-check | Python with numpy, ffmpeg; optionally a tool that lets a model listen |
| sound-finder | web access |

## How the habits fit together

```mermaid
flowchart LR
    A[Idea] --> S[sprint<br/>what is next?]
    S --> C[crew-chief<br/>build and inspect]
    C --> D[audit<br/>ready to ship?]
    D -->|problems| C
    D -->|ready| Y{Your yes}
    Y --> R[Release]
    C -.->|chat gets long| H[handoff]
    H -.->|fresh session| C
    M[manager] -.->|watches all sessions| C
```

Three rules run through all of them:

1. **A report is a claim.** Somebody or something other than the author checks it.
2. **What was not checked is said out loud.**
3. **Publishing, deleting and sharing wait for a person.**

Every rule has a story behind it, such as a backup that failed for eleven days while
its alarm reported success. They are in **[How I work with AI](docs/how-i-work.md)**.

---

## crew-chief

**The problem.** Sub-agents are easy to start and hard to trust. They get vague orders,
edit the same file, or review each other forever.

**How it works.** Every job passes five stops: *size up, brief, build, inspect, sign off.*

```mermaid
flowchart TD
    U[Size up] -->|no reason for a crew| B[Build alone]
    U -->|space, speed or fresh eyes| T[Brief] --> P[Build in parallel]
    B --> K[Automatic checks]
    P --> K
    K -->|risky change| I[Independent inspector]
    K -->|safe change| O[Sign off]
    I -->|error, once| F[Fix] --> I2[Second look] --> O
    I -->|no error| O
    I2 -->|still broken| Y[You decide]
```

- The inspector gets the request, the diff and the test output, never the builder's
  explanation.
- Inspection ends after two rounds. If a serious problem survives, you decide.
- Older problems are reported to you, not fixed in passing.

**Try it:** `Add order cancellation. Use a crew only if it is worth it.`

**Limits.** An inspection costs extra tokens and time. In [the example
run](examples/crew-chief-signoff.md) one inspector used about 90,000 tokens on a small
change. [Skill file](skills/crew-chief/SKILL.md)

## audit

**The problem.** Ask a model to find problems and it will find some, whether they exist
or not.

**How it works.** Scanners look for problems. A new agent gets only the list of claims
and opens the code to test each one. What it cannot confirm is dropped.

- **`/playbook:audit`** reports up to ten problems with file, line, fix, and whether an
  agent or a person has to act.
- **`/playbook:audit live`** scores readiness across code, server, automations,
  integrations, CI, backups and product. The code score is calculated from the verified
  findings. Anything not checked is named, so a high score cannot hide a blind spot.

It changes nothing in your project, and it asks before saving a history or fixing
anything.

**Limits.** It is a careful review, not a penetration test, and it cannot prove that a
project is safe. [Skill file](skills/audit/SKILL.md) · [Example](examples/audit-report.md)

## handoff

**The problem.** Long chats slow down and forget. A pasted summary is out of date by the
next day.

**How it works.** It writes the state into a file in your project first: done, left, open
decisions, not verified, next step. Then it gives you a prompt of two to five lines that
points to the file.

**Blind mode**, `/playbook:handoff blind`, answers a different question: does a skill or
rule work when nobody mentions it? It writes an ordinary request without giving the test
away, plus a checklist for you.

**Limits.** The record is as honest as the session that wrote it. That is why it has a
"not verified" line. [Skill file](skills/handoff/SKILL.md) · [Example](examples/handoff-record.md)

## manager

**The problem.** With six sessions open, one has been waiting for your answer since this
morning and you do not know which.

**How it works.** One chat becomes the manager. It reads the local session files, tells you
who is waiting, asks you those questions one by one, and keeps dated reminders. In the
Claude desktop app it can also open work in the right project and pass on your answers.

It separates "the session says it is done" from "I looked at it", and it never turns your
general "go ahead" into permission to publish or delete.

**Try it:** `What is waiting for me?`

**Limits.** Claude Code does not document its session files, so an update can break the
status script. It reads them and never changes them. Without the desktop app you get
status, questions and reminders, but no messaging. [Skill file](skills/manager/SKILL.md)

## sprint

**The problem.** The plan is spread over notes, and "almost done" slowly turns into "done".

**How it works.** It reads your `SPRINT.md` (or the file you name) and gives an overview you
can read in a minute. An item is finished only if the source says so. It ends with at most
three things that *you* have to do.

**Limits.** It is only as current as your notes. If they are old or disagree, it says so and
offers to update them. [Skill file](skills/sprint/SKILL.md) · [Example](examples/sprint-overview.md)

## sound-check

**The problem.** Claude cannot hear. Models that can are useful, and sometimes wrong with
full confidence.

**How it works.** A complaint counts only if it comes back in a second listening or a
measurement supports it. The included script measures loudness, energy per frequency band
and hits per second, builds fair A/B pairs in both orders, and finds the moments where an
effect covers speech.

**From one of my games:** a new sound felt weak. Its share of energy between 150 and 400 Hz
was 10%; the old sound had 48%. The version I kept has 35%.

**Limits.** Listening needs a separate tool, such as
[kulak-goz](https://github.com/avenoxai/avenoxbeyin/tree/HEAD/extras/kulak-goz), and sends
the file to that model's provider. The skill asks first. Measuring stays on your computer.
[Skill file](skills/sound-check/SKILL.md)

## sound-finder

**The problem.** Effects generated with code sound thin, and "free" sounds often have a
license nobody read.

**How it works.** It searches Freesound (CC0), Kenney and Sonniss in that order, reads the
license on the source's own page, picks one sound instead of giving you twenty, and records
name, link, author, license and date in your project.

**Limits.** It chooses by description, waveform and measurement. If no person has listened,
the report says so. [Skill file](skills/sound-finder/SKILL.md)

---

## What has been tested

| | Status |
|---|---|
| audit, crew-chief, sprint, handoff | Run once each by fresh agents on demo-shop. [Results](examples/README.md) |
| manager and sound-check scripts | 12 automated tests, on Windows and Linux in CI |
| Plugin package | Passes `claude plugin validate`, and installs in a clean configuration with all seven skills |
| manager conversation, sound-check listening, sound-finder search | I use my own Turkish versions. These English versions have not had a full run yet |
| Automatic loading by request | Not measured yet |

The skills are instructions to a model, not guarantees. Results differ between runs.

## Contributing

Did a skill do the wrong thing? Open an issue with the request, what happened and what you
expected. A real failure is more useful than a new rule. Tests run with:

```bash
python -m unittest discover -s tests
```

## Credits

`crew-chief` was inspired by the delegation policy in
[avenoxskills](https://github.com/avenoxai/avenoxskills).

Made by [Mustafa Ayverdi](https://mustafaayverdi.com). Related:
[Ajan İzleyici](https://github.com/locko6634-mustafa/ajan-izleyici), a local dashboard that
shows Claude Code sub-agents while they work.

[MIT License](LICENSE)
