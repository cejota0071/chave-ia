"""
Application configuration
"""
import os
from typing import List

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings"""
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS_STR: str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
    ALLOWED_ORIGINS: List[str] = [origin.strip() for origin in ALLOWED_ORIGINS_STR.split(",")]
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./chave_ia.db")
    
    # ML Model
    MODEL_PATH: str = os.getenv("MODEL_PATH", "engine/artifacts/models/category_clf.joblib")

# Global settings instance
settings = Settings()
