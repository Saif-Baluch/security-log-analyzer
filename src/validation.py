"""Part 2: validation.

Checks every row and reports rejected rows with line number and reason.
"""
from datetime import datetime

from csv_reader import FIELDS

KNOWN_EVENTS = {
    "login_success",
    "login_failed",
    "logout",
    "access_denied",
    "file_access",
    "sudo_command",
    "user_created",
    "group_add_admin",
}
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_timestamp(text):
    return datetime.strptime(text.strip(), TIME_FORMAT)


def check_record(record):
    if not record["timestamp"]:
        return "missing timestamp"
    if not record["username"]:
        return "missing username"
    if not record["event_type"]:
        return "missing event_type"
    try:
        parse_timestamp(record["timestamp"])
    except ValueError:
        return "invalid timestamp '" + record["timestamp"] + "'"
    if record["event_type"].lower() not in KNOWN_EVENTS:
        return "unknown event_type '" + record["event_type"] + "'"
    return None


def validate_rows(rows):
    accepted = []
    rejected = []
    for line_no, row in rows:
        if row is None:
            rejected.append((line_no, "unreadable record (not valid CSV)"))
            continue
        if not row or all(not cell.strip() for cell in row):
            rejected.append((line_no, "empty line"))
            continue
        if len(row) != len(FIELDS):
            rejected.append((line_no, "wrong number of columns (" + str(len(row)) + ")"))
            continue
        record = dict(zip(FIELDS, [cell.strip() for cell in row]))
        reason = check_record(record)
        if reason:
            rejected.append((line_no, reason))
            continue
        accepted.append({"line": line_no, "record": record, "raw": ",".join(row)})
    return accepted, rejected
