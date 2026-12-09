# Rehearsal Log — Incident 1 (IDOR / Order ID Enumeration)

**Date:** 08 Dec 2026
**Responder:** Amaan Jahangir (all runbook roles performed solo, per the runbook's note)
**Source material:** `evidence/task-5/access.log` (traffic capture) and `evidence/task-5/sample-run-output.txt` (rule output), both generated in the same session.

## Step-by-step walkthrough

| Time | Step (per runbook) | What happened |
|---|---|---|
| 18:05:51–18:05:59 | *(attack traffic occurring)* | `sales1` session fetched order IDs 11, 12, 20, 58, 45, 4, 33 in quick succession — a mix of legitimate single-order lookups and a fast browsing burst. |
| 18:06:01–18:06:05 | *(attack traffic occurring)* | Same session then requested order IDs 8, 10, 13, 15, 18, 19 — all returned `403`, the deliberate IDOR enumeration attempt blocked by the Task 3 fix. |
| 18:06:06–18:06:13 | *(attack traffic occurring)* | Same session also sent two SQL injection payloads on `/orders?q=` and probed `/admin` four times (all `403`) — the full chained pattern from Task 2, replayed as a single rehearsal session. |
| Immediately after capture | **Responder confirms the alert against `access.log`** (runbook, Incident 1, step 1) | Ran `python3 run_all_rules.py ../evidence/task-5/access.log`, saved as `evidence/task-5/sample-run-output.txt`. Rule 1 showed **one** alert: IDs 11, 12, 20, 45, 58 (18:05:53–18:05:57, status 200). |
| Immediately after | **Check whether any request returned 200** (runbook step 2) | The Rule 1 alert itself showed only `200`s — which, read in isolation, looks like a non-issue (just normal browsing, matching the known Task 4 false positive). |
| Immediately after | *(gap identified)* | Manually re-checked the raw `access.log` rather than trusting the Rule 1 alert alone, and found the second burst (orders 8, 10, 13, 15, 18, 19, all `403`, 18:06:01–18:06:05) — this is the real IDOR attempt, and Rule 1 never alerted on it separately because its 60-second cooldown (triggered by the first, benign burst) was still active. |
| Immediately after | **Check whether the same source tried other patterns** (runbook step 4) | Reviewed Rule 2 and Rule 3 output: both fired in the same session (SQLi payloads at 18:06:06–07, admin probing at 18:06:08–13). This confirmed the IDOR attempt was part of a larger, chained attack session, not an isolated event. |
| Immediately after | **Document and communicate** (runbook step 3/communication) | Since every attack request in this session returned a safe status (`403` on IDOR/admin, safe empty result on SQLi), this was logged as a **fully blocked attempt** — no breach occurred, no emergency escalation needed. Noted for the next regular check-in rather than an urgent call to the IT Lead. |

## What was unclear during the walkthrough

1. **The runbook doesn't say which exact command to use** to "confirm the alert against access.log" — I had to decide myself to run `tail`/manually scroll the file rather than trust the rule output at face value. This should be made explicit.
2. **The biggest gap:** the runbook assumes one rule alert = one incident. In this rehearsal, a single attack session produced only one Rule 1 alert because of the cooldown, even though a second, more serious burst happened minutes later. Nothing in the runbook told me to double-check for this.
3. It also wasn't clear how long "the next regular check-in" (for non-urgent, blocked attempts) should be — the runbook doesn't name a cadence.

## Supporting comparison: normal traffic (no attack)

For contrast, a second capture of genuinely normal use only (`evidence/task-5/normal.log` / `evidence/task-5/normal-run-output.txt`, 18:27:03–18:27:45, all legitimate single-order views and one search) still triggered the same Rule 1 alert (IDs 11, 12, 20, 45, 58) purely from quick browsing — confirming this is a real, repeatable false positive, not a one-off from Task 4.