# Security Log Analyzer and Automated Alert System

A Python tool that reads security log CSV files, checks them, applies rules and raises alerts.
The project is built in 12 parts. Each part is merged into this one project, with one `main.py` and one README.

**Current state: Parts 1 and 2 of 12 merged.**

## Requirements

Python 3 on Linux, macOS or Windows. No packages to install.

## Folder contents

- `main.py` : the one entry point of the whole project (in the project root)
- `src/csv_reader.py` : Part 1, CSV reader
- `src/validation.py` : Part 2, row validation
- `data/sample_logs.csv` : synthetic sample log file (contains a few deliberately bad rows)
- `tests/test_csv_reader.py` : tests for Part 1
- `tests/test_validation.py` : tests for Part 2

## How to run

Open a terminal inside this folder (the one that contains `src` and `data`), then:

    python3 main.py

Or on your own file:

    python3 main.py path/to/logs.csv

Output:

    Total rows read: 130
    Accepted: 125
    Rejected: 5
    Line 6: missing username
    Line 9: invalid timestamp '20-11-2026 09:31:00'
    Line 16: wrong number of columns (4)
    Line 17: empty line
    Line 27: unknown event_type 'teleport'

## Tests

    python3 main.py --test

Result: 11 tests, 0 failed.

## Parts

### Part 1: CSV Reader (done)

- Turns every row into a dictionary (timestamp, source, event_type, username, source_ip, message)
- Clear error messages for a missing file or a wrong header
- Empty files and short rows do not crash the program

### Part 2: Validation (done)

- Checks required fields, timestamp format, known event types and column count
- Rejected rows are listed with line number and reason, never silently dropped
- Accepted and rejected counters

## Limitations right now

- Accepted rows are not yet converted to one common format
- No rules and no alerts yet



## Data and privacy

Only synthetic data is used. Do not add real logs, passwords or tokens.
