#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONNOUSERSITE=1
cd "$ROOT"
/usr/bin/python3 scripts/generate_dataset.py --seed 10
