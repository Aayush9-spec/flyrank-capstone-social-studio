#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

docker compose up --build -d --wait

echo
echo "Social Media Studio is running."
echo "Dashboard: http://127.0.0.1:8080"
echo "Health:    http://127.0.0.1:8080/api/health"
