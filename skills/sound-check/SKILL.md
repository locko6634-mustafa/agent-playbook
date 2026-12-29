---
name: sound-check
description: Reviews finished or changed audio with two kinds of evidence, a listening model and measurements, before it ships. Catches misread words, swallowed syllables, repeats, effects that cover speech, and game sounds that became weak or tiring. Use for "check the audio", "the sound feels off", "is the voice-over right", or before publishing a video or game with sound. Not for finding new sounds (sound-finder) or plain transcription.
---

# Sound check

You cannot hear. A model that accepts audio can, but it is sometimes wrong and
always confident. So no decision rests on one opinion: a complaint counts when it
**comes back in a second listening** or when a **measurement** supports it. The
last ear is the user's.

## Tools

**Measuring** needs ffmpeg and Python with numpy. Nothing leaves the computer.
Use `python3`, or `py -3` on Windows.

```
python3 "${CLAUDE_SKILL_DIR}/scripts/measure.py" stats <file> [<file> ...]
python3 "${CLAUDE_SKILL_DIR}/scripts/measure.py" pair <old> <new> <folder>
python3 "${CLAUDE_SKILL_DIR}/scripts/measure.py" masking <speech-only> <full-mix>
```

**Listening** needs a tool that sends audio to a model which accepts it. One that
works from the terminal is
[kulak-goz](https://github.com/avenoxai/avenoxbeyin/tree/HEAD/extras/kulak-goz)
(MIT, uses Google's Antigravity CLI). Use what the user has. If there is none, or
its quota is used up, do the measurements and report "not listened to". Do not
stop the job.

**Privacy.** Listening uploads the file to another company. Ask before the first
upload, and always for client material, private conversations or personal data. If the
answer is no, or nobody answers, continue as if there were no listening tool.

## Voice-over

1. Check the final mix, not only the raw voice. Ask for the script if you do not have
   it; without one you can only look for repeats, gaps and covered speech.
2. **Do not give the model the script.** If it has the text, it reports the text
   instead of the sound. Ask for a word-for-word transcript and compare it with
   the script yourself.
3. For names and foreign words, ask for syllables as heard. Otherwise the model
   writes the correct spelling and hides the wrong pronunciation.
4. Cut every suspicious word into a clip of a few seconds and ask again. A full
   recording can hide a swallowed syllable, because the model fills it in.
5. Ask separately about repeats, missing words, odd stress and effects that cover
   speech. Confirm that last one with `masking`.
6. Do not generate the voice again on your own if it costs money or quota.

## Games and effects

1. Record the sounds as they occur in play: fast repeats, overlaps, real levels.
   Single files mislead.
2. If there is an older version, `pair` writes both orders at equal loudness. Have
   both checked. Models tend to prefer the one they hear last, so if the verdict
   changes with the order, throw it away. The pair hides a difference in loudness on
   purpose, so report that number separately.
3. Do not ask "which is better". Ask event by event: what do you hear, what does
   it resemble, what is unpleasant? Do not say which version is new.
4. Compare the complaint with `stats`. "Weak" often shows up as a lower level at
   150-400 Hz or, in a loop, fewer hits per second. Compare the level in dB: a share can
   also fall because another band grew.

## How far to trust it

- On first use in a session, test the listener with a recording whose content you
  know and whose file name gives nothing away. If it fails, ignore its opinions.
- Loudness, very short effects and exact cut points are measured, never asked.
- A score is for sorting, not for rejecting. Let the user hear a borderline take
  before you discard it.
- If the user asked for a check, report and offer the fix. If fixing is part of the job,
  fix only what was confirmed, and keep the original file. After two rounds of fix and check, deliver and name
  what remains.

## Report

What the listener heard, what was measured, what was fixed, what remains, and the
seconds the user should listen to. "The model liked it" does not mean it is good.
