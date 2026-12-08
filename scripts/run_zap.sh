#!/usr/bin/env bash
# Menjalankan OWASP ZAP full scan terhadap aplikasi lokal memakai Podman.
# Prasyarat: aplikasi berjalan di http://127.0.0.1:5000
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p zap
BASE=${BASE:-http://127.0.0.1:5000}
podman run --rm --network=host --userns=keep-id \
  -v "$PWD/zap:/zap/wrk:Z" \
  ghcr.io/zaproxy/zaproxy:stable \
  zap-full-scan.py -t "$BASE" -r full.html -J full.json -w full.md -I -m 10
echo "Laporan: zap/full.html, zap/full.json, zap/full.md"
