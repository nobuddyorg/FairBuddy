#!/usr/bin/env bash
# Description: Run the frontend unit and end-to-end tests.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../frontend"

npm ci
npm run test:unit
npm run test:e2e
