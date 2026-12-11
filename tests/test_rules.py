import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

from config import DEFAULT_CONFIG
from helpers import make_event, make_series
from rules import rule_failed_logins, rule_success_after_failures


class TestRules(unittest.TestCase):
    def test_part4_five_failures_in_window(self):
        hits = rule_failed_logins(make_series([0, 60, 120, 180, 240]), DEFAULT_CONFIG)
        self.assertEqual(len(hits), 1)
        self.assertEqual(len(hits[0]["events"]), 5)

    def test_part4_four_failures_no_alert(self):
        self.assertEqual(rule_failed_logins(make_series([0, 60, 120, 180]), DEFAULT_CONFIG), [])

    def test_part4_failures_spread_out(self):
        self.assertEqual(rule_failed_logins(make_series([0, 150, 300, 450, 600]), DEFAULT_CONFIG), [])

    def test_part4_boundary_exact_window(self):
        self.assertEqual(len(rule_failed_logins(make_series([0, 75, 150, 225, 300]), DEFAULT_CONFIG)), 1)

    def test_part4_boundary_just_outside_window(self):
        self.assertEqual(rule_failed_logins(make_series([0, 75, 150, 225, 301]), DEFAULT_CONFIG), [])

    def test_part4_users_counted_separately(self):
        events = make_series([0, 60, 120], username="ahmed") + make_series([30, 90, 150], username="sara")
        events.sort(key=lambda event: event["timestamp"])
        self.assertEqual(rule_failed_logins(events, DEFAULT_CONFIG), [])

    def test_part4_success_events_ignored(self):
        events = make_series([0, 10, 20, 30, 40], event_type="login_success")
        self.assertEqual(rule_failed_logins(events, DEFAULT_CONFIG), [])

    def test_part5_success_after_failures(self):
        events = make_series([0, 30, 60]) + [make_event(90, event_type="login_success", line=10)]
        hits = rule_success_after_failures(events, DEFAULT_CONFIG)
        self.assertEqual(len(hits), 1)
        self.assertEqual(len(hits[0]["events"]), 4)

    def test_part5_success_before_failures(self):
        events = [make_event(0, event_type="login_success", line=2)] + make_series([30, 60, 90])
        self.assertEqual(rule_success_after_failures(events, DEFAULT_CONFIG), [])

    def test_part5_success_outside_window(self):
        events = make_series([0, 30, 60]) + [make_event(700, event_type="login_success", line=10)]
        self.assertEqual(rule_success_after_failures(events, DEFAULT_CONFIG), [])

    def test_part5_too_few_failures(self):
        events = make_series([0, 30]) + [make_event(60, event_type="login_success", line=10)]
        self.assertEqual(rule_success_after_failures(events, DEFAULT_CONFIG), [])

    def test_part5_second_success_does_not_repeat(self):
        events = make_series([0, 30, 60]) + [
            make_event(90, event_type="login_success", line=10),
            make_event(100, event_type="login_success", line=11),
        ]
        self.assertEqual(len(rule_success_after_failures(events, DEFAULT_CONFIG)), 1)
