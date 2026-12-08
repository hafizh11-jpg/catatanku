#!/usr/bin/env bash
# Menjalankan CatatanKu di lingkungan lokal (staging simulation).
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
fi

if [ ! -f app.db ]; then
  .venv/bin/python seed.py
fi

exec .venv/bin/python app.py
