# Infrastructure Security — Before and After

## Findings Summary

| ID | Before Hardening | After Hardening | Status |
|---|---|---|---|
| ID01 | Flask container failed to start | Startup command corrected | Fixed |
| ID02 | Untrusted self-signed certificate | Laboratory exception documented | Accepted for lab |
| ID03 | Certificate hostname mismatch | Hostname changed to localhost | Fixed |
| ID04 | Missing Subject Alternative Name | DNS and IP SAN entries added | Fixed |
| ID05 | TLS private key embedded in image | Restricted read-only runtime mount | Mitigated |
| ID06 | Static RSA key exchange permitted | ECDHE cipher suites enforced for TLS 1.2 | Fixed |
| ID07 | Weak CBC cipher suites permitted | AES-GCM enforced for TLS 1.2 | Fixed |
| ID08 | Nginx version disclosed | Server tokens disabled | Fixed |
| ID09 | Missing HTTP security headers | Security headers and CSP enforced | Fixed |
| ID10 | Unrestricted request sizes and insufficient timeouts | 1 MB request limit and security timeouts configured | Mitigated |
| ID11 | No Docker log rotation | 10 MB limit and three log files configured | Mitigated |
| ID12 | Flask running as root | Dedicated non-root UID 10001 | Fixed |
| ID13 | Vulnerable container packages | Base images and packages updated | Mitigated |
| ID14 | Unpinned Python dependencies | Exact dependency versions configured | Fixed |
| ID15 | Nginx running as root | Non-root UID 101 with restricted certificate access | Fixed |
| ID16 | Excessive container privileges | All capabilities dropped and privilege escalation restricted | Fixed |
| ID17 | No container resource limits | CPU, memory and PID limits enforced | Fixed |
| ID18 | Writable container root filesystems | Read-only filesystems and controlled writable mounts | Fixed |

## Additional Security Improvements

- HTTPS-only application access through port 8443.
- Flask isolated from direct external access.
- Automated certificate and logging-directory preparation.
- Environment variable template without real secrets.
- Automated Jenkins security verification with 25 successful checks recorded.
- Fresh-clone deployment and container permission testing.
- Web Server SRG and NIST TLS compliance assessment.

## Residual Risks

- Self-signed certificates are accepted only within the laboratory environment.
- Unfixed package vulnerabilities require continued monitoring.
- Full Web Server SRG and NIST compliance has not been demonstrated.
- Production deployment requires trusted certificates and further operational testing.
- Full application functionality requires final integration testing.

## Supporting Documentation

- [Detailed infrastructure findings](baseline/infra-findings.md)
- [Infrastructure compliance assessment](infra-compliance.md)

## Conclusion

The infrastructure was hardened using a defence-in-depth approach covering transport security, container isolation, least privilege, vulnerability management and automated security verification. Remaining risks and compliance limitations are documented to support transparent risk management.
