#!/usr/bin/env bash
# Description: Run the unit tests.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

uv run pytest -m "not integration"
