# Task 4: Detection Rules, False Positives & Tuning

## Summary of Detection Scripts (`detection/`)
- `log_parser.py`: Strips ANSI color codes from Flask/Werkzeug log lines and extracts IP, timestamp, HTTP method, path, query string, and status code.
- `rule1_idor_enumeration.py`: Flags when one source IP requests 5 or more distinct `/orders/<id>` IDs within 60 seconds (with a 60-second cooldown).
- `rule2_injection_input.py`: Flags suspicious SQL/injection-style characters or keywords in `/orders` query strings.
- `rule3_admin_probe.py`: Flags repeated `403` responses on `/admin` within a window (with a 120-second cooldown).
- `run_all_rules.py`: Runs all three rules on a log file and prints alert summaries.

## Normal vs. Attack Test Findings
- **Attack log (`access.log`):** Triggered all three rules—IDOR order ID requests, SQLi-style queries on `/orders`, and `403` `/admin` probes.
- **Normal log (`normal-run-output.txt`):** Rule 2 and Rule 3 reported no alerts, while Rule 1 triggered once during normal browsing (`11, 12, 20, 58, 45` within a few seconds).

## False Positives & Tuning Ideas
1. **Shared host IP (`192.168.56.1`) & fast normal browsing (Rule 1):**
   - All requests from the host share `192.168.56.1`, so opening 5 different orders quickly during normal work hits the 5-ID / 60-second threshold even on `200` responses.
   - **Tuning:** Raise the threshold (for example, 8–10 distinct order IDs in 60 seconds), prioritize `403` responses, or track by authenticated user/session when available.
2. **Cooldown windows (Rule 1 & Rule 3):**
   - A 60-second cooldown on Rule 1 can skip an alert if a normal burst happens right before an enumeration test; Rule 3's 120-second cooldown groups repeated `/admin` `403`s into a single alert.
   - **Tuning:** Adjust window and cooldown lengths based on how fast probes happen and how detailed alert grouping should be.
3. **Query decoding & `200` responses on SQLi probes (Rule 2):**
   - Suspicious strings in query parameters are flagged even if the app returns `200`, showing the payload reached the endpoint parameter.
   - **Tuning:** Keep patterns specific to SQL/injection syntax to avoid flagging normal search words, and use `unquote_plus` if `+` should be treated as spaces.