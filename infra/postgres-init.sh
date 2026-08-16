#!/bin/bash
# Creates one database per service in the shared Postgres instance.
set -e
for db in identity consent onboarding market demo trading funds portfolio ai health brain admin broker notifications profile; do
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-SQL
    SELECT 'CREATE DATABASE $db' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$db')\gexec
SQL
done
echo "All service databases created."
