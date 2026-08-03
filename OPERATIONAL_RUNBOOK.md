# StockAI Operational Runbook

## Service Architecture

```
Frontend → nginx (SSL/TLS)
           ↓
API Gateway (Rate Limiting)
           ↓
Backend (FastAPI)
           ↓
Database (PostgreSQL) + Cache (Redis) + Queue (Celery)
```

## Common Operations

### Restart Services

```bash
# Restart all services
docker-compose -f docker-compose.prod.yml restart

# Restart specific service
docker-compose restart backend
docker-compose restart celery_worker

# Check status
docker-compose ps
```

### View Logs

```bash
# Backend logs
docker-compose logs backend -f

# Celery worker logs
docker-compose logs celery_worker -f

# Nginx logs
docker-compose logs nginx -f

# View historical logs
docker-compose logs backend --tail 100
```

### Database Operations

```bash
# Connect to database
psql -h $DB_HOST -U $DB_USER -d stockmarket_db

# Check database size
SELECT pg_size_pretty(pg_database_size('stockmarket_db'));

# List active connections
SELECT count(*) FROM pg_stat_activity;

# Kill long-running queries
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE duration > interval '5 minutes';

# Vacuum to reclaim space
VACUUM ANALYZE;

# Check index usage
SELECT schemaname, tablename, indexname, idx_scan
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
```

### Cache Operations

```bash
# Connect to Redis
redis-cli -h $REDIS_HOST -a $REDIS_PASSWORD

# Check memory usage
info memory

# Clear all cache
FLUSHALL

# Clear specific key
DEL prediction:123

# List keys
KEYS *

# Check cache size
DBSIZE
```

### Celery Tasks

```bash
# Check active tasks
celery -A backend.celery_app inspect active

# Revoke task
celery -A backend.celery_app revoke task-id --terminate

# Purge queue
celery -A backend.celery_app purge

# Monitor workers
celery -A backend.celery_app events
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs
docker-compose logs backend

# Verify environment variables
env | grep -E 'DATABASE|REDIS'

# Test database connection
psql -h $DB_HOST -U $DB_USER -d stockmarket_db -c "SELECT 1"

# Test Redis connection
redis-cli -h $REDIS_HOST ping
```

### High CPU Usage

```bash
# Check running processes
top -p $(docker inspect -f '{{.State.Pid}}' stockai-backend-prod)

# Check database queries
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY total_time DESC LIMIT 10;

# Kill long-running query
SELECT pg_terminate_backend(pid) FROM pg_stat_activity 
WHERE duration > interval '10 minutes';
```

### High Memory Usage

```bash
# Check Docker stats
docker stats stockai-backend-prod

# Check memory leaks in logs
docker-compose logs backend | grep -i memory

# Restart service to clear memory
docker-compose restart backend
```

### Predictions Stuck

```bash
# Check Celery tasks
celery -A backend.celery_app inspect active

# Check Redis queue
redis-cli -h $REDIS_HOST LLEN celery

# Purge stuck tasks
celery -A backend.celery_app purge

# Restart workers
docker-compose restart celery_worker
```

### Database Connection Issues

```bash
# Check pool status
SELECT count(*) FROM pg_stat_activity;

# Increase pool size if needed
# Edit docker-compose.yml and update connection pool config

# Restart backend
docker-compose restart backend
```

### SSL Certificate Issues

```bash
# Check certificate expiration
openssl x509 -in /etc/nginx/ssl/cert.pem -noout -dates

# Renew certificate
certbot renew

# Reload nginx
docker-compose exec nginx nginx -s reload
```

## Performance Tuning

### Database
```sql
-- Enable query logging for slow queries
ALTER SYSTEM SET log_min_duration_statement = 1000;
SELECT pg_reload_conf();

-- Increase work_mem for complex queries
ALTER SYSTEM SET work_mem = '256MB';
SELECT pg_reload_conf();

-- Check index usage
SELECT * FROM pg_stat_user_indexes ORDER BY idx_scan DESC;
```

### Redis
```bash
# Monitor memory
INFO memory

# Set max memory policy
CONFIG SET maxmemory-policy allkeys-lru

# Check eviction stats
INFO stats
```

### Backend
```python
# Increase workers
# Edit docker-compose.yml
# workers: 4 → workers: 8

# Increase timeout
# Edit FastAPI config
# timeout: 30 → timeout: 60
```

## Monitoring

### Key Metrics to Watch
- Request latency (p50, p95, p99)
- Error rate (% of 5xx responses)
- Database connection pool utilization
- Cache hit ratio
- CPU/Memory usage
- Disk space usage
- Queue depth

### Alerts Setup

```yaml
# In Datadog/CloudWatch
alerts:
  - error_rate > 1% for 5 minutes → Page
  - cpu_usage > 80% for 10 minutes → Alert
  - memory_usage > 85% for 10 minutes → Alert
  - disk_usage > 90% → Page
  - queue_depth > 1000 → Alert
  - response_time_p99 > 2000ms → Alert
```

## Disaster Recovery

### Backup Schedule
- **Daily**: Automated PostgreSQL backups to S3
- **Weekly**: Test restore process
- **Monthly**: Keep copy off-site

### Restore from Backup

```bash
# Download backup from S3
aws s3 cp s3://stockai-backups/db_backup_latest.sql.gz .

# Restore
gunzip -c db_backup_latest.sql.gz | \
  psql -h $DB_HOST -U $DB_USER -d stockmarket_db

# Verify
SELECT COUNT(*) FROM stocks;
```

### Failover Procedure

1. **Detect failure** (automated alerts)
2. **Notify team** (PagerDuty)
3. **Assess damage** (check logs, metrics)
4. **Activate standby** (switch DNS to failover)
5. **Restore data** (if needed)
6. **Communicate** (status page)
7. **Post-mortem** (within 24 hours)

## Maintenance Windows

Schedule maintenance during low-traffic periods:
- **Monday-Thursday**: 2:00-3:00 AM UTC
- **No maintenance**: Friday-Sunday

### Steps for Maintenance
1. Announce maintenance (status page)
2. Enable maintenance mode
3. Stop accepting new requests
4. Wait for active requests to complete
5. Perform maintenance
6. Test thoroughly
7. Disable maintenance mode
8. Verify everything works

## Escalation Path

```
Level 1: On-call engineer
  ↓ (unresolved in 15 min)
Level 2: Engineering lead
  ↓ (unresolved in 30 min)
Level 3: Team lead + CTO
  ↓ (critical issue)
Level 4: All hands on deck
```

## Useful Commands

```bash
# Get container ID
docker ps --filter "name=stockai-backend" --quiet

# Execute command in container
docker exec -it stockai-backend-prod bash

# View real-time resource usage
docker stats --no-stream

# Prune unused images
docker image prune -a

# Check disk space
df -h

# Monitor network
iftop

# Network diagnostics
ping -c 5 $DB_HOST
telnet $DB_HOST 5432
```

---

**Last Updated:** 2026-08-03  
**Next Review:** After production deployment
