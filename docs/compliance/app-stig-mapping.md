# App Compliance Mapping: Application Security and Development STIG

Source: DISA, Application Security and Development STIG, Version 6, Release 5 (5 Oct 2026). Baseline = tag v0-baseline.
Verified against the V6R5 Check Text in STIG Viewer: [ ] (tick when done)

| Finding | V-ID | STIG ID | Sev | What the auditor tests | Original app | Final app |
|---|---|---|---|---|---|---|
| APP-01 | V-222444 | APSC-DV-000650 | CAT II | Search the logs for passwords, session IDs, keys or other sensitive data. It is a finding if any is present. | Not met: rotate() writes the new secret into the log. | TBD |
| APP-02 (who) | V-222449 | APSC-DV-000700 | CAT II | Use the app, then check each log entry for the user ID. It is a finding if there is none. | Not met: the app has no users, so no identity is logged. | TBD |
| APP-02, APP-09 (IP) | V-222448 | APSC-DV-000690 | CAT II | Check whether the IP addresses of connecting systems are kept in the logs. | Partially met: an address is logged, but it is always the Nginx proxy (172.18.0.3), not the real client. | TBD |
| APP-02 (outcome) | V-222476 | APSC-DV-001010 | CAT II | Logs must show the result of operations. A numeric code is acceptable, and success may be implied only if that is documented. | Partially met: HTTP status codes (200, 403) appear in access lines, but the app's own rotation line has no outcome and implied success is not documented. | TBD |
| APP-02, APP-10 (changes) | V-222472 | APSC-DV-000970 | CAT II | Application data changes must be logged, with the account that made them. | Partially met: one log line per rotation, but with no user and containing the secret. | TBD |
| APP-02 (timestamps) | V-222499 | APSC-DV-001270 | CAT II | Log time stamps must be within one second of the OS time source, or the app must use the OS clock. | Met: Flask logging uses the host OS clock (verified against date). | TBD |
| APP-05 | V-222425 | APSC-DV-000460 | CAT I | Try to access a resource you are not allowed to reach. Access should be denied. | Not met: a forged X-Admin header gives full access (curl evidence). | TBD |
| APP-05, APP-06 | V-222522 | APSC-DV-001540 | CAT I | Check how organizational users access the app and confirm they are uniquely identified and authenticated. | Not met: no authentication, only a client-supplied header. | TBD |
| APP-08 | V-222603 | APSC-DV-002500 | CAT II | It is a finding if CSRF is unremediated or no mitigations are enabled. | Not met: no CSRF tokens on either form. | TBD |
| APP-04 | V-222642 | APSC-DV-003110 | CAT I | Review source and configuration for embedded credentials. | Partially met: credentials are hard-coded in source (placeholders only). Real values must come from environment variables or Docker secrets. | TBD |
| APP-13 | V-222658, V-222659 | APSC-DV-003240, APSC-DV-003250 | CAT I | It is a finding if any component is no longer supported or maintained. | Not met: python:3.8 is end of life and flask is unpinned. | TBD |

## Rules that apply once login is added

| Rule | V-ID | STIG ID | Sev | Why it applies later |
|---|---|---|---|---|
| Store only cryptographic representations of passwords | V-222542 | APSC-DV-001740 | CAT I | Not applicable now because the app has no passwords. It applies as soon as login exists. |
| Transmit only cryptographically protected passwords | V-222543 | APSC-DV-001750 | CAT I | Applies once login exists. Nginx TLS covers transmission. |

## Findings with no applicable STIG rule found

- APP-03, APP-06, APP-11: functional and design defects.
- APP-07 (revoke missing): possible Web Server SRG lifecycle item, to be checked with Youssef.
- APP-10 (weak secret generation): no direct rule found.
- APP-12: Bandit B104 / CWE-605 only.
