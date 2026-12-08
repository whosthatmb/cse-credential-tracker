# Application Findings: Before and After

Baseline = tag v0-baseline. Final = main at v1-final. Evidence is in docs/baseline/Screenshots and docs/final.

| ID | Baseline (v0-baseline) | Final | Result | Evidence |
|---|---|---|---|---|
| APP-01 | Rotation wrote the new secret into the log. | Log line holds the credential name only. 0 secret-shaped strings in the log. | Fixed | APP-01-02-log-evidence.png (before), APP-02-success-log.png (after, count 0) |
| APP-02 | No user, no real client IP, no outcome. Failures left no application event. | Audit line with user, IP, action, credential and outcome for success, denial, unknown credential and login. | Fixed | APP-02-denied-log.png, APP-02-success-log.png, APP-02-unknown-and-injection.png |
| APP-03 | Dates were text, so 12/5/2026 sorted before 9/20/2026. | Real date objects in ISO format. The expired certificate sorts first. | Fixed | APP-03-11-after.png |
| APP-04 (a) | Credential values hard-coded in source. | Values loaded from environment variables. grep for PLACEHOLDER returns 0. | Fixed | APP-04a-after.png |
| APP-04 (b) | In-memory store, lost on restart. | Unchanged. | Accepted, with timeline (database or vault before production) | Findings file, Decision column |
| APP-05 | A forged X-Admin header gave full access. | The same forged header with a valid CSRF token returns 403 and is logged. | Fixed | APP-05-curl-bypass.png (before), APP-05-curl-after.png, APP-05-forged-valid-token.png |
| APP-06 | The Rotate button always returned 403. | After login the same button returns rotated. | Fixed | APP-06-browser-403.png (before), APP-06-browser-after.png, APP-06-browser-anon-403.png |
| APP-07 | No revoke route. | POST /revoke/<name>, admin only, CSRF-protected and audited. Credentials carry an active or revoked status, shown on the home page. | Fixed in the app (real provider integration accepted, with timeline) | APP-07-revoke-api.png, APP-07-revoke-ui.png |
| APP-08 | No CSRF tokens. | Per-session token on every POST. Without a token 403, with a token 200. SameSite=Lax, Secure and HttpOnly cookie flags. | Fixed | APP-08-csrf-blocked.png, APP-08-cookie-flags.png |
| APP-09 | Every log line showed the Nginx container address. | The real client address from X-Real-IP appears on every audit line. | Fixed | APP-01-02-log-evidence.png (before, proxy address), APP-02-denied-log.png (after) |
| APP-10 | Secret was a SHA-256 hash of time.time(), a guessable input. | secrets.token_hex(32), 256 bits from the OS secure source. | Fixed | APP-10-container-check.png |
| APP-11 | Expiry hard-coded to 1/1/2027 on every rotation. | Expiry is today plus a 90-day policy (an assumption). | Fixed | APP-03-11-after.png |
| APP-12 | Flask binds to 0.0.0.0 (Bandit B104). | Unchanged, because Nginx must reach Flask. Port 5000 is exposed, not published. | Accepted, provisional | bandit-output.txt, docker compose ps |
| APP-13 | Unpinned flask and python:3.8 (end of life). | All dependencies pinned. Base image is Python 3.12. | Pending Trivy scan | pip-audit-output.txt, requirements.txt |

## Tool results

| Tool | Baseline | Final |
|---|---|---|
| Bandit | 1 issue (B104, Medium) | 1 issue (B104, accepted) |
| pip-audit | No known vulnerabilities (unpinned flask, different Python) | No known vulnerabilities (all dependencies pinned) |

Bandit reported the same single issue before and after. The other findings were found by manual review and curl testing, because they are logic flaws a pattern scanner cannot see.
