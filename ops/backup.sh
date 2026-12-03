#!/bin/sh
# Set PGHOST, PGDATABASE, PGUSER and a protected PGPASSFILE before running.
set -eu
umask 077
: "${BACKUP_DIR:?Set a private backup directory}"
: "${PGDATABASE:?Select the database to back up}"
mkdir -p "$BACKUP_DIR"
partial=$(mktemp "$BACKUP_DIR/.zeqoro.XXXXXX")
trap 'rm -f "$partial"' EXIT
pg_dump --format=custom --file="$partial" "$PGDATABASE"
pg_restore --list "$partial" >/dev/null
mv "$partial" "$BACKUP_DIR/zeqoro-$(date -u +%Y%m%dT%H%M%SZ)-${partial##*.}.dump"
