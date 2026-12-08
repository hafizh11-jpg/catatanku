SHELL := /bin/bash
PY := .venv/bin/python
PIP := .venv/bin/pip
BASE ?= http://127.0.0.1:5000

.PHONY: help venv seed run test bandit audit zap sonar fmt tf-validate clean

help: ## Tampilkan daftar perintah
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

venv: ## Buat virtualenv dan install requirement + tools
	python3 -m venv .venv
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt pip-audit bandit python-docx python-pptx pytest

seed: ## Inisialisasi database contoh
	$(PY) seed.py

run: ## Jalankan aplikasi (staging lokal, port 5000)
	$(PY) app.py

test: ## Jalankan smoke test
	$(PY) -m pytest -q tests/

bandit: ## SAST Python dengan Bandit
	.venv/bin/bandit -r app.py seed.py

audit: ## Audit dependensi dengan pip-audit
	.venv/bin/pip-audit -r requirements.txt

zap: ## DAST dengan OWASP ZAP (butuh aplikasi berjalan)
	mkdir -p zap
	podman run --rm --network=host --userns=keep-id -v "$(PWD)/zap:/zap/wrk:Z" \
		ghcr.io/zaproxy/zaproxy:stable zap-full-scan.py -t $(BASE) -r full.html -J full.json -w full.md -I -m 10

sonar: ## Kirim hasil analisis ke SonarQube (butuh SONAR_TOKEN & SONAR_HOST_URL)
	podman run --rm --network=host --userns=keep-id -v "$(PWD):/usr/src:Z" -w /usr/src \
		-e SONAR_HOST_URL=$${SONAR_HOST_URL:-http://127.0.0.1:9000} -e SONAR_TOKEN=$${SONAR_TOKEN} \
		docker.io/sonarsource/sonar-scanner-cli

fmt: ## Format terraform
	tofu -chdir=terraform/gcp fmt -recursive

tf-validate: ## Validasi terraform tanpa backend
	tofu -chdir=terraform/gcp init -backend=false -input=false
	tofu -chdir=terraform/gcp validate

clean: ## Bersihkan artefak lokal
	rm -rf .venv app.db zap-out .pytest_cache
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
