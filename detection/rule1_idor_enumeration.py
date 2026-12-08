"""
Rule 1 - Repeated access to other users' order IDs (IDOR / enumeration pattern)

Plain-English description:
Flags a source that requests FIVE OR MORE DIFFERENT numeric order IDs
(e.g. /orders/1, /orders/7, /orders/23 ...) within a 60-second window.
A genuine user normally opens one or two orders they already know about;
someone probing for IDOR walks through many different IDs quickly to see
what comes back, whether or not the server lets them through.

Usage: python3 rule1_idor_enumeration.py access.log
"""
import sys
import re
from collections import defaultdict
from datetime import timedelta
from log_parser import parse_log

WINDOW_SECONDS = 60
THRESHOLD = 5
ORDER_PATH_RE = re.compile(r"^/orders/(\d+)$")


def run(log_path):
    events = []
    for e in parse_log(log_path):
        if e["method"] == "GET":
            m = ORDER_PATH_RE.match(e["path"])
            if m:
                e["order_id"] = m.group(1)
                events.append(e)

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
            distinct_ids = {x["order_id"] for x in window}
            if len(distinct_ids) >= THRESHOLD and (cooldown_until is None or e["timestamp"] > cooldown_until):
                alerts.append({
                    "ip": ip,
                    "start": window[0]["timestamp"],
                    "end": e["timestamp"],
                    "order_ids": sorted(distinct_ids, key=int),
                    "statuses": sorted({x["status"] for x in window}),
                })
                cooldown_until = e["timestamp"] + timedelta(seconds=WINDOW_SECONDS)
    return alerts


if __name__ == "__main__":
    log_path = sys.argv[1] if len(sys.argv) > 1 else "access.log"
    alerts = run(log_path)
    if not alerts:
        print("[Rule 1 - IDOR enumeration] No alerts.")
    for a in alerts:
        print(f"[Rule 1 - IDOR enumeration] ALERT: {a['ip']} requested "
              f"{len(a['order_ids'])} distinct order IDs ({', '.join(a['order_ids'])}) "
              f"between {a['start']} and {a['end']} (status codes seen: {a['statuses']})")