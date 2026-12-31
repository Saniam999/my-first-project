import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core import normalize_clock

class ClockTests(unittest.TestCase):

    def test_valid_times(self):
        cases = {
            "ساعت ۸ صبح": "0800",
            "۸:۳۰ صبح": "0830",
            "۸ شب": "2000",
            "۲۰:۱۵": "2015",
            "۰۹:۰۵": "0905",
            "0800": "0800",
            "23:59": "2359",
            "۱۲ ظهر": "1200",
            "۱۲ شب": "0000",
            "8:00": "0800",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(normalize_clock(value), expected)

    def test_invalid_times(self):
        for value in ["25:00", "08:60", "8", "abc"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_clock(value)

if __name__ == "__main__":
    unittest.main(verbosity=2)
