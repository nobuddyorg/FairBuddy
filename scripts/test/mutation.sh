#!/usr/bin/env bash
# Description: Run mutation testing, gate on the kill rate, and write a report and badge.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

MIN_KILL_RATE="${1:-80}"
MAX_SURVIVAL_RATE=$((100 - MIN_KILL_RATE))

mkdir -p reports
session_file="reports/mutation-session.sqlite"
rm -f "$session_file"

uv run cosmic-ray init cosmic-ray.toml "$session_file"
uv run cr-filter-pragma "$session_file"
uv run cosmic-ray baseline cosmic-ray.toml
uv run cosmic-ray exec cosmic-ray.toml "$session_file"

report_output="$(uv run cr-report --surviving-only --no-show-output --no-show-diff "$session_file")"
echo "$report_output"

{
  echo "## Mutation Testing"
  echo
  echo '```'
  echo "$report_output"
  echo '```'
  echo
  echo "Minimum required kill rate: **${MIN_KILL_RATE}%**"
} > reports/mutation-summary.md

uv run cr-badge cosmic-ray.toml reports/mutation-badge.svg "$session_file"

uv run cr-rate "$session_file" --fail-over "$MAX_SURVIVAL_RATE"
