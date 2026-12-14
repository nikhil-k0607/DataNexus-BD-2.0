#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

echo "Starting DataNexus BD 2.0..."

docker compose up -d --wait

echo ""
docker compose ps

echo ""
echo "Dashboard: http://localhost:3000"
echo "FastAPI:   http://localhost:8001/docs"

xdg-open http://localhost:3000
