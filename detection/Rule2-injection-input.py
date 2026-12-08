"""
Rule 2 - Injection-style input in search/query parameters

Plain-English description:
Flags any request whose query string (e.g. the ?q= search box) contains
classic SQL-injection indicators: a stray quote, SQL keywords like OR/UNION/
SELECT/DROP used as their own words, a numeric tautology (e.g. 1=1), or a
comment marker (--). Genuine customer-name searches are plain words; attack
payloads carry this kind of SQL syntax instead.

Usage: python3 rule2_injection_input.py access.log
"""
import sys
import re
from log_parser import parse_log

SUSPICIOUS_RE = re.compile(
    r"('|--|;|\bunion\b|\bselect\b|\bdrop\b|\bor\b\s*\d+\s*=\s*\d+|\bsleep\s*\()",
    re.IGNORECASE,
)


def run(log_path):
    alerts = []
    for e in parse_log(log_path):
        if e["query"] and SUSPICIOUS_RE.search(e["query"]):
            alerts.append(e)
    return alerts


if __name__ == "__main__":
    log_path = sys.argv[1] if len(sys.argv) > 1 else "access.log"
    alerts = run(log_path)
    if not alerts:
        print("[Rule 2 - Injection input] No alerts.")
    for a in alerts:
        print(f"[Rule 2 - Injection input] ALERT: {a['ip']} at {a['timestamp']} "
              f"sent suspicious query on {a['path']}: \"{a['query']}\" (status {a['status']})")