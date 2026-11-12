# Project Plan: Credential Tracker Security Assessment

**Deadline:** Thu 10 Dec 2026, 14:00 (target submission: 9 Dec)
**Team:** A (Infrastructure): <Youssef> | B (Application): <Monssef>

## Ownership

| Area | Owner | Files |
|---|---|---|
| Infrastructure | A | nginx.conf, nginx_dockerfile, docker-compose.yml, flask_dockerfile |
| Application | B | flask_app.py, requirements.txt, templates/* |

Rule: do not edit the other person's files. Request changes via PR comment.

## Phase 1: Baseline (12-22 Nov)

| ID | Task | Owner | Due | Status |
|---|---|---|---|---|
| 1.1 | Accept invite, clone repo, confirm v0-baseline visible | A | 12 Nov | Todo |
| 1.2 | Manual code review of flask_app.py (docs/baseline/app-findings.md) | B | 15 Nov | Todo |
| 1.3 | Review templates/index.html and revoke.html | B | 15 Nov | Todo |
| 1.4 | Review nginx.conf, nginx_dockerfile, flask_dockerfile, compose (docs/baseline/infra-findings.md) | A | 15 Nov | Todo |
| 1.5 | Build and run ORIGINAL stack, screenshot results | A | 16 Nov | Todo |
