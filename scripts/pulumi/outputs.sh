#!/usr/bin/env bash
# Description: Print the stack outputs.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure"

pulumi stack output --stack "${STACK:-dev}"
