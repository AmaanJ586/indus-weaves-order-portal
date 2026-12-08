# Task 3 — Manual Test Log (Normal Use After Fixes)

**Date:** 08 Dec 2026
**Purpose:** Confirm the fixes in `app/app.py` did not break legitimate functionality for any role.

| # | Action | Expected | Actual result | Pass/Fail |
|---|---|---|---|---|
| 1 | `sales1` logs in, visits `/orders` | Sees own orders only | Returned sales1's own order list, correctly scoped | Pass |
| 2 | `sales1` searches `?q=Harbor` | Returns matching orders from own list | Returned sales1's orders for Harbor Retail Group only | Pass |
| 3 | `sales1` visits `/orders/8` (not their order) | 403 Forbidden (security fix) | Returned `403 - You do not have access to this order` | Pass |
| 4 | `admin` logs in, visits `/orders/8` | Allowed — admin can view any order | Order #8 details returned normally | Pass |
| 5 | `dispatch1` logs in, visits `/orders/8` | Allowed — dispatch can view any order | Order #8 details returned normally | Pass |

**Conclusion:** All five checks behaved as expected. The authorization fix correctly blocks a sales user from viewing another user's order while still allowing admin and dispatch roles — who need visibility into all orders for their jobs — unrestricted access. The search function continues to work normally for legitimate queries while no longer being vulnerable to injection.