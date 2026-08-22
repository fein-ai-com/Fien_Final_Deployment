#!/usr/bin/env bash
# Verify connectivity to the Fein RDS PostgreSQL instance and report readiness.
#
#   export PGPASSWORD='...'        # never commit this
#   ./infra/rds-check.sh
#
# The instance lives in a private subnet (10.0.21.0/24), so the OpenVPN
# tunnel must be up before this can succeed.
set -uo pipefail

RDS_HOST="${RDS_HOST:-fein-ai-rds.c1agsm4u84ho.ap-south-1.rds.amazonaws.com}"
RDS_PORT="${RDS_PORT:-5432}"
RDS_USER="${RDS_USER:-postgres}"

SERVICE_DBS=(identity consent onboarding market demo trading funds portfolio
             ai health brain admin broker notifications profile)

echo "==> 1. DNS"
ip="$(dig +short "$RDS_HOST" | tail -1)"
if [[ -z "$ip" ]]; then echo "    FAIL: does not resolve"; exit 1; fi
echo "    $RDS_HOST -> $ip"
[[ "$ip" =~ ^10\. ]] && echo "    private address (expected: VPN required)"

echo "==> 2. TCP ${RDS_PORT}"
if ! nc -z -w 10 "$RDS_HOST" "$RDS_PORT" 2>/dev/null; then
  echo "    FAIL: port unreachable."
  echo "    Check: is the OpenVPN tunnel up, and does the RDS security group"
  echo "    allow 5432 from the VPN client CIDR?"
  exit 1
fi
echo "    reachable"

if [[ -z "${PGPASSWORD:-}" ]]; then
  echo "==> PGPASSWORD not set; stopping after reachability check."; exit 0
fi

echo "==> 3. Authentication + server version"
ver="$(psql -h "$RDS_HOST" -p "$RDS_PORT" -U "$RDS_USER" -d postgres \
        -tAc "select version();" 2>&1)" || { echo "    FAIL: $ver"; exit 1; }
echo "    ${ver}"
maj="$(psql -h "$RDS_HOST" -p "$RDS_PORT" -U "$RDS_USER" -d postgres \
        -tAc "show server_version;" 2>/dev/null)"
echo "    server_version=${maj}"
[[ "$maj" == 16* ]] && echo "    matches expected major 16" \
                    || echo "    WARNING: expected major 16, got ${maj}"

echo "==> 4. Per-service databases"
existing="$(psql -h "$RDS_HOST" -p "$RDS_PORT" -U "$RDS_USER" -d postgres \
             -tAc "select datname from pg_database where not datistemplate;" 2>/dev/null)"
missing=()
for db in "${SERVICE_DBS[@]}"; do
  if grep -qx "$db" <<<"$existing"; then echo "    ok      $db"
  else echo "    MISSING $db"; missing+=("$db"); fi
done

if (( ${#missing[@]} )); then
  echo
  echo "==> ${#missing[@]} database(s) missing. Create them with:"
  for db in "${missing[@]}"; do echo "    createdb -h $RDS_HOST -U $RDS_USER $db"; done
  exit 2
fi
echo "==> All checks passed."
