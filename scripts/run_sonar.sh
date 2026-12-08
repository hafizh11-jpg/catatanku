#!/usr/bin/env bash
# Menjalankan SonarQube (server + scanner) secara lokal dengan Podman.
# Hasil dapat dilihat di http://127.0.0.1:9000/dashboard?id=catatanku
set -euo pipefail
cd "$(dirname "$0")/.."

if ! podman network exists sonar-net; then podman network create sonar-net; fi
podman volume create sonar-db >/dev/null 2>&1 || true
podman volume create sonar-data >/dev/null 2>&1 || true

if ! podman container exists sonar-db; then
  podman run -d --name sonar-db --network sonar-net \
    -e POSTGRES_USER=sonar -e POSTGRES_PASSWORD=sonar -e POSTGRES_DB=sonar \
    -v sonar-db:/var/lib/postgresql/data docker.io/library/postgres:16-alpine
fi

if ! podman container exists sonarqube; then
  podman run -d --name sonarqube --network sonar-net -p 9000:9000 \
    --ulimit nofile=131072:131072 \
    -e SONAR_JDBC_URL=jdbc:postgresql://sonar-db:5432/sonar \
    -e SONAR_JDBC_USERNAME=sonar -e SONAR_JDBC_PASSWORD=sonar \
    -e SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true \
    -v sonar-data:/opt/sonarqube/data docker.io/library/sonarqube:community
fi

echo "Menunggu SonarQube di http://127.0.0.1:9000 ..."
until curl -sf http://127.0.0.1:9000/api/system/status | grep -q '"status":"UP"'; do sleep 5; done

if [ -z "${SONAR_TOKEN:-}" ]; then
  echo "Buat token dulu (login admin):"
  echo "  curl -u \"admin:\${SONAR_ADMIN_PASSWORD}\" -X POST 'http://127.0.0.1:9000/api/user_tokens/generate?name=scan'"
  echo "lalu jalankan: SONAR_TOKEN=<token> $0"
  exit 0
fi

podman run --rm --network=host --userns=keep-id -v "$PWD:/usr/src:Z" -w /usr/src \
  -e SONAR_HOST_URL=http://127.0.0.1:9000 -e SONAR_TOKEN="$SONAR_TOKEN" \
  docker.io/sonarsource/sonar-scanner-cli
