#!/usr/bin/env bash
# Description: Run the unit tests with coverage.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

uv run pytest \
  -m "not integration" \
  --junitxml=reports/test-results.xml \
  --cov=services \
  --cov-report=term-missing \
  --cov-report=xml:reports/coverage.xml \
  --cov-fail-under=80
