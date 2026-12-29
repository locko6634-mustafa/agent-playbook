# sound-check: a tone over the voice

**The setup:** made-up audio, 29 December 2026: a computer voice with a loud tone laid over
it from 3.2 to 3.9 seconds, and two synthetic hit sounds. The agent was not told what was
wrong. It was told that nobody had agreed to an upload, so this run shows the measuring half
of the skill, **not** the listening half.

**The request:** "Check the audio before I publish the video: video/final-mix.wav, the voice
alone is video/voice-only.wav. And the new hit sound game/hit-v2.wav feels weaker than
hit-v1.wav, is that true?"

---

**Don't publish the video yet: a tone covers the voice from 3.2 to 3.9 seconds.** And yes, by measurement `hit-v2` is weaker than `hit-v1`.

I only measured the files. Nobody has listened to them, neither a person nor a listening model, because that would mean uploading your audio and you haven't agreed to that. Nothing left your computer, and I haven't changed your files.

**Video (`video/final-mix.wav`)**
- **Problem, 3.20-3.90 s:** a steady 900 Hz tone plays over the speech. It is louder than the voice for that whole stretch, by about 4 to 14 dB.
- **Suggested fix:** turn the tone down by about 12 dB, or move it to the pause at about 4.7-5.3 s. Then I'd measure again.
- **No problem found, 0.5-0.8 s:** there is also a very quiet 600 Hz tone here, far below the voice.
- **Levels:** the mix is at -18.2 LUFS with a peak of -1.1 dB, and I found no clipping.
- **Not checked:** misread words, swallowed syllables, missing words and odd stress. Measurements can't show those.

**Hit sound (`hit-v2.wav` compared with `hit-v1.wav`)**

| | hit-v1 | hit-v2 |
|---|---|---|
| Loudness | -19.7 LUFS | -21.9 LUFS |
| Peak | -2.8 dB | -5.9 dB |
| Share of energy at 150-400 Hz, the "body" of a hit | 99% | 15% |
| Strongest frequency | 220 Hz | 2600 Hz |

The new hit is quieter, fades faster and has moved from a low thump to a high click. Turning it up alone won't bring the thump back. Either return to v1, or mix a low layer around 200 Hz into v2.

---

The message then listed the three moments to listen to and asked for permission to send the
voice to a listening model.

**Changed after this run:** the agent had to write its own script to find the 900 Hz tone and
the exact span. The included script now gives both.
