@echo off
REM Stock Market Prediction - Quick Start Script for Windows

echo 🚀 Stock Market Prediction App - Quick Start
echo ==============================================
echo.

REM Check Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker for Windows first.
    exit /b 1
)

echo ✅ Docker found
echo.

REM Create .env if doesn't exist
if not exist .env (
    echo 📝 Creating .env from .env.example...
    copy .env.example .env
)

REM Start services
echo 🐳 Starting Docker services...
docker-compose up -d

REM Wait for services
echo ⏳ Waiting for services to be healthy...
timeout /t 10 /nobreak

REM Check services
echo.
echo Checking services...
docker ps

echo.
echo ✅ Setup Complete!
echo.
echo 🌐 API: http://localhost:8000
echo 📚 Docs: http://localhost:8000/docs
echo 🔴 Redis: localhost:6379
echo 🗄️  PostgreSQL: localhost:5432
echo.
echo Next steps:
echo 1. Visit http://localhost:8000/docs to test the API
echo 2. Read DEVELOPER_QUICKSTART.md for more details
echo.
echo To stop services: docker-compose down
echo To view logs: docker-compose logs -f
echo.
pause
