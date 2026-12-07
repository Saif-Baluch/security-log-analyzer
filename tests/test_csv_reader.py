import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from csv_reader import FIELDS, read_rows

GOOD_ROW = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "192.168.1.10", "Login ok"]


def write_temp_csv(directory, text):
    path = os.path.join(directory, "logs.csv")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


def test_part1_empty_file():
    with tempfile.TemporaryDirectory() as directory:
        assert read_rows(write_temp_csv(directory, "")) == []


def test_part1_missing_file():
    try:
        read_rows("does_not_exist.csv")
    except FileNotFoundError:
        return
    raise AssertionError("expected FileNotFoundError")


def test_part1_wrong_header():
    with tempfile.TemporaryDirectory() as directory:
        path = write_temp_csv(directory, "a,b,c\n1,2,3\n")
        try:
            read_rows(path)
        except ValueError:
            return
    raise AssertionError("expected ValueError")


def test_part1_row_count_and_values():
    text = ",".join(FIELDS) + "\n" + ",".join(GOOD_ROW) + "\n" + ",".join(GOOD_ROW) + "\n"
    with tempfile.TemporaryDirectory() as directory:
        rows = read_rows(write_temp_csv(directory, text))
    assert len(rows) == 2
    assert rows[0]["username"] == "ali"
    assert rows[0]["event_type"] == "login_success"


def test_part1_short_row_does_not_crash():
    text = ",".join(FIELDS) + "\n2026-11-20 09:00:01,auth\n"
    with tempfile.TemporaryDirectory() as directory:
        rows = read_rows(write_temp_csv(directory, text))
    assert len(rows) == 1
    assert rows[0]["username"] == ""


def test_part1_header_only_file():
    with tempfile.TemporaryDirectory() as directory:
        assert read_rows(write_temp_csv(directory, ",".join(FIELDS) + "\n")) == []
