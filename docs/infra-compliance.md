# Infrastructure Compliance Assessment

**Application:** Credential Rotation Tracker | **Owner:** Person A (Infrastructure) | **Date:** 8 December 2026

## 1. Scope and methodology

Targeted assessment against DISA Web Server SRG V4R5 using the supplied XCCDF XML. Official V-IDs, titles and Check Text below are extracted from that file. Implementation and retest descriptions are based on the supplied infrastructure findings log, not a new live audit. Statuses are engineering assessments, not official certification. Unselected SRG controls are not assessed.

Evidence: [Infrastructure findings and screenshots](baseline/infra-findings.md), [TLS scan](after/scans/final-tls-scan.txt), [Network scan](after/scans/final-network-scan.txt). Paths assume this document is saved under `docs/`. Raw scan files and final repository state were not independently rechecked.

## 2. Web Server SRG mapping

| V-ID | Official requirement | Finding | Implementation / reported evidence | Assessment | Remaining action |
|---|---|---|---|---|---|
| V-206353 | The web server must use cryptography to protect the integrity of remote sessions. | ID06, ID07 | TLS protects external sessions; final TLS scan records negotiated suites. | Implemented for external HTTPS | Internal HTTP remains outside this verified boundary. |
| V-206376 | The web server must not be a proxy server. | Architecture | Nginx forwards requests to Flask. | Open | Reverse proxy is intentional; document deviation and seek approval. |
| V-206384 | The web server must protect system resources and privileged operations from hosted applications. | ID12, ID15–18 | Non-root users, dropped capabilities, no-new-privileges, resource limits and read-only roots verified. | Partially verified | Review all application access against operational need. |
| V-206386 | The web server must be configured to use a specified IP address and port. | Network verification | Host publication restricted to 127.0.0.1:8443; Flask has no published port. | Partially verified | Test all alternative host addresses and inspect actual Nginx listener. |
| V-206387 | The web server must encrypt passwords during transmission. | ID06, ID07 | External HTTPS protects credentials in transit to Nginx. | Partially verified | Internal HTTP to Flask is not encrypted; verify password paths and implement internal TLS if required. |
| V-206389 | Only authenticated system administrators or the designated PKI Sponsor for the web server must have access to the web servers private key. | ID05, ID15 | Key mode 0640, restricted group 10002, read-only mount; Nginx service can read key. | Partially verified | Verify authorized identities and group membership; assess service access and historical copies. |
| V-206412 | Warning and error messages displayed to clients must be modified to minimize the identity of the web server, patches, loaded modules, and directory paths. | ID08 | server_tokens off; curl confirmed version hidden. | Partially verified | Inspect representative error pages for paths, modules and patch details. |
| V-206413 | Debugging and trace information used to diagnose the web server must be disabled. | ID12, ID15 | Flask non-debug startup reported. | Not fully verified | Inspect effective Nginx configuration for debugging and tracing. |
| V-206421 | The web server must use a logging mechanism that is configured to allocate log record storage capacity large enough to accommodate the logging requirements of the web server. | ID11 | Docker json-file rotation 10m/3 confirmed. | Partially verified | Establish storage and retention requirements under SP 800-92; test rollover. |
| V-206428 | The web server must prohibit or restrict the use of nonsecure or unnecessary ports, protocols, modules, and/or services. | ID06, ID07; network | TLS 1.2/1.3; only target host port 8443 published. | Partially verified | Review modules, internal HTTP and unrelated VM services separately. |
| V-206433 | The web server must be tuned to handle the operational requirements of the hosted application. | ID10, ID17 | 1 MiB request limit; 10-second timeouts; resource limits; 2 MB request returned 413; 100 requests at concurrency five succeeded. | Partially verified | Assess expected traffic and independently test timeouts and DoS resilience. |
| V-206434 | The web server must employ cryptographic mechanisms (TLS/DTLS/SSL) preventing the unauthorized disclosure of information during transmission. | ID06, ID07 | External client-to-Nginx traffic encrypted; TLS scan and HTTPS health check reported. | Implemented for external HTTPS | Internal traffic remains HTTP; review any additional external connections. |
| V-206439 | A web server must maintain the confidentiality of controlled information during transmission through the use of an approved TLS version. | ID06, ID07 | TLS 1.2/1.3 enabled; TLS 1.3 ChaCha20-Poly1305 observed. | Open | Restrict suites to applicable NIST-approved algorithms and assess FIPS validation. |
| V-206440 | The web server must remove all export ciphers to protect the confidentiality and integrity of transmitted information. | ID06, ID07 | Final TLS scan reports only modern ECDHE/AES-GCM and TLS 1.3 suites; no export suites reported. | Implemented | Repeat scan after configuration changes. |
| V-206443 | The web server must install security-relevant software updates within 30 days unless the time period is directed by an authoritative source (e.g., IAVM, CTOs, DTMs, STIGs). | ID13, ID14 | Updated images and packages; Trivy rescans reported zero fixable high/critical findings with ignore-unfixed filter. | Not fully verified | Establish release-to-install records and 30-day patch process; residual CVEs remain. |
| V-264357 | The web server must provide protected storage for cryptographic keys with organization-defined safeguards and/or hardware protected key store. | ID05, ID15 | Restricted filesystem storage and read-only key mount. | Partially verified | Define organizational safeguards and verify adequacy; evaluate protected keystore. |

