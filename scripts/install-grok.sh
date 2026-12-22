#!/usr/bin/env bash
# Install the medical research agent for Grok, Grok Bot, and Grok Build.
# Usage:
#   bash scripts/install-grok.sh
#   bash scripts/install-grok.sh --target grok-build --dry-run
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
dry_run=false
for arg in "$@"; do
  if [[ "$arg" == "--dry-run" ]]; then
    dry_run=true
  fi
done
if [[ "$dry_run" == false ]]; then
  python3 scripts/build_skill_catalog.py
fi
python3 scripts/install_grok.py "$@"
