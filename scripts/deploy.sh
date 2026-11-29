#!/usr/bin/env bash
# Обновление на сервере: подтянуть код и пересобрать
set -euo pipefail
cd "$(dirname "$0")/.."

git pull --ff-only
docker compose up -d --build
docker image prune -f
docker compose ps