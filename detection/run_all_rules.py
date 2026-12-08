"""
Runs all three detection rules against a given access log and prints every
alert together, grouped by rule.

Usage: python3 run_all_rules.py access.log
"""
import sys
import rule1_idor_enumeration as r1
import rule2_injection_input as r2
import rule3_admin_probe as r3


def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else "access.log"

    print("=== Rule 1: IDOR / order ID enumeration ===")
    a1 = r1.run(log_path)
    if not a1:
        print("No alerts.")
    for a in a1:
        print(f"ALERT: {a['ip']} requested {len(a['order_ids'])} distinct order IDs "
              f"({', '.join(a['order_ids'])}) between {a['start']} and {a['end']} "
              f"(status codes seen: {a['statuses']})")

    print("\n=== Rule 2: Injection-style input ===")
    a2 = r2.run(log_path)
    if not a2:
        print("No alerts.")
    for a in a2:
        print(f"ALERT: {a['ip']} at {a['timestamp']} sent suspicious query on "
              f"{a['path']}: \"{a['query']}\" (status {a['status']})")

    print("\n=== Rule 3: Admin page probing ===")
    a3 = r3.run(log_path)
    if not a3:
        print("No alerts.")
    for a in a3:
        print(f"ALERT: {a['ip']} was refused /admin {a['count']} times "
              f"between {a['start']} and {a['end']}")


if __name__ == "__main__":
    main()