# Security Log Analyzer and Automated Alert System

A Python tool that reads security log CSV files, checks them, applies rules and raises alerts.
The project is built in 12 parts. Each part is merged into this one project, with one `main.py` and one README.

**Current state: Part 1 of 12 merged.**

## Requirements

Python 3 on Linux, macOS or Windows. No packages to install.

## Folder contents

- `main.py` : the one entry point of the whole project (in the project root)
- `src/csv_reader.py` : Part 1, CSV reader
- `data/sample_logs.csv` : synthetic sample log file (contains a few deliberately bad rows)
- `tests/test_csv_reader.py` : tests for Part 1

## How to run

Open a terminal inside this folder (the one that contains `src` and `data`), then:

    python3 main.py

Or on your own file:

    python3 main.py path/to/logs.csv

Output:

    Total rows read: 130
    Row 1: {'timestamp': '2026-11-20 09:00:01', 'source': 'auth', 'event_type': 'login_success', 'username': 'ali', 'source_ip': '192.168.1.10', 'message': 'Login ok'}
    Row 2: {'timestamp': '2026-11-20 09:02:10', 'source': 'auth', 'event_type': 'login_failed', 'username': 'usman', 'source_ip': '192.168.1.30', 'message': 'Bad password'}
    Row 3: {'timestamp': '2026-11-20 09:03:45', 'source': 'auth', 'event_type': 'login_success', 'username': 'usman', 'source_ip': '192.168.1.30', 'message': 'Login ok'}

## Tests

    python3 main.py --test

Result: 6 tests, 0 failed.

## Parts

### Part 1: CSV Reader (done)

- Turns every row into a dictionary (timestamp, source, event_type, username, source_ip, message)
- Clear error messages for a missing file or a wrong header
- Empty files and short rows do not crash the program

## Limitations right now

- Rows are not checked. Bad rows are read as they are
- No rules and no alerts yet

## Next part

Part 2 checks every row and reports the bad ones with a reason.

## Data and privacy

Only synthetic data is used. Do not add real logs, passwords or tokens.
