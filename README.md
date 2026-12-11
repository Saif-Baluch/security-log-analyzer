# Security Log Analyzer and Automated Alert System

A Python tool that reads security log CSV files, checks them, applies rules and raises alerts.


## Requirements and installation

- Python 3 on Linux, macOS or Windows (tested with Python 3.12.3)
- Only the Python standard library is used. There is nothing to install (no `pip install` step)
- Installation: unzip the folder and open a terminal inside it (the folder that contains `main.py`, `src` and `data`)

## Folder contents

- `main.py` : the one entry point of the whole project (in the project root)
- `src/csv_reader.py` : Part 1, CSV reader
- `src/validation.py` : Part 2, row validation
- `src/normalization.py` : Part 3, common event structure
- `src/config.py` : settings for the rules (thresholds, time windows)
- `src/rules.py` : Parts 4 and 5, detection rules (R1, R2 so far)
- `data/sample_logs.csv` : synthetic sample log file (contains a few deliberately bad rows)
- `tests/` : unittest tests, one file per part

## Data format and data dictionary

The input is a CSV file with this header (the header must match exactly, in this order):

    timestamp,source,event_type,username,source_ip,message

| Column | Meaning | Example |
|---|---|---|
| timestamp | When the event happened. Format `YYYY-MM-DD HH:MM:SS`, 24-hour clock. No time zone is stored, so all rows are assumed to use the same one | `2026-11-20 09:00:01` |
| source | Which system or application wrote the log line | `auth`, `app`, `sys` |
| event_type | What happened. Allowed values: `login_success`, `login_failed`, `logout`, `access_denied`, `file_access`, `sudo_command`, `user_created`, `group_add_admin`. Any other value is rejected | `login_failed` |
| username | The account the event belongs to. Compared in lowercase | `ali` |
| source_ip | Address the event came from. May be empty. | `192.168.1.10` |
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
    ALERT R1: ahmed had 5 failed logins within 300 seconds
    ALERT R2: ahmed logged in successfully after 5 failed attempts

## Detection rules

| ID | Name | What it detects |
|---|---|---|
| R1 | Repeated failed logins | 5 or more `login_failed` events of one user within 300 seconds |
| R2 | Successful login after failures | A `login_success` of a user after at least 3 failed logins of the same user in the previous 600 seconds |

How the time window works:

- **R1 and R4:** the events of one user (R1) or one source IP (R4) are put in time order. Starting from one event, the program counts the following events that happened at most the window length later. The limit is inclusive: exactly 300 seconds still counts, 301 seconds does not. If the count reaches the threshold, one alert is raised for the whole group and counting restarts after that group, so one burst gives one alert and not many repeated ones. Otherwise the start moves to the next event.
- **R2:** for each successful login, the program looks at the failed logins of the same user in the 600 seconds before it (inclusive). If there are at least 3, an alert is raised. After any successful login the failure history of that user is cleared, so a second login right after does not repeat the alert.

## Configuration

All thresholds and time windows are in `DEFAULT_CONFIG` in `src/config.py`. Change the numbers there to make a rule more or less strict.

## Tests

    python3 main.py --test

or, with the standard tool directly:

    python3 -m unittest discover -s tests

The tests also run with `pytest tests` if pytest is installed.

Result: 29 tests, all passed.

## Parts

### Part 1: CSV Reader (done)

- Turns every row into a dictionary (timestamp, source, event_type, username, source_ip, message)
- Clear error messages for a missing file or a wrong header (a refused file never has its content shown in the error)
- Empty files, short rows and records that are not valid CSV do not crash the program

### Part 2: Validation (done)

- Checks required fields, timestamp format, known event types and column count
- Rejected rows are listed with line number and reason, never silently dropped
- A record that is not valid CSV (for example one huge field) is rejected as "unreadable record"
- Accepted and rejected counters

### Part 3: Normalization (done)

- Common structure: timestamp (datetime), source, event_type, username, source_ip, message, line number, raw line
- Usernames and event types are lowercased, extra spaces removed
- Events sorted by time, line number kept for evidence later

### Part 4: Rule R1, Repeated Failed Logins (done)

- R1: 5 failed logins for one user within 300 seconds
- Threshold and window are set in `DEFAULT_CONFIG` in `src/config.py`
- Sliding window search that handles exact boundary values

### Part 5: Rule R2, Success After Failures (done)

- R2: successful login after at least 3 failures within 600 seconds
- A success resets the failure history of that user so it does not repeat
- R1 keeps working next to R2

## Privacy and security

- Only synthetic data is used. Do not add real logs, passwords or tokens
- The program only reads the input file as data. Nothing from a log is ever executed
- When a whole file is refused (wrong header, not text), the error does not show the file content. For a rejected row the program shows only the line number and the reason (for a bad timestamp or event type, also that one value)
- Usernames and IP addresses are written to the output as they are, because the data is synthetic. With real logs they should be masked or redacted before the results are shared

## Limitations right now

- Only rules R1 and R2 exist so far
- Alerts are plain text lines without ID, severity or evidence
- Rules use fixed thresholds, so harmless unusual activity can raise false positives and slow or spread-out attacks can be missed
- R1 and R2 follow one username at a time; R4 follows one source IP at a time. Attacks that spread over many users or IPs are not combined
- The data is synthetic (about 130 rows, one log format, no time zone), so results do not represent real-world accuracy
- Only the exact CSV columns listed in the data dictionary are supported; a file with a different header is refused
- A file that is not valid UTF-8 is refused as a whole, because the program cannot tell which bytes are wrong

