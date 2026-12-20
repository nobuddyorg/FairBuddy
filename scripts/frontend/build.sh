#!/usr/bin/env bash
# Description: Build the static frontend export.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../frontend"

npm ci
npm run build
