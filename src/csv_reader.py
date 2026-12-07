"""Part 1: CSV reader.

Reads a security log CSV file and turns every row into a dictionary.
"""
import csv
import os

FIELDS = ["timestamp", "source", "event_type", "username", "source_ip", "message"]


def read_rows(path):
    if not os.path.isfile(path):
        raise FileNotFoundError("input file not found: " + path)
    records = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            return records
        if [cell.strip().lower() for cell in header] != FIELDS:
            raise ValueError("unexpected header: " + ",".join(header))
        for row in reader:
            padded = list(row) + [""] * (len(FIELDS) - len(row))
            records.append(dict(zip(FIELDS, [cell.strip() for cell in padded[: len(FIELDS)]])))
    return records
