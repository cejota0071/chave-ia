"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from dotenv import load_dotenv
import os

from app.api.v1.endpoints import auth, budget, ml
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine

# Load environment variables
load_dotenv()

# Rate limiting
limiter = Limiter(key_func=get_remote_address)

# FastAPI app
app = FastAPI(
    title="Chaves I.A. API",
    version="1.0.0",
    description="API for Gasta Fácil with ML-powered categorization",
)

# Add rate limiting middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(budget.router, prefix="/api/v1/budget", tags=["budget"])
app.include_router(ml.router, prefix="/api/v1/ml", tags=["ml"])

@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    from app.db.base import Base
    from app.db.session import engine
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0", "timestamp": __import__("datetime").datetime.utcnow().isoformat()}


