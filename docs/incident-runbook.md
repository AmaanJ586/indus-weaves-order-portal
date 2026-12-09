# Incident Response Runbook — Indus Weaves Exports Order Portal

**Author:** Amaan Jahangir
**Scope:** Sample order portal, isolated lab only (`192.168.56.10:5000`). All data is fictional/generated.

## Roles

| Role | Responsibility |
|---|---|
| **Incident Responder** | First to investigate an alert. Confirms it's real, contains it, collects evidence. |
| **IT Lead (client contact)** | Indus Weaves Exports' point of contact. Approves containment actions that affect the live portal (e.g. taking it offline), kept informed throughout. |
| **Ezitech Mentor / Engagement Lead** | External escalation point for anything serious or unclear. Reviews the incident afterward. |

*In this lab engagement, all three roles are performed by the same person (the intern). In a real deployment these would be separate staff; the runbook is written so each role's responsibility is clear regardless of who holds it.*

## Evidence handling (applies to all incidents)

1. Do not restart or clear the portal/server until the relevant `access.log` lines have been copied out and saved (e.g. to `evidence/incidents/<date>/`).
2. Save: the triggering log lines, a screenshot of the detection rule's alert output, and a screenshot of the affected page/response if still reproducible.
3. Note the exact time (from the log, not memory) the alert fired and the time containment began — this is what the rehearsal log in Step 2 timestamps.
4. Keep evidence files read-only once saved; do not edit them after the fact.

## Incident 1 — IDOR / Unauthorized Order Access

**Detected by:** Rule 1 (`detection/rule1_idor_enumeration.py`) — 5+ distinct order IDs from one source within 60 seconds.

**Containment steps:**
1. Responder confirms the alert against `access.log`: which order IDs, which account/session, what status codes came back.
2. If any request returned `200` (meaning the fix in `app/app.py` was somehow bypassed or not deployed), treat as active data exposure: immediately invalidate the session (clear server-side sessions or rotate `app.secret_key`) and notify the IT Lead before continuing.
3. If all requests correctly returned `403` (the fix is working), this is a blocked attempt, not a breach — document it but no emergency action against the portal is needed.
4. Review whether the same source attempted other patterns (check Rule 2 and Rule 3 output for the same time window) — IDOR attempts are often chained with other probing.

**Communication:** Responder informs IT Lead within the same working session for any `200`-status finding (active exposure); a `403`-status finding (blocked attempt) is reported in the next regular check-in, not urgently.

---

## Incident 2 — SQL Injection via Order Search

**Detected by:** Rule 2 (`detection/rule2_injection_input.py`) — search query containing SQL syntax (quotes, `--`, `OR 1=1`, `DROP`, `UNION`, etc.).

**Containment steps:**
1. Responder checks the query string and the response: did the query return more rows than the user should see (indicates the vulnerable, unpatched code path), or was it rejected/empty (indicates the parameterized-query fix is working)?
2. If data was returned beyond the user's own records, treat as an active exfiltration event: note exactly which records were exposed by re-running the same query safely as admin to compare, then notify IT Lead immediately.
3. If the result was empty/safe, log the attempt; no emergency containment needed, but flag the source for closer watching (did it also trip Rule 1 or Rule 3?).
4. Do not attempt to "clean" the database — the fix is at the code level (parameterized queries), not the data; if no code regression is found, no DB changes are needed.

**Communication:** Any successful injection (data returned beyond scope) is reported to the IT Lead the same day. A safely blocked attempt is logged and mentioned in the weekly summary.

---

## Incident 3 — Admin Page Probing

**Detected by:** Rule 3 (`detection/rule3_admin_probe.py`) — 2+ `403` responses on `/admin` from one source within 2 minutes.

**Containment steps:**
1. Responder confirms the source never actually reached the admin panel (check for any `200` on `/admin` from the same source around the same time — that would indicate a successful admin compromise, a far more serious event).
2. If only `403`s are seen: this is a blocked probing attempt. Log it, no urgent containment needed.
3. If a `200` is seen on `/admin` from a non-admin source: treat as a confirmed breach — this would mean either a credential compromise or a bug reintroducing the access-control bypass. Escalate immediately to the Ezitech Mentor and notify the IT Lead; consider taking the portal offline until investigated.

**Communication:** A confirmed `200` breach is escalated immediately (same-session) to both IT Lead and Ezitech Mentor. Repeated `403`-only probing is noted and reviewed at the next regular check-in.

---

## Who to call (escalation path)

1. **Incident Responder** (you) — always first.
2. **IT Lead (client)** — for anything affecting the live portal, or any confirmed data exposure, regardless of incident type.
3. **Ezitech Mentor / Engagement Lead** — for anything that looks like a successful breach (not just a blocked attempt), or anything the Responder is unsure how to handle.

---

## Changes after rehearsal

A rehearsal of Incident 1 (IDOR) on 08 Dec 2026 — see `docs/rehearsal-log.md` — surfaced three gaps, now fixed below:

1. **Never trust a single rule alert as the full picture.** The rehearsal showed that Rule 1's 60-second cooldown can suppress a second, separate burst of order-ID requests if it happens shortly after an earlier (even benign) burst. In the rehearsal, this meant the actual blocked attack attempt never got its own alert — only the earlier, unrelated browsing burst did. **Fix:** Incident 1's containment steps now explicitly require manually reviewing the raw `access.log` around the alert's timestamp (not just reading the rule's alert text), specifically checking a window of at least 5 minutes before and after, for any additional bursts the rule's cooldown may have hidden.
2. **Specify the exact command to use.** The original runbook said "confirm the alert against access.log" without saying how. **Fix:** added the command below to each incident's containment steps.
3. **Define a cadence for non-urgent logging.** "Next regular check-in" was undefined. **Fix:** set as a fixed weekly review, every Monday, for all blocked/non-urgent attempts logged that week.

**Command to use when confirming an alert (added to all three incidents' containment steps):**
```bash
grep -A2 -B2 "<order id or path from the alert>" access.log
```
or, to see everything in a time window around an alert:
```bash
awk -v start="18:05:00" -v end="18:10:00" '$0 >= start && $0 <= end' access.log
```
(adjust the date/time portion to match the log's actual format)