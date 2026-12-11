"""Settings for the detection rules.

Change the numbers here to make a rule more or less strict.
"""

DEFAULT_CONFIG = {
    # Part 4, rule R1: repeated failed logins
    "failed_login_threshold": 5,
    "failed_login_window_seconds": 300,
    # Part 5, rule R2: successful login after failures
    "success_after_failures_min": 3,
    "success_after_failures_window_seconds": 600,
}
