#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

CERT_DIR="${1:-certs}"
CERT_GROUP=10002

# Prevent accidental replacement of existing certificates.
if [ -e "$CERT_DIR" ] || [ -L "$CERT_DIR" ]; then
    echo "Certificate directory already exists."
    echo "Existing files will not be overwritten."
    exit 1
fi

# Restrict permissions during certificate generation.
umask 077

mkdir "$CERT_DIR"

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
sudo chgrp "$CERT_GROUP" \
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