| V-264362 | The web server must use HTTP/2, at a minimum.  | Network verification | HTTP/1.1 observed in testing. | Not verified | Test HTTP/2 negotiation; enable if absent and required. |

## 3. Official Check Text

The following text is reproduced from the supplied XML for traceability.

### V-206353

Review the web server documentation and configuration to make certain that the web server is configured to use cryptography to protect the integrity of remote access sessions.

If the web server is not configured to use cryptography to protect the integrity of remote access sessions, this is a finding.

### V-206376

Review the web server documentation and deployed configuration to determine if the web server is also a proxy server.

If the web server is also acting as a proxy server, this is a finding.

### V-206384

Review the web server documentation and configuration to determine the access to server resources given to hosted applications.

If hosted applications have access to more system resources than needed for operation, this is a finding.

### V-206386

Review the web server documentation and deployment configuration to determine whether the web server is configured to listen on a specified IP address and port.

Request a client user try to access the web server on any other available IP addresses on the hosting hardware.

If an IP address is not configured on the web server or a client can reach the web server on other IP addresses assigned to the hosting hardware, this is a finding.

### V-206387

Review the web server documentation and deployed configuration to determine whether passwords are being passed to or from the web server.

If the transmission of passwords is not encrypted, this is a finding.

### V-206389

If the web server does not have a private key, this is N/A. 

Review the web server documentation and deployed configuration to determine whether only authenticated system administrators and the designated PKI Sponsor for the web server can access the web server private key.

If the private key is accessible by unauthenticated or unauthorized users, this is a finding.

### V-206412

Review the web server documentation and deployed configuration to determine whether the web server offers different modes of operation that will minimize the identity of the web server, patches, loaded modules, and directory paths given to clients on error conditions.

If the web server is not configured to minimize the information given to clients, this is a finding.

### V-206413

Review the web server documentation and deployed configuration to determine if debugging and trace information are enabled.

If the web server is configured with debugging and trace information enabled, this is a finding.

### V-206421

Review the web server documentation and deployment configuration to determine if the web server is using a logging mechanism to store log records. If a logging mechanism is in use, validate that the mechanism is configured to use record storage capacity in accordance with specifications within NIST SP 800-92 for log record storage requirements.

If the web server is not using a logging mechanism, or if the mechanism has not been configured to allocate log record storage capacity in accordance with NIST SP 800-92, this is a finding.

### V-206428

Review the web server documentation and deployment configuration to determine which ports and protocols are enabled.

Verify that the ports and protocols being used are permitted, necessary for the operation of the web server and the hosted applications and are secure for a production system.

If any of the ports or protocols are not permitted, are nonsecure or are not necessary for web server operation, this is a finding.

### V-206433

