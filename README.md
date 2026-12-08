9fbb956b9f5be52f78397a190a98bc26ad6a2555 

# Credential Rotation Tracker

## Overview

The Credential Rotation Tracker is a containerised Flask
application protected by an Nginx HTTPS reverse proxy.

The application has been hardened as part of the
Cybersecurity Engineering assessment.

## Prerequisites

- Ubuntu or a compatible Linux environment
- Docker Engine
- Docker Compose
- OpenSSL
- Git
- Sudo access

## Deployment Instructions

### 1. Prepare the application directory

After cloning the repository, navigate to:

```bash
cd cse-credential-tracker/Application_1
```

### 2. Generate TLS certificates and prepare runtime directories

```bash
bash generate-certs.sh
```

The setup script:

- Creates the Flask logging directory with UID/GID 10001.
- Configures restricted logging directory permissions.
- Generates a self-signed TLS certificate and private key.
- Includes SAN entries for localhost and 127.0.0.1.
- Configures certificate access through supplementary group 10002.
- Restricts private key permissions to 640.

Existing certificates will not be overwritten.

Certificates, private keys and application logs are excluded from Git and the Docker build context.

### 3. Configure environment variables

Create the environment file without overwriting an existing configuration:

```bash
test -f .env || cp .env.example .env
nano .env
```

Configure all four required environment variables:

- FLASK_SECRET_KEY
- ADMIN_PASSWORD_HASH
- PAYMENTS_API_KEY
- PARTNER_TLS_CERT

Replace the example placeholders with appropriate values, including a valid administrator password hash.

The .env file must never be committed to GitHub.

### 4. Build and start the application

```bash
sudo docker compose up -d --build
```

Sudo is used to avoid restricted build-context directory access issues when using the classic Docker builder.

Flask and Nginx continue to run as non-root users inside their respective containers.

### 5. Verify container status

```bash
sudo docker compose ps -a
```

Both Flask and Nginx should be running.

### 6. Verify HTTPS connectivity

```bash
curl --cacert certs/nginx.crt -s -o /dev/null -w 'HTTP status: %{http_code}\n' https://localhost:8443/
```

The expected response is HTTP status 200.

The application can be accessed at:

https://localhost:8443

A browser certificate warning may appear until the locally generated certificate is explicitly trusted.

### 7. Verify runtime permissions

```bash
sudo docker compose exec flask sh -c 'id; test -w /app/logs && echo "PASS: Logs writable"'
```

```bash
sudo docker compose exec nginx sh -c 'id; test -r /etc/nginx/certs/nginx.key && echo "PASS: Private key readable"; test ! -w /etc/nginx/certs/nginx.key && echo "PASS: Private key not writable"'
```

Flask should run as UID 10001 and Nginx as UID 101.

### 8. View application logs

```bash
sudo docker compose logs --tail=20 flask nginx
```

### 9. Troubleshooting

If Nginx fails to resolve the Flask upstream hostname during startup, recreate the application network and start Flask first:

```bash
sudo docker compose down
sudo docker compose up -d flask
```

Wait until Flask is running, then execute:

```bash
sudo docker compose up -d nginx
```

Verify HTTPS connectivity again.

### 10. Stop the application

```bash
sudo docker compose down
```

### Fresh Clone Verification

On 8 December 2026, deployment was tested in a separate local checkout containing the combined infrastructure and application changes.

Results:

- Flask and Nginx images built successfully.
- Both containers started successfully.
- Flask created and wrote its application log.
- Nginx successfully accessed its TLS private key.
- Private key modification was prevented.
- Both containers retained their non-root identities.
- HTTPS returned HTTP 200 OK.
- HTTP security headers remained enabled.

Full application authentication and credential rotation testing are outside the scope of this infrastructure deployment verification.


## Infrastructure Security Controls

- TLS 1.2 and TLS 1.3
- Restricted TLS 1.2 cipher suites
- HTTP security headers
- Nginx version disclosure protection
- Request size limits and connection timeouts
- External TLS certificate and private key storage
- Read-only certificate bind mount
- Docker log rotation for Nginx
- Non-root Flask and Nginx containers
- Updated Flask base image and dependencies
- Dropped Linux capabilities
- No-new-privileges protection
- CPU, memory and process limits
- Sensitive file exclusion from Docker build contexts

## Certificate Security and Production Limitations

The self-signed certificate is intended exclusively
for the controlled laboratory environment.

For production deployment, Company X should obtain
a certificate from its approved internal certificate
authority or another trusted certificate authority.

Private keys must never be committed to GitHub.

## Vulnerability Assessment

Infrastructure findings, remediation decisions,
before-and-after screenshots and vulnerability
scan reports are maintained in the docs directory.

## Automated Security Verification

After starting the application, run the automated security
verification script from the Application_1 directory:

```bash
cd Application_1
./verify-security.sh
```

The script performs 25 security checks covering HTTPS,
Nginx security headers, container hardening, resource
restrictions, network exposure and certificate storage.

Prerequisites:
- Both Docker Compose containers must be running.
- The laboratory TLS certificate must be trusted locally.
- Docker Compose, Bash, curl, OpenSSL and Git must be available.

The script returns exit code 0 when all checks pass
and exit code 1 when a check fails.

Latest verified result: 25/25 checks passed
(1 December 2026).

## CI/CD Security Pipeline (Jenkins)

### Overview

Jenkins provides an automated CI/CD security pipeline
for the Credential Rotation Tracker application.

The pipeline retrieves the application from GitHub,
validates its configuration, builds Docker images,
deploys an isolated test environment and performs
automated security verification.

### Pipeline Stages

1. Checkout from GitHub
2. Validate Configuration
3. Build Docker Images
4. Deploy Test Environment
5. HTTPS Health Check
6. Automated Security Verification

### Security Controls

- Read-only GitHub SSH deploy key.
- Jenkins running as a non-root user.
- Jenkins access restricted to localhost.
- Concurrent pipeline executions disabled.
- Separate application testing environment.
- HTTPS certificate and hostname verification.
- Automated HTTP security header verification.
- Container privilege and resource limit verification.
- Private keys excluded from version control.
- Pipeline failure when security checks fail.

### Verification Results

Jenkins build #10 successfully completed all 25
automated security checks:

- Total checks: 25
- Passed: 25
- Failed: 0
- Result: SUCCESS

The repository-based pipeline configuration requires
a final verification run following the latest changes.

### Required Local Configuration

Before running the pipeline, configure:

- Jenkins with Docker and Docker Compose access.
- GitHub SSH credentials with read-only repository access.
- A local test certificate and private key.
- The CI_TEST_DIR parameter pointing to the absolute
  test environment directory on the Docker host.
- Correct certificate and log directory permissions.
- The trusted test certificate at
  /var/jenkins_home/ci-test.crt.
- Jenkins connectivity to the CI Docker network.

### Security Limitations

Jenkins requires access to the Docker socket to build
and deploy containers. This provides elevated control
over the Docker host and is accepted for the isolated
university laboratory environment.

A production deployment should use isolated build
agents and more restrictive Docker access.

The self-signed test certificate is intended for
laboratory use only.

Passing the automated security checks demonstrates
that the tested controls are functioning but does
not guarantee that the application is vulnerability-free.
