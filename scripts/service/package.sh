#!/usr/bin/env bash
# Description: Build the Lambda deployment package (arm64, Python 3.14) into build/lambda/api.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

out="build/lambda/api"
rm -rf "$out"
mkdir -p "$out"

uv export --package add-item --frozen --no-dev --no-editable --quiet -o build/lambda/requirements.txt
uv pip install \
  --no-sources \
  --no-installer-metadata \
  --no-compile-bytecode \
  --python-platform aarch64-manylinux2014 \
  --python 3.14 \
  --target "$out" \
  --quiet \
  -r build/lambda/requirements.txt
