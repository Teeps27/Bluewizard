# BlueWizard - Complete Deployment Guide

## 🚀 Deployment Options

1. **Docker Compose** (Recommended for quick deployment)
2. **Railway** (Easy cloud deployment)
3. **AWS** (Full production setup)
4. **Vercel + Railway** (Frontend on Vercel, Backend on Railway)

---

## Option 1: Docker Compose Deployment (Recommended)

### Prerequisites
- Docker & Docker Compose installed
- Domain name (optional but recommended)
- SSL certificate (Let's Encrypt recommended)

### Step 1: Clone & Configure

```bash
cd bluewizard

# Copy production environment file
cp .env.production.example .env.production

# Edit with your values
nano .env.production
```

**Required Changes in `.env.production`:**
```env
POSTGRES_PASSWORD=your_super_secure_password_here
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key
SENDGRID_API_KEY=SG.your-sendgrid-key
JWT_SECRET=generate_random_32_char_string
```

### Step 2: Build & Run

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Start all services
docker-compose -f docker-compose.prod.yml --env-file .env.production up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Step 3: Run Database Migrations

```bash
# Access backend container
docker exec -it bluewizard-backend sh

# Run migrations
npm run migrate

# Exit container
exit
```

### Step 4: Verify Deployment

```bash
# Check health endpoints
curl http://localhost:3000/health
curl http://localhost:3001

# View logs
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs frontend
```

### Step 5: Set Up Reverse Proxy (Nginx)

```nginx
# /etc/nginx/sites-available/bluewizard

server {
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

server {
    server_name bluewizard.yourdomain.com;

    location / {
        proxy_pass http://localhost:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Step 6: Enable SSL with Let's Encrypt

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificates
sudo certbot --nginx -d api.yourdomain.com -d bluewizard.yourdomain.com

# Enable auto-renewal
sudo certbot renew --dry-run
```

---

## Option 2: Railway Deployment

### Backend Deployment

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
railway login
```

2. **Create New Project**
```bash
cd bluewizard/backend
railway init
```

3. **Add Services**
```bash
# Add PostgreSQL
railway add postgresql

# Add Redis
railway add redis
```

4. **Configure Environment Variables**
```bash
railway variables set ANTHROPIC_API_KEY=your-key
railway variables set SENDGRID_API_KEY=your-key
railway variables set JWT_SECRET=your-secret
# ... add all other variables
```

5. **Deploy**
```bash
railway up
```

### Frontend Deployment on Vercel

```bash
cd ../frontend
npm install -g vercel
vercel

# Set environment variable
vercel env add NEXT_PUBLIC_API_URL
# Enter your Railway backend URL
```

---

## Option 3: AWS Deployment

### Architecture
- EC2 for backend
- RDS for PostgreSQL
- ElastiCache for Redis
- S3 for file storage
- CloudFront for frontend
- Route53 for DNS

### Step 1: Create RDS Instance

```bash
aws rds create-db-instance \
    --db-instance-identifier bluewizard-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username bluewizard \
    --master-user-password YOUR_PASSWORD \
    --allocated-storage 20
```

### Step 2: Create ElastiCache

```bash
aws elasticache create-cache-cluster \
    --cache-cluster-id bluewizard-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --num-cache-nodes 1
```

### Step 3: Launch EC2 Instance

```bash
# Launch EC2 instance (Ubuntu 22.04)
# Connect via SSH
ssh -i your-key.pem ubuntu@your-ec2-ip

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
sudo usermod -aG docker $USER

# Clone repository
git clone https://github.com/yourusername/bluewizard.git
cd bluewizard

# Set up environment
cp .env.production.example .env.production
nano .env.production  # Add your values

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Step 4: Set Up Load Balancer (Optional)

```bash
aws elbv2 create-load-balancer \
    --name bluewizard-lb \
    --subnets subnet-xxx subnet-yyy \
    --security-groups sg-xxx
```

---

## 📊 Monitoring Setup

### Option 1: PM2 (Node.js Process Manager)

```bash
# Install PM2
npm install -g pm2

# Start backend
cd backend
pm2 start dist/index.js --name bluewizard-api

# Start frontend
cd ../frontend
pm2 start npm --name bluewizard-web -- start

# Save configuration
pm2 save
pm2 startup

# Monitor
pm2 monit
```

### Option 2: Prometheus + Grafana

Create `docker-compose.monitoring.yml`:

```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    container_name: prometheus
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana
    container_name: grafana
    ports:
      - "3002:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  prometheus_data:
  grafana_data:
```

### Option 3: Sentry (Error Tracking)

```bash
# Install Sentry SDK
npm install @sentry/node

# Add to backend/src/index.ts
import * as Sentry from "@sentry/node";

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV,
});
```

---

## 🔒 Security Checklist

- [ ] Environment variables not committed to git
- [ ] Strong passwords for database
- [ ] SSL/TLS enabled (HTTPS)
- [ ] Rate limiting configured
- [ ] CORS configured properly
- [ ] API keys rotated regularly
- [ ] Database backups automated
- [ ] Firewall rules configured
- [ ] Security headers enabled (Helmet.js)
- [ ] SQL injection prevention (parameterized queries)

---

## 🔄 Backup Strategy

### Database Backups

```bash
# Create backup script: backup.sh
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="bluewizard_backup_$DATE.sql"

docker exec bluewizard-postgres pg_dump \
  -U bluewizard bluewizard > "$BACKUP_DIR/$FILENAME"

# Compress
gzip "$BACKUP_DIR/$FILENAME"

# Keep only last 7 days
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

# Add to crontab
# 0 2 * * * /path/to/backup.sh
```

### Restore from Backup

```bash
# Decompress
gunzip bluewizard_backup_20251010.sql.gz

# Restore
docker exec -i bluewizard-postgres psql \
  -U bluewizard bluewizard < bluewizard_backup_20251010.sql
```

---

## 📈 Scaling Considerations

### Horizontal Scaling

1. **Load Balancer**: Nginx or AWS ALB
2. **Multiple Backend Instances**: Docker Swarm or Kubernetes
3. **Database Read Replicas**: PostgreSQL streaming replication
4. **Redis Cluster**: For high availability

### Vertical Scaling

- Upgrade server resources (CPU, RAM)
- Optimize database queries
- Add database indexes
- Implement caching strategies

---

## 🚨 Troubleshooting

### Backend Won't Start

```bash
# Check logs
docker logs bluewizard-backend

# Common issues:
# 1. Database connection failed
docker-compose ps  # Check if postgres is running

# 2. Missing environment variables
docker exec bluewizard-backend env | grep API_KEY

# 3. Port already in use
sudo lsof -i :3000
```

### Database Migration Errors

```bash
# Reset database (CAUTION: deletes all data)
docker-compose down -v
docker-compose up -d postgres
docker exec -it bluewizard-backend npm run migrate
```

### High Memory Usage

```bash
# Check memory usage
docker stats

# Restart services
docker-compose restart backend
```

---

## 📊 Performance Optimization

### Backend

1. **Enable Compression**
```typescript
import compression from 'compression';
app.use(compression());
```

2. **Database Connection Pooling** ✅ Already implemented

3. **Redis Caching** ✅ Already implemented

### Frontend

1. **Image Optimization**: Use Next.js Image component
2. **Code Splitting**: Automatic with Next.js
3. **CDN**: Use Vercel Edge or CloudFront

---

## ✅ Production Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Database migrations tested
- [ ] SSL certificates obtained
- [ ] Backups configured
- [ ] Monitoring set up
- [ ] Error tracking configured

### Post-Deployment
- [ ] Health checks responding
- [ ] Frontend accessible
- [ ] API endpoints working
- [ ] Email sending working
- [ ] Database accessible
- [ ] Logs being generated
- [ ] Metrics being collected

---

## 🎯 Cost Estimation

### Small Scale (< 1000 users/month)
- **Railway**: ~$20/month
- **Vercel**: Free tier
- **Anthropic API**: ~$50/month
- **SendGrid**: Free tier (100 emails/day)
- **Total**: ~$70/month

### Medium Scale (1000-10000 users/month)
- **AWS EC2 (t3.medium)**: ~$30/month
- **RDS (db.t3.small)**: ~$25/month
- **ElastiCache**: ~$15/month
- **Anthropic API**: ~$200/month
- **SendGrid**: ~$20/month
- **Total**: ~$290/month

### Large Scale (10000+ users/month)
- Contact for enterprise pricing

---

## 📞 Support & Maintenance

### Log Locations
- Backend: `backend/logs/`
- Docker: `docker logs bluewizard-backend`
- Nginx: `/var/log/nginx/`

### Monitoring Dashboards
- Health: `http://your-domain/health`
- Metrics: `http://your-domain:9090` (Prometheus)
- Grafana: `http://your-domain:3002`

---

## ✅ Phase 8 Complete!

BlueWizard is now fully production-ready with:
- ✅ Docker deployment
- ✅ Multiple hosting options
- ✅ Monitoring & logging
- ✅ Backup strategies
- ✅ Security hardening
- ✅ Scaling guidelines

**Status: READY FOR PRODUCTION DEPLOYMENT! 🚀**
