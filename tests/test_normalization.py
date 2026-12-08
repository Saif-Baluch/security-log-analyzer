import os
import sys
import tempfile
import unittest
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

from csv_reader import FIELDS
from normalization import load_events, normalize
from validation import validate_rows

GOOD_ROW = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "192.168.1.10", "Login ok"]


def write_temp_csv(directory, text):
    path = os.path.join(directory, "logs.csv")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


class TestNormalization(unittest.TestCase):
    def test_part3_lowercase_and_sort(self):
        rows = [
            (3, ["2026-11-20 09:05:00", "AUTH", "Login_Failed", "  AHMED ", "10.0.0.5", "m"]),
            (2, ["2026-11-20 09:00:00", "auth", "login_success", "Ali", "1.1.1.1", "m"]),
        ]
        accepted, rejected = validate_rows(rows)
        events = normalize(accepted)
        self.assertEqual([event["username"] for event in events], ["ali", "ahmed"])
        self.assertEqual(events[1]["event_type"], "login_failed")
        self.assertEqual(events[0]["line"], 2)
        self.assertLess(events[0]["timestamp"], events[1]["timestamp"])

    def test_part3_timestamp_with_outer_spaces(self):
        rows = [(2, [" 2026-11-20 09:00:00 ", "auth", "login_success", "ali", "1.1.1.1", "m"])]
        accepted, rejected = validate_rows(rows)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(normalize(accepted)[0]["timestamp"], datetime(2026, 11, 20, 9, 0, 0))

    def test_part3_load_events_counts(self):
        text = ",".join(FIELDS) + "\n" + ",".join(GOOD_ROW) + "\nbroken,line\n" + ",".join(GOOD_ROW) + "\n"
        with tempfile.TemporaryDirectory() as directory:
            events, rejected, total = load_events(write_temp_csv(directory, text))
        self.assertEqual(total, 3)
        self.assertEqual(len(events), 2)
        self.assertEqual(len(rejected), 1)
