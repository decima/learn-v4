#!/bin/bash
set -euo pipefail

STUDENT_PW="${PG_STUDENT_PASSWORD:-tp_students_2026}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'students') THEN
            CREATE ROLE students WITH LOGIN CREATEDB PASSWORD '${STUDENT_PW}';
        END IF;
    END
    \$\$;

    SELECT 'CREATE DATABASE space_travel'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'space_travel')\gexec

    SELECT 'CREATE DATABASE imdb'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'imdb')\gexec
EOSQL

for DB_NAME in space_travel imdb; do
    psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$DB_NAME" <<-EOSQL
        REVOKE CREATE ON SCHEMA public FROM PUBLIC;
        GRANT CONNECT ON DATABASE ${DB_NAME} TO students;
        GRANT USAGE ON SCHEMA public TO students;
        GRANT SELECT ON ALL TABLES IN SCHEMA public TO students;
        ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO students;
EOSQL
done
