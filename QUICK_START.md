# BlueWizard - Quick Start Guide
**Get BlueWizard up and running in 5 minutes! 🚀**

---

## Prerequisites

Before you begin, ensure you have:
- ✅ Docker Desktop installed ([Download](https://www.docker.com/products/docker-desktop))
- ✅ Anthropic API Key ([Get one](https://console.anthropic.com/))
- ✅ SendGrid API Key (optional, [Sign up](https://sendgrid.com/)) or SMTP credentials

---

## Quick Start (3 Steps)

### Step 1: Configure Environment

```bash
# Navigate to the project directory
cd bluewizard

# Copy the environment template
cp .env.production.example .env.production

# Edit the file with your values
# Windows: notepad .env.production
# Mac/Linux: nano .env.production
```

**Minimum Required Changes:**
```env
POSTGRES_PASSWORD=your_strong_password_here
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key
JWT_SECRET=generate_a_random_32_character_secret_here
SENDGRID_API_KEY=SG.your-sendgrid-key (or configure SMTP)
```

**Generate JWT Secret:**
```bash
# Option 1: Using OpenSSL
openssl rand -base64 32

# Option 2: Using Node.js
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"

# Option 3: Using PowerShell (Windows)
[Convert]::ToBase64String([System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
```

### Step 2: Deploy

**On Linux/Mac:**
```bash
chmod +x deploy.sh
./deploy.sh
```

**On Windows (PowerShell):**
```powershell
.\deploy.ps1
```

The script will:
1. ✅ Check Docker installation
2. ✅ Validate environment variables
3. ✅ Build Docker images (~5 minutes first time)
4. ✅ Start all services
5. ✅ Run database migrations
6. ✅ Perform health checks
7. ✅ Display access URLs

### Step 3: Access the Application

Once deployment completes:

- **Frontend:** http://localhost:3001
- **Backend API:** http://localhost:3000
- **Health Check:** http://localhost:3000/health

---

## Test the Chat Interface

1. Open http://localhost:3001 in your browser
2. Click on the chat widget (blue icon in bottom-right)
3. Try these example conversations:

```
Example 1 - Emergency:
"Hi, I have a burst pipe in my basement flooding everywhere!"

Example 2 - Routine:
"My kitchen sink is draining slowly. Can someone take a look?"

Example 3 - Schedule:
"I'd like to schedule an appointment for a new water heater installation."
```

---

## Verify Everything Works

### 1. Backend Health Check
```bash
curl http://localhost:3000/health
```
Expected response:
```json
{
  "status": "ok",
  "timestamp": "2025-10-10T...",
  "services": {
    "database": "connected",
    "redis": "connected"
  }
}
```

### 2. Test API Endpoints
```bash
# Get all plumbers
curl http://localhost:3000/api/v1/plumbers

# Start a chat conversation
curl -X POST http://localhost:3000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, I need help with a leaking faucet"}'
```

### 3. Check Logs
```bash
# View all logs
docker-compose -f docker-compose.prod.yml logs -f

# View specific service logs
docker logs -f bluewizard-backend
docker logs -f bluewizard-frontend
```

---

## Common Issues & Solutions

### Issue: "Docker is not installed"
**Solution:** Install Docker Desktop from https://www.docker.com/products/docker-desktop

### Issue: "Port already in use"
**Solution:** Stop other services on ports 3000, 3001, 5432, or 6379
```bash
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:3000 | xargs kill -9
```

### Issue: "Backend health check failed"
**Solution:** Check backend logs
```bash
docker logs bluewizard-backend
```
Common causes:
- Database connection failed (check POSTGRES_PASSWORD)
- Missing environment variables
- Port conflict

### Issue: "Cannot connect to Anthropic API"
**Solution:**
1. Verify your API key is correct in .env.production
2. Check internet connectivity
3. Ensure API key has proper permissions

### Issue: "Email sending failed"
**Solution:**
- Verify SendGrid API key or SMTP credentials
- Check FROM_EMAIL is valid
- Review email logs in database

---

## Useful Commands

### Service Management
```bash
# Stop all services
./deploy.sh stop          # Linux/Mac
.\deploy.ps1 stop          # Windows

# Restart services
./deploy.sh restart       # Linux/Mac
.\deploy.ps1 restart      # Windows

# View service status
./deploy.sh status        # Linux/Mac
.\deploy.ps1 status       # Windows

# View logs
./deploy.sh logs          # Linux/Mac
.\deploy.ps1 logs         # Windows

# Clean up (removes all data!)
./deploy.sh clean         # Linux/Mac
.\deploy.ps1 clean        # Windows
```

### Docker Commands
```bash
# List running containers
docker ps

# Restart a specific service
docker restart bluewizard-backend

# View logs for a service
docker logs -f bluewizard-backend

# Access backend shell
docker exec -it bluewizard-backend sh

# Run database migrations manually
docker exec -it bluewizard-backend npm run migrate

# Check database
docker exec -it bluewizard-postgres psql -U bluewizard -d bluewizard
```

---

## What's Next?

### Development
- [ ] Customize the frontend (see FRONTEND_COMPLETE_GUIDE.md)
- [ ] Add custom business logic
- [ ] Modify AI conversation prompts
- [ ] Add new appointment types

### Production Setup
- [ ] Configure domain name
- [ ] Set up SSL/TLS certificates
- [ ] Configure email delivery
- [ ] Set up monitoring and alerts
- [ ] Implement backup strategy
- [ ] Configure CDN for static assets

### Testing
- [ ] Run full test suite (see TESTING_GUIDE.md)
- [ ] Perform load testing
- [ ] Test email flows
- [ ] Verify appointment scheduling

---

## Project Structure Overview

```
bluewizard/
├── backend/              # Node.js + TypeScript backend
│   ├── src/
│   │   ├── config/      # Configuration files
│   │   ├── controllers/ # HTTP request handlers
│   │   ├── models/      # Database models
│   │   ├── services/    # Business logic
│   │   ├── routes/      # API routes
│   │   └── types/       # TypeScript types
│   └── tests/           # Unit tests
├── frontend/            # Next.js frontend
│   ├── src/app/        # Next.js 14 app directory
│   ├── src/components/ # React components
│   └── src/lib/        # API client
├── database/
│   └── migrations/     # SQL migration files
├── docs/               # Architecture documentation
├── deploy.sh           # Linux/Mac deployment script
├── deploy.ps1          # Windows deployment script
└── docker-compose.prod.yml  # Production Docker config
```

---

## Environment Variables Reference

### Required Variables
| Variable | Description | Example |
|----------|-------------|---------|
| `POSTGRES_PASSWORD` | Database password | `MyStr0ngP@ssw0rd` |
| `ANTHROPIC_API_KEY` | Claude API key | `sk-ant-...` |
| `JWT_SECRET` | JWT token secret | `random32charstring...` |

### Optional Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `SENDGRID_API_KEY` | SendGrid key for emails | N/A |
| `SMTP_HOST` | SMTP server | `smtp.gmail.com` |
| `SMTP_USER` | SMTP username | N/A |
| `SMTP_PASS` | SMTP password | N/A |
| `BUSINESS_NAME` | Your business name | `BlueWizard Plumbing` |
| `BUSINESS_PHONE` | Contact phone | `+1-555-PLUMBER` |

---

## Getting Help

### Documentation
- **Architecture:** `ARCHITECTURE.md`
- **Deployment:** `DEPLOYMENT_GUIDE.md`
- **Testing:** `TESTING_GUIDE.md`
- **Frontend:** `FRONTEND_COMPLETE_GUIDE.md`
- **Test Results:** `PRE_DEPLOYMENT_TEST_REPORT.md`

### Troubleshooting
1. Check logs: `docker logs bluewizard-backend`
2. Review health endpoint: http://localhost:3000/health
3. Verify environment variables in .env.production
4. Ensure all required services are running: `docker ps`

### Support Resources
- Review error logs in `backend/logs/`
- Check Docker container status
- Verify database connectivity
- Test API endpoints with curl

---

## Performance Tips

### Backend
- Default database pool: 2-10 connections (adjust in .env)
- Redis caching enabled by default
- Logs automatically rotated (10MB max)

### Frontend
- Next.js automatic optimization
- Static assets cached
- API calls batched where possible

---

## Security Notes

- ✅ Never commit .env.production to git
- ✅ Use strong passwords for POSTGRES_PASSWORD
- ✅ Rotate JWT_SECRET regularly
- ✅ Keep API keys secure
- ✅ Use HTTPS in production (configure reverse proxy)
- ✅ Enable rate limiting (configured by default)

---

## Quick Reference Card

```bash
# Start
./deploy.sh                                  # Deploy everything
http://localhost:3001                        # Open app

# Monitor
docker logs -f bluewizard-backend            # Backend logs
docker logs -f bluewizard-frontend           # Frontend logs
curl http://localhost:3000/health            # Health check

# Manage
./deploy.sh stop                             # Stop services
./deploy.sh restart                          # Restart services
./deploy.sh logs                             # View all logs

# Debug
docker exec -it bluewizard-backend sh        # Access backend shell
docker exec -it bluewizard-postgres psql -U bluewizard -d bluewizard  # Database
```

---

## Success Checklist

After deployment, verify:
- [ ] Frontend loads at http://localhost:3001
- [ ] Backend responds at http://localhost:3000/health
- [ ] Chat widget appears and responds
- [ ] Database is accessible
- [ ] Redis is connected
- [ ] No errors in logs

---

**Congratulations! BlueWizard is now running! 🎉**

For detailed deployment options, see `DEPLOYMENT_GUIDE.md`.
For comprehensive testing, see `TESTING_GUIDE.md`.
