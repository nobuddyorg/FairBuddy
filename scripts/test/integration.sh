#!/usr/bin/env bash
# Description: Run the integration tests.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

if [ -z "${PULUMI_CONFIG_PASSPHRASE:-}" ]; then
  read -rsp "Enter PULUMI_CONFIG_PASSPHRASE: " PULUMI_CONFIG_PASSPHRASE
  echo
  export PULUMI_CONFIG_PASSPHRASE

  echo "Tip: exporting PULUMI_CONFIG_PASSPHRASE in your shell profile makes this easier."
fi

pulumi login s3://fairbuddy-pulumi-state
uv run pytest -m integration infrastructure/tests
