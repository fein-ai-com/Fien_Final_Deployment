#!/usr/bin/env bash
# Build every Fein service image and push it to Amazon ECR.
#
#   AWS_PROFILE=fein ./infra/ecr-push.sh              # provision + build + push all
#   AWS_PROFILE=fein ./infra/ecr-push.sh identity-service gateway
#   DRY_RUN=1 ./infra/ecr-push.sh                     # print what would happen
#
# Requires: aws cli v2, docker (buildx), credentials for the Fein AWS account.
set -euo pipefail

AWS_REGION="${AWS_REGION:-ap-south-1}"
ECR_NAMESPACE="${ECR_NAMESPACE:-fein}"
# EC2 hosts are x86_64; this Mac is arm64. Always build for the target arch.
PLATFORM="${PLATFORM:-linux/amd64}"
DRY_RUN="${DRY_RUN:-0}"
# Optional buildx builder name (e.g. BUILDER=colima). Empty = buildx default.
BUILDER="${BUILDER:-}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

SERVICES=(
  identity-service consent-service onboarding-service market-service
  demo-service trading-service funds-service portfolio-service
  ai-service health-service brain-service admin-service
  broker-service notifications-service profile-service
)
# gateway is built from the repo root because it also compiles the frontend.
ALL=("${SERVICES[@]}" gateway)

TARGETS=("$@")
[[ ${#TARGETS[@]} -eq 0 ]] && TARGETS=("${ALL[@]}")

run() { if [[ "$DRY_RUN" == "1" ]]; then echo "  [dry-run] $*"; else "$@"; fi; }

if docker buildx version >/dev/null 2>&1; then
  HAVE_BUILDX=1
else
  HAVE_BUILDX=0
  echo "==> docker buildx not found; falling back to 'docker build --platform' + 'docker push'"
  echo "    (cross-arch builds run under qemu emulation and will be slower)"
fi

echo "==> Resolving AWS account"
if [[ "$DRY_RUN" == "1" ]]; then
  ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text 2>/dev/null || echo '<ACCOUNT_ID>')"
else
  ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
fi
REGISTRY="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
TAG="$(git rev-parse --short HEAD)"
echo "    account=${ACCOUNT_ID} region=${AWS_REGION} tag=${TAG} platform=${PLATFORM}"

LIFECYCLE='{"rules":[
  {"rulePriority":1,"description":"expire untagged after 7 days",
   "selection":{"tagStatus":"untagged","countType":"sinceImagePushed","countUnit":"days","countNumber":7},
   "action":{"type":"expire"}},
  {"rulePriority":2,"description":"keep last 20 tagged images",
   "selection":{"tagStatus":"any","countType":"imageCountMoreThan","countNumber":20},
   "action":{"type":"expire"}}]}'

echo "==> Ensuring ECR repositories exist"
for svc in "${TARGETS[@]}"; do
  repo="${ECR_NAMESPACE}/${svc}"
  if [[ "$DRY_RUN" != "1" ]] && aws ecr describe-repositories --repository-names "$repo" --region "$AWS_REGION" >/dev/null 2>&1; then
    echo "    exists:  $repo"
  else
    echo "    create:  $repo"
    run aws ecr create-repository \
      --repository-name "$repo" \
      --region "$AWS_REGION" \
      --image-tag-mutability IMMUTABLE \
      --image-scanning-configuration scanOnPush=true \
      --encryption-configuration encryptionType=AES256 >/dev/null
    run aws ecr put-lifecycle-policy \
      --repository-name "$repo" \
      --region "$AWS_REGION" \
      --lifecycle-policy-text "$LIFECYCLE" >/dev/null
  fi
done

echo "==> Logging docker in to ${REGISTRY}"
if [[ "$DRY_RUN" != "1" ]]; then
  aws ecr get-login-password --region "$AWS_REGION" \
    | docker login --username AWS --password-stdin "$REGISTRY"
fi

echo "==> Building and pushing"
for svc in "${TARGETS[@]}"; do
  repo="${ECR_NAMESPACE}/${svc}"
  uri="${REGISTRY}/${repo}"
  if [[ "$svc" == "gateway" ]]; then
    ctx="."; dockerfile="gateway/Dockerfile"
  else
    ctx="$svc"; dockerfile="${svc}/Dockerfile"
  fi
  echo "--- ${svc}  ->  ${uri}:${TAG}"
  if [[ "$HAVE_BUILDX" == "1" ]]; then
    run docker buildx build \
      ${BUILDER:+--builder "$BUILDER"} \
      --platform "$PLATFORM" \
      --file "$dockerfile" \
      --tag "${uri}:${TAG}" \
      --provenance=false \
      --push \
      "$ctx"
  else
    # No buildx: plain build (honours --platform via qemu) then push each tag.
    run docker build \
      --platform "$PLATFORM" \
      --file "$dockerfile" \
      --tag "${uri}:${TAG}" \
      "$ctx"
    run docker push "${uri}:${TAG}"
  fi
done

echo "==> Done. Pushed tag ${TAG} for: ${TARGETS[*]}"
