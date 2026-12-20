#!/bin/bash
# Description: This script destroys the infrastructure using Pulumi.

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure" > /dev/null || exit

pulumi login s3://fairbuddy-pulumi-state
pulumi destroy --stack "${STACK:-dev}"

popd > /dev/null || exit
