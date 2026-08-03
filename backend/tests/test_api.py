import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.main import app
from backend.database.db import Base, get_db
import os

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

class TestHealth:
    def test_health_check(self):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestAuth:
    def test_signup(self):
        response = client.post(
            "/api/auth/signup",
            json={
                "email": "test@example.com",
                "username": "testuser",
                "password": "password123"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["user"]["email"] == "test@example.com"

    def test_login(self):
        # First signup
        client.post(
            "/api/auth/signup",
            json={
                "email": "test@example.com",
                "username": "testuser",
                "password": "password123"
            }
        )
        
        # Then login
        response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "password123"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_invalid_credentials(self):
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401

class TestStocks:
    def test_get_stocks(self):
        response = client.get("/api/stocks")
        assert response.status_code == 200
        assert "stocks" in response.json() or isinstance(response.json(), list)

class TestPredictions:
    def test_health_for_predictions(self):
        response = client.get("/api/health")
        assert response.status_code == 200

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
