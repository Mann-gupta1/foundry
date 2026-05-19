#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> Creating directory structure..."
mkdir -p data/{raw,processed,synthetic,samples,eval}
mkdir -p outputs results logs config
mkdir -p src/foundry/{data,training,tracking,serving,eval,safety,utils}
mkdir -p tests/unit tests/integration
mkdir -p notebooks docs monitoring vault infra

echo "==> Seeding sample data..."
bash scripts/seed_data.sh

echo "==> Installing package (dev + data extras)..."
pip install -e ".[dev,data]" -q 2>/dev/null || pip install -e ".[dev]" -q

echo "==> Setup complete. Run: make test"
