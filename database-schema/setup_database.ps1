# Bluewizard Database Setup Script (PowerShell)
# This script creates the database and runs all migrations

param(
    [string]$DbName = "bluewizard",
    [string]$DbUser = "bluewizard",
    [string]$DbPassword = "bluewizard_dev_password",
    [string]$DbHost = "localhost",
    [int]$DbPort = 5432
)

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Bluewizard Database Setup" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Database: $DbName"
Write-Host "User: $DbUser"
Write-Host "Host: ${DbHost}:${DbPort}"
Write-Host "==================================" -ForegroundColor Cyan

# Set environment variable for password
$env:PGPASSWORD = $DbPassword

# Check if PostgreSQL is accessible
try {
    $result = & pg_isready -h $DbHost -p $DbPort 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: PostgreSQL is not running on ${DbHost}:${DbPort}" -ForegroundColor Red
        Write-Host "Please start PostgreSQL and try again" -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ PostgreSQL is running" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Cannot connect to PostgreSQL" -ForegroundColor Red
    exit 1
}

# Create database user if it doesn't exist
Write-Host "Creating database user..." -ForegroundColor Yellow
$userExists = & psql -h $DbHost -p $DbPort -U postgres -tAc "SELECT 1 FROM pg_user WHERE usename = '$DbUser'"
if ($userExists -ne "1") {
    & psql -h $DbHost -p $DbPort -U postgres -c "CREATE USER $DbUser WITH PASSWORD '$DbPassword';"
}
Write-Host "✓ Database user ready" -ForegroundColor Green

# Create database if it doesn't exist
Write-Host "Creating database..." -ForegroundColor Yellow
$dbExists = & psql -h $DbHost -p $DbPort -U postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$DbName'"
if ($dbExists -ne "1") {
    & psql -h $DbHost -p $DbPort -U postgres -c "CREATE DATABASE $DbName OWNER $DbUser;"
}
Write-Host "✓ Database ready" -ForegroundColor Green

# Grant privileges
Write-Host "Granting privileges..." -ForegroundColor Yellow
& psql -h $DbHost -p $DbPort -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE $DbName TO $DbUser;"
Write-Host "✓ Privileges granted" -ForegroundColor Green

# Run migrations
Write-Host "Running migrations..." -ForegroundColor Yellow
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$migrationFiles = Get-ChildItem -Path $scriptDir -Filter "*.sql" | Sort-Object Name

foreach ($file in $migrationFiles) {
    Write-Host "Applying $($file.Name)..." -ForegroundColor Yellow
    & psql -h $DbHost -p $DbPort -U $DbUser -d $DbName -f $file.FullName
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ $($file.Name) applied" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to apply $($file.Name)" -ForegroundColor Red
        exit 1
    }
}

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Database setup completed successfully!" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Connection string:"
Write-Host "postgresql://${DbUser}:${DbPassword}@${DbHost}:${DbPort}/${DbName}" -ForegroundColor Cyan
Write-Host ""
Write-Host "To connect to the database:"
Write-Host "psql postgresql://${DbUser}:${DbPassword}@${DbHost}:${DbPort}/${DbName}" -ForegroundColor Cyan
