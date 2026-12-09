# Final Report: Security Engagement for the Indus Weaves Exports Order Portal

| | |
|---|---|
| **Client** | Indus Weaves Exports (fictional textile exporter, Faisalabad) |
| **Prepared for** | IT Lead, Indus Weaves Exports |
| **Prepared by** | Amaan Jahangir, Ezitech (Cyber Security) |
| **Engagement window** | 04 Dec 2026 to 18 Dec 2026 |
| **Target** | Sample order portal, isolated lab (`http://192.168.56.10:5000`) |
| **Data** | Generated sample data only. No real customer, order or person is involved. |

---

## 1. Executive summary

Indus Weaves Exports asked for a short, honest security test of its internal order-tracking portal: attack it the way a real attacker would, prove what breaks, fix it, and leave monitoring and a handover behind.

**What we found.** Two vulnerabilities, which chain together:

| # | Finding | Severity |
|---|---|---|
| F-1 | Any logged-in user can open any order by changing the number in the URL (broken access control / IDOR) | **High** |
| F-2 | The order search box can be abused to return the entire order table in one request (SQL injection), bypassing the rule that sales staff see only their own orders | **Critical** |

**What it means for the business.** A sales account with no special privileges, whether a curious employee or an attacker who has stolen one password, could copy the company's complete order book (every customer, product, quantity, amount and status) in a single request. 60 orders were exposed in the lab.

**What we did about it.** Both issues were fixed in the portal code. We re-ran the exact same attack requests after the fix: the order lookup now returns "403 access denied" and the search injection no longer returns other people's data (section 4).

**How you will notice it next time.** Three detection rules watch the portal access log for the attack patterns we used: repeated order-ID access, injection-style input in requests, and probing of admin pages (section 5). An incident runbook, rehearsed once on the lab, tells the team what to do when one fires (section 6).

**Recommended next step.** Deploy the fixed build, keep the detection rules running against the live access log, and have the IT lead walk through the runbook with the sales and dispatch leads once.

---

## 2. Scope and method

- **In scope:** the sample order portal and its generated data, running in an isolated VirtualBox lab owned by the tester.
- **Out of scope:** any real Indus Weaves system. Nothing was deployed to or tested against one.
- **Rules of engagement:** see [`scope-and-rules-of-engagement.md`](scope-and-rules-of-engagement.md).
- **Method:** logged in as a normal sales user (`sales1`) and tested what that account could reach that it should not. Each issue was proven with a request, the response, and the server log line.
- **Severity scale used:**

| Rating | Meaning |
|---|---|
| Critical | Whole data set exposed or system control gained, by any logged-in user, with little effort |
| High | Sensitive data exposed beyond the user's role, one record at a time or with effort |
| Medium | Limited exposure or needs unusual conditions |
| Low | Minor weakness, little direct impact |

---

## 3. Findings

### F-1: Broken access control (IDOR) on the order detail page: **High**

**Where:** `GET /orders/<order_id>`

**What is wrong.** The page checks that you are logged in but never checks that the order is yours. Any authenticated user can read any order by changing the number in the URL.

**Evidence.**

Request, sent as `sales1` (who does not own order 8):

```
GET /orders/8 HTTP/1.1
Host: 192.168.56.10:5000
Cookie: session=<sales1's session cookie>
```

Response (this should not have been returned):

```
Order #8
Customer: Silk Route Imports
Product: Cotton towels
Quantity: 693
Amount: 3082.8
Status: Packed
Date: 2026-11-23
Notes: Sample order (generated data)
```

Server log line:

```
192.168.56.1 - - [08/Dec/2026 ...] "GET /orders/8 HTTP/1.1" 200 -
```

Screenshots: [curl request](../evidence/task-2/idor-curl.png), [order page in browser](../evidence/task-2/idor-order-detail.png), [server log](../evidence/task-2/idor-server-log.png).

**Root cause.** `order_detail()` has an authentication check but no authorization check. The database query looks the order up by ID only, with no owner or role condition. (The query itself is parameterized, so this is an access-control flaw, not an injection flaw.)

**Business impact.** Any staff member could browse every customer order by incrementing the number in the address bar, exposing customer names, products, amounts and internal notes to people with no reason to see them.

### F-2 (chained): SQL injection in order search leading to full data exfiltration: **Critical**

**Where:** `GET /orders?q=<search text>`

**What is wrong.** The search text is pasted directly into the SQL statement. The page is meant to show non-admin users only their own orders, but a crafted search value breaks out of that filter and returns every order in the database.

**Evidence.**

Request, sent as `sales1` (decoded payload: `' OR 1=1 -- `):

```
GET /orders?q=%27+OR+1%3D1+--+ HTTP/1.1
Host: 192.168.56.10:5000
Cookie: session=<sales1's session cookie>
```

