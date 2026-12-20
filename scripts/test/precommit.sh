#!/usr/bin/env bash
# Description: Run all pre-commit hooks.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

uv run prek run --all-files
