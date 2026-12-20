#!/bin/bash
# Description: This script deploys the infrastructure using Pulumi.

set -euo pipefail

"$(dirname "${BASH_SOURCE[0]}")/../service/package.sh"

pushd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure" > /dev/null || exit

pulumi login s3://fairbuddy-pulumi-state
pulumi up --stack "${STACK:-dev}"

popd > /dev/null || exit
