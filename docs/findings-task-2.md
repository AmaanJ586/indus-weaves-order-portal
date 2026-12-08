# Task 2 Findings — Indus Weaves Exports Order Portal

**Tester:** Amaan Jahangir
**Target:** Sample order portal, isolated lab (`http://192.168.56.10:5000`)
**Date:** 08 Dec 2026
**Scope note:** All testing performed only against the fictional sample portal and generated data in my own isolated VirtualBox lab. See `docs/scope-and-rules-of-engagement.md`.

---

## Finding 1: Broken Access Control / IDOR on Order Detail Page

**Severity:** High

**Location:** `GET /orders/<order_id>`

**Description:**
The order detail page checks only that a user is logged in — it never checks whether the logged-in user actually owns the requested order. Any authenticated user, regardless of role, can view any order in the system by changing the numeric ID in the URL.

**Proof — Request:**
```
GET /orders/8 HTTP/1.1
Host: 192.168.56.10:5000
Cookie: session=<sales1's session cookie>
```

**Proof — Response (should not have come back to sales1):**
```html
<h2>Order #8</h2>
Customer: Silk Route Imports
Product: Cotton towels
Quantity: 693
Amount: 3082.8
Status: Packed
Date: 2026-11-23
Notes: Sample order (generated data)
```
Order #8 belongs to a different sales owner than `sales1`, confirmed via session showing "Logged in as **sales1** (sales)".

**Proof — Server log line:**
```
192.168.56.1 - - [08/Dec/2026 ...] "GET /orders/8 HTTP/1.1" 200 -
```
A `200` response with no corresponding ownership check confirms the request was fulfilled rather than rejected.

**Root cause (code, `app.py`):**
```python
@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    if not session.get("user"):
        return redirect("/login")
    # intentionally no ownership check (lab only)
    o = db().execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
```
The query is parameterized (safe from injection) but has no `WHERE owner_id = ?` or role check — only an authentication check, not an authorization check.

**Business impact (plain words):**
Any staff member — sales or dispatch — could browse every customer order in the company by simply guessing or incrementing order numbers in the URL. This exposes customer names, product details, order amounts and internal notes to employees who have no business reason to see them, and would let a low-privilege or compromised account pull the company's entire order book.

---

## Finding 2 (Chained): SQL Injection in Order Search Leading to Full Data Exfiltration

**Severity:** Critical

**Location:** `GET /orders?q=<search text>`

**Description:**
The order list page is supposed to restrict non-admin users to only their own orders (`WHERE owner_id=<uid> AND customer LIKE '%<q>%'`). However, the search parameter `q` is inserted directly into the SQL string with no parameterization or escaping. A crafted search value breaks out of the intended filter and returns every order in the database — not just the one record exposed by Finding 1, but the entire table in one request. This is the chained path from access control weakness to full data exfiltration.

**Proof — Request:**
```
GET /orders?q=%27+OR+1%3D1+--+ HTTP/1.1
Host: 192.168.56.10:5000
Cookie: session=<sales1's session cookie>
```
(decoded: `q = ' OR 1=1 -- `)

**Proof — Response:**
The orders table returned rows belonging to multiple different customers and owners — not just the 2–3 orders that belong to `sales1` — confirming the owner filter was bypassed entirely.

**Proof — Server log line:**
```
192.168.56.1 - - [08/Dec/2026 ...] "GET /orders?q=%27+OR+1%3D1+--+ HTTP/1.1" 200 -
```

**Root cause (code, `app.py`):**
```python
sql = (f"SELECT id, customer, product, status FROM orders "
       f"WHERE owner_id={session['uid']} AND customer LIKE '%{q}%'")
rows = db().execute(sql).fetchall()
```
The query is built with an f-string instead of a parameterized query (`?` placeholders). The injected payload `' OR 1=1 -- ` closes the string literal early, adds an always-true condition, and comments out the rest of the original query (including the trailing `%'`), so the `owner_id` restriction never applies.

A secondary contributing issue: unhandled database errors are shown directly to the user (`<pre>{{ e }}</pre>` in the `/orders` error path), which makes it easier for an attacker to iterate on injection payloads by reading the raw SQL error messages.

**Chain summary (step by step):**
1. A low-privilege `sales` user logs in and is meant to see only their own orders.
2. Using Finding 1 (IDOR), they can already view individual orders outside their own by ID.
3. Using this injection in the search box, they can skip the ID-guessing entirely and pull **all 60 orders across all customers and owners** in a single request.
4. Net result: a sales-role account with no special privileges can exfiltrate the company's complete order book in one query.

**Business impact (plain words):**
This is more severe than Finding 1 alone: instead of needing to guess order numbers one at a time, an attacker (or a curious/malicious employee) can dump the entire order database — every customer, product, quantity, amount and status — through the normal search box, with a single crafted search term. Combined with the missing ownership check, this represents a complete bypass of the portal's role-based access control for order data.

---

## Summary Table

| # | Finding | Severity | Impact |
|---|---|---|---|
| 1 | Broken access control / IDOR on `/orders/<id>` | High | Any logged-in user can view any single order by guessing its ID |
| 2 | SQL injection in `/orders?q=` search, chained to full exfiltration | Critical | Any logged-in user can dump the entire orders table in one request |