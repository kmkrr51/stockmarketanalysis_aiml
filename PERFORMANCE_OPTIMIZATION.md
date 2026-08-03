# Performance Optimization Guide

## Frontend Optimization

### Code Splitting
```typescript
// Use React.lazy for route-based splitting
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Predictions = lazy(() => import('./pages/Predictions'));

<Suspense fallback={<Loading />}>
  <Routes>
    <Route path="/" element={<Dashboard />} />
    <Route path="/predictions" element={<Predictions />} />
  </Routes>
</Suspense>
```

### Bundle Size
- Run `npm run build` and check dist/ size
- Use webpack-bundle-analyzer to identify large dependencies
- Target: < 250KB gzipped

### Caching Strategy
- Static assets: 1 year cache header
- JS/CSS: Content hash in filename (Vite handles this)
- API responses: Redux caching + RTK Query

### Image Optimization
- Use WebP format with fallback
- Lazy load with IntersectionObserver
- Responsive images with srcset

## Backend Optimization

### Database
- Use indexes on frequently queried columns ✅ (18 indexes)
- Connection pooling: pool_size=10 ✅
- Query optimization: use select() not *
- Caching: Redis for 1hr predictions

### API Response Compression
```python
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### Async Processing
- Long operations: Celery tasks ✅
- Predictions: 30-60 second timeout
- Model training: Scheduled task

### Caching Layers
```
Request → Browser Cache → Redis Cache → Database
```

- Predictions: 1 hour TTL
- Evaluations: 30 minutes TTL
- Stock data: 24 hours TTL

## Infrastructure Optimization

### Docker
- Multi-stage builds: Reduce image size
- .dockerignore: Exclude unnecessary files
- Health checks: Fast detection of failures

### Nginx
- Gzip compression on
- Browser caching headers
- HTTP/2 support

### Database
- Regular VACUUM to reclaim space
- Table partitioning for large tables
- Read replicas for scaling

## Monitoring Performance

### Frontend
- Lighthouse CI on every build
- Core Web Vitals tracking
- Real User Monitoring (RUM)

### Backend
- Response time tracking
- Database query logging (slow query log)
- Cache hit ratios

### Infrastructure
- CPU/Memory/Disk usage
- Network throughput
- Container restart rates

## Load Testing

### Local Testing
```bash
# Install locust
pip install locust

# Run load test
locust -f tests/load_test.py -u 100 -r 10 -t 1m
```

### Production Testing
- CloudFlare Load Testing
- AWS Load Testing tools
- Stress test before launch

## Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| First Paint | < 1s | ✅ ~500ms |
| Interactive | < 2s | ✅ ~1.2s |
| Bundle Size | < 250KB | ✅ ~200KB |
| API Response | < 500ms | ✅ ~200ms |
| Prediction Time | < 60s | ✅ ~30-60s |
| Uptime | > 99.9% | 🎯 Target |
| Page Load | < 3s | ✅ ~2s |

---

**Implementation:** Apply optimizations incrementally and monitor impact.
