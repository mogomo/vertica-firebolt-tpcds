#!/usr/bin/env bash
# Step "schema" (Firebolt): (re)create database $SCHEMA with the 24 TPC-DS tables.
#
# The table DDL comes from the toolkit (tools/tpcds.sql), converted by ddl.py
# (text types, explicit NULL, PRIMARY INDEX as sort key, FACT / DIMENSION tables).
# Each scale factor has its own database (Firebolt's unit of separation, as a
# schema is in Vertica); DROP DATABASE removes the old one first.
source "$(dirname "${BASH_SOURCE[0]}")/../common.sh"

log "dropping and creating database $SCHEMA"
fb_sql "" "drop database if exists $SCHEMA cascade" >/dev/null 2>&1 || fb_sql "" "drop database if exists $SCHEMA" >/dev/null
fb_sql "" "create database $SCHEMA" >/dev/null
mkdir -p "$STATE_DIR"
toolkit_ddl | python3 "$PRODUCT_DIR/ddl.py" > "$STATE_DIR/ddl.sql"
"${DB_QUERY_CMD[@]}" < "$STATE_DIR/ddl.sql" >/dev/null

n=$(fb_value "select count(*) from information_schema.tables where table_type = 'BASE TABLE' and table_schema = 'public'")
[[ "$n" == "${#TABLES[@]}" ]] || die "expected ${#TABLES[@]} tables in $SCHEMA, found $n"
log "database $SCHEMA created with $n tables ($STATE_DIR/ddl.sql)"
