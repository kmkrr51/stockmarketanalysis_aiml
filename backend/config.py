"""Configuration management for the FastAPI application"""

import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field
import json


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    API_PORT: int = Field(default=8000, env="API_PORT")
    API_HOST: str = Field(default="0.0.0.0", env="API_HOST")
    API_TITLE: str = Field(default="Stock Market Prediction API", env="API_TITLE")
    API_VERSION: str = Field(default="1.0.0", env="API_VERSION")
    API_DESCRIPTION: str = Field(default="AI/ML platform for multi-model stock price prediction", env="API_DESCRIPTION")
    RELOAD: bool = Field(default=False, env="RELOAD")
    
    # Database
    DB_HOST: str = Field(default="localhost", env="DB_HOST")
    DB_PORT: int = Field(default=5432, env="DB_PORT")
    DB_NAME: str = Field(default="stock_market_db", env="DB_NAME")
    DB_USER: str = Field(default="postgres", env="DB_USER")
    DB_PASSWORD: str = Field(default="postgres123", env="DB_PASSWORD")
    DATABASE_URL: str = Field(default="", env="DATABASE_URL")
    
    # Redis
    REDIS_HOST: str = Field(default="localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(default=6379, env="REDIS_PORT")
    REDIS_PASSWORD: str = Field(default="", env="REDIS_PASSWORD")
    REDIS_DB: int = Field(default=0, env="REDIS_DB")
    REDIS_URL: str = Field(default="", env="REDIS_URL")
    
    # CORS
    CORS_ORIGINS: List[str] = Field(default=["http://localhost:3000", "http://localhost:5173"], env="CORS_ORIGINS")
    CORS_CREDENTIALS: bool = Field(default=True, env="CORS_CREDENTIALS")
    CORS_METHODS: List[str] = Field(default=["GET", "POST", "PUT", "DELETE", "OPTIONS"], env="CORS_METHODS")
    CORS_HEADERS: List[str] = Field(default=["*"], env="CORS_HEADERS")
    
    # Security
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", env="SECRET_KEY")
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # External APIs
    YFINANCE_ENABLED: bool = Field(default=True, env="YFINANCE_ENABLED")
    ALPHA_VANTAGE_KEY: str = Field(default="", env="ALPHA_VANTAGE_KEY")
    IEX_CLOUD_KEY: str = Field(default="", env="IEX_CLOUD_KEY")
    
    # NSE Configuration
    NSE_ENABLED: bool = Field(default=True, env="NSE_ENABLED")
    NSE_DEFAULT_YEARS: int = Field(default=5, ge=1, le=5, env="NSE_DEFAULT_YEARS")
    NSE_FETCH_TIMEOUT: int = Field(default=30, env="NSE_FETCH_TIMEOUT")  # seconds
    
    # ML Parameters
    TRAIN_WINDOW_DAYS: int = Field(default=180, env="TRAIN_WINDOW_DAYS")
    FORECAST_HORIZON_DAYS: int = Field(default=30, env="FORECAST_HORIZON_DAYS")
    TEST_SPLIT_RATIO: float = Field(default=0.2, env="TEST_SPLIT_RATIO")
    VALIDATION_SPLIT_RATIO: float = Field(default=0.1, env="VALIDATION_SPLIT_RATIO")
    
    # Cache TTL (seconds)
    PREDICTION_CACHE_TTL: int = Field(default=3600, env="PREDICTION_CACHE_TTL")
    MODEL_EVAL_CACHE_TTL: int = Field(default=1800, env="MODEL_EVAL_CACHE_TTL")
    STOCK_DATA_CACHE_TTL: int = Field(default=86400, env="STOCK_DATA_CACHE_TTL")
    
    # Celery
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND")
    
    # Development
    ENABLE_TEST_ENDPOINTS: bool = Field(default=True, env="ENABLE_TEST_ENDPOINTS")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    @property
    def database_url(self) -> str:
        """Get database URL"""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @property
    def redis_url(self) -> str:
        """Get Redis URL"""
        if self.REDIS_URL:
            return self.REDIS_URL
        password = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else "@"
        return f"redis://{password}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    def parse_cors_origins(self) -> List[str]:
        """Parse CORS origins from string if needed"""
        if isinstance(self.CORS_ORIGINS, str):
            try:
                return json.loads(self.CORS_ORIGINS)
            except json.JSONDecodeError:
                return [self.CORS_ORIGINS]
        return self.CORS_ORIGINS


# Load settings from .env
settings = Settings()
