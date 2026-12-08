import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

from csv_reader import FIELDS, read_rows

GOOD_ROW = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "192.168.1.10", "Login ok"]


def write_temp_csv(directory, text):
    path = os.path.join(directory, "logs.csv")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


class TestCsvReader(unittest.TestCase):
    def test_part1_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(read_rows(write_temp_csv(directory, "")), [])

    def test_part1_header_only_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(read_rows(write_temp_csv(directory, ",".join(FIELDS) + "\n")), [])

    def test_part1_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            read_rows("does_not_exist.csv")

    def test_part1_wrong_header(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp_csv(directory, "a,b,c\n1,2,3\n")
            with self.assertRaises(ValueError):
                read_rows(path)

    def test_part1_row_count_and_values(self):
        text = ",".join(FIELDS) + "\n" + ",".join(GOOD_ROW) + "\n" + ",".join(GOOD_ROW) + "\n"
        with tempfile.TemporaryDirectory() as directory:
            rows = read_rows(write_temp_csv(directory, text))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["username"], "ali")
        self.assertEqual(rows[0]["event_type"], "login_success")

    def test_part1_short_row_does_not_crash(self):
        text = ",".join(FIELDS) + "\n2026-11-20 09:00:01,auth\n"
        with tempfile.TemporaryDirectory() as directory:
            rows = read_rows(write_temp_csv(directory, text))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["username"], "")

    def test_part1_oversized_field_does_not_crash(self):
        huge = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "1.1.1.1", "A" * 200000]
        text = ",".join(FIELDS) + "\n" + ",".join(huge) + "\n" + ",".join(GOOD_ROW) + "\n"
        with tempfile.TemporaryDirectory() as directory:
            rows = read_rows(write_temp_csv(directory, text))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["username"], "ali")

    def test_part1_wrong_header_does_not_echo_file_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp_csv(directory, "root:x:0:0:secret-line\nmore\n")
            with self.assertRaises(ValueError) as caught:
                read_rows(path)
        self.assertNotIn("secret-line", str(caught.exception))
