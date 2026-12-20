#!/bin/bash
# Description: This script deploys the infrastructure using Pulumi.

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure" > /dev/null || exit

pulumi login s3://fairbuddy-pulumi-state
pulumi up

popd > /dev/null || exit
