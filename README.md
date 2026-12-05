# Indus Weaves Exports – Full-Scope Security Engagement

**Intern:** Amaan Jahangir
**Organisation:** Ezitech Software House
**Technology:** Cyber Security (Advanced)
**Client (fictional):** Indus Weaves Exports, a textile exporter in Faisalabad
**Engagement window:** 4 December 2026 – 18 December 2026

## Overview
A security engagement for a fictional internal order-tracking portal. The aim is to test the portal as an attacker would, fix what breaks, add detection rules, and leave a handover pack. All data is generated sample data.

## Scope and "own lab only" rule
Every test in this project is performed only against a portal running in an isolated lab that I own. No real system, person or data is involved. Full details: [docs/scope-and-rules-of-engagement.md](docs/scope-and-rules-of-engagement.md)

## Tasks
| Task | Description | Status |
|---|---|---|
| 1 | Stand up the sample order portal and isolated test lab | In progress |
| 2 | Chain broken access control and injection into a data-exfiltration proof | Pending |
| 3 | Fix the portal and prove each fix before/after | Pending |
| 4 | Add detection rules for the chained attack | Pending |
| 5 | Write and rehearse the incident runbook | Pending |
| 6 | Package the engagement, handover and demo | Pending |

## Repository structure
- `app/` – the sample order portal
- `docs/` – scope note and other documents
- `evidence/` – screenshots and test output
- `detection/` – detection rules (Task 4)

## How to start the portal and lab
*To be added once the portal is built.*