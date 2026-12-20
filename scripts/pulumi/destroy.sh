#!/usr/bin/env bash
# Description: Destroy the stack.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure"

pulumi destroy --stack "${STACK:-dev}"
