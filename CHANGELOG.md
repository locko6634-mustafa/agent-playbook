# Changelog

## 1.1.0 (2026-12-29)

**New**
- `finish-line`: from "it should work" to a verified, clean commit.
- Examples from real runs of finish-line, manager, sound-check and sound-finder.
- README: Windows copy commands, how to update and remove, what the plugin costs in
  tokens, and which skill to use when two seem to fit.

**Fixed**
- manager: a question followed by its options was not shown as waiting. The common
  layouts are now found, also with a short closing sentence, and a `?` inside a link or
  code does not count. It remains a guess from the layout, and the skill says so.
- manager: an on-screen question can be skipped without hiding the next one, the status
  marks quiet sessions that still wait for you, and a long message no longer pushes its
  own question out of view.
- manager: a damaged reminder file is named, and an unreadable record no longer stops the
  report for the other sessions.
- audit live: something the project needs but does not have (a backup, a server that
  starts) now scores 0. It used to be left out, so a project without backups lost no
  points. The report also says how much of the scale was covered.
- crew-chief: a worktree starts from the remote default branch by default, so unpushed
  commits are missing there too. The skill said only uncommitted work was.
- sound-check: `masking` gives time spans and the frequency of the effect instead of a
  list of moments; `stats` adds the level per band; a missing numpy is explained.
- sound-check: `pair` compares two sounds on one scale when one is too short for LUFS.
- sound-finder: says that Freesound downloads need an account.
- demo-shop: needs Node 22.13, not 22.5.

**Changed**
- finish-line and crew-chief say who inspects and who commits when both are used.
- sprint and handoff say what to do when the notes are behind the work, and how to record
  the user's own unfinished changes.
- Skill descriptions name their neighbours, so that the right one loads.
- audit and crew-chief say what to do when the Opus model is not available.
- handoff no longer leaves open whether `HANDOFF.md` is committed: it is not, unless you
  ask.
- Tests also run on macOS, and the demo project is tested on Node 22.

## 1.0.0 (2026-12-26)

First version: crew-chief, audit, handoff, manager, sprint, sound-check, sound-finder.
