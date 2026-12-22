#!/usr/bin/env bash
# Install the medical research agent for Grok, Grok Bot, and Grok Build.
# Usage:
#   bash scripts/install-grok.sh
#   bash scripts/install-grok.sh --target grok-build --dry-run
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 scripts/build_skill_catalog.py
python3 scripts/install_grok.py "$@"
