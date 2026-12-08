"""
Rule 3 - Admin page probing by a non-admin source

Plain-English description:
Flags a source that hits /admin and gets refused (403) two or more times
within a two-minute window. A legitimate admin logs in once and stays on
the page; repeated 403s on /admin mean someone without admin rights is
trying the page anyway.

Usage: python3 rule3_admin_probe.py access.log
"""
import sys
from collections import defaultdict
from datetime import timedelta
from log_parser import parse_log

WINDOW_SECONDS = 120
THRESHOLD = 2


def run(log_path):
    events = [e for e in parse_log(log_path)
              if e["path"] == "/admin" and e["status"] == 403]
    events.sort(key=lambda e: e["timestamp"])
    by_ip = defaultdict(list)
    for e in events:
        by_ip[e["ip"]].append(e)

    alerts = []
    for ip, evs in by_ip.items():
        window = []
        cooldown_until = None
        for e in evs:
            window = [x for x in window
                      if (e["timestamp"] - x["timestamp"]).total_seconds() <= WINDOW_SECONDS]
            window.append(e)
            if len(window) >= THRESHOLD and (cooldown_until is None or e["timestamp"] > cooldown_until):
                alerts.append({
                    "ip": ip,
                    "start": window[0]["timestamp"],
                    "end": e["timestamp"],
                    "count": len(window),
                })
                cooldown_until = e["timestamp"] + timedelta(seconds=WINDOW_SECONDS)
    return alerts


if __name__ == "__main__":
    log_path = sys.argv[1] if len(sys.argv) > 1 else "access.log"
    alerts = run(log_path)
    if not alerts:
        print("[Rule 3 - Admin probing] No alerts.")
    for a in alerts:
        print(f"[Rule 3 - Admin probing] ALERT: {a['ip']} was refused /admin "
              f"{a['count']} times between {a['start']} and {a['end']}")