"""Run repeatable QA checks for dashboard values and stale-reading logic."""
import csv
import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from build_dashboard import parse_time, STALE_AFTER_HOURS, validate_input_rows

def is_stale(timestamp, reference_time, threshold_hours=STALE_AFTER_HOURS):
    age = (reference_time - parse_time(timestamp)).total_seconds() / 3600
    return age > threshold_hours

class DashboardQATests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "practice-data.csv").open(newline="", encoding="utf-8-sig") as f:
            cls.source = list(csv.DictReader(f))
        with (ROOT / "dashboard_data.csv").open(newline="", encoding="utf-8-sig") as f:
            cls.output = list(csv.DictReader(f))

    def test_01_normal_display_matches_source(self):
        self.assertEqual(len(self.source), len(self.output))
        for source, shown in zip(self.source, self.output):
            self.assertEqual(source["timestamp"], shown["display_timestamp"])
            self.assertEqual(source["sensor_id"], shown["sensor_id"])
            self.assertEqual(str(int(source["watts"])), shown["display_watts"])
            self.assertEqual(str(int(source["voltage"])), shown["display_voltage"])

    def test_02_empty_input_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no sensor readings"):
            validate_input_rows([])

    def test_03_invalid_negative_watts_is_rejected(self):
        bad_reading = {"timestamp":"2026-01-01T08:00:00Z",
                       "sensor_id":"SENSOR-TEST","watts":-5,"voltage":5,"status":"open"}
        with self.assertRaisesRegex(ValueError, "Watts must be zero or greater"):
            validate_input_rows([bad_reading])

    def test_04_stale_reading_is_flagged(self):
        reference = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        old = "2026-01-01T08:00:00Z"
        recent = "2026-01-01T11:00:00Z"
        self.assertTrue(is_stale(old, reference))
        self.assertFalse(is_stale(recent, reference))

if __name__ == "__main__":
    unittest.main(verbosity=2)
