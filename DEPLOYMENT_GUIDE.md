# Production Deployment Guide

## Pre-Deployment Checklist

- [ ] All tests passing (unit, integration, E2E)
- [ ] Code review completed
- [ ] Security scan completed (Trivy)
- [ ] Performance testing done
- [ ] Database migrations tested
- [ ] Backups configured and tested
- [ ] Monitoring setup complete
- [ ] SSL/TLS certificates ready
- [ ] Environment variables configured
- [ ] Load balancing configured
- [ ] Auto-scaling configured
- [ ] Disaster recovery plan documented

## Step 1: Prepare Infrastructure

### AWS (Recommended)
```bash
# Create VPC
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# Create RDS PostgreSQL
aws rds create-db-instance \
  --db-instance-identifier stockai-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --master-username stockai \
  --master-user-password $DB_PASSWORD \
  --allocated-storage 100 \
  --backup-retention-period 30

# Create ElastiCache Redis
aws elasticache create-cache-cluster \
  --cache-cluster-id stockai-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1

# Create ECS cluster
aws ecs create-cluster --cluster-name stockai-prod
```

### Azure (Alternative)
```bash
# Create resource group
az group create --name stockai-prod --location eastus

# Create PostgreSQL
az postgres server create \
  --resource-group stockai-prod \
  --name stockai-db \
  --location eastus \
  --admin-user stockai

# Create Redis
az redis create \
  --resource-group stockai-prod \
  --name stockai-redis \
  --location eastus \
  --sku Basic \
  --vm-size c0

# Create AKS cluster
az aks create \
  --resource-group stockai-prod \
  --name stockai-aks \
  --node-count 3
```

## Step 2: Configure SSL/TLS

### Using Let's Encrypt (Free)
```bash
# Install Certbot
apt-get install certbot python3-certbot-nginx

# Generate certificate
certbot certonly --nginx -d stockai.com -d api.stockai.com

# Auto-renewal
certbot renew --dry-run
```

### Using AWS Certificate Manager
```bash
aws acm request-certificate \
  --domain-name stockai.com \
  --subject-alternative-names "*.stockai.com"
```

## Step 3: Build and Push Docker Images

```bash
# Build images
docker build -t stockai-backend:latest -f backend/Dockerfile .
docker build -t stockai-frontend:latest -f frontend/Dockerfile .

# Tag for registry
docker tag stockai-backend:latest $REGISTRY/stockai-backend:latest
docker tag stockai-frontend:latest $REGISTRY/stockai-frontend:latest

# Push to registry
docker push $REGISTRY/stockai-backend:latest
docker push $REGISTRY/stockai-frontend:latest
```

## Step 4: Deploy Services

### Using Docker Compose
```bash
# Pull configuration
scp prod/.env.production server:~/.env.production

# Start services
ssh user@server
docker-compose -f docker-compose.prod.yml up -d

# Verify services
docker-compose ps
```

### Using Kubernetes
```bash
# Create namespace
kubectl create namespace stockai

# Deploy backend
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml

# Deploy frontend
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/frontend-service.yaml

# Deploy ingress (with SSL)
kubectl apply -f k8s/ingress.yaml
```

### Using AWS ECS
```bash
# Register task definition
aws ecs register-task-definition \
  --cli-input-json file://task-definition.json

# Create service
aws ecs create-service \
  --cluster stockai-prod \
  --service-name stockai-backend \
  --task-definition stockai-backend:1 \
  --desired-count 3
```

## Step 5: Database Setup

```bash
# Connect to database
psql -h $DB_HOST -U stockai -d stockmarket_db

# Run migrations
python backend/database/init_db.py

# Verify tables
\dt  # List tables
```

## Step 6: Configure Monitoring

### Sentry (Error Tracking)
```python
# Already configured in backend/monitoring.py
# Set SENTRY_DSN in .env.production
```

### CloudWatch (AWS)
```bash
# Create log group
aws logs create-log-group --log-group-name /stockai/backend
aws logs create-log-group --log-group-name /stockai/frontend

# Configure log retention
aws logs put-retention-policy \
  --log-group-name /stockai/backend \
  --retention-in-days 30
```

### Datadog (APM)
```python
from datadog import initialize, api
from datadog_checks.base import AgentCheck

options = {
    'api_key': os.getenv('DATADOG_API_KEY'),
    'app_key': os.getenv('DATADOG_APP_KEY')
}
initialize(**options)
```

## Step 7: Setup Auto-Scaling

### AWS Auto Scaling Group
```bash
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name stockai-backend-asg \
  --launch-configuration stockai-backend-lc \
  --min-size 2 \
  --max-size 10 \
  --desired-capacity 3 \
  --load-balancer-names stockai-alb
```

### Kubernetes Auto-Scaling
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Step 8: Setup Backups

```bash
# Enable automated backups
aws rds modify-db-instance \
  --db-instance-identifier stockai-db \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00"

# Create snapshot
aws rds create-db-snapshot \
  --db-instance-identifier stockai-db \
  --db-snapshot-identifier stockai-backup-$(date +%s)
```

## Step 9: Health Checks

```bash
# Test backend
curl -X GET https://api.stockai.com/api/health
# Response: {"status": "healthy", "version": "1.0.0"}

# Test frontend
curl -I https://stockai.com/
# Response: 200 OK

# Check database
psql -h $DB_HOST -U stockai -d stockmarket_db -c "SELECT 1"

# Check Redis
redis-cli -h $REDIS_HOST ping
# Response: PONG
```

## Step 10: Verify Deployment

```bash
# Check all services running
docker-compose ps

# Check logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Verify database
psql -c "SELECT COUNT(*) FROM stocks"

# Check API endpoints
curl https://api.stockai.com/api/stocks
curl https://api.stockai.com/api/health
```

## Step 11: Load Testing

```bash
# Install Apache Bench
apt-get install apache2-utils

# Run load test
ab -n 1000 -c 100 https://stockai.com/

# Expected: > 100 requests/sec
```

## Step 12: Post-Deployment

### Monitoring
- Check error rates in Sentry
- Monitor CPU/Memory usage
- Track API response times
- Monitor database connections

### Alerts
- Setup critical alerts in Datadog
- Email alerts for errors
- Slack notifications for deployments
- PagerDuty for on-call

### Rollback Plan
```bash
# If issues detected, rollback to previous version
docker-compose down
docker image pull $REGISTRY/stockai-backend:previous
docker-compose up -d
```

## Maintenance Schedule

- **Daily**: Monitor error rates and performance
- **Weekly**: Review logs and metrics
- **Monthly**: Database maintenance (VACUUM, ANALYZE)
- **Quarterly**: Security patches and updates
- **Annually**: Disaster recovery drill

## Emergency Contacts

- **Database Issues**: DB Admin (on-call)
- **Performance Issues**: DevOps Engineer
- **Security Issues**: Security Team
- **Customer Issues**: Support Team

---

**Deployment Status:** Ready for Production  
**Next Review:** Post-deployment (Week 11)