Review the web server documentation and deployed configuration to determine what parameters are set to tune the web server.

Review the hosted applications along with risk analysis documents to determine the expected user traffic.

If the web server has not been tuned to avoid a DoS, this is a finding.

### V-206434

Review the web server documentation and deployed configuration to determine whether the transmission of data between the web server and external devices is encrypted.

If the web server does not encrypt the transmission, this is a finding.

### V-206439

Review the web server documentation and deployed configuration to determine which version of TLS is being used.

If the TLS version is not an approved version according to NIST SP 800-52 or non-FIPS-approved algorithms are enabled, this is a finding.

### V-206440

Review the web server documentation and deployed configuration to determine if export ciphers are removed.

If the web server does not have the export ciphers removed, this is a finding.

### V-206443

Verify the web server installs security-relevant software updates within 30 days unless the time period is directed by an authoritative source (e.g., IAVM, CTOs, DTMs, STIGs).

If security-relevant software updates to the web server are not installed within 30 days, unless the time period is directed by an authoritative source, this is a finding.

### V-264357

Verify the web server is configured to provide protected storage for cryptographic keys with organization-defined safeguards and/or hardware protected key store.

If the web server is not configured to provide protected storage for cryptographic keys with organization-defined safeguards and/or hardware protected key store, this is a finding.

### V-264362

Verify the web server uses HTTP/2. 

If the web server does not use HTTP/2 at a minimum, this is a finding.

## 4. NIST SP 800-52 Rev. 2 alignment

This section carries forward the TLS assessment in the infrastructure findings log. The NIST publication itself was not supplied or independently reopened for this document; the mappings are thematic, not a clause-by-clause audit.
| Topic | Finding | Reported result | Assessment |
|---|---|---|---|
| Certificate trust | ID02 | Self-signed certificate with explicit laboratory trust | Lab exception; trusted CA required for production |
| Certificate identity | ID03, ID04 | localhost and 127.0.0.1 SAN entries | Mitigated within lab scope |
| Private key protection | ID05, ID15 | Runtime read-only mount and restricted permissions | Partial; historical exposure and key lifecycle remain |
| TLS protocol versions | ID06, ID07 | TLS 1.2 and 1.3 enabled | Aligned by version; not proof of full compliance |
| TLS 1.2 suites | ID06, ID07 | ECDHE-RSA AES-GCM only; static RSA and CBC removed | Hardened; FIPS validation not demonstrated |
| TLS 1.3 suites | ID06, ID07 | AES-GCM and ChaCha20-Poly1305 | Partial alignment; ChaCha20 not listed in selected revision per findings log |
| Internal transport | Network | HTTP between Nginx and Flask | Not encrypted; review production requirement |

## 5. Residual risk and follow-up

Proposed actions, subject to risk-owner approval: before production, resolve certificate trust, internal transport, TLS algorithm alignment, reverse-proxy deviation and HTTP/2 verification. Within 30 days, review patch records, log retention, historical key exposure and remaining image vulnerabilities; monitor advisories weekly. Re-run the Jenkins verification pipeline against the final merged revision. The previously reported 25/25 checks do not establish full SRG compliance.

## 6. Conclusion

The reported infrastructure changes reduce exposure and improve confidentiality, integrity and availability. Full Web Server SRG and NIST TLS compliance is not demonstrated. Open and partially verified controls must remain visible rather than being marked compliant on the basis of configuration changes alone.

## 7. References

- DISA, Web Server Security Requirements Guide V4R5, supplied `U_Web_Server_SRG_V4R5_Manual-xccdf.xml` (primary source for SRG requirements and Check Text).

- NIST SP 800-52 Rev. 2, Guidelines for the Selection, Configuration, and Use of TLS Implementations: https://doi.org/10.6028/NIST.SP.800-52r2 (reference carried forward from findings).

- NIST SP 800-92, Guide to Computer Security Log Management: https://doi.org/10.6028/NIST.SP.800-92 (referenced by V-206421).

- [Infrastructure Security Assessment](baseline/infra-findings.md).
