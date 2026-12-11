"""Small helpers shared by the test files."""
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from validation import TIME_FORMAT

TEST_BASE = datetime(2026, 11, 20, 9, 0, 0)


def make_event(seconds, username="ali", event_type="login_failed", source_ip="10.0.0.1", line=1):
    stamp = TEST_BASE + timedelta(seconds=seconds)
    raw = ",".join([stamp.strftime(TIME_FORMAT), "auth", event_type, username, source_ip, "test"])
    return {
        "timestamp": stamp,
        "source": "auth",
        "event_type": event_type,
        "username": username,
        "source_ip": source_ip,
        "message": "test",
        "line": line,
        "raw": raw,
    }


def make_series(offsets, **kwargs):
    return [make_event(offset, line=index + 2, **kwargs) for index, offset in enumerate(offsets)]
