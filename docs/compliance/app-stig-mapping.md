# App Compliance Mapping: Application Security and Development STIG

Source: DISA, Application Security and Development STIG, Version 6, Release 5 (5 Oct 2026). Baseline = tag v0-baseline. Final = main at v1-final.
Verified against the V6R5 Check Text in STIG Viewer: [ ] (tick when done)

| Finding | V-ID | STIG ID | Sev | What the auditor tests | Original app | Final app |
|---|---|---|---|---|---|---|
| APP-01 | V-222444 | APSC-DV-000650 | CAT II | Search the logs for passwords, session IDs, keys or other sensitive data. It is a finding if any is present. | Not met: rotate() writes the new secret into the log. | Met: the log holds no secret-shaped string (grep count 0 after repeated rotations). |
| APP-02 (who) | V-222449 | APSC-DV-000700 | CAT II | Use the app, then check each log entry for the user ID. It is a finding if there is none. | Not met: the app has no users, so no identity is logged. | Partially met: every audit line carries user=admin or user=anonymous, but there is one shared admin account. Per-person accounts accepted, with a timeline. |
| APP-02, APP-09 (IP) | V-222448 | APSC-DV-000690 | CAT II | Check whether the IP addresses of connecting systems are kept in the logs. | Partially met: only the Nginx proxy address was logged. | Met: the real client address from X-Real-IP, which Nginx sets from the connection, appears on every audit line. |
| APP-02 (outcome) | V-222476 | APSC-DV-001010 | CAT II | Logs must show the result of operations. A numeric code is acceptable, and success may be implied only if documented. | Partially met: HTTP status codes only, with no application-level outcome. | Met: every audit line records an outcome (success, denied, failure, unknown_credential). |
| APP-02, APP-10 (changes) | V-222472 | APSC-DV-000970 | CAT II | Application data changes must be logged, with the account that made them. | Partially met: one log line per rotation, with no user and containing the secret. | Met: each rotation logs user, IP, credential name and outcome, and never the secret. |
| APP-02 (timestamps) | V-222499 | APSC-DV-001270 | CAT II | Log time stamps must be within one second of the OS time source, or the app must use the OS clock. | Met: Flask logging uses the host OS clock. | Met: unchanged. |
| APP-05 | V-222425 | APSC-DV-000460 | CAT I | Try to access a resource you are not allowed to reach. Access should be denied. | Not met: a forged X-Admin header gave full access. | Met: a forged header with a valid CSRF token returns 403, and the refusal is logged. |
| APP-05, APP-06 | V-222522 | APSC-DV-001540 | CAT I | Check how organizational users access the app and confirm they are uniquely identified and authenticated. | Not met: no authentication, only a client-supplied header. | Partially met: password login with a signed session, but one shared account. Per-person accounts accepted, with a timeline. |
| APP-08 | V-222603 | APSC-DV-002500 | CAT II | It is a finding if CSRF is unremediated or no mitigations are enabled. | Not met: no CSRF tokens on either form. | Met: per-session tokens on every POST, plus SameSite=Lax, Secure and HttpOnly cookies. A request without a token returns 403, and with a token returns 200. |
| APP-04 | V-222642 | APSC-DV-003110 | CAT I | Review source and configuration for embedded credentials. | Partially met: credentials hard-coded in source (placeholders only). | Met for source code: values load from environment variables (.env, not in Git). Storing real secrets in a vault is accepted, with a timeline. |
| APP-13 | V-222658, V-222659 | APSC-DV-003240, APSC-DV-003250 | CAT I | It is a finding if any component is no longer supported or maintained. | Not met: python:3.8 end of life and flask unpinned. | Pending: dependencies pinned and base image moved to Python 3.12. Confirm support status and the Trivy scan before marking Met. |

## Rules that apply after the login fix

| Rule | V-ID | STIG ID | Sev | Final app |
|---|---|---|---|---|
| Store only cryptographic representations of passwords | V-222542 | APSC-DV-001740 | CAT I | Met: only a scrypt hash is stored (ADMIN_PASSWORD_HASH in .env). |
| Transmit only cryptographically protected passwords | V-222543 | APSC-DV-001750 | CAT I | Met: TLS 1.2 and 1.3 only (Nginx hardening). |

## Findings with no applicable STIG rule found

- APP-03, APP-06, APP-11: functional and design defects, fixed.
- APP-07 (revoke missing): possible Web Server SRG lifecycle item, to be checked with Youssef.
- APP-10 (weak secret generation): no direct rule found, fixed with secrets.token_hex(32).
- APP-12: Bandit B104 / CWE-605 only, accepted.