Response: the order table returned rows for many different customers and owners, not just the few orders that belong to `sales1`.

Server log line:

```
192.168.56.1 - - [08/Dec/2026 ...] "GET /orders?q=%27+OR+1%3D1+--+ HTTP/1.1" 200 -
```

Screenshots: [curl request](../evidence/task-2/sqli-curl.png), [order list in browser](../evidence/task-2/sqli-order-detail.png), [server log](../evidence/task-2/sqli-server-log.png).

**Root cause.** The query is built with an f-string instead of placeholders:

```python
sql = (f"SELECT id, customer, product, status FROM orders "
       f"WHERE owner_id={session['uid']} AND customer LIKE '%{q}%'")
```

The payload closes the string early, adds an always-true condition and comments out the rest, so the `owner_id` restriction never applies. A contributing issue: database errors were shown to the user, which helps an attacker refine payloads by reading the raw SQL error text.

**The chain, step by step.**

1. A low-privilege sales user logs in and is meant to see only their own orders.
2. With F-1 they can already read individual orders outside their own by guessing IDs.
3. With F-2 they skip the guessing and pull **all 60 orders across all customers and owners** in one request.
4. Net result: an ordinary sales account can copy the company's complete order book in a single request.

**Business impact.** Instead of guessing order numbers one at a time, anyone with a sales login can dump the entire order database through the normal search box. Combined with F-1, role-based access control for order data is bypassed completely.

---

## 4. Fixes and verification

Both findings were fixed in `app/app.py`. The identical attack requests were re-run afterwards. Full detail: [`before-after-remediation-check.md`](before-after-remediation-check.md).

| Finding | Fix | Before | After |
|---|---|---|---|
| F-1 IDOR | Added a server-side authorization check in `order_detail()`: a non-admin, non-dispatch user can only open an order they own | `200`, full order data returned | `403`, "You do not have access to this order" |
| F-2 SQL injection | Replaced the f-string query with a parameterized query (`?` placeholders) and removed raw error text from the response | `200`, all 60 orders returned | `200`, empty result: the payload is treated as plain search text |

Screenshots of the after state: [IDOR and SQLi re-test](../evidence/task-3/after-idor-and-sqli.png), [normal use as sales1 still works](../evidence/task-3/after-normal-use-sales1.png), [admin and dispatch access](../evidence/task-3/after-admin-dispatch-access.png).

---

## 5. Detection

Three rules in [`detection/`](../detection/) read the portal's access log and print an alert when they see one of the attack patterns used in this engagement. A shared parser (`log_parser.py`) removes colour codes from the Flask/Werkzeug log lines and extracts the source IP, time, method, path, query string and status code. `run_all_rules.py` runs all three rules against a log file.

| Rule | Attack pattern | Related finding | Fires when | Cooldown |
|---|---|---|---|---|
| 1. IDOR / order ID enumeration | Walking through order IDs | F-1 | One source IP requests 5 or more distinct `/orders/<id>` IDs within 60 seconds | 60 s |
| 2. Injection-style input | SQL injection in the search box | F-2 | SQL or injection-style characters or keywords appear in an `/orders` query string | none stated |
| 3. Admin page probing | Looking for admin access | n/a | 2 or more 403 ressponses on /admin within 2 minutes | 120 s |

### Alerts on attack traffic

Source: [`evidence/task-5/sample-run-output.txt`](../evidence/task-5/sample-run-output.txt)

```
=== Rule 1: IDOR / order ID enumeration ===
ALERT: 192.168.56.1 requested 5 distinct order IDs (11, 12, 20, 45, 58) between 2026-12-08 18:05:53 and 2026-12-08 18:05:57 (status codes seen: [200])

=== Rule 2: Injection-style input ===
ALERT: 192.168.56.1 at 2026-12-08 18:06:06 sent suspicious query on /orders: "q='+OR+1=1+--+" (status 200)
ALERT: 192.168.56.1 at 2026-12-08 18:06:07 sent suspicious query on /orders: "q=';+DROP+TABLE+orders--" (status 200)

=== Rule 3: Admin page probing ===
ALERT: 192.168.56.1 was refused /admin 2 times between 2026-12-08 18:06:08 and 2026-12-08 18:06:11
```

All three rules fired. Rule 2 caught both the `' OR 1=1 --` payload from finding F-2 and a second `DROP TABLE` payload.

### Output on normal traffic

Source: [`evidence/task-5/normal-run-output.txt`](../evidence/task-5/normal-run-output.txt)

```
=== Rule 1: IDOR / order ID enumeration ===
ALERT: 192.168.56.1 requested 5 distinct order IDs (11, 12, 20, 45, 58) between 2026-12-08 18:27:08 and 2026-12-08 18:27:14 (status codes seen: [200])

=== Rule 2: Injection-style input ===
No alerts.

=== Rule 3: Admin page probing ===
No alerts.
```

