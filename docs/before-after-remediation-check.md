# Task 3 — Before/After Remediation Check

**Tester/Developer:** Amaan Jahangir
**Target:** Sample order portal, isolated lab (`http://192.168.56.10:5000`)
**Date:** 08 Dec 2026
**Related findings:** `docs/findings.md`

Both findings from Task 2 were fixed in `app/app.py`. The same attack requests were re-run after the fix to confirm each one now fails safely.

---

## Finding 1 — IDOR on `/orders/<order_id>`

**Fix applied:** Added a server-side authorization check in `order_detail()` — a non-admin, non-dispatch user can now only view an order they own.

**Request (identical in both runs):**
```
curl -b cookies.txt http://192.168.56.10:5000/orders/8
```
(logged in as `sales1`, who does not own order #8)

**Before (Task 2):**
```
HTTP 200
<h2>Order #8</h2>
Customer: Silk Route Imports
Product: Cotton towels
... (full order data returned)
```

**After (Task 3):**
```
HTTP 403
<h3>403 - You do not have access to this order</h3>
```

**Result:** Fixed. The same request from the same low-privilege session now correctly fails instead of leaking the order.

---

## Finding 2 — SQL Injection (chained) in `/orders?q=`

**Fix applied:** Replaced the f-string-built SQL in `orders()` with a parameterized query (`?` placeholders), so user input can no longer alter the query structure. Also removed the raw exception text that was previously echoed to the user.

**Request (identical in both runs):**
```
curl -b cookies.txt "http://192.168.56.10:5000/orders?q=%27+OR+1%3D1+--+"
```
(logged in as `sales1`)

**Before (Task 2):**
```
HTTP 200
Orders table showing rows from multiple different customers/owners
(all 60 orders in the database, not just sales1's own)
```

**After (Task 3):**
```
HTTP 200
Orders table empty — the payload text is now treated as literal search text,
not SQL, and matches none of sales1's own orders
```

**Result:** Fixed. The injection payload no longer breaks out of the query; it is now treated as plain search text and correctly scoped to the logged-in user's own orders.

---

## Summary

| Finding | Before | After |
|---|---|---|
| IDOR on `/orders/<id>` | 200, full order data leaked | 403, access denied |
| SQL injection on `/orders?q=` | 200, all 60 orders returned | 200, empty/correctly-scoped result |

See `evidence/task-3/` for the corresponding terminal screenshots.