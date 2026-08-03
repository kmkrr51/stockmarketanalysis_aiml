#!/bin/bash

# Production Database Restore Script
# Restores PostgreSQL database from backup file

set -e

BACKUP_FILE=$1
DB_HOST=${DATABASE_HOST:-localhost}
DB_PORT=${DATABASE_PORT:-5432}
DB_NAME=${DATABASE_NAME:-stockmarket_db}
DB_USER=${DATABASE_USER:-stockai}

if [ -z "$BACKUP_FILE" ]; then
  echo "Usage: ./restore_db.sh <backup_file>"
  echo "Example: ./restore_db.sh ./backups/db_backup_20240101_120000.sql.gz"
  exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
  echo "Error: Backup file not found: $BACKUP_FILE"
  exit 1
fi

echo "Starting database restore from: $BACKUP_FILE"

# Check if file is gzipped
if [[ "$BACKUP_FILE" == *.gz ]]; then
  echo "Decompressing backup..."
  zcat "$BACKUP_FILE" | PGPASSWORD=$DATABASE_PASSWORD psql \
    -h $DB_HOST \
    -p $DB_PORT \
    -U $DB_USER \
    -d $DB_NAME \
    --verbose
else
  PGPASSWORD=$DATABASE_PASSWORD psql \
    -h $DB_HOST \
    -p $DB_PORT \
    -U $DB_USER \
    -d $DB_NAME \
    --verbose < "$BACKUP_FILE"
fi

echo "Restore completed at $(date)"
