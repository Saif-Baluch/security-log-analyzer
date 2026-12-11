"""Security Log Analyzer and Automated Alert System - main entry point.

Every part has its own module in src/ and is wired in here.
"""
import argparse
import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_INPUT = os.path.join(DATA_DIR, "sample_logs.csv")

sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from config import DEFAULT_CONFIG  # Part 4 (settings)
from normalization import load_events  # Part 3 (uses Part 1 reader and Part 2 validation)
from rules import run_rules  # Parts 4 and 5 (detection rules)
from validation import TIME_FORMAT


def run_tests():
    suite = unittest.defaultTestLoader.discover(os.path.join(BASE_DIR, "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return len(result.failures) + len(result.errors)


def main():
    parser = argparse.ArgumentParser(description="Security Log Analyzer and Automated Alert System")
    parser.add_argument("input", nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--test", action="store_true", help="run all tests")
    args = parser.parse_args()

    if args.test:
        sys.exit(1 if run_tests() else 0)

    try:
        # Part 1 (read) + Part 2 (validate) + Part 3 (normalize), in one call
        events, rejected, total = load_events(args.input)
    except (FileNotFoundError, ValueError) as error:
        print("Error: " + str(error))
        sys.exit(1)

    print("Total rows read: %d" % total)
    print("Accepted: %d" % (total - len(rejected)))
    print("Rejected: %d" % len(rejected))
    for line_no, reason in rejected:
        print("Line %d: %s" % (line_no, reason))
    print("Normalized events: %d" % len(events))
    if events:
        first = events[0]
        print(
            "First event: %s | %s | %s | %s | line %d"
            % (
                first["timestamp"].strftime(TIME_FORMAT),
                first["username"],
                first["event_type"],
                first["source_ip"],
                first["line"],
            )
        )

    # Detection rules
    hits = run_rules(events, DEFAULT_CONFIG)
    for hit in hits:
        print("ALERT %s: %s" % (hit["rule"], hit["message"]))
    if not hits:
        print("No alerts")


if __name__ == "__main__":
    main()
