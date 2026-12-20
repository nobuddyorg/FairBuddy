#!/usr/bin/env bash
# Description: Run the GitHub Actions locally with act.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

test -f .secrets || { echo "Error: .secrets file not found. Please create it with the necessary secrets." >&2; exit 1; }
act pull_request --secret-file .secrets
