# Infrastructure Security Findings

## Baseline (v0-baseline)

| ID | Finding | Where | Why it matters | Decision (Fix/Accept) + justification |
|---|---|---|---|---|
| INF-01 | Nginx SSL certificate directives are commented out | nginx.conf | HTTPS may fail to start without certificate configuration | Fix - Enable and validate certificate configuration |
| INF-02 | Self-signed certificate and private key generated inside Docker image | nginx_dockerfile | Private key is stored inside the image and may be exposed to anyone with image access | Fix - Move certificate and private key outside the image |
| INF-03 | Python 3.8 base image | flask_dockerfile | Python 3.8 is no longer supported and may contain unpatched vulnerabilities | Fix - Upgrade to a supported Python version after compatibility testing |
| INF-04 | Nginx uses floating image tag | nginx_dockerfile | Builds may use different image versions over time | Fix - Pin a supported image version |
| INF-05 | TLS protocol and cipher restrictions are commented out | nginx.conf | The intended TLS policy is not explicitly enforced | Fix - Configure and test approved TLS versions and cipher suites |
| INF-06 | No explicit security headers | nginx.conf | Missing browser security controls can increase exposure to certain web attacks | Fix - Add and test appropriate security headers |
| INF-07 | No explicit container privilege restrictions | docker-compose.yml | Containers may have unnecessary privileges | Fix - Apply least-privilege controls and retest |
| INF-08 | No explicit container resource limits | docker-compose.yml | Excessive resource consumption may affect availability | Fix - Add and test suitable resource limits |
| INF-09 | Flask Dockerfile contains an invalid startup command | flask_dockerfile | Application may fail to build or start | Fix - Correct startup command and verify |
| INF-10 | Nginx publishes port 443 on all host interfaces | docker-compose.yml | Service may be accessible beyond the intended testing environment | Fix - Restrict exposure to the local VM during testing |

## Baseline Scanning

| Tool | Test | Result | Evidence |
|---|---|---|---|
| Docker Compose | Configuration validation | Passed | Screenshot A-B01 |
| Docker | Original image build | Pending | Screenshot A-B02 |
| Nmap | Port and service enumeration | Pending | |
| Nmap | TLS protocols and cipher suites | Pending | |
| Trivy | Nginx image vulnerability scan | Pending | |
| Trivy | Flask image vulnerability scan | Pending | |

## Fixes and Retesting

| Finding ID | Fix implemented | Retest performed | Result | Evidence |
|---|---|---|---|---|
| | | | | |

## Compliance Mapping

| Finding ID | Standard / Control | Initial status | Final status | Evidence |
|---|---|---|---|---|
| | | | | |

## Screenshots

| Screenshot ID | Description | Before / After |
|---|---|---|
| A-B01 | Original Docker Compose configuration | Before |
| A-B02 | Original Docker image build | Before |

## Remaining Risks

To be completed after security improvements and retesting.
