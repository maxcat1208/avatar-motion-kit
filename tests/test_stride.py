"""Run from the kit root with python -m unittest discover -s tests."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills" / "avatar-motion-review"
sys.path.insert(0, str(ROOT / "scripts"))
from check_stride import audit
from check_contact import measure


class StrideTest(unittest.TestCase):
    def test_recorded_regression(self):
        for name, exitcode in [("before", 1), ("after", 0)]:
            out = subprocess.run([sys.executable, str(ROOT / "scripts/check_stride.py"),
                                  str(ROOT / "references" / (name + ".json")),
                                  "--max-acceleration", "10000", "--max-contact-error", ".001"],
                                 text=True, capture_output=True)
            self.assertEqual(out.returncode, exitcode, out.stderr)
            metrics = json.loads(out.stdout)
            self.assertEqual(metrics["stance_error"], 0)
            self.assertEqual(metrics["forward_rebound"] > 0, name == "before")

    def test_wrap_at_zero(self):
        data = dict(knee=[1]+[0]*99, period=2)
        row = audit(data)
        self.assertEqual(row["peak_phase"], 0)
        self.assertEqual(row["peak_acceleration"], 5000)
        self.assertEqual(row["forward_rebound"], 1)

    def test_contact(self):
        sample = json.loads((ROOT / "references/contacts.json").read_text())
        self.assertEqual(measure(sample)["pairs"], 64)
        self.assertLess(measure(sample)["max_drift"], .00001)
        for i, row in enumerate(sample):
            for point in row:
                if point:
                    point["point"][2] += i * .01
        self.assertGreater(measure(sample)["max_drift"], .01)

    def test_roll_and_lift(self):
        def foot(k, x):
            return dict(pivot=k, point=[x, 0, 0])
        rows = [[foot("heel", 0)], [foot("toe", 1)], [None], [foot("toe", 3)]]
        with self.assertRaises(ValueError):
            measure(rows)
        self.assertEqual(measure(rows + [rows[-1]])["max_drift"], 0)

    def test_invalid(self):
        for invalid in [dict(knee=[0]*39), dict(knee=[float("nan")]*50),
                        dict(period=-1), dict(stance=[True]*100, sole=[0]*99)]:
            with self.assertRaises(ValueError):
                audit({**dict(knee=[0]*100, period=1), **invalid})


if __name__ == "__main__":
    unittest.main()
