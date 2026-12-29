---
name: sound-finder
description: Finds, selects and documents sound effects with a clean license for games, videos and apps (Freesound CC0, Kenney, Sonniss GDC). Use when a project needs a click, impact, coin, ambience or other effect, or when a current sound is to be replaced, before generating audio with code. Not for judging an existing sound (sound-check), speech, voice-over or music composition.
---

# Sound finder

Look for a real recording before you synthesize one. Sounds generated with code
tend to feel thin. The user should not have to pick from a list of twenty:
choose the best one, ask once before downloading, put it in place, and let them hear it
in the product.

## Where to look, in order

Stop at the first source that has a good match. If a page refuses automated reading, do
not work around it: use the next source and name the one you could not read.

1. The project's own sound folder and rules.
2. **[Freesound](https://freesound.org)** for a specific real-world sound. Set
   the license filter to `Creative Commons 0`. Downloading needs a free account, so
   the user downloads the file and tells you where it is.
3. **[Kenney](https://kenney.nl/assets)** for interface sounds, clicks, impacts
   and coins.
4. **[Sonniss GDC bundles](https://gdc.sonniss.com)** for rich recordings. The
   archives are several gigabytes in total: confirm in the track list that the sound is
   there, then download only that archive.
5. If nothing fits, generate it with code and say why the others did not fit.

## License

- On Freesound the license belongs to each sound. Open the sound's own page and
  see "Creative Commons 0" there. Skip "Attribution" and "NonCommercial" unless
  the user accepts those terms.
- Read the license text that ships with a Kenney or Sonniss pack. Do not put raw
  Sonniss files in a public repository.
- If you cannot confirm a license on the source's own page, do not use the sound.
- Record every sound in `THIRD_PARTY_NOTICES.md`: name, link, author, license,
  download date.

## Choosing without ears

You cannot hear the file. Use what you can see and measure:

- description, tags, rating, downloads, duration and recording quality;
- the waveform, if you have a browser: a clean start, no long silence, separate hits;
- for a sound that plays often, a recording with several variations, plus a
  small random pitch change at playback;
- after the download, for impacts: the energy between 150 and 400 Hz. That is the body
  of the hit. The `sound-check` skill measures it, if it is available.

## Downloading

Tell the user the file name, source and size, and download after they agree. If
a site needs a sign-in, the user signs in; never create an account or type a
password. In that message give your choice, the license as you saw it on the page, why
you chose it and its weak points. Check that the file really is audio before copying it into the project.

## Report

Which sound went where, its source and license, and what was measured. If no
person has listened to it yet, write "not heard by a person".
