# Scope and Rules of Engagement

**Engagement:** Full-Scope Security Engagement – Indus Weaves Exports Order Portal
**Tester:** Amaan Jahangir (Ezitech Cyber Security Intern)
**Test window:** 4 December 2026 – 18 December 2026

## 1. Purpose
Indus Weaves Exports is a fictional textile exporter. This document defines what may be tested in the sample order portal and the rules every test must follow.

## 2. In scope
| Item | Detail |
|---|---|
| Sample order portal | Flask application at http://192.168.56.10:5000 |
| Pages | Login, order list (including search), order detail, admin page, logout |
| Lab host | Ubuntu VM "192.168.56.10" owned and controlled by the tester |
| Tester machines | Windows host and Kali Linux VM owned by the tester |
| Data | Generated sample data only (4 sample users, 60 sample orders) |

## 3. Out of scope
- Any system, network, website or account not owned by the tester.
- The tester's home or university network, router, and other devices.
- The internet and any real Ezitech, Indus Weaves or third-party system.
- Denial-of-service or resource-exhaustion attacks against the host machine.
- Any real person's, customer's or order's data.

## 4. Rules of engagement
1. **Own lab only.** Every test is performed only against the portal running in my own isolated lab.
2. Testing starts only after the clean snapshot `pre-testing-indus` exists, so the lab can be restored.
3. The lab uses a Host-Only network. No bridged adapter and no port forwarding are configured. The NAT adapter is used only to install packages, and may be disconnected during testing.
4. All data is generated sample data. No real data is ever imported.
5. Testing is limited to the test window above.
6. Every action is recorded as evidence (commands, requests, responses, screenshots).
7. Any real credential or token is kept out of the public repository.
8. Findings are used only to improve the sample portal.

## 5. Lab architecture
| Component | Role | Network |
|---|---|---|
| Ubuntu VM (192.168.56.10) | Runs the portal and SQLite database | Host-Only (+ NAT for package installs only) |
| Kali Linux | Attacker machine for later tasks | Host-Only |
| Windows host | Browser, Burp Suite, Git | Host-Only |

## 6. Known intentional weaknesses
The portal is deliberately weak for training purposes. The weaknesses are not disclosed here and are tested and fixed in later tasks.

## 7. Rollback
If the lab breaks, restore the VirtualBox snapshot `pre-testing-indus`.