| Rule | Attack traffic | Normal traffic |
|---|---|---|
| 1. IDOR / enumeration | Alert | **Alert (false positive)** |
| 2. Injection-style input | 2 alerts | Quiet |
| 3. Admin probing | Alert | Quiet |

### False positive and tuning

Rule 1 fired during normal browsing. Every request in the lab comes from the same host address (`192.168.56.1`), and opening five different orders in a few seconds reaches the 5-ID / 60-second threshold even when every response is a normal `200`. In production, a salesperson quickly checking five orders could trigger the same alert.

Recommended tuning (full detail in [`false-positives-task-4.md`](false-positives-task-4.md)):

1. **Rule 1:** raise the threshold (for example 8 to 10 distinct IDs in 60 seconds), give extra weight to `403` responses, and track by logged-in user or session instead of by IP address where the log allows it.
2. **Cooldowns (Rules 1 and 3):** adjust the window and cooldown lengths to how fast probing really happens. A cooldown can suppress a second burst right after a normal one.
3. **Rule 2:** keep the patterns specific to SQL syntax so ordinary search words are not flagged. Rule 2 flags the payload even when the app answers `200`, which shows the request reached the endpoint.

**Limit:** these rules detect attempts in the access log. They do not show whether an attempt succeeded, so every alert should be checked against the runbook (section 6).

---

## 6. Incident runbook

The full runbook is [`incident-runbook.md`](incident-runbook.md). It was rehearsed once on the lab; the walkthrough is in [`rehearsal-log.md`](rehearsal-log.md). Summary:

**Roles.** The *Incident Responder* investigates an alert, contains it and collects evidence. The *IT Lead* (client contact) approves any action that affects the live portal and is kept informed. The *Ezitech Mentor / Engagement Lead* is the escalation point for anything serious or unclear. In this lab one person played all three roles; the runbook keeps each responsibility separate so a real team can split them.

**Evidence handling (all incidents).** Copy out and save the relevant `access.log` lines before restarting or clearing anything (for example to `evidence/incidents/<date>/`). Save the triggering log lines and a screenshot of the alert. Record the alert time and the containment start time from the log, not from memory. Keep saved evidence read-only.

| Incident | Detected by | First check | Escalate immediately if |
|---|---|---|---|
| 1. IDOR / unauthorized order access | Rule 1 | Which order IDs, which session, which status codes | Any request returned `200` on an order the user does not own: invalidate sessions (clear them or rotate `app.secret_key`) and notify the IT Lead |
| 2. SQL injection via order search | Rule 2 | Did the query return more rows than the user's own, or was it rejected or empty? | Data beyond the user's scope came back: notify the IT Lead the same day, after re-running the query safely as admin to see what was exposed |
| 3. Admin page probing | Rule 3 | Did the same source ever get a `200` on `/admin`? | A `200` for a non-admin source is a confirmed breach: escalate to the Ezitech Mentor and the IT Lead, and consider taking the portal offline |

Attempts that were fully blocked (`403`, or a safe empty result) are logged and reviewed in a fixed weekly review every Monday. They do not need an urgent call.

**Escalation path.** Incident Responder first, always. IT Lead for anything affecting the live portal or any confirmed data exposure. Ezitech Mentor for anything that looks like a successful breach or that the Responder is unsure how to handle.

### Rehearsal result

On 08 Dec 2026 the team's Incident 1 procedure was rehearsed against a single captured session that replayed the whole chained attack: a fast browsing burst, a blocked burst of order-ID requests (all `403`), two SQL injection payloads and four blocked `/admin` probes. Every attack request returned a safe status, so the outcome was a fully blocked attempt with no breach.

The rehearsal exposed three gaps in the first version of the runbook, all fixed:

1. **A single Rule 1 alert can hide the real attempt.** The only Rule 1 alert showed `200` responses from normal browsing. The real IDOR attempt (orders 8, 10, 13, 15, 18, 19, all `403`) came minutes later and got no alert, because Rule 1's 60-second cooldown was still running. Fix: Incident 1 now requires reviewing the raw `access.log` for at least 5 minutes before and after the alert time, not just reading the alert text.
2. **No exact command was given for confirming an alert.** Fix: a `grep` command and a time-window command were added to each incident's containment steps.
3. **"Next regular check-in" was undefined.** Fix: a fixed weekly review every Monday.

---

## 7. Limitations and residual risk

- This engagement reported the two findings above. Other weakness classes (for example password guessing, session handling, cross-site scripting, request forgery, security headers) are not covered by this report and have not been declared safe.
- Testing was done in a lab with generated data. Results on a real deployment may differ if its configuration differs from the lab.
- Detection rules are log-based and catch the attack patterns we used. They are not a substitute for further testing.