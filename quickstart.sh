#!/bin/bash
# Stock Market Prediction - Quick Start Script

echo "🚀 Stock Market Prediction App - Quick Start"
echo "=============================================="
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

echo "✅ Docker found"

# Create .env if doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
fi

# Start services
echo "🐳 Starting Docker services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check postgres
echo "🗄️  Checking PostgreSQL..."
docker exec stock_prediction_postgres pg_isready -U postgres || exit 1

# Check redis
echo "🔴 Checking Redis..."
docker exec stock_prediction_redis redis-cli ping || exit 1

# Create venv if needed
if [ ! -d "venv" ]; then
    echo "🐍 Creating Python virtual environment..."
    python3.12 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip setuptools wheel
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Run migrations
echo "🔄 Running database migrations..."
docker exec stock_prediction_backend alembic upgrade head

echo ""
echo "✅ Setup Complete!"
echo ""
echo "🌐 API: http://localhost:8000"
echo "📚 Docs: http://localhost:8000/docs"
echo "🔴 Redis: localhost:6379"
echo "🗄️  PostgreSQL: localhost:5432"
echo ""
echo "Next steps:"
echo "1. Visit http://localhost:8000/docs to test the API"
echo "2. Read DEVELOPER_QUICKSTART.md for more details"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"
