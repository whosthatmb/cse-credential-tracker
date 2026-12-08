#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

CERT_DIR="${1:-certs}"
CERT_GROUP=10002

# Prepare Flask logging directory
sudo install -d -m 750 -o 10001 -g 10001 ./logs

# Prepare persistent Flask logging directory
LOG_DIR="./logs"
FLASK_UID=10001
FLASK_GID=10001

sudo install -d -m 750 \
    -o "$FLASK_UID" \
    -g "$FLASK_GID" \
    "$LOG_DIR"

echo "Flask logging directory prepared."

# Prevent accidental replacement of existing certificates.
if [ -e "$CERT_DIR" ] || [ -L "$CERT_DIR" ]; then
    echo "Certificate directory already exists."
    echo "Existing files will not be overwritten."
    exit 1
fi

# Restrict permissions during certificate generation.
# Allow the non-root Nginx supplementary group to read the key.
sudo chown "$(id -u):${CERT_GROUP}" \
    "$CERT_DIR" \
    "$CERT_DIR/nginx.crt" \
    "$CERT_DIR/nginx.key"

chmod 750 "$CERT_DIR"
chmod 644 "$CERT_DIR/nginx.crt"
chmod 640 "$CERT_DIR/nginx.key"

# Generate a local certificate and private key.
openssl req -x509 -nodes -newkey rsa:2048 \
    -sha256 \
    -keyout "$CERT_DIR/nginx.key" \
    -out "$CERT_DIR/nginx.crt" \
    -days 365 \
    -subj "/C=GB/O=Cybersecurity Lab/CN=localhost" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
    -addext "basicConstraints=critical,CA:FALSE" \
    -addext "keyUsage=critical,digitalSignature,keyEncipherment" \
    -addext "extendedKeyUsage=serverAuth"

# Allow the non-root Nginx supplementary group to read the key.
sudo chown "$(id -u):${CERT_GROUP}" \
    "$CERT_DIR" \
    "$CERT_DIR/nginx.crt" \
    "$CERT_DIR/nginx.key"

chmod 750 "$CERT_DIR"
chmod 644 "$CERT_DIR/nginx.crt"
chmod 640 "$CERT_DIR/nginx.key"

echo "Certificate generation completed."
echo "Certificate: $CERT_DIR/nginx.crt"
echo "Private key: $CERT_DIR/nginx.key"
echo "For laboratory use only."
