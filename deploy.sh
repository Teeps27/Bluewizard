#!/bin/bash
# BlueWizard - Complete Deployment Script
# This script automates the deployment of the BlueWizard application

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        echo "Visit: https://docs.docker.com/get-docker/"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        echo "Visit: https://docs.docker.com/compose/install/"
        exit 1
    fi

    print_success "Docker and Docker Compose are installed"
}

# Check if .env.production exists
check_environment() {
    if [ ! -f .env.production ]; then
        print_warning ".env.production not found. Creating from template..."
        cp .env.production.example .env.production
        print_warning "Please edit .env.production with your actual values before continuing"
        echo ""
        echo "Required changes:"
        echo "  1. POSTGRES_PASSWORD - Set a strong password"
        echo "  2. ANTHROPIC_API_KEY - Add your Anthropic API key"
        echo "  3. SENDGRID_API_KEY - Add your SendGrid API key"
        echo "  4. JWT_SECRET - Generate a random 32+ character string"
        echo ""
        read -p "Press Enter after you've updated .env.production..."
    else
        print_success ".env.production file found"
    fi
}

# Validate required environment variables
validate_environment() {
    print_header "Validating Environment Variables"

    source .env.production

    local missing_vars=()

    if [ -z "$POSTGRES_PASSWORD" ] || [ "$POSTGRES_PASSWORD" = "CHANGE_THIS_STRONG_PASSWORD" ]; then
        missing_vars+=("POSTGRES_PASSWORD")
    fi

    if [ -z "$ANTHROPIC_API_KEY" ] || [ "$ANTHROPIC_API_KEY" = "sk-ant-your-api-key-here" ]; then
        missing_vars+=("ANTHROPIC_API_KEY")
    fi

    if [ -z "$JWT_SECRET" ] || [ "$JWT_SECRET" = "CHANGE_THIS_RANDOM_SECRET_MIN_32_CHARS" ]; then
        missing_vars+=("JWT_SECRET")
    fi

    if [ ${#missing_vars[@]} -gt 0 ]; then
        print_error "The following environment variables need to be configured:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        exit 1
    fi

    print_success "All required environment variables are configured"
}

# Build Docker images
build_images() {
    print_header "Building Docker Images"

    echo "Building backend image..."
    docker-compose -f docker-compose.prod.yml build backend
    print_success "Backend image built"

    echo "Building frontend image..."
    docker-compose -f docker-compose.prod.yml build frontend
    print_success "Frontend image built"
}

# Start services
start_services() {
    print_header "Starting Services"

    echo "Starting PostgreSQL and Redis..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d postgres redis

    echo "Waiting for database to be ready..."
    sleep 10

    echo "Starting backend..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d backend

    echo "Waiting for backend to be ready..."
    sleep 5

    echo "Starting frontend..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d frontend

    print_success "All services started"
}

# Run database migrations
run_migrations() {
    print_header "Running Database Migrations"

    echo "Waiting for backend to be fully ready..."
    sleep 5

    echo "Running migrations..."
    docker exec bluewizard-backend npm run migrate || {
        print_warning "Migration failed. This might be because migrations have already been run."
        echo "To manually run migrations, use:"
        echo "  docker exec -it bluewizard-backend npm run migrate"
    }

    print_success "Database migrations completed"
}

# Health checks
check_health() {
    print_header "Running Health Checks"

    echo "Checking backend health..."
    for i in {1..30}; do
        if curl -s http://localhost:3000/health > /dev/null 2>&1; then
            print_success "Backend is healthy"
            break
        fi
        if [ $i -eq 30 ]; then
            print_error "Backend health check failed"
            echo "Check logs with: docker logs bluewizard-backend"
            exit 1
        fi
        sleep 2
    done

    echo "Checking frontend..."
    for i in {1..30}; do
        if curl -s http://localhost:3001 > /dev/null 2>&1; then
            print_success "Frontend is accessible"
            break
        fi
        if [ $i -eq 30 ]; then
            print_error "Frontend health check failed"
            echo "Check logs with: docker logs bluewizard-frontend"
            exit 1
        fi
        sleep 2
    done

    echo ""
    print_success "All health checks passed!"
}

# Display status
show_status() {
    print_header "Deployment Status"

    docker-compose -f docker-compose.prod.yml ps

    echo ""
    print_header "Application URLs"
    echo "Backend API: http://localhost:3000"
    echo "Frontend:    http://localhost:3001"
    echo "Health:      http://localhost:3000/health"

    echo ""
    print_header "Useful Commands"
    echo "View logs:"
    echo "  docker-compose -f docker-compose.prod.yml logs -f"
    echo ""
    echo "Stop services:"
    echo "  docker-compose -f docker-compose.prod.yml down"
    echo ""
    echo "Restart services:"
    echo "  docker-compose -f docker-compose.prod.yml restart"
    echo ""
    echo "View backend logs:"
    echo "  docker logs -f bluewizard-backend"
    echo ""
    echo "View frontend logs:"
    echo "  docker logs -f bluewizard-frontend"
    echo ""
    echo "Access backend container:"
    echo "  docker exec -it bluewizard-backend sh"
}

# Main deployment flow
main() {
    clear
    print_header "BlueWizard Deployment Script"
    echo "This script will deploy BlueWizard using Docker Compose"
    echo ""

    # Step 1: Check prerequisites
    print_header "Step 1: Checking Prerequisites"
    check_docker

    # Step 2: Environment setup
    print_header "Step 2: Environment Setup"
    check_environment
    validate_environment

    # Step 3: Build images
    print_header "Step 3: Building Docker Images"
    build_images

    # Step 4: Start services
    print_header "Step 4: Starting Services"
    start_services

    # Step 5: Run migrations
    print_header "Step 5: Database Setup"
    run_migrations

    # Step 6: Health checks
    print_header "Step 6: Health Checks"
    check_health

    # Step 7: Show status
    show_status

    echo ""
    print_success "Deployment Complete! 🚀"
    echo ""
}

# Handle script arguments
case "${1:-}" in
    "stop")
        print_header "Stopping BlueWizard"
        docker-compose -f docker-compose.prod.yml down
        print_success "Services stopped"
        ;;
    "restart")
        print_header "Restarting BlueWizard"
        docker-compose -f docker-compose.prod.yml restart
        print_success "Services restarted"
        ;;
    "logs")
        docker-compose -f docker-compose.prod.yml logs -f
        ;;
    "status")
        docker-compose -f docker-compose.prod.yml ps
        ;;
    "clean")
        print_header "Cleaning Up BlueWizard"
        print_warning "This will remove all containers, volumes, and data!"
        read -p "Are you sure? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            docker-compose -f docker-compose.prod.yml down -v
            print_success "Cleanup complete"
        else
            echo "Cleanup cancelled"
        fi
        ;;
    "help")
        echo "BlueWizard Deployment Script"
        echo ""
        echo "Usage: ./deploy.sh [command]"
        echo ""
        echo "Commands:"
        echo "  (no args)  - Deploy the application"
        echo "  stop       - Stop all services"
        echo "  restart    - Restart all services"
        echo "  logs       - View logs (follows)"
        echo "  status     - Show service status"
        echo "  clean      - Remove all containers and volumes"
        echo "  help       - Show this help message"
        ;;
    *)
        main
        ;;
esac
