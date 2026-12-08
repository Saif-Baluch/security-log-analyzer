"""Security Log Analyzer and Automated Alert System - main entry point.

Every new part adds its own module in src/ and is wired in here.
"""
import argparse
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_INPUT = os.path.join(BASE_DIR, "data", "sample_logs.csv")

sys.path.insert(0, os.path.join(BASE_DIR, "src"))
sys.path.insert(0, BASE_DIR)

from csv_reader import read_raw_rows  # Part 1 (reader)
from validation import validate_rows  # Part 2 (validation)


def run_tests():
    import importlib
    import pkgutil
    import tests

    failures = 0
    total = 0
    for info in sorted(pkgutil.iter_modules(tests.__path__), key=lambda m: m.name):
        module = importlib.import_module("tests." + info.name)
        names = sorted(n for n, v in vars(module).items() if n.startswith("test_") and callable(v))
        for name in names:
            total += 1
            try:
                getattr(module, name)()
                print("PASS " + name)
            except Exception as error:
                failures += 1
                print("FAIL " + name + ": " + repr(error))
    print("%d tests, %d failed" % (total, failures))
    return failures


def main():
    parser = argparse.ArgumentParser(description="Security Log Analyzer and Automated Alert System")
    parser.add_argument("input", nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--test", action="store_true", help="run all tests")
    args = parser.parse_args()

    if args.test:
        sys.exit(1 if run_tests() else 0)

    try:
        # Part 1: read the CSV
        rows = read_raw_rows(args.input)
        # Part 2: validate every row
        accepted, rejected = validate_rows(rows)
    except (FileNotFoundError, ValueError) as error:
        print("Error: " + str(error))
        sys.exit(1)

    print("Total rows read: %d" % len(rows))
    print("Accepted: %d" % len(accepted))
    print("Rejected: %d" % len(rejected))
    for line_no, reason in rejected:
        print("Line %d: %s" % (line_no, reason))


if __name__ == "__main__":
    main()
