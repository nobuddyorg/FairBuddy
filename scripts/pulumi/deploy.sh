#!/usr/bin/env bash
# Description: Package the Lambda and deploy the stack.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

scripts/service/package.sh
cd infrastructure
pulumi up --stack "${STACK:-dev}"
