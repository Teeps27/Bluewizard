# BlueWizard - Windows Deployment Script (PowerShell)
# This script automates the deployment of the BlueWizard application on Windows

# Colors for output
function Write-Header {
    param($Message)
    Write-Host "`n========================================" -ForegroundColor Blue
    Write-Host $Message -ForegroundColor Blue
    Write-Host "========================================`n" -ForegroundColor Blue
}

function Write-Success {
    param($Message)
    Write-Host "✓ $Message" -ForegroundColor Green
}

function Write-Warning {
    param($Message)
    Write-Host "⚠ $Message" -ForegroundColor Yellow
}

function Write-Error {
    param($Message)
    Write-Host "✗ $Message" -ForegroundColor Red
}

# Check if Docker is installed
function Test-Docker {
    Write-Header "Checking Prerequisites"

    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        Write-Error "Docker is not installed. Please install Docker Desktop first."
        Write-Host "Visit: https://docs.docker.com/desktop/install/windows-install/"
        exit 1
    }

    if (-not (Get-Command docker-compose -ErrorAction SilentlyContinue)) {
        # Try docker compose (new syntax)
        $composeVersion = docker compose version 2>$null
        if (-not $composeVersion) {
            Write-Error "Docker Compose is not available."
            exit 1
        }
    }

    Write-Success "Docker and Docker Compose are installed"
}

# Check environment file
function Test-Environment {
    Write-Header "Environment Setup"

    if (-not (Test-Path .env.production)) {
        Write-Warning ".env.production not found. Creating from template..."
        Copy-Item .env.production.example .env.production
        Write-Warning "Please edit .env.production with your actual values before continuing"
        Write-Host ""
        Write-Host "Required changes:" -ForegroundColor Yellow
        Write-Host "  1. POSTGRES_PASSWORD - Set a strong password"
        Write-Host "  2. ANTHROPIC_API_KEY - Add your Anthropic API key"
        Write-Host "  3. SENDGRID_API_KEY - Add your SendGrid API key"
        Write-Host "  4. JWT_SECRET - Generate a random 32+ character string"
        Write-Host ""
        Read-Host "Press Enter after you've updated .env.production"
    }
    else {
        Write-Success ".env.production file found"
    }
}

# Validate environment variables
function Test-EnvironmentVariables {
    Write-Header "Validating Environment Variables"

    $envContent = Get-Content .env.production
    $envVars = @{}

    foreach ($line in $envContent) {
        if ($line -match '^([^#][^=]+)=(.*)$') {
            $envVars[$matches[1]] = $matches[2]
        }
    }

    $missingVars = @()

    if (-not $envVars['POSTGRES_PASSWORD'] -or $envVars['POSTGRES_PASSWORD'] -eq 'CHANGE_THIS_STRONG_PASSWORD') {
        $missingVars += 'POSTGRES_PASSWORD'
    }

    if (-not $envVars['ANTHROPIC_API_KEY'] -or $envVars['ANTHROPIC_API_KEY'] -eq 'sk-ant-your-api-key-here') {
        $missingVars += 'ANTHROPIC_API_KEY'
    }

    if (-not $envVars['JWT_SECRET'] -or $envVars['JWT_SECRET'] -eq 'CHANGE_THIS_RANDOM_SECRET_MIN_32_CHARS') {
        $missingVars += 'JWT_SECRET'
    }

    if ($missingVars.Count -gt 0) {
        Write-Error "The following environment variables need to be configured:"
        foreach ($var in $missingVars) {
            Write-Host "  - $var"
        }
        exit 1
    }

    Write-Success "All required environment variables are configured"
}

# Build Docker images
function Build-Images {
    Write-Header "Building Docker Images"

    Write-Host "Building backend image..."
    docker-compose -f docker-compose.prod.yml build backend
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Backend build failed"
        exit 1
    }
    Write-Success "Backend image built"

    Write-Host "Building frontend image..."
    docker-compose -f docker-compose.prod.yml build frontend
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Frontend build failed"
        exit 1
    }
    Write-Success "Frontend image built"
}

# Start services
function Start-Services {
    Write-Header "Starting Services"

    Write-Host "Starting PostgreSQL and Redis..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d postgres redis

    Write-Host "Waiting for database to be ready..."
    Start-Sleep -Seconds 10

    Write-Host "Starting backend..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d backend

    Write-Host "Waiting for backend to be ready..."
    Start-Sleep -Seconds 5

    Write-Host "Starting frontend..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d frontend

    Write-Success "All services started"
}

# Run database migrations
function Invoke-Migrations {
    Write-Header "Running Database Migrations"

    Write-Host "Waiting for backend to be fully ready..."
    Start-Sleep -Seconds 5

    Write-Host "Running migrations..."
    docker exec bluewizard-backend npm run migrate
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Migration may have failed. This might be normal if migrations were already run."
        Write-Host "To manually run migrations, use:"
        Write-Host "  docker exec -it bluewizard-backend npm run migrate"
    }
    else {
        Write-Success "Database migrations completed"
    }
}

