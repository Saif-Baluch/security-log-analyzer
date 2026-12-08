"""Part 3: normalization.

Turns accepted rows into one common event structure, sorted by time.
"""
from csv_reader import read_raw_rows
from validation import parse_timestamp, validate_rows


def normalize(accepted):
    events = []
    for item in accepted:
        record = item["record"]
        events.append(
            {
                "timestamp": parse_timestamp(record["timestamp"]),
                "source": record["source"].lower(),
                "event_type": record["event_type"].lower(),
                "username": record["username"].lower(),
                "source_ip": record["source_ip"],
                "message": record["message"],
                "line": item["line"],
                "raw": item["raw"],
            }
        )
    events.sort(key=lambda event: (event["timestamp"], event["line"]))
    return events


def load_events(path):
    rows = read_raw_rows(path)
    accepted, rejected = validate_rows(rows)
    return normalize(accepted), rejected, len(rows)
