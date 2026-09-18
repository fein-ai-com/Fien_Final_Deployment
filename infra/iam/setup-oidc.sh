#!/usr/bin/env bash
# One-time: let GitHub Actions push to ECR without long-lived AWS keys.
#
#   ./infra/iam/setup-oidc.sh
#
# Creates a GitHub OIDC identity provider and a role that only
# FeinAI-Org/fein-platform workflows can assume, scoped to the fein/*
# ECR repositories. Requires IAM admin; these are privileged operations
# so run them yourself rather than delegating.
set -euo pipefail

ACCOUNT_ID="${ACCOUNT_ID:-842693856455}"
REGION="${AWS_REGION:-ap-south-1}"
ROLE_NAME="${ROLE_NAME:-fein-github-ecr-push}"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROVIDER="arn:aws:iam::${ACCOUNT_ID}:oidc-provider/token.actions.githubusercontent.com"

echo "==> 1. GitHub OIDC provider"
if aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$PROVIDER" >/dev/null 2>&1; then
  echo "    already exists"
else
  aws iam create-open-id-connect-provider \
    --url https://token.actions.githubusercontent.com \
    --client-id-list sts.amazonaws.com \
    --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1 >/dev/null
  echo "    created"
fi

echo "==> 2. Role ${ROLE_NAME}"
if aws iam get-role --role-name "$ROLE_NAME" >/dev/null 2>&1; then
  aws iam update-assume-role-policy --role-name "$ROLE_NAME" \
    --policy-document "file://${DIR}/github-oidc-trust.json"
  echo "    trust policy updated"
else
  aws iam create-role --role-name "$ROLE_NAME" \
    --description "GitHub Actions pushes Fein service images to ECR" \
    --assume-role-policy-document "file://${DIR}/github-oidc-trust.json" >/dev/null
  echo "    created"
fi

echo "==> 3. Inline ECR push policy (scoped to fein/*)"
aws iam put-role-policy --role-name "$ROLE_NAME" \
  --policy-name ecr-push --policy-document "file://${DIR}/ecr-push-policy.json"
echo "    attached"

ARN="arn:aws:iam::${ACCOUNT_ID}:role/${ROLE_NAME}"
echo
echo "==> Done. Role ARN:"
echo "    ${ARN}"
echo
echo "    Add it to GitHub (as an account with admin on the repo):"
echo "      gh secret set AWS_ECR_ROLE_ARN --repo FeinAI-Org/fein-platform --body '${ARN}'"
echo "    Then trigger the build:"
echo "      gh workflow run build-push-ecr.yml --repo FeinAI-Org/fein-platform"
