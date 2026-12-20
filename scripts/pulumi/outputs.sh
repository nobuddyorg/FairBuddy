#!/bin/bash
# Description: This script prints the outputs of the Pulumi stack.

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../infrastructure" > /dev/null || exit

pulumi login s3://fairbuddy-pulumi-state
pulumi stack output --stack "${STACK:-dev}"

popd > /dev/null || exit
