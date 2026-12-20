#!/usr/bin/env bash
# Description: Manual trigger for a lambda function/service.

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure" > /dev/null || exit
  TABLE_NAME="$(pulumi stack output table_name)"
  export TABLE_NAME
popd > /dev/null || exit


pushd "$(dirname "${BASH_SOURCE[0]}")/../../services" > /dev/null || exit

pkgs=()

# Populate pkgs from ../services, excluding hidden dirs and libs/
for dir in ./*/; do
  dir="${dir%/}"           # Remove trailing slash
  pkg="${dir##*/}"         # Get folder name
  [[ "$pkg" == .* || "$pkg" == "libs" ]] && continue
  pkgs+=("$pkg")
done

if [[ ${#pkgs[@]} -eq 0 ]]; then
  echo "No services found in ../services"
  popd > /dev/null || exit
  exit 1
fi

uv sync

echo "Choose service:"
select pkg in "${pkgs[@]}"; do
  [[ -n "${pkg:-}" ]] || { echo "Invalid choice"; continue; }
  mod="${pkg//-/_}"   # Replace dashes with underscores
  exec uv run --package "$pkg" python -m "${mod}.main"
done

popd > /dev/null || exit
