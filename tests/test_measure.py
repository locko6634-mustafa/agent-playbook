import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).parents[1] / "skills" / "sound-check" / "scripts" / "measure.py"
RATE = 48000


def tone(hertz, seconds, level=0.3):
    return level * np.sin(2 * np.pi * hertz * np.arange(int(RATE * seconds)) / RATE)


class MeasureTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, samples):
        path = self.root / name
        with wave.open(str(path), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        return str(path)

    def run_script(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout + result.stderr

    def test_energy_lands_in_the_right_band(self):
        row = self.run_script("stats", self.write("low.wav", tone(250, 2))).splitlines()[1].split(" | ")
        shares = [int(v) for v in row[-1].split()]
        self.assertGreaterEqual(shares[1], 98)

    def test_hits_per_second(self):
        beat = np.concatenate([tone(300, 0.05), np.zeros(int(RATE * 0.45))])
        row = self.run_script("stats", self.write("beat.wav", np.tile(beat, 8))).splitlines()[1].split(" | ")
        self.assertAlmostEqual(float(row[4]), 2.0, delta=0.3)

    def test_pair_makes_both_orders_equally_loud(self):
        quiet, loud = self.write("a.wav", tone(500, 2, 0.05)), self.write("b.wav", tone(500, 2, 0.5))
        self.run_script("pair", quiet, loud, str(self.root / "out"))
        for name in ("order-1.wav", "order-2.wav"):
            with wave.open(str(self.root / "out" / name)) as file:
                x = np.frombuffer(file.readframes(file.getnframes()), "<i2").astype(float)
            first, second = x[:RATE * 2], x[-RATE * 2:]
            self.assertAlmostEqual(np.std(first) / np.std(second), 1, delta=0.05)

    def test_masking_finds_the_covered_moment(self):
        speech = tone(300, 4, 0.2)
        effect = np.zeros_like(speech)
        effect[RATE * 2:int(RATE * 2.5)] = tone(1000, 0.5, 0.2)
        out = self.run_script("masking", self.write("s.wav", speech), self.write("m.wav", speech + effect))
        self.assertIn("2.00 s:", out)
        self.assertIn("10 moments", out)

    def test_silence_is_an_error(self):
        self.assertIn("ERROR", self.run_script("stats", self.write("zero.wav", np.zeros(RATE)), ok=False))


if __name__ == "__main__":
    unittest.main()
