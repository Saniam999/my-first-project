import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core import (
    clean_title,
    validate_recurrence,
    reminder_schedule,
    next_reminder,
    parse_iso_datetime
)

class CoreTests(unittest.TestCase):

    def setUp(self):
        self.start = datetime(
            2026, 12, 30, 8, 0, tzinfo=timezone.utc
        )

    def test_title(self):
        self.assertEqual(clean_title(" تماس   با علی "), "تماس با علی")

    def test_empty_title(self):
        with self.assertRaises(ValueError):
            clean_title(" ")

    def test_recurrence(self):
        self.assertEqual(
            validate_recurrence("custom", 3), ("custom", 3)
        )

    def test_invalid_recurrence(self):
        with self.assertRaises(ValueError):
            validate_recurrence("hourly", 1)

    def test_schedule(self):
        result = reminder_schedule(self.start, 20, 3)
        self.assertEqual(
            [x.minute for x in result], [0, 20, 40]
        )

    def test_next(self):
        self.assertEqual(
            next_reminder(self.start, 20, 3, 1),
            datetime(2026, 12, 30, 8, 20, tzinfo=timezone.utc)
        )

    def test_finished(self):
        self.assertIsNone(
            next_reminder(self.start, 20, 3, 3)
        )

    def test_naive_time(self):
        with self.assertRaises(ValueError):
            reminder_schedule(datetime(2026, 12, 30, 8), 20, 3)

    def test_timezone(self):
        result = parse_iso_datetime("2026-12-30T09:00:00+01:00")
        self.assertEqual(result, self.start)

if __name__ == "__main__":
    unittest.main(verbosity=2)
