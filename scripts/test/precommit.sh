#!/bin/bash
# Description: Run all pre-commit hooks

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../" > /dev/null || exit

uv run prek run --all-files

popd > /dev/null || exit
