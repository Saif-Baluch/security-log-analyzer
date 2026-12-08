# Security Log Analyzer and Automated Alert System

A Python tool that reads security log CSV files, checks every row, converts the valid rows into one common event structure, and reports exactly what was accepted and what was rejected.

## Requirements and installation

- Python 3 on Linux, macOS or Windows (tested with Python 3.12.3)
- Only the Python standard library is used. There is nothing to install (no `pip install` step)
- Installation: unzip the folder and open a terminal inside it (the folder that contains `main.py`, `src` and `data`)

## Folder contents

- `main.py` : the single entry point of the whole project (in the project root)
- `src/csv_reader.py` : CSV reading
- `src/validation.py` : row validation
- `src/normalization.py` : common event structure
- `data/sample_logs.csv` : synthetic sample log file (contains a few deliberately bad rows)
- `tests/` : unittest tests

## Data format and data dictionary

The input is a CSV file with this header (the header must match exactly, in this order):

    timestamp,source,event_type,username,source_ip,message

| Column | Meaning | Example |
|---|---|---|
| timestamp | When the event happened. Format `YYYY-MM-DD HH:MM:SS`, 24-hour clock. No time zone is stored, so all rows are assumed to use the same one | `2026-11-20 09:00:01` |
| source | Which system or application wrote the log line | `auth`, `app`, `sys` |
| event_type | What happened. Allowed values: `login_success`, `login_failed`, `logout`, `access_denied`, `file_access`, `sudo_command`, `user_created`, `group_add_admin`. Any other value is rejected | `login_failed` |
| username | The account the event belongs to. Compared in lowercase | `ali` |
| source_ip | Address the event came from. May be empty | `192.168.1.10` |
| message | Free text from the log. May be empty. It is stored as evidence and never used to make decisions | `Login ok` |

Missing values: `timestamp`, `username` and `event_type` must not be empty, otherwise the row is rejected and reported with its line number and the reason. Empty lines and rows with the wrong number of columns are rejected too.

Data source: all data in this project is synthetic (made up for the project). It contains a few deliberately bad rows so that error handling can be shown. No real logs, passwords or tokens are used.

## How to run

Open a terminal inside the project folder, then:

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
    Normalized events: 125
    First event: 2026-11-20 09:00:01 | ali | login_success | 192.168.1.10 | line 2

## Tests

    python3 main.py --test

or, with the standard tool directly:

    python3 -m unittest discover -s tests

The tests also run with `pytest tests` if pytest is installed.

Result: 17 tests, all passed.

## Features

**Reading**
- Turns every row into a dictionary (timestamp, source, event_type, username, source_ip, message)
- Clear error messages for a missing file or a wrong header (a refused file never has its content shown in the error)
- Empty files, short rows and records that are not valid CSV do not crash the program

**Validation**
- Checks required fields, timestamp format, known event types and column count
- Rejected rows are listed with line number and reason, never silently dropped
- A record that is not valid CSV (for example one huge field) is rejected as "unreadable record"
- Accepted and rejected counters

**Normalization**
- Common structure: timestamp (datetime), source, event_type, username, source_ip, message, line number, raw line
- Usernames and event types are lowercased, extra spaces removed
- Events sorted by time, line number kept for evidence later

## Privacy and security

- Only synthetic data is used. Do not add real logs, passwords or tokens
- The program only reads the input file as data. Nothing from a log is ever executed
- When a whole file is refused (wrong header, not text), the error does not show the file content. For a rejected row the program shows only the line number and the reason (for a bad timestamp or event type, also that one value)
- Usernames and IP addresses are written to the output as they are, because the data is synthetic. With real logs they should be masked or redacted before the results are shared

## Limitations

- No detection rules and no alerts yet
- The data is synthetic (about 130 rows, one log format, no time zone), so results do not represent real-world accuracy
- Only the exact CSV columns listed in the data dictionary are supported; a file with a different header is refused
- A file that is not valid UTF-8 is refused as a whole, because the program cannot tell which bytes are wrong