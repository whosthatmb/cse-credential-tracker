#!/usr/bin/env bash

set -uo pipefail
cd "$(dirname "$0")" || exit 1

URL="${VERIFY_URL:-https://localhost:8443}"
CERT_FILE="${VERIFY_CERT:-certs/nginx.crt}"

compose() {
    if [ -n "${VERIFY_COMPOSE_FILE:-}" ]; then
        docker compose -p "$VERIFY_PROJECT" \
            -f "$VERIFY_COMPOSE_FILE" "$@"
    else
        docker compose "$@"
    fi
}

https_curl() {
    local args=()

    if [ -n "${VERIFY_CERT:-}" ]; then
        args+=(--cacert "$VERIFY_CERT")
    fi

    if [ -n "${VERIFY_CONNECT_TO:-}" ]; then
        args+=(--connect-to "$VERIFY_CONNECT_TO")
    fi

    curl "${args[@]}" "$@"
}

PASSED=0
FAILED=0

check() {
    local description="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf '[PASS] %s\n' "$description"
        PASSED=$((PASSED + 1))
    else
        printf '[FAIL] %s\n' "$description"
        FAILED=$((FAILED + 1))
    fi
}

echo "=============================================="
echo " Credential Rotation Tracker"
echo " Automated Security Verification"
echo "=============================================="
date
echo

# Identify running containers
FLASK=$(compose ps -q flask)
NGINX=$(compose ps -q nginx)

if [ -z "$FLASK" ] || [ -z "$NGINX" ]; then
    echo "ERROR: Start both containers first."
    exit 1
fi

# HTTPS and certificate verification
echo "--- HTTPS and Certificate Security ---"

check "Trusted HTTPS connection" \
    https_curl -fsS --max-time 10 "$URL"

check "Certificate hostname validation" \
    openssl x509 -in "$CERT_FILE" \
    -noout -checkhost localhost

HEADERS=$(https_curl -fsSI --max-time 10 "$URL") || HEADERS=""

# HTTP security headers
echo
echo "--- Nginx Security Headers ---"

check "Nginx version hidden" \
    grep -Eiq '^Server: nginx[[:space:]]*$' <<< "$HEADERS"

check "MIME sniffing protection" \
    grep -Eiq '^X-Content-Type-Options: nosniff' <<< "$HEADERS"

check "Clickjacking protection" \
    grep -Eiq '^X-Frame-Options: DENY' <<< "$HEADERS"

check "Referrer policy enabled" \
    grep -Eiq '^Referrer-Policy: strict-origin-when-cross-origin' <<< "$HEADERS"

check "Content Security Policy enforced" \
    grep -Eiq '^Content-Security-Policy:' <<< "$HEADERS"

# Container security
echo
echo "--- Container Security ---"

for service in flask nginx; do

    CID=$(compose ps -q "$service")

    check "$service runs as non-root" \
        compose exec -T "$service" \
        sh -c '[ "$(id -u)" -ne 0 ]'

    check "$service capabilities dropped" \
        test "$(docker inspect \
        --format '{{json .HostConfig.CapDrop}}' "$CID")" \
        = '["ALL"]'

    check "$service privilege escalation disabled" \
        grep -q 'no-new-privileges' <<< \
        "$(docker inspect \
        --format '{{json .HostConfig.SecurityOpt}}' "$CID")"

    check "$service read-only root filesystem" \
        test "$(docker inspect \
        --format '{{.HostConfig.ReadonlyRootfs}}' "$CID")" \
        = "true"

    check "$service memory limit configured" \
        test "$(docker inspect \
        --format '{{.HostConfig.Memory}}' "$CID")" -gt 0

    check "$service CPU limit configured" \
        test "$(docker inspect \
        --format '{{.HostConfig.NanoCpus}}' "$CID")" -gt 0

    check "$service process limit configured" \
        test "$(docker inspect \
        --format '{{.HostConfig.PidsLimit}}' "$CID")" -gt 0

done

# Network and certificate storage
echo
echo "--- Network and Certificate Storage ---"

check "Flask port not published to host" \
    test -z "$(docker port "$FLASK")"

check "Nginx certificate mount is read-only" \
    grep -qx 'false' <<< \
    "$(docker inspect --format \
    '{{range .Mounts}}{{if eq .Destination "/etc/nginx/certs"}}{{println .RW}}{{end}}{{end}}' \
    "$NGINX")"

check "Private key excluded from Git tracking" \
    test -z "$(git ls-files -- certs/nginx.key)"

check "Private key covered by Git ignore rules" \
    git check-ignore certs/nginx.key

# Summary
echo
echo "=============================================="
echo " SECURITY VERIFICATION SUMMARY"
echo "=============================================="
echo "Total tests: $((PASSED + FAILED))"
echo "Passed:      $PASSED"
echo "Failed:      $FAILED"

if [ "$FAILED" -eq 0 ]; then
    echo "RESULT: ALL CHECKS PASSED"
    exit 0
else
    echo "RESULT: REVIEW FAILED CHECKS"
    exit 1
fi
