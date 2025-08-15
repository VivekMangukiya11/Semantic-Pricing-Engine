# Smart Semantic Pricing Engine - PowerShell Deployment Script

Write-Host "Smart Semantic Pricing Engine - Deployment Script" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "Docker: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Docker is not installed. Please install Docker first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if Docker Compose is installed
try {
    $composeVersion = docker-compose --version
    Write-Host "Docker Compose: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Docker Compose is not installed. Please install Docker Compose first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "SUCCESS: Docker and Docker Compose are available" -ForegroundColor Green

# Stop any existing containers
Write-Host "Stopping any existing containers..." -ForegroundColor Yellow
docker-compose down

# Remove old volumes if requested
if ($args[0] -eq "--reset") {
    Write-Host "Removing old data (reset mode)..." -ForegroundColor Yellow
    docker-compose down -v
}

# Build and start the application
Write-Host "Building and starting the application..." -ForegroundColor Yellow
docker-compose up --build -d

Write-Host ""
Write-Host "Waiting for the application to start..." -ForegroundColor Yellow
Write-Host "This may take 1-2 minutes for the first run..." -ForegroundColor Yellow

# Wait for the application to be ready
$maxAttempts = 50
$attempt = 0

do {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/health/live" -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            Write-Host ""
            Write-Host "SUCCESS: Application is ready!" -ForegroundColor Green
            Write-Host ""
            Write-Host "API Endpoints:" -ForegroundColor Cyan
            Write-Host "   - API Base URL: http://localhost:8000" -ForegroundColor White
            Write-Host "   - Interactive Docs: http://localhost:8000/docs" -ForegroundColor White
            Write-Host "   - Health Check: http://localhost:8000/api/v1/health/live" -ForegroundColor White
            Write-Host ""
            Write-Host "Quick Test Commands:" -ForegroundColor Cyan
            Write-Host "   # Search for materials" -ForegroundColor White
            Write-Host "   curl `"http://localhost:8000/api/v1/materials/search?query=waterproof%20tile%20adhesive&limit=3`"" -ForegroundColor White
            Write-Host ""
            Write-Host "   # Check health" -ForegroundColor White
            Write-Host "   curl http://localhost:8000/api/v1/health/live" -ForegroundColor White
            Write-Host ""
            Write-Host "Deployment completed successfully!" -ForegroundColor Green
            Read-Host "Press Enter to continue"
            exit 0
        }
    } catch {
        # Continue waiting
    }
    
    $attempt++
    Write-Host "   Waiting... (attempt $attempt/$maxAttempts)" -ForegroundColor Yellow
    Start-Sleep -Seconds 10
} while ($attempt -lt $maxAttempts)

Write-Host ""
Write-Host "ERROR: Application failed to start within the expected time." -ForegroundColor Red
Write-Host "Check the logs with: docker-compose logs app" -ForegroundColor Yellow
Read-Host "Press Enter to exit"
exit 1
