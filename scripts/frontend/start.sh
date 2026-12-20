#!/usr/bin/env bash
# Description: Start the frontend dev server.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../frontend"

npm ci
npm run dev
