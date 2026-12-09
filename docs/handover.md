### Handover Guide — Indus Weaves Exports Order Portal

**Author:** Amaan Jahangir
**Prepared for:** IT Lead, Indus Weaves Exports (fictional client)
**Scope:** Sample order portal, isolated lab only (`192.168.56.10:5000`). All data is fictional/generated.

### Repository Overview
| Path | Contents |
|---|---|
| app/ | Flask order portal (app.py), database seed script (seed.py creating portal.db with 4 users and 60 sample orders), and requirements.txt (Flask). |
| detection/ | Log parser (log_parser.py with ANSI color stripping), three detection rules (rule1_idor_enumeration.py, rule2_injection_input.py, rule3_admin_probe.py), and runner (run_all_rules.py). |
| docs/ | Scope note (scope-and-rules-of-engagement.md), findings (findings-task-2.md), remediation proof (before-after-remediation-check.md, manual-test-log.md), detection notes (false-positives-task-4.md), runbook and rehearsal (incident-runbook.md, rehearsal-log.md), and final report (final-report.md). |
| evidence/ | Screenshots and log outputs from Tasks 1–5 (task-1/, task-2/, task-3/, task-5/). |
| Root files | README.md, access.log, normal.log, sample-run-output.txt, and normal-run-output.txt. |

### Lab Setup and How to Run

**Prerequisites:** VirtualBox with an Ubuntu VM (Host-Only adapter at `192.168.56.10`), Python 3, and Git.

**Start the portal:**
```
git clone <repo-url>
cd <repo-folder>/app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 seed.py
python3 app.py
```

**Portal URL:** http://192.168.56.10:5000

**Sample logins (lab only):**
| User | Password |  Role |
|---|---|---|
| admin | Admin@123 | admin |
| sales1 | Sales1@123 | sales |
| sales2 | Sales2@123 | sales |
| dispatch1 | Dispatch1@123 | dispatch |

### Running the Detection Rules
**Command (run from the repository root):**
```
python3 detection/run_all_rules.py evidence/task-5/access.log > evidence/task-5/sample-run-output.txt
python3 detection/run_all_rules.py evidence/task-5/normal.log > evidence/task-5/normal-run-output.txt
```
**Active rules:**
- **Rule 1 (`rule1_idor_enumeration.py`):** Flags 5+ distinct `/orders/<id>` requests from one IP within 60 seconds (60-second cooldown).
- **Rule 2 (`rule2_injection_input.py`):** Flags SQL/injection-style syntax in `/orders` query strings. 
- **Rule 3 (`rule3_admin_probe.py`):** Flags 2+ `403` responses on `/admin` from one IP within 2 minutes (120-second cooldown).
  
### Summary of Fixes Applied
1. **IDOR on `/orders/<order_id>` (`app/app.py`):** Added a server-side ownership and role check in `order_detail()` so non-admin, non-dispatch users receive `403` when requesting orders they do not own.
2. **SQL injection on `/orders?q=` (`app/app.py`):** Replaced f-string SQL concatenation in `orders()` with parameterized queries (`?` placeholders) and removed raw database error messages from responses.
   

### Operational and Maintenance Notes
1. **Deploy only the patched build:** Never run the unpatched Task 2 version of `app/app.py` outside an isolated test snapshot.
2. **Account for Rule 1 false positives:** Because lab traffic shares the host IP (`192.168.56.1`), rapid legitimate browsing across 5+ orders triggers Rule 1; see `docs/false-positives-task-4.md` for threshold and session-tracking tuning options.
3. **Follow the incident runbook:** Use `docs/incident-runbook.md` when any rule fires, including checking 5 minutes before and after a Rule 1 alert in raw logs and reviewing blocked attempts every Monday.