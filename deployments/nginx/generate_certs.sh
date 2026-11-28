#!/bin/bash
# generate_certs.sh — Generate self-signed TLS certificate for local dev
# For production, replace with Let's Encrypt / cert-manager / ACM.
set -e
CERTS_DIR="$(dirname "$0")/certs"
mkdir -p "$CERTS_DIR"

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "$CERTS_DIR/aegisops.key" \
  -out    "$CERTS_DIR/aegisops.crt" \
  -subj   "/C=US/ST=CA/L=SanFrancisco/O=AegisOps/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,DNS:aegisops.local,IP:127.0.0.1"

echo "✅ Self-signed cert generated:"
echo "   $CERTS_DIR/aegisops.crt"
echo "   $CERTS_DIR/aegisops.key"
echo ""
echo "⚠️  For production: replace with a real CA-signed certificate."
