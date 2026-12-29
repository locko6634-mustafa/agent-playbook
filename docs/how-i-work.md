# How I work with AI

[Türkçe](how-i-work.tr.md)

I build products with Claude Code every day: a booking system for small
businesses, websites, browser games and video pipelines. The code is mostly
written by the model. My job is to decide what is worth building, to notice when
something is wrong, and to make "it is finished" mean something.

I did not start with rules. Each one below exists because something went wrong.
These are the stories, and the skill each one turned into.

## 1. "Done" is a claim, not a fact

An audit of one of my own products found that the off-site backup had been
failing for eleven days. The alarm that should have warned me reported success
on every run. Nothing looked broken, and that was the problem.

Since then a finished job comes with evidence: a test run, a diff, a file, a page
somebody opened. A report also names what was *not* checked. That line is often
the most useful one.

The same line decides when a change may be committed: the checks ran, the commit holds
that job and nothing else, and whatever I was editing myself is still there, untouched.

→ [`finish-line`](../skills/finish-line/SKILL.md), [`audit`](../skills/audit/SKILL.md), [`manager`](../skills/manager/SKILL.md)

## 2. The one who builds does not inspect

A model that has just explained why its code is right is a poor judge of that
code. So a fresh agent gets the request, the diff and the test output, and not
the explanation.

The same goes for problems that were found. In one audit, a second agent checked
seven claims from the first group: four were true, two were partly true and one
was wrong. Without that step I would have started fixing something that
was not broken.

→ [`crew-chief`](../skills/crew-chief/SKILL.md), [`audit`](../skills/audit/SKILL.md)

## 3. More agents is not more progress

I once put four writers and two reviewers on a job and ran two full rounds of
inspection. It took too long and burned a large part of my quota. Agents can review each
other's work forever, and it always looks busy.

Now there has to be a reason for a crew, and inspection ends after two rounds. If
a serious problem survives both, the plan is probably wrong, and that is my
decision to make.

→ [`crew-chief`](../skills/crew-chief/SKILL.md)

## 4. Memory belongs in files

Long chats become slow and begin to forget. Pasting a giant summary into a new
chat helps for a day, until it is out of date.

I keep the state of the work in the project: what is done, what is left, which
decision is open. The prompt for the next session is three lines long and points
to that file.

→ [`handoff`](../skills/handoff/SKILL.md), [`sprint`](../skills/sprint/SKILL.md)

## 5. Opinions need a second kind of evidence

I use a model that can listen to check voice-overs and game sounds. It is useful,
and sometimes wrong with full confidence.

- It said an effect was covering the speech. The measurement showed that it was not.
- It transcribed a whole recording twice without noticing a swallowed syllable.
  When I cut out a clip of 3.4 seconds, it heard the mistake in six out of six tries.
- One of my game sounds felt weak. The numbers explained it: the share of energy
  between 150 and 400 Hz had dropped from 48% to 10%. The version I liked in the end
  had 35%.

One opinion is a hint. An opinion that repeats, or that a measurement supports, is
a reason to change something.

→ [`sound-check`](../skills/sound-check/SKILL.md), [`sound-finder`](../skills/sound-finder/SKILL.md)

## 6. Some buttons stay mine

Publishing, deleting, paying and sharing with other people need my own "yes", for
that one step. An agent may prepare everything up to the button. A general "take
care of it" does not count, and neither does one agent telling another that I agreed.

→ [`manager`](../skills/manager/SKILL.md)

## 7. Test the habit, not the text

A skill that looks good on paper may never load when it matters. So I test with an
ordinary request that does not mention the skill, and see whether it is used. If I
have to say its name, it does not work yet.

→ `/playbook:handoff blind`

## What I do not claim

These habits do not make a model infallible, and they are not a benchmark. They
come from one person's projects. They make mistakes visible earlier and cheaper,
and for me that has been worth more than a cleverer prompt.
