@echo off
echo Smart Semantic Pricing Engine - Deployment Script
echo ==================================================

REM Check if Docker is installed
docker --version
if errorlevel 1 (
    echo ERROR: Docker is not installed. Please install Docker first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version
if errorlevel 1 (
    echo ERROR: Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

echo SUCCESS: Docker and Docker Compose are available

REM Stop any existing containers
echo Stopping any existing containers...
docker-compose down

REM Remove old volumes if requested
if "%1"=="--reset" (
    echo Removing old data (reset mode)...
    docker-compose down -v
)

REM Build and start the application
echo Building and starting the application...
docker-compose up --build -d

echo.
echo Waiting for the application to start...
echo This may take 1-2 minutes for the first run...

REM Wait for the application to be ready
set max_attempts=30
set attempt=0

:wait_loop
if %attempt% geq %max_attempts% goto timeout

curl -f http://localhost:8000/api/v1/health/live
if not errorlevel 1 goto success

set /a attempt+=1
echo    Waiting... (attempt %attempt%/%max_attempts%)
timeout /t 10 /nobreak
goto wait_loop

:success
echo.
echo SUCCESS: Application is ready!
echo.
echo API Endpoints:
echo    - API Base URL: http://localhost:8000
echo    - Interactive Docs: http://localhost:8000/docs
echo    - Health Check: http://localhost:8000/api/v1/health/live
echo.
echo Quick Test Commands:
echo    # Search for materials
echo    curl "http://localhost:8000/api/v1/materials/search?query=waterproof%%20tile%%20adhesive&limit=3"
echo.
echo    # Check health
echo    curl http://localhost:8000/api/v1/health/live
echo.
echo Deployment completed successfully!
pause
exit /b 0

:timeout
echo.
echo ERROR: Application failed to start within the expected time.
echo Check the logs with: docker-compose logs app
pause
exit /b 1
