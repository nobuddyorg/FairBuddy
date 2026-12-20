#!/bin/bash
# Description: Local start of the frontend application

set -euo pipefail

pushd "$(dirname "${BASH_SOURCE[0]}")/../../frontend" > /dev/null || exit

npm ci
npm run dev

popd > /dev/null || exit
