#!/usr/bin/env bash
# Deploy an image tag to the fien.si app servers, one server at a time.
#
#   AWS_PROFILE=fien ./infra/aws/deploy.sh <image-tag>     # from a laptop
#   ./infra/aws/deploy.sh "$GITHUB_SHA"                    # from CI (OIDC creds)
#
# Servers are found by tag (Project=fien.si, Name=fien-app-*). For each one:
# take it out of the load balancer, send the compose file + server-deploy.sh
# through AWS Systems Manager (no SSH), run it, put it back and wait until the
# load balancer reports it healthy. One at a time, so the site stays up and
# database migrations never run twice at once.
set -euo pipefail

TAG="${1:?usage: deploy.sh <image-tag>}"
export AWS_REGION="${AWS_REGION:-ap-south-1}"
export MSYS_NO_PATHCONV=1   # Git Bash on Windows: don't rewrite "/" arguments
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# The Windows AWS CLI ends lines with \r; strip it so ids compare cleanly.
aws() { command aws "$@" | tr -d '\r'; }
TG_ARN="$(aws elbv2 describe-target-groups --names fien-web --query 'TargetGroups[0].TargetGroupArn' --output text)"
# Before the HTTPS listener exists the target group serves no traffic, so the
# load balancer can't health-check it; rely on server-deploy.sh's own check.
TG_IN_USE="$(aws elbv2 describe-target-groups --names fien-web --query 'length(TargetGroups[0].LoadBalancerArns)' --output text)"

mapfile -t SERVERS < <(aws ec2 describe-instances \
  --filters Name=tag:Project,Values=fien.si "Name=tag:Name,Values=fien-app-*" Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].InstanceId' --output text | tr '\t' '\n' | sort)
[[ ${#SERVERS[@]} -gt 0 ]] || { echo "no running fien-app servers found" >&2; exit 1; }
echo "==> Deploying ${TAG} to ${SERVERS[*]}"

b64() { base64 -w0 "$1" 2>/dev/null || base64 "$1" | tr -d '\n'; }
COMPOSE_B64="$(b64 "$ROOT/docker-compose.prod.yml")"
SCRIPT_B64="$(b64 "$ROOT/infra/aws/server-deploy.sh")"
REMOTE="set -e; mkdir -p /opt/fien; cd /opt/fien; \
echo ${COMPOSE_B64} | base64 -d > docker-compose.prod.yml; \
echo ${SCRIPT_B64} | base64 -d > server-deploy.sh; chmod 700 server-deploy.sh; \
./server-deploy.sh ${TAG}"
PY=""
for c in python3 python; do  # skip Windows' Microsoft Store placeholder
  if command -v "$c" >/dev/null && "$c" -c "" 2>/dev/null; then PY="$c"; break; fi
done
[[ -n "$PY" ]] || { echo "python is required" >&2; exit 1; }
PARAMS="$("$PY" -c 'import json, sys; print(json.dumps({"commands": [sys.argv[1]], "executionTimeout": ["1200"]}))' "$REMOTE")"

wait_health() {  # <instance> <wanted state>
  [[ "$TG_IN_USE" == 0 ]] && return 0
  for _ in $(seq 1 60); do
    state="$(aws elbv2 describe-target-health --target-group-arn "$TG_ARN" --targets Id="$1" \
      --query 'TargetHealthDescriptions[0].TargetHealth.State' --output text)"
    [[ "$state" == "$2" ]] && return 0
    sleep 5
  done
  echo "    $1 did not become $2 (is $state)" >&2; return 1
}

for id in "${SERVERS[@]}"; do
  echo "--- ${id}"
  registered="$(aws elbv2 describe-target-health --target-group-arn "$TG_ARN" \
    --query "TargetHealthDescriptions[?Target.Id=='${id}'] | length(@)" --output text)"
  if [[ "$registered" != 0 ]]; then
    aws elbv2 deregister-targets --target-group-arn "$TG_ARN" --targets Id="$id"
    wait_health "$id" unused || true
  fi
  cmd="$(aws ssm send-command --document-name AWS-RunShellScript --instance-ids "$id" \
    --comment "fien.si deploy ${TAG}" --parameters "$PARAMS" --timeout-seconds 600 \
    --cloud-watch-output-config CloudWatchOutputEnabled=true,CloudWatchLogGroupName=/fien/deploys \
    --query Command.CommandId --output text)"
  status=Pending
  while [[ "$status" =~ ^(Pending|InProgress|Delayed)$ ]]; do
    sleep 5
    status="$(aws ssm get-command-invocation --command-id "$cmd" --instance-id "$id" \
      --query Status --output text 2>/dev/null || echo Pending)"
  done
  aws ssm get-command-invocation --command-id "$cmd" --instance-id "$id" \
    --query StandardOutputContent --output text | tail -25
  if [[ "$status" != Success ]]; then
    aws ssm get-command-invocation --command-id "$cmd" --instance-id "$id" \
      --query StandardErrorContent --output text | tail -25 >&2
    echo "==> Deploy FAILED on ${id} (${status}); it stays out of the load balancer." >&2
    exit 1
  fi
  aws elbv2 register-targets --target-group-arn "$TG_ARN" --targets Id="$id"
  wait_health "$id" healthy
  echo "    ${id} healthy"
done
echo "==> ${TAG} is live on all servers"
