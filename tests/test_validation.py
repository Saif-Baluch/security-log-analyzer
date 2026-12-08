import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

from csv_reader import FIELDS, read_raw_rows
from validation import validate_rows

GOOD_ROW = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "192.168.1.10", "Login ok"]


def write_temp_csv(directory, text):
    path = os.path.join(directory, "logs.csv")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


class TestValidation(unittest.TestCase):
    def test_part2_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(read_raw_rows(write_temp_csv(directory, "")), [])

    def test_part2_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            read_raw_rows("does_not_exist.csv")

    def test_part2_wrong_header(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp_csv(directory, "a,b,c\n1,2,3\n")
            with self.assertRaises(ValueError):
                read_raw_rows(path)

    def test_part2_row_count(self):
        text = ",".join(FIELDS) + "\n" + ",".join(GOOD_ROW) + "\n" + ",".join(GOOD_ROW) + "\n"
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(len(read_raw_rows(write_temp_csv(directory, text))), 2)

    def test_part2_bad_rows_rejected_with_reasons(self):
        rows = [
            (2, list(GOOD_ROW)),
            (3, ["bad", "auth", "login_failed", "x", "1.1.1.1", "m"]),
            (4, [GOOD_ROW[0], "auth", "login_failed", "", "1.1.1.1", "m"]),
            (5, []),
            (6, ["a", "b"]),
            (7, [GOOD_ROW[0], "auth", "teleport", "x", "1.1.1.1", "m"]),
            (8, ["", "auth", "login_failed", "x", "1.1.1.1", "m"]),
            (9, GOOD_ROW + ["extra"]),
        ]
        accepted, rejected = validate_rows(rows)
        reasons = dict(rejected)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(len(rejected), 7)
        self.assertIn("timestamp", reasons[3])
        self.assertIn("username", reasons[4])
        self.assertIn("empty", reasons[5])
        self.assertIn("columns", reasons[6])
        self.assertIn("event_type", reasons[7])
        self.assertIn("timestamp", reasons[8])
        self.assertIn("columns", reasons[9])

    def test_part2_unreadable_record_is_rejected_not_crash(self):
        huge = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "1.1.1.1", "A" * 200000]
        text = ",".join(FIELDS) + "\n" + ",".join(huge) + "\n" + ",".join(GOOD_ROW) + "\n"
        with tempfile.TemporaryDirectory() as directory:
            rows = read_raw_rows(write_temp_csv(directory, text))
        accepted, rejected = validate_rows(rows)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(len(rejected), 1)
        self.assertIn("unreadable", rejected[0][1])
