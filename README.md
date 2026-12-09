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
| 1 | Stand up the sample order portal and isolated test lab | Done |
| 2 | Chain broken access control and injection into a data-exfiltration proof | Done |
| 3 | Fix the portal and prove each fix before/after | Done |
| 4 | Add detection rules for the chained attack | Done |
| 5 | Write and rehearse the incident runbook | Done |
| 6 | Package the engagement, handover and demo | Done |

Task 2 findings (IDOR and chained SQL injection, with request/response/log evidence): [docs/findings-task-2.md](docs/findings-task-2.md)

Task 3 remediation (fixes applied, before/after proof, and manual test log confirming normal use): [docs/before-after-remediation-check.md](docs/before-after-remediation-check.md) · [docs/manual-test-log.md](docs/manual-test-log.md)

Task 4 detection rules, test outputs, and false-positive/tuning notes: [docs/false-positives-task-4.md](docs/false-positives-task-4.md) · [evidence/task-5/normal-run-output.txt](evidence/task-5/normal-run-output.txt) · [evidence/task-5/sample-run-output.txt](evidence/task-5/sample-run-output.txt)

Task 5 incident runbook (three incidents, roles, containment, evidence handling) and rehearsal log (one incident walked through with real timestamps, plus the gap it surfaced): [docs/incident-runbook.md](docs/incident-runbook.md) · [docs/rehearsal-log.md](docs/rehearsal-log.md)

Task 6 final report, client handover guide, and walkthrough demo: [docs/final-report.md](docs/final-report.md) · [docs/handover.md](docs/handover.md) · [demo/indus-weaves-order-portal-demo.mp4](demo/indus-weaves-order-portal-demo.mp4)


## Repository structure
- `demo/` – video walkthrough (`indus-weaves-order-portal-demo.mp4`)
- `render.yaml` – repeatable free-host deployment configuration for Render
- `app/` – the sample order portal
- `docs/` – scope note, task findings/remediation, detection notes, incident runbook/rehearsal log, and other documents
- `evidence/` – screenshots and test output (`access.log`) & (`normal.log`) sample attack and normal traffic logs (`sample-run-output.txt`) rule runner output on normal and attack traffic (`normal-run-output.txt`) rule runner output on normal traffic
- `detection/` – log parser (`log_parser.py` with ANSI color stripping), rules (`rule1_idor_enumeration.py`, `rule2_injection_input.py`, `rule3_admin_probe.py`), and runner (`run_all_rules.py`)
  
## How to start the portal and lab

### Requirements
VirtualBox with an Ubuntu VM (Host-Only adapter at 192.168.56.10), Python 3 and Git.

### Start the portal
```
git clone <repo-url>
cd <repo-folder>/app
python3 -m venv venv
source venv/bin/activate
pip install flask
python seed.py      # creates portal.db with 4 users and 60 sample orders
python app.py       # portal on http://192.168.56.10:5000
cd ..
python3 detection/run_all_rules.py evidence/task-5/access.log
python3 detection/run_all_rules.py evidence/task-5/normal.log
```

### Sample logins (lab only)
| User | Password | Role |
|---|---|---|
| admin | Admin@123 | admin |
| sales1 | Sales1@123 | sales |
| sales2 | Sales2@123 | sales |
| dispatch1 | Dispatch1@123 | dispatch |

### Lab isolation
All testing is done only against this portal in my own isolated VirtualBox lab. See the scope note for the rules.