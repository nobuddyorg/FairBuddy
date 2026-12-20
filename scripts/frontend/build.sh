#!/bin/bash
# Description: Build a production ready frontend bundle for deployment.

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../frontend" > /dev/null || exit

npm ci
npm run build

popd > /dev/null || exit
