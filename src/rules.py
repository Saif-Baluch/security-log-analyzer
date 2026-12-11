"""Detection rules.

Part 4 : R1, repeated failed logins by one user inside a time window.
Part 5 : R2, a successful login right after several failed attempts.
Every rule is a function (events, config) -> list of hits and is listed in RULES.
"""


RULE_NAMES = {
    "R1": "Repeated failed logins",
    "R2": "Successful login after failures",
}


def find_bursts(events, window_seconds, threshold):
    bursts = []
    total = len(events)
    start = 0
    end = 0
    while start < total:
        if end < start:
            end = start
        while end < total and (events[end]["timestamp"] - events[start]["timestamp"]).total_seconds() <= window_seconds:
            end += 1
        if end - start >= threshold:
            bursts.append(events[start:end])
            start = end
        else:
            start += 1
    return bursts


def rule_failed_logins(events, config):
    by_user = {}
    for event in events:
        if event["event_type"] == "login_failed":
            by_user.setdefault(event["username"], []).append(event)
    hits = []
    window = config["failed_login_window_seconds"]
    for user in sorted(by_user):
        for burst in find_bursts(by_user[user], window, config["failed_login_threshold"]):
            hits.append(
                {
                    "rule": "R1",
                    "entity": user,
                    "events": burst,
                    "message": "%s had %d failed logins within %d seconds" % (user, len(burst), window),
                }
            )
    return hits


def rule_success_after_failures(events, config):
    pending = {}
    hits = []
    window = config["success_after_failures_window_seconds"]
    needed = config["success_after_failures_min"]
    for event in events:
        user = event["username"]
        if event["event_type"] == "login_failed":
            pending.setdefault(user, []).append(event)
        elif event["event_type"] == "login_success":
            recent = [
                failure
                for failure in pending.get(user, [])
                if (event["timestamp"] - failure["timestamp"]).total_seconds() <= window
            ]
            if len(recent) >= needed:
                hits.append(
                    {
                        "rule": "R2",
                        "entity": user,
                        "events": recent + [event],
                        "message": "%s logged in successfully after %d failed attempts" % (user, len(recent)),
                    }
                )
            pending[user] = []
    return hits


RULES = [rule_failed_logins, rule_success_after_failures]


def run_rules(events, config):
    hits = []
    for rule in RULES:
        hits.extend(rule(events, config))
    return hits
