#!/bin/bash
# Runs ON an app server (sent by infra/aws/deploy.sh through AWS Systems
# Manager). Expects /opt/fien/docker-compose.prod.yml next to it.
#
#   server-deploy.sh <image-tag>
#
# Builds .env.prod from Secrets Manager (values never leave AWS), pulls the
# images for <image-tag> from ECR, restarts the stack and waits until the
# gateway answers.
set -euo pipefail

TAG="${1:?usage: server-deploy.sh <image-tag>}"
REGION=ap-south-1
REGISTRY=842693856455.dkr.ecr.${REGION}.amazonaws.com
PGHOST=fein-ai-rds.c1agsm4u84ho.ap-south-1.rds.amazonaws.com
export PATH="/snap/bin:$PATH"
cd /opt/fien

secret="$(aws secretsmanager get-secret-value --region "$REGION" --secret-id fien/prod/app \
  --query SecretString --output text)"
umask 077
{
  echo "ECR_REGISTRY=${REGISTRY}"
  echo "IMAGE_TAG=${TAG}"
  echo "ENVIRONMENT=prod"
  echo "LOG_LEVEL=INFO"
  echo "AWS_REGION=${REGION}"
  echo "LOG_GROUP=/fien/prod"
  echo "SERVER_NAME=$(hostname)"
  echo "UVICORN_WORKERS=1"
  echo "PGHOST=${PGHOST}"
  echo "PGPORT=5432"
  jq -r 'to_entries[] | "\(.key)=\(.value)"' <<<"$secret"
} > .env.prod.new
mv .env.prod.new .env.prod

aws ecr get-login-password --region "$REGION" \
  | docker login --username AWS --password-stdin "$REGISTRY" >/dev/null

compose() { docker compose -p fien -f docker-compose.prod.yml --env-file .env.prod "$@"; }
compose pull --quiet
compose up -d --remove-orphans

echo "waiting for the gateway..."
for _ in $(seq 1 60); do
  code="$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/ || true)"
  api="$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/api/v1/market/instruments || true)"
  if [[ "$code" == 200 && "$api" == 401 ]]; then
    echo "gateway up (page $code, API $api)"
    compose ps --format '{{.Service}} {{.Status}}'
    echo "${TAG}" > /opt/fien/DEPLOYED_TAG
    docker image prune -af --filter "until=168h" >/dev/null 2>&1 || true
    exit 0
  fi
  sleep 3
done
echo "gateway did not come up (page $code, API $api)" >&2
compose ps --format '{{.Service}} {{.Status}}' >&2
exit 1
