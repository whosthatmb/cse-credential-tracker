# Infrastructure Security Assessment

**Credential Rotation Tracker | Cybersecurity Engineering | Person A — Infrastructure**

Assessment record: 3 December 2026. Baseline and post-remediation evidence are retained in their existing repository locations.

## Contents

- [Executive summary](#executive-summary)
- [Scope and methodology](#scope-and-methodology)
- [Findings register](#findings-register)
- [Detailed findings](#detailed-findings)
- [Network and TLS verification](#network-and-tls-verification)
- [Vulnerability assessment](#vulnerability-assessment)
- [Automated verification and Jenkins](#automated-verification-and-jenkins)
- [Compliance mapping](#compliance-mapping)
- [Residual risks and remediation plan](#residual-risks-and-remediation-plan)
- [Evidence index](#evidence-index)
- [Conclusion](#conclusion)
- [References](#references)

## Executive summary

The assessment identified 18 infrastructure findings spanning deployment reliability, TLS, Nginx and Docker. The application was hardened and retested using configuration inspection, OpenSSL, Nmap, Trivy, curl, browser testing and automated verification. One successful Jenkins run passed all 25 implemented infrastructure checks. The final filtered Trivy scans reported zero fixable HIGH or CRITICAL findings in both images; Flask retains 375 findings, including 86 HIGH and 2 CRITICAL. These results are bounded by the laboratory environment and test coverage, not a certification of security.

## Scope and methodology

Scope: Flask and Nginx containers, Docker Compose configuration, TLS certificates, dependency and image security, application network exposure and Jenkins verification. Application business logic and unrelated VM services are outside this infrastructure assessment. The workflow was baseline identification, risk assessment, mitigation, retesting, evidence capture and standards mapping. Status labels describe the implemented measure, not full satisfaction of an entire standard. Evidence links use the original case-sensitive filenames; baseline and after screenshots are mixed in the existing Screenshots directory.

## Findings register

| ID | Finding | Outcome |
|---|---|---|
| [ID01](#id01) | Incorrect container startup command | Resolved |
| [ID02](#id02) | Untrusted self-signed TLS certificate | Lab exception |
| [ID03](#id03) | Certificate hostname mismatch | Mitigated |
| [ID04](#id04) | Missing Subject Alternative Name | Mitigated |
| [ID05](#id05) | TLS private key embedded in image | Mitigated; historical exposure review remains |
| [ID06](#id06) | Static RSA key exchange accepted | Mitigated |
| [ID07](#id07) | CBC cipher suites accepted | Mitigated |
| [ID08](#id08) | Nginx version disclosure | Mitigated |
| [ID09](#id09) | Missing HTTP security headers | Mitigated |
| [ID10](#id10) | Request limits and timeouts not hardened | Partially verified |
| [ID11](#id11) | Log rotation not configured | Mitigated; rollover untested |
| [ID12](#id12) | Flask container runs as root | Mitigated |
| [ID13](#id13) | Vulnerable container image components | Partially mitigated |
| [ID14](#id14) | Unpinned Python dependencies | Mitigated |
| [ID15](#id15) | Nginx master process runs as root | Mitigated |
| [ID16](#id16) | Excessive capabilities and privilege acquisition | Mitigated |
| [ID17](#id17) | Missing container resource limits | Mitigated within tested load |
| [ID18](#id18) | Writable container root filesystems | Mitigated |

## Detailed findings

### ID01

**Incorrect container startup command**

- **Affected component:** flask.dockerfile
- **Baseline and risk:** Exit code 127 prevented the application from starting. This is a deployment reliability issue, not an independently exploitable vulnerability.
- **Mitigation:** Corrected the final CMD instruction and rebuilt the Flask image.
- **Retest:** Container started and HTTPS requests succeeded.
- **Outcome:** Resolved
- **Standards alignment:** SA-11; SSDF PW.8

**Evidence:** [flask_error127.png](Screenshots/flask_error127.png) · [ID01.png](Screenshots/ID01.png)

### ID02

**Untrusted self-signed TLS certificate**

- **Affected component:** nginx.dockerfile / certificate
- **Baseline and risk:** Browser could not automatically authenticate the server; bypassing warnings risks impersonation.
- **Mitigation:** Retained a self-signed certificate for the controlled lab and used explicit certificate trust for testing. Recommend a trusted CA-issued certificate for production.
- **Retest:** Trusted laboratory HTTPS checks succeeded; public trust was not established.
- **Outcome:** Lab exception
- **Standards alignment:** SP 800-52r2 §3.2; SC-12

**Evidence:** [ID02.png](Screenshots/ID02.png) · [ID02_2.png](Screenshots/ID02_2.png) · [ID02_3.png](Screenshots/ID02_3.png) · [ID02_4.png](Screenshots/ID02_4.png)

### ID03

**Certificate hostname mismatch**

- **Affected component:** nginx.dockerfile / certificate
- **Baseline and risk:** Certificate identified myserver.com rather than localhost.
- **Mitigation:** Regenerated certificate for localhost.
- **Retest:** OpenSSL identity checks and HTTPS connectivity verified with the regenerated certificate.
- **Outcome:** Mitigated
- **Standards alignment:** SP 800-52r2 §3.2.1

**Evidence:** [ID03.png](Screenshots/ID03.png) · [ID03_2.png](Screenshots/ID03_2.png)

### ID04

**Missing Subject Alternative Name**

- **Affected component:** TLS certificate
- **Baseline and risk:** Original certificate lacked SAN entries and failed hostname validation.
- **Mitigation:** Generated certificate with DNS:localhost and IP:127.0.0.1 SAN entries.
- **Retest:** OpenSSL inspection confirmed both identities; HTTPS returned HTTP 200.
- **Outcome:** Mitigated
- **Standards alignment:** SP 800-52r2 §3.2.1

**Evidence:** [ID04.png](Screenshots/ID04.png) · [ID04_fix.png](Screenshots/ID04_fix.png)

### ID05

**TLS private key embedded in image**

- **Affected component:** nginx.dockerfile / Docker Compose
- **Baseline and risk:** Private keys in image layers may be extracted and used for impersonation.
- **Mitigation:** Removed key generation from Dockerfile; mounted certificates read-only at runtime; set private-key permissions to 0640; excluded certificate files from Git and build context; added generate-certs.sh and selectively removed affected historical local images.
- **Retest:** Fresh deployment, key permissions, mount access, historical local image removal and HTTPS were tested. Complete Git history, cache and previously distributed copies cannot be guaranteed clean.
- **Outcome:** Mitigated; historical exposure review remains
- **Standards alignment:** SP 800-52r2 §3.2; SP 800-190 sensitive data guidance; SC-12

**Evidence:** [ID05.png](Screenshots/ID05.png) · [ID05_2.png](Screenshots/ID05_2.png) · [ID05_3.png](Screenshots/ID05_3.png)

### ID06

**Static RSA key exchange accepted**

- **Affected component:** nginx.conf
- **Baseline and risk:** Static RSA key transport does not provide forward secrecy.
- **Mitigation:** Restricted TLS 1.2 to ECDHE-RSA AES-GCM suites.
- **Retest:** Nmap enumeration confirmed static RSA key transport was no longer accepted.
- **Outcome:** Mitigated
- **Standards alignment:** SP 800-52r2 server cipher-suite guidance

**Evidence:** [ID06.png](Screenshots/ID06.png)

### ID07

**CBC cipher suites accepted**

- **Affected component:** nginx.conf
- **Baseline and risk:** Legacy CBC suites are less desirable than modern authenticated encryption.
- **Mitigation:** Restricted TLS 1.2 to AES-GCM suites.
- **Retest:** Nmap confirmed CBC suites were no longer accepted. This is additional hardening; the selected NIST revision permits certain CBC suites.
- **Outcome:** Mitigated
- **Standards alignment:** SP 800-52r2 server cipher-suite guidance

**Evidence:** [ID07.png](Screenshots/ID07.png) · [ID07_2.png](Screenshots/ID07_2.png)

### ID08

**Nginx version disclosure**

- **Affected component:** nginx.conf
- **Baseline and risk:** Exact Nginx version (1.31.8) disclosed in HTTP responses could aid vulnerability reconnaissance.
- **Mitigation:** Set server_tokens off.
- **Retest:** curl confirmed exact version hidden; server technology remains identifiable.
- **Outcome:** Mitigated
- **Standards alignment:** DISA Web Server SRG information disclosure (thematic); OWASP Server header

**Evidence:** [ID08.png](Screenshots/ID08.png) · [ID08_2.png](Screenshots/ID08_2.png)

### ID09

**Missing HTTP security headers**

- **Affected component:** nginx.conf
- **Baseline and risk:** Missing headers reduce browser protection against clickjacking, MIME sniffing, script injection and referrer disclosure.
- **Mitigation:** Added X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Referrer-Policy: strict-origin-when-cross-origin and CSP. Tested CSP in Report-Only mode before enforcement.
- **Retest:** curl and Firefox verified headers and tested functionality without observed CSP violations. This does not prove absence of XSS.
- **Outcome:** Mitigated
- **Standards alignment:** OWASP HTTP Headers and CSP Cheat Sheets; DISA SRG (thematic)

**Evidence:** [ID09.png](Screenshots/ID09.png) · [ID09_2.png](Screenshots/ID09_2.png) · [ID09_3.png](Screenshots/ID09_3.png)

### ID10

**Request limits and timeouts not hardened**

- **Affected component:** nginx.conf
- **Baseline and risk:** Default limits may allow unnecessary resource consumption.
- **Mitigation:** Set client_max_body_size 1m, client_header_timeout 10s, client_body_timeout 10s and send_timeout 10s.
- **Retest:** Normal requests returned HTTP 200; a 2 MB request returned HTTP 413. Timeout behaviour was not independently tested.
- **Outcome:** Partially verified
- **Standards alignment:** SC-5; DISA SRG availability (thematic)

**Evidence:** [ID10.png](Screenshots/ID10.png) · [ID10_2.png](Screenshots/ID10_2.png) · [ID10_3.png](Screenshots/ID10_3.png)

### ID11

**Log rotation not configured**

- **Affected component:** docker-compose.yml
- **Baseline and risk:** Unbounded Nginx container logs may consume host disk space.
- **Mitigation:** Configured json-file driver with max-size 10m and max-file 3.
- **Retest:** Docker inspection confirmed settings; HTTPS and logs remained available. Actual rollover was not independently tested.
- **Outcome:** Mitigated; rollover untested
- **Standards alignment:** AU-4; CIS Docker logging guidance (thematic)

**Evidence:** [ID11.png](Screenshots/ID11.png) · [ID11_2.png](Screenshots/ID11_2.png) · [ID11_3.png](Screenshots/ID11_3.png)

### ID12

**Flask container runs as root**

- **Affected component:** flask.dockerfile
- **Baseline and risk:** UID 0 increases potential impact of application compromise.
- **Mitigation:** Created dedicated user UID/GID 10001 and adjusted mounted log directory ownership.
- **Retest:** Process identity confirmed non-root execution; logs writable and HTTPS returned 200.
- **Outcome:** Mitigated
- **Standards alignment:** AC-6; SP 800-190 image configuration; CIS non-root guidance

**Evidence:** [ID12.png](Screenshots/ID12.png) · [ID12_2.png](Screenshots/ID12_2.png)

### ID13

**Vulnerable container image components**

- **Affected component:** flask.dockerfile / nginx.dockerfile
- **Baseline and risk:** Outdated Python 3.8 image and vulnerable packages increased exposure.
- **Mitigation:** Replaced Python 3.8 with python:3.12-slim-bookworm; updated base images and OS packages; rebuilt and rescanned.
- **Retest:** Initial HIGH/CRITICAL findings fell from 3149 to 103 (96.73%); initial fixable findings fell from 2639 to 0. Later patching reduced Flask HIGH/CRITICAL to 88. Final filtered scans detected no fixable HIGH/CRITICAL findings in either image. Residual findings remain.
- **Outcome:** Partially mitigated
- **Standards alignment:** SI-2; RA-5; SP 800-190 image vulnerabilities; SSDF RV.2

**Evidence:** [ID13.png](Screenshots/ID13.png) · [ID13_2.png](Screenshots/ID13_2.png) · [ID13_3.png](Screenshots/ID13_3.png) · [ID13_4.png](Screenshots/ID13_4.png)

Scan reports: [ID13-flask-before.txt](scans/ID13-flask-before.txt) · [ID13-flask-fixable-before.txt](scans/ID13-flask-fixable-before.txt) · [ID13-flask-after.txt](../after/scans/ID13-flask-after.txt) · [ID13-flask-fixable-after.txt](../after/scans/ID13-flask-fixable-after.txt) · [patched-flask.txt](../after/scans/patched-flask.txt) · [patched-nginx.txt](../after/scans/patched-nginx.txt)

### ID14

**Unpinned Python dependencies**

- **Affected component:** requirements.txt
- **Baseline and risk:** Uncontrolled dependency changes reduce build consistency and increase supply-chain risk.
- **Mitigation:** Pinned direct and transitive Python dependencies to exact versions.
- **Retest:** pip freeze comparison and pip check confirmed installed versions and dependency consistency; HTTPS remained functional and vulnerability findings did not increase in the performed retest.
- **Outcome:** Mitigated
- **Standards alignment:** CM-2; SSDF PW.4; SP 800-190 image vulnerabilities

**Evidence:** [ID14.png](Screenshots/ID14.png) · [ID14_2.png](Screenshots/ID14_2.png) · [ID14_3.png](Screenshots/ID14_3.png)

### ID15

**Nginx master process runs as root**

- **Affected component:** nginx.dockerfile / nginx.conf / docker-compose.yml
- **Baseline and risk:** Root execution increases potential compromise impact.
- **Mitigation:** Set UID/GID 101, moved PID file to /tmp, used internal HTTPS port 8443 and supplementary group 10002 for restricted TLS key access.
- **Retest:** Master and worker processes ran as UID 101; key readable but not writable by Nginx; HTTPS, headers and logs remained functional.
- **Outcome:** Mitigated
- **Standards alignment:** AC-6; SP 800-190 image configuration; CIS non-root guidance

**Evidence:** [ID15.png](Screenshots/ID15.png) · [ID15_2.png](Screenshots/ID15_2.png) · [ID15_3.png](Screenshots/ID15_3.png) · [ID15_4.png](Screenshots/ID15_4.png) · [ID15_5.png](Screenshots/ID15_5.png)

### ID16

**Excessive capabilities and privilege acquisition**

- **Affected component:** docker-compose.yml
- **Baseline and risk:** Default capabilities and absent no-new-privileges setting increase potential compromise impact.
- **Mitigation:** Set cap_drop: ALL and security_opt: no-new-privileges:true for both containers.
- **Retest:** Capability bounding sets reduced from 14 to zero; NoNewPrivs changed from 0 to 1; seccomp filtering remained enabled and tested functionality was preserved.
- **Outcome:** Mitigated
- **Standards alignment:** AC-6; SP 800-190 runtime security; CIS capabilities guidance

**Evidence:** [ID16.png](Screenshots/ID16.png) · [ID16_2.png](Screenshots/ID16_2.png)

### ID17

**Missing container resource limits**

- **Affected component:** docker-compose.yml
- **Baseline and risk:** Unrestricted CPU, memory and process consumption can affect host availability.
- **Mitigation:** Flask: 256 MiB, 1 CPU, 128 PIDs. Nginx: 128 MiB, 0.5 CPU, 64 PIDs. Memory-plus-swap limit equals memory limit.
- **Retest:** Docker and cgroup inspection confirmed limits; 100 HTTPS requests with five concurrent requests succeeded, with no observed restart or OOM termination.
- **Outcome:** Mitigated within tested load
- **Standards alignment:** SC-5; SC-6; CIS resource limits guidance

**Evidence:** [ID17.png](Screenshots/ID17.png) · [ID17_2.png](Screenshots/ID17_2.png) · [ID17_3.png](Screenshots/ID17_3.png) · [ID17_4.png](Screenshots/ID17_4.png) · [ID17_5.png](Screenshots/ID17_5.png)

### ID18

**Writable container root filesystems**

- **Affected component:** docker-compose.yml
- **Baseline and risk:** Writable application and configuration files can facilitate tampering and persistence.
- **Mitigation:** Enabled read_only: true for both containers; provided /tmp tmpfs, Nginx cache tmpfs and dedicated Flask log storage.
- **Retest:** Root filesystem writes rejected; temporary storage, logging and HTTPS remained functional.
- **Outcome:** Mitigated
- **Standards alignment:** CM-5; SP 800-190 runtime security; CIS read-only filesystem guidance

**Evidence:** [ID18.png](Screenshots/ID18.png) · [ID18_2.png](Screenshots/ID18_2.png) · [ID18_3.png](Screenshots/ID18_3.png)

## Network and TLS verification

```mermaid
flowchart TD
    A[Local client] -->|HTTPS 127.0.0.1:8443| B[Nginx non-root UID 101]
    B -->|Internal HTTP port 5000| C[Flask non-root UID 10001]
```

Nginx is the only published host-port entry point of the target application; Flask has no published host port. The VM also had Apache on ports 80 and 443 and a separate laboratory application on 5000. This is not a claim of complete VM isolation. Internal traffic is HTTP. TLS 1.2 accepts ECDHE-RSA AES-GCM only; TLS 1.3 accepts AES-GCM and ChaCha20-Poly1305. Nmap reported minimum cipher strength A, not a comprehensive TLS compliance grade. ChaCha20 is not listed in the selected NIST revision's TLS 1.3 suite guidance; FIPS validation was not demonstrated.

Evidence: [Final network scan](../after/scans/final-network-scan.txt) · [Final TLS scan](../after/scans/final-tls-scan.txt).

## Vulnerability assessment

| Image / stage | Reported findings | HIGH + CRITICAL |
|---|---:|---:|
| Flask original baseline | Not established here | 3149 |
| Flask initial remediation | Not established here | 103 |
| Flask before final package updates | 386 | Not confirmed here |
| Flask after final package updates | 375 | 88 |
| Nginx before final updates | 48 | Not confirmed here |
| Nginx after base image update | 33 | Not confirmed here |
| Nginx after final package updates | 0 reported | 0 reported |

The final Flask HIGH/CRITICAL reduction relative to the original baseline is approximately 97.21%, subject to comparable scan scope and database settings. The final Flask total includes 369 OS and 6 Python package findings. Final filtered scans using `--ignore-unfixed --severity HIGH,CRITICAL` reported zero fixable findings for both images. Confirm scan filters before comparing total counts; a zero result is not proof of absence of vulnerabilities.

Remaining critical findings: CVE-2025-7458 (libsqlite3-0, 3.40.1-2+deb12u2) and CVE-2023-45853 (zlib1g, 1:1.2.13.dfsg-1+deb12u1, will_not_fix). No fixed version was reported in the final scan. Application-specific exploitability has not been established.

## Automated verification and Jenkins

The repository-based Jenkins pipeline checks out source using a read-only GitHub deployment key, validates Compose configuration, builds images, deploys a separate test project, performs an HTTPS health check with explicit certificate trust, and runs the infrastructure verification script. A successful run reported **25/25 checks passed**. The checks cover selected TLS, headers, process identity, capabilities, no-new-privileges, read-only filesystems, resource limits, port publication and certificate/key handling. The final package changes still require a fresh repository-based Jenkins run after the final push.

Implementation: [Jenkinsfile](../../Jenkinsfile) · [Verification script](../../Application_1/verify-security.sh) · [Test Compose configuration](../../ci-cd/docker-compose.test.yml).

Evidence: [Jenkins screenshot](Screenshots/Jenkins.png). [Jenkins screenshot](Screenshots/Jenkins2.png) . The original document also references `Screenshots/Automated_verification.png`; its presence is not confirmed by the supplied directory listing. Verify its exact filename before linking it.

## Compliance mapping

The following mappings relate observed engineering measures to selected controls and guidance. NIST SP 800-53 identifiers and SSDF practice identifiers are official; the association with our work is an assessment decision. CIS and DISA mappings are thematic because exact benchmark revisions and control IDs have not been established. NIST TLS cipher guidance is cited by topic rather than an unverified subsection number. No full compliance or formal certification is claimed.

| Finding | Standard / control | Baseline → implementation | Assessment |
|---|---|---|---|
| [ID01](#id01) | SA-11; SSDF PW.8 | Incorrect container startup command → Corrected the final CMD instruction and rebuilt the Flask image. | Resolved |
| [ID02](#id02) | SP 800-52r2 §3.2; SC-12 | Untrusted self-signed TLS certificate → Retained a self-signed certificate for the controlled lab and used explicit certificate trust for testing. Recommend a trusted CA-issued certificate for production. | Lab exception |
| [ID03](#id03) | SP 800-52r2 §3.2.1 | Certificate hostname mismatch → Regenerated certificate for localhost. | Mitigated |
| [ID04](#id04) | SP 800-52r2 §3.2.1 | Missing Subject Alternative Name → Generated certificate with DNS:localhost and IP:127.0.0.1 SAN entries. | Mitigated |
| [ID05](#id05) | SP 800-52r2 §3.2; SP 800-190 sensitive data guidance; SC-12 | TLS private key embedded in image → Removed key generation from Dockerfile; mounted certificates read-only at runtime; set private-key permissions to 0640; excluded certificate files from Git and build context; added generate-certs.sh and selectively removed affected historical local images. | Mitigated; historical exposure review remains |
| [ID06](#id06) | SP 800-52r2 server cipher-suite guidance | Static RSA key exchange accepted → Restricted TLS 1.2 to ECDHE-RSA AES-GCM suites. | Mitigated |
| [ID07](#id07) | SP 800-52r2 server cipher-suite guidance | CBC cipher suites accepted → Restricted TLS 1.2 to AES-GCM suites. | Mitigated |
| [ID08](#id08) | DISA Web Server SRG information disclosure (thematic); OWASP Server header | Nginx version disclosure → Set server_tokens off. | Mitigated |
| [ID09](#id09) | OWASP HTTP Headers and CSP Cheat Sheets; DISA SRG (thematic) | Missing HTTP security headers → Added X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Referrer-Policy: strict-origin-when-cross-origin and CSP. Tested CSP in Report-Only mode before enforcement. | Mitigated |
| [ID10](#id10) | SC-5; DISA SRG availability (thematic) | Request limits and timeouts not hardened → Set client_max_body_size 1m, client_header_timeout 10s, client_body_timeout 10s and send_timeout 10s. | Partially verified |
| [ID11](#id11) | AU-4; CIS Docker logging guidance (thematic) | Log rotation not configured → Configured json-file driver with max-size 10m and max-file 3. | Mitigated; rollover untested |
| [ID12](#id12) | AC-6; SP 800-190 image configuration; CIS non-root guidance | Flask container runs as root → Created dedicated user UID/GID 10001 and adjusted mounted log directory ownership. | Mitigated |
| [ID13](#id13) | SI-2; RA-5; SP 800-190 image vulnerabilities; SSDF RV.2 | Vulnerable container image components → Replaced Python 3.8 with python:3.12-slim-bookworm; updated base images and OS packages; rebuilt and rescanned. | Partially mitigated |
| [ID14](#id14) | CM-2; SSDF PW.4; SP 800-190 image vulnerabilities | Unpinned Python dependencies → Pinned direct and transitive Python dependencies to exact versions. | Mitigated |
| [ID15](#id15) | AC-6; SP 800-190 image configuration; CIS non-root guidance | Nginx master process runs as root → Set UID/GID 101, moved PID file to /tmp, used internal HTTPS port 8443 and supplementary group 10002 for restricted TLS key access. | Mitigated |
| [ID16](#id16) | AC-6; SP 800-190 runtime security; CIS capabilities guidance | Excessive capabilities and privilege acquisition → Set cap_drop: ALL and security_opt: no-new-privileges:true for both containers. | Mitigated |
| [ID17](#id17) | SC-5; SC-6; CIS resource limits guidance | Missing container resource limits → Flask: 256 MiB, 1 CPU, 128 PIDs. Nginx: 128 MiB, 0.5 CPU, 64 PIDs. Memory-plus-swap limit equals memory limit. | Mitigated within tested load |
| [ID18](#id18) | CM-5; SP 800-190 runtime security; CIS read-only filesystem guidance | Writable container root filesystems → Enabled read_only: true for both containers; provided /tmp tmpfs, Nginx cache tmpfs and dedicated Flask log storage. | Mitigated |

### Network and development assurance

| Control / practice | Official control or practice name | Implementation and limitation |
|---|---|---|
| CM-7 / SC-7 | Least Functionality / Boundary Protection | Restricted host port publication; complete host isolation not assessed. |
| PO.3 | Implement Supporting Toolchains | GitHub, Jenkins and Docker integrated. |
| PO.4 | Define and Use Criteria for Software Security Checks | 25 automated checks with pass/fail results. |
| PO.5 | Implement and Maintain Secure Environments for Software Development | Separate test Compose project; Jenkins host isolation not established. |
| PS.1 | Protect All Forms of Code from Unauthorized Access and Tampering | Read-only deployment key; wider source access governance not assessed. |
| PW.8 | Test Executable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | Automated verification and health checks. |
| PW.9 | Configure Software to Have Secure Settings by Default | Version-controlled hardened configurations. |
| RV.1 / RA-5 | Identify and Confirm Vulnerabilities on an Ongoing Basis / Vulnerability Monitoring and Scanning | Manual Trivy scans; continuous scanning not established. |
| RV.2 / SI-2 | Assess, Prioritize, and Remediate Vulnerabilities / Flaw Remediation | Package updates and rescans; residual findings remain. |

## Residual risks and remediation plan

| Risk / limitation | Existing protection | Recommended action |
|---|---|---|
| Self-signed certificate | Explicit lab trust | Use trusted CA-issued certificate and lifecycle management before production. |
| TLS 1.3 cipher alignment | Modern TLS suites | Restrict to selected NIST-approved suites if required and retest; assess FIPS requirements. |
| Remaining Flask CVEs | Non-root execution, dropped capabilities, no-new-privileges, read-only root and limited exposure | Assess actual exploitability; evaluate alternative supported images or removal of unused packages. Monitor advisories weekly and review within 30 days. |
| Historical key exposure | Runtime read-only mount and restricted permissions | Confirm Git history and caches; rotate any potentially exposed key and assess distributed images. |
| Nginx timeout and log rollover | Configured limits | Independently test timeout behaviour and actual log rollover. |
| Mutable base image tags | Supported image tags and pinned Python dependencies | Consider digest pinning with controlled updates. |
| Jenkins Docker daemon access | Separate application test project | Use protected dedicated build agents; Docker socket access can confer host-equivalent privileges. |
| Manual vulnerability scanning | Baseline and final Trivy reports | Add automated scanning and risk-based failure criteria to pipeline. |
| Unrelated VM services and internal HTTP | Loopback HTTPS publication; no Flask host port | Review host firewall, unnecessary services, network segmentation and internal TLS for production. |
| Application-level coverage | Selected infrastructure checks | Integrate Person B changes and perform end-to-end security testing. |

Residual vulnerability acceptance is proposed only for the controlled laboratory, subject to appropriate risk-owner approval. Compensating controls reduce exposure but do not establish that remaining CVEs are unexploitable. Rebuild and retest after available fixes, and record any approved exceptions with an owner and review date.

## Evidence index

All paths are relative to `docs/baseline/infra-findings.md`. Finding-specific screenshot links are included above. The directory inventory showed 56 screenshots in baseline and none in after, plus 17 text reports. No evidence files have been renamed or moved.

### Baseline scan reports

- [ID13-flask-before.txt](scans/ID13-flask-before.txt)
- [ID13-flask-fixable-before.txt](scans/ID13-flask-fixable-before.txt)

### Post-mitigation scan reports

- [final-flask-fixable.txt](../after/scans/final-flask-fixable.txt)
- [final-flask.txt](../after/scans/final-flask.txt)
- [final-network-scan.txt](../after/scans/final-network-scan.txt)
- [final-nginx-fixable.txt](../after/scans/final-nginx-fixable.txt)
- [final-nginx.txt](../after/scans/final-nginx.txt)
- [final-tls-scan.txt](../after/scans/final-tls-scan.txt)
- [ID13-flask-after.txt](../after/scans/ID13-flask-after.txt)
- [ID13-flask-fixable-after.txt](../after/scans/ID13-flask-fixable-after.txt)
- [ID14-flask-after.txt](../after/scans/ID14-flask-after.txt)
- [patched-flask-fixable.txt](../after/scans/patched-flask-fixable.txt)
- [patched-flask.txt](../after/scans/patched-flask.txt)
- [patched-nginx-fixable.txt](../after/scans/patched-nginx-fixable.txt)
- [patched-nginx.txt](../after/scans/patched-nginx.txt)
- [updated-flask.txt](../after/scans/updated-flask.txt)
- [updated-nginx.txt](../after/scans/updated-nginx.txt)

### Additional screenshots

- [trivy_scan](Screenshots/trivy_scan.png)
- [vulnerability scan](Screenshots/vuln_scan.png)
- [nmap scan](Screenshots/nmap.png)
- [Testing application](Screenshots/app_test.png)

The generic screenshot names do not establish their contents; review them before using them as evidence. Validate every relative link on the VM and inspect screenshots for credentials or other sensitive information before publishing.

## Conclusion

All 18 findings have been documented and mapped to relevant guidance. The technical controls reduce the target application's exposure and improve repeatability of testing. The laboratory certificate exception, residual CVEs, incomplete behavioural tests and CI/CD limitations remain explicitly documented. Final evidence review, Git push, integrated testing and a fresh Jenkins run are required before final submission.

## References

1. McKay, K. and Cooper, D. (2019). *Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations*. NIST SP 800-52 Rev. 2. https://doi.org/10.6028/NIST.SP.800-52r2
2. Souppaya, M., Morello, J. and Scarfone, K. (2017). *Application Container Security Guide*. NIST SP 800-190. https://doi.org/10.6028/NIST.SP.800-190
3. Souppaya, M., Scarfone, K. and Dodson, D. (2022). *Secure Software Development Framework (SSDF) Version 1.1*. NIST SP 800-218. https://doi.org/10.6028/NIST.SP.800-218
4. Joint Task Force (2020). *Security and Privacy Controls for Information Systems and Organizations*. NIST SP 800-53 Rev. 5. https://doi.org/10.6028/NIST.SP.800-53r5
5. CIS (n.d.). *CIS Docker Benchmark*. https://www.cisecurity.org/benchmark/docker
6. DISA (n.d.). *Web Server Security Requirements Guide*. https://public.cyber.mil/stigs/
7. OWASP (n.d.). *HTTP Security Response Headers Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html
8. OWASP (n.d.). *Content Security Policy Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html
9. Docker (n.d.). *JSON File Logging Driver*. https://docs.docker.com/engine/logging/drivers/json-file/
10. Docker (n.d.). *Compose Services Reference*. https://docs.docker.com/reference/compose-file/services/
11. Docker (n.d.). *Docker Engine Security*. https://docs.docker.com/engine/security/
12. NGINX (n.d.). *ngx_http_ssl_module*. https://nginx.org/en/docs/http/ngx_http_ssl_module.html
13. Aqua Security (n.d.). *Trivy Documentation*. https://trivy.dev/docs/
14. Jenkins (n.d.). *Pipeline Documentation*. https://www.jenkins.io/doc/book/pipeline/
15. Nmap (n.d.). *ssl-enum-ciphers NSE Script*. https://nmap.org/nsedoc/scripts/ssl-enum-ciphers.html


## Final Integration and Deployment Testing

**Date:** 8 December 2026

Following feedback from the application security team member, additional deployment testing was conducted using a separate checkout containing both infrastructure and application changes.

| Deployment issue | Resolution | Verification |
|---|---|---|
| Flask could not write to the mounted logging directory | Updated `generate-certs.sh` to prepare the directory with UID/GID 10001 and restricted permissions | Flask successfully wrote to the logging directory |
| Nginx required access to the TLS private key while running as a non-root user | Configured certificate group 10002 and private key permissions of 0640 | Nginx could read but not modify the private key |
| Environment variable template was incomplete | Updated `.env.example` with all four required variables using placeholders | Configuration template updated without exposing real secrets |
| Remaining container package vulnerabilities | Updated operating system packages in both Dockerfiles | Images rebuilt successfully |
| Nginx failed to resolve the Flask upstream during deployment | Recreated the Compose network and started Flask before Nginx | Both containers started and HTTPS returned HTTP 200 |
| Deployment instructions were incomplete | Updated README with installation, verification and troubleshooting instructions | Deployment procedure tested in a separate checkout |

### Verification Results

- Both container images built successfully.
- Both containers started successfully.
- Flask operated as non-root UID 10001.
- Nginx operated as non-root UID 101.
- Flask logging directory was writable by the intended application user.
- Nginx could read but not modify the TLS private key.
- HTTPS returned HTTP 200.
- HTTP security headers remained enabled.

### Limitations

Full authentication and credential rotation functionality require final integration testing. The underlying cause of the Nginx upstream resolution failure has not been conclusively established, although a working deployment procedure has been documented.

### Collaborative Development

The deployment issues were identified through peer feedback and addressed before the final integration of infrastructure and application security changes. The fixes were committed to the infrastructure branch and pushed for peer review.
