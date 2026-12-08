"""CSV reader (Part 1, extended in Part 2).

read_raw_rows : (line number, raw cells) for every data row. Used by validation (Part 2).
read_rows     : every row as a dictionary. This is the Part 1 reader.
"""
import csv
import os

FIELDS = ["timestamp", "source", "event_type", "username", "source_ip", "message"]


def read_raw_rows(path):
    if not os.path.isfile(path):
        raise FileNotFoundError("input file not found: " + path)
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            return rows
        if [cell.strip().lower() for cell in header] != FIELDS:
            raise ValueError("unexpected header: " + ",".join(header))
        for row in reader:
            rows.append((reader.line_num, row))
    return rows


def read_rows(path):
    records = []
    for _line_no, row in read_raw_rows(path):
        padded = list(row) + [""] * (len(FIELDS) - len(row))
        records.append(dict(zip(FIELDS, [cell.strip() for cell in padded[: len(FIELDS)]])))
    return records
