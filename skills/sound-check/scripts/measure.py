#!/usr/bin/env python3
"""Measure audio and build fair comparison pairs (ffmpeg + numpy).

measure.py stats <file> [<file> ...]       loudness, peak, energy per band, hits per second
measure.py pair <old> <new> <folder>       equal loudness, both orders: order-1.wav (old, new), order-2.wav (new, old)
measure.py masking <speech> <mix>          moments where effects come close to the speech
                                           (same timeline, constant speech level)
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

RATE = 48000
BANDS = [(20, 150), (150, 400), (400, 2000), (2000, 6000), (6000, 20000)]


def ffmpeg(*args, data=None):
    try:
        result = subprocess.run(["ffmpeg", "-hide_banner", *(["-nostdin"] if data is None else []), *map(str, args)],
                                input=data, capture_output=True)
    except FileNotFoundError:
        sys.exit("ERROR: ffmpeg was not found. Install it and try again.")
    if result.returncode:
        sys.exit("ERROR ffmpeg: " + result.stderr.decode("utf-8", "replace")[-400:])
    return result


def read(path):
    raw = ffmpeg("-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", RATE, "-f", "f32le", "-").stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if x.size < RATE // 10 or not np.any(x):
        sys.exit(f"ERROR: {path} is empty, silent or shorter than 0.1 seconds")
    return x


def loudness(path):
    """(LUFS, true peak). LUFS is None when the sound is too short to measure."""
    log = ffmpeg("-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode("utf-8", "replace")
    summary = log[log.rfind("Summary:"):]
    i, peak = re.search(r"I:\s+(-?[\d.]+) LUFS", summary), re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    lufs = float(i.group(1)) if i else None
    return (None if lufs is None or lufs <= -69 else lufs), (float(peak.group(1)) if peak else None)


def band_shares(x):
    n = 4096
    x = np.pad(x, (0, max(0, n - x.size)))
    power = np.zeros(n // 2 + 1)
    for start in range(0, x.size - n + 1, n // 2):
        power += np.abs(np.fft.rfft(x[start:start + n] * np.hanning(n))) ** 2
    freq = np.fft.rfftfreq(n, 1 / RATE)
    total = power[(freq >= 20) & (freq < 20000)].sum() or 1.0
    return [100 * power[(freq >= low) & (freq < high)].sum() / total for low, high in BANDS]


def hits(x):
    """Rises of 6 dB over the previous 60 ms, within 30 dB of the peak, at least 60 ms apart."""
    step = RATE // 100
    e = 10 * np.log10(np.mean(x[:x.size // step * step].reshape(-1, step) ** 2, axis=1) + 1e-10)
    floor, count, last = e.max() - 30, 0, -99
    for i in range(e.size):
        before = e[max(0, i - 6):i].mean() if i else -100
        if e[i] > floor and e[i] - before > 6 and i - last >= 6:
            count, last = count + 1, i
    return count


def stats(paths):
    names = "  ".join(f"{low}-{high}" for low, high in BANDS)
    print(f"file | seconds | LUFS | peak dB | hits/s | energy share % ({names} Hz)")
    for path in paths:
        x = read(path)
        lufs, peak = loudness(path)
        seconds = x.size / RATE
        print(f"{Path(path).name} | {seconds:.2f} | {'-' if lufs is None else f'{lufs:.1f}'} | "
              f"{'-' if peak is None else f'{peak:.1f}'} | {hits(x) / seconds:.1f} | "
              + "  ".join(f"{share:.0f}" for share in band_shares(x)))


def pair(old, new, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    parts = []
    for path in (old, new):
        x = read(path).astype(np.float64)
        lufs, _ = loudness(path)
        level = lufs if lufs is not None else 20 * np.log10(np.sqrt(np.mean(x ** 2)))
        parts.append(x * 10 ** ((-20 - level) / 20))
    top = max(np.abs(p).max() for p in parts)
    if top > 0.9:  # turn both down together so they stay equal
        parts = [p * 0.9 / top for p in parts]
    gap = np.zeros(int(RATE * 1.5))
    for name, (first, second) in (("order-1.wav", parts), ("order-2.wav", parts[::-1])):
        data = np.concatenate([first, gap, second]).astype(np.float32).tobytes()
        ffmpeg("-v", "error", "-y", "-f", "f32le", "-ar", RATE, "-ac", "1", "-i", "-",
               "-c:a", "pcm_s16le", folder / name, data=data)
        print(f"{folder / name}: first 0-{first.size / RATE:.1f} s, second from {(first.size + gap.size) / RATE:.1f} s")


def masking(speech, mix):
    s, m = read(speech).astype(np.float64), read(mix).astype(np.float64)
    n = min(s.size, m.size)
    s, m = s[:n], m[:n]
    if np.corrcoef(s, m)[0, 1] < 0.8:
        sys.exit("ERROR: speech and mix are not aligned, or the music is too loud. This method cannot measure them.")
    s = s * (m @ s) / (s @ s)
    step = RATE // 20

    def db(x):
        return 10 * np.log10(np.mean(x[:n // step * step].reshape(-1, step) ** 2, axis=1) + 1e-12)

    speech_db, effect_db = db(s), db(m - s)
    moments = [i for i in range(speech_db.size)
               if speech_db[i] > speech_db.max() - 20 and effect_db[i] > speech_db[i] - 6]
    for i in moments:
        print(f"{i / 20:.2f} s: speech {speech_db[i]:.1f} dB, effect {effect_db[i]:.1f} dB")
    print(f"{len(moments)} moments of 50 ms. Three or more in a row are a real masking candidate.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "stats":
        stats(a[1:])
    elif len(a) == 4 and a[0] == "pair":
        pair(*a[1:])
    elif len(a) == 3 and a[0] == "masking":
        masking(*a[1:])
    else:
        sys.exit(__doc__)
