#!/usr/bin/env bash
# Description: Create the S3 bucket for the Pulumi state (exists already; only to recreate it).

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

uv run aws s3 mb s3://fairbuddy-pulumi-state

uv run aws s3api put-bucket-versioning \
  --bucket fairbuddy-pulumi-state \
  --versioning-configuration Status=Enabled

uv run aws s3api put-bucket-encryption \
  --bucket fairbuddy-pulumi-state \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'

uv run aws s3api put-public-access-block \
  --bucket fairbuddy-pulumi-state \
  --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
