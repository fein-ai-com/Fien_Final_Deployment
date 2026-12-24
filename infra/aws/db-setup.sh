#!/bin/bash
# Runs ON an app server, once (safe to re-run): creates the fien_app login and
# the 15 service databases on RDS, owned by fien_app and closed to PUBLIC.
# Master credentials come from the RDS-managed secret, the app password from
# fien/prod/app; neither is printed.
set -euo pipefail
export PATH="/snap/bin:$PATH"
REGION=ap-south-1
HOST=fein-ai-rds.c1agsm4u84ho.ap-south-1.rds.amazonaws.com
MASTER_SECRET='rds!db-3f2e5f6a-9c16-4470-8dd4-d87a3ed3cd30'
DBS="identity consent onboarding market demo trading funds portfolio ai health brain admin broker notifications profile"

master="$(aws secretsmanager get-secret-value --region $REGION --secret-id "$MASTER_SECRET" --query SecretString --output text)"
app="$(aws secretsmanager get-secret-value --region $REGION --secret-id fien/prod/app --query SecretString --output text)"
MUSER="$(jq -r .username <<<"$master")"; MPASS="$(jq -r .password <<<"$master")"
AUSER="$(jq -r .PGUSER <<<"$app")";      APASS="$(jq -r .PGPASSWORD <<<"$app")"

sql="DO \$\$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '${AUSER}') THEN
    CREATE ROLE ${AUSER} LOGIN PASSWORD '${APASS}';
  ELSE
    ALTER ROLE ${AUSER} LOGIN PASSWORD '${APASS}';
  END IF;
END \$\$;
GRANT ${AUSER} TO CURRENT_USER;"
for db in $DBS; do
  sql+="
SELECT 'CREATE DATABASE ${db} OWNER ${AUSER}' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${db}') \\gexec
ALTER DATABASE ${db} OWNER TO ${AUSER};
REVOKE ALL ON DATABASE ${db} FROM PUBLIC;
GRANT CONNECT, TEMP ON DATABASE ${db} TO ${AUSER};"
done

docker run --rm -i -e PGPASSWORD="$MPASS" -e PGSSLMODE=require postgres:16-alpine \
  psql -h "$HOST" -U "$MUSER" -d postgres -v ON_ERROR_STOP=1 -q <<<"$sql"

echo "databases owned by ${AUSER}:"
docker run --rm -e PGPASSWORD="$MPASS" -e PGSSLMODE=require postgres:16-alpine \
  psql -h "$HOST" -U "$MUSER" -d postgres -Atc \
  "SELECT string_agg(datname, ' ' ORDER BY datname) FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba WHERE r.rolname = '${AUSER}'"
