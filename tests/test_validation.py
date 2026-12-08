import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from csv_reader import FIELDS, read_raw_rows
from validation import validate_rows

GOOD_ROW = ["2026-11-20 09:00:01", "auth", "login_success", "ali", "192.168.1.10", "Login ok"]


def write_temp_csv(directory, text):
    path = os.path.join(directory, "logs.csv")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


def test_part2_empty_file():
    with tempfile.TemporaryDirectory() as directory:
        assert read_raw_rows(write_temp_csv(directory, "")) == []


def test_part2_missing_file():
    try:
        read_raw_rows("does_not_exist.csv")
    except FileNotFoundError:
        return
    raise AssertionError("expected FileNotFoundError")


def test_part2_wrong_header():
    with tempfile.TemporaryDirectory() as directory:
        path = write_temp_csv(directory, "a,b,c\n1,2,3\n")
        try:
            read_raw_rows(path)
        except ValueError:
            return
    raise AssertionError("expected ValueError")


def test_part2_row_count():
    text = ",".join(FIELDS) + "\n" + ",".join(GOOD_ROW) + "\n" + ",".join(GOOD_ROW) + "\n"
    with tempfile.TemporaryDirectory() as directory:
        assert len(read_raw_rows(write_temp_csv(directory, text))) == 2


def test_part2_bad_rows_rejected_with_reasons():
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
    assert len(accepted) == 1
    assert len(rejected) == 7
    assert "timestamp" in reasons[3]
    assert "username" in reasons[4]
    assert "empty" in reasons[5]
    assert "columns" in reasons[6]
    assert "event_type" in reasons[7]
    assert "timestamp" in reasons[8]
    assert "columns" in reasons[9]
