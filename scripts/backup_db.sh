#!/bin/bash

# Production Database Backup Script
# Backs up PostgreSQL database and uploads to cloud storage

set -e

DB_HOST=${DATABASE_HOST:-localhost}
DB_PORT=${DATABASE_PORT:-5432}
DB_NAME=${DATABASE_NAME:-stockmarket_db}
DB_USER=${DATABASE_USER:-stockai}
BACKUP_DIR="${BACKUP_DIR:-.}/backups"
S3_BUCKET="${S3_BUCKET:-}"
RETENTION_DAYS=${RETENTION_DAYS:-30}

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/db_backup_${TIMESTAMP}.sql.gz"

echo "Starting database backup at $(date)"

# Create backup
PGPASSWORD=$DATABASE_PASSWORD pg_dump \
  -h $DB_HOST \
  -p $DB_PORT \
  -U $DB_USER \
  -d $DB_NAME \
  --verbose \
  | gzip > "$BACKUP_FILE"

echo "Backup created: $BACKUP_FILE"
echo "Backup size: $(du -h $BACKUP_FILE | cut -f1)"

# Upload to S3 if configured
if [ -n "$S3_BUCKET" ]; then
  echo "Uploading to S3 bucket: $S3_BUCKET"
  aws s3 cp "$BACKUP_FILE" "s3://$S3_BUCKET/backups/" \
    --sse AES256 \
    --storage-class STANDARD_IA
  echo "Uploaded successfully"
fi

# Clean up old backups (local)
echo "Cleaning up backups older than $RETENTION_DAYS days..."
find "$BACKUP_DIR" -name "db_backup_*.sql.gz" -type f -mtime +$RETENTION_DAYS -delete

echo "Backup completed at $(date)"