# Health checks
function Test-Health {
    Write-Header "Running Health Checks"

    Write-Host "Checking backend health..."
    $backendHealthy = $false
    for ($i = 1; $i -le 30; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3000/health" -UseBasicParsing -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                Write-Success "Backend is healthy"
                $backendHealthy = $true
                break
            }
        }
        catch {
            Start-Sleep -Seconds 2
        }
    }

    if (-not $backendHealthy) {
        Write-Error "Backend health check failed"
        Write-Host "Check logs with: docker logs bluewizard-backend"
        exit 1
    }

    Write-Host "Checking frontend..."
    $frontendHealthy = $false
    for ($i = 1; $i -le 30; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3001" -UseBasicParsing -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                Write-Success "Frontend is accessible"
                $frontendHealthy = $true
                break
            }
        }
        catch {
            Start-Sleep -Seconds 2
        }
    }

    if (-not $frontendHealthy) {
        Write-Error "Frontend health check failed"
        Write-Host "Check logs with: docker logs bluewizard-frontend"
        exit 1
    }

    Write-Host ""
    Write-Success "All health checks passed!"
}

# Display status
function Show-Status {
    Write-Header "Deployment Status"

    docker-compose -f docker-compose.prod.yml ps

    Write-Host ""
    Write-Header "Application URLs"
    Write-Host "Backend API: http://localhost:3000"
    Write-Host "Frontend:    http://localhost:3001"
    Write-Host "Health:      http://localhost:3000/health"

    Write-Host ""
    Write-Header "Useful Commands"
    Write-Host "View logs:"
    Write-Host "  docker-compose -f docker-compose.prod.yml logs -f"
    Write-Host ""
    Write-Host "Stop services:"
    Write-Host "  docker-compose -f docker-compose.prod.yml down"
    Write-Host ""
    Write-Host "Restart services:"
    Write-Host "  docker-compose -f docker-compose.prod.yml restart"
    Write-Host ""
    Write-Host "View backend logs:"
    Write-Host "  docker logs -f bluewizard-backend"
    Write-Host ""
    Write-Host "View frontend logs:"
    Write-Host "  docker logs -f bluewizard-frontend"
}

# Main deployment flow
function Start-Deployment {
    Clear-Host
    Write-Header "BlueWizard Deployment Script"
    Write-Host "This script will deploy BlueWizard using Docker Compose"
    Write-Host ""

    # Step 1: Check prerequisites
    Test-Docker

    # Step 2: Environment setup
    Test-Environment
    Test-EnvironmentVariables

    # Step 3: Build images
    Build-Images

    # Step 4: Start services
    Start-Services

    # Step 5: Run migrations
    Invoke-Migrations

    # Step 6: Health checks
    Test-Health

    # Step 7: Show status
    Show-Status

    Write-Host ""
    Write-Success "Deployment Complete! 🚀"
    Write-Host ""
}

# Handle script arguments
param(
    [Parameter(Position=0)]
    [string]$Command = "deploy"
)

switch ($Command) {
    "stop" {
        Write-Header "Stopping BlueWizard"
        docker-compose -f docker-compose.prod.yml down
        Write-Success "Services stopped"
    }
    "restart" {
        Write-Header "Restarting BlueWizard"
        docker-compose -f docker-compose.prod.yml restart
        Write-Success "Services restarted"
    }
    "logs" {
        docker-compose -f docker-compose.prod.yml logs -f
    }
    "status" {
        docker-compose -f docker-compose.prod.yml ps
    }
    "clean" {
        Write-Header "Cleaning Up BlueWizard"
        Write-Warning "This will remove all containers, volumes, and data!"
        $confirm = Read-Host "Are you sure? (yes/no)"
        if ($confirm -eq "yes") {
            docker-compose -f docker-compose.prod.yml down -v
            Write-Success "Cleanup complete"
        }
        else {
            Write-Host "Cleanup cancelled"
        }
    }
    "help" {
        Write-Host "BlueWizard Deployment Script (PowerShell)"
        Write-Host ""
        Write-Host "Usage: .\deploy.ps1 [command]"
        Write-Host ""
        Write-Host "Commands:"
        Write-Host "  deploy     - Deploy the application (default)"
        Write-Host "  stop       - Stop all services"
        Write-Host "  restart    - Restart all services"
        Write-Host "  logs       - View logs (follows)"
        Write-Host "  status     - Show service status"
        Write-Host "  clean      - Remove all containers and volumes"
        Write-Host "  help       - Show this help message"
    }
    default {
        Start-Deployment
    }
}
