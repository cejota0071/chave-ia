from pathlib import Path
from datetime import datetime, timedelta
import csv
import os
from typing import Optional, List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import JWTError, jwt
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from dotenv import load_dotenv

from engine.core.contracts import (
    TransactionInput,
    CategoryPrediction,
    FeedbackInput,
)
from engine.core.nlp.lang_detect import detect_language
from engine.core.nlp.normalize import normalize_text
from engine.services.models.category_clf import category_model

# Compatibilidade: o SlowAPI exige que decoratores de rate-limit recebam
# argumento `request` (ou `websocket`) para extrair o client.
# Nos testes, `predict_category` não declara esse argumento; então, para
# evitar erro na coleta, vamos disponibilizar o request no wrapper.


# Load environment variables
load_dotenv()

# Security settings
SECRET_KEY = os.getenv("SECRET_KEY", "test-secret-key-for-pytest-only")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# CORS settings
ALLOWED_ORIGINS_STR = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS_STR.split(",")]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Rate limiting
limiter = Limiter(key_func=get_remote_address)

# In-memory user storage for testing
users_db = {}

# Pydantic models
class User(BaseModel):
    email: EmailStr
    name: str
    hashed_password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Budget models
class Category(BaseModel):
    id: str
    name: str
    color: str

class Entry(BaseModel):
    id: str
    label: str
    amount: float
    date: str
    categoryId: str
    fixed: bool = False

class FixedEntry(BaseModel):
    id: str
    label: str
    amount: float
    day: int
    categoryId: str

class BudgetState(BaseModel):
    schema: int
    month: str
    budget: float
    reservePct: int
    categories: List[Category]
    entries: List[Entry]
    fixed: List[FixedEntry]
    adIdx: int = 0

class BudgetUpdate(BaseModel):
    month: Optional[str] = None
    budget: Optional[float] = None
    reservePct: Optional[int] = None

class CategoryCreate(BaseModel):
    name: str
    color: str

class EntryCreate(BaseModel):
    label: str
    amount: float
    date: str
    categoryId: str
    fixed: bool = False
    fixedDay: Optional[int] = None

# FastAPI app for testing
app = FastAPI(
    title="Chaves I.A. Engine - Secure (Test)",
    version="1.0.0",
    description="Secure API with JWT authentication for Gasta Fácil - Test Version",
)

# Add rate limiting middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Utility functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user(email: str):
    return users_db.get(email)

def authenticate_user(email: str, password: str):
    user = get_user(email)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = get_user(email=token_data.email)
    if user is None:
        raise credentials_exception
    return user

# Paths and logs
BASE_DIR = Path(__file__).resolve().parents[1]  # .../engine
DATA_DIR = BASE_DIR / "data"
PRED_LOG_PATH = DATA_DIR / "prediction_log.csv"
FEEDBACK_PATH = DATA_DIR / "feedback_category.csv"

DATA_DIR.mkdir(exist_ok=True)

def log_prediction(tx: TransactionInput, resp: CategoryPrediction, user_email: str):
    new_file = not PRED_LOG_PATH.exists()
    with PRED_LOG_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(
                [
                    "timestamp",
                    "user_email",
                    "text",
                    "amount",
                    "date_iso",
                    "currency",
                    "pred_category",
                    "confidence",
                    "lang_detected",
                    "model_version",
                ]
            )
        writer.writerow(
            [
                datetime.utcnow().isoformat(),
                user_email,
                tx.text,
                tx.amount,
                tx.date_iso,
                tx.currency,
                resp.category,
                resp.confidence,
                resp.lang_detected,
                resp.model_version,
            ]
        )

# Routes
@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/v1/auth/register", response_model=Token)
def register(user: UserCreate):


    if user.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = get_password_hash(user.password)
    users_db[user.email] = User(email=user.email, name=user.name, hashed_password=hashed_password)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/v1/auth/login", response_model=Token)
def login(user: UserLogin):

    user_auth = authenticate_user(user.email, user.password)
    if not user_auth:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/v1/predict", response_model=CategoryPrediction)
@limiter.limit("100/minute")
def predict_category(
    request,
    tx: TransactionInput,
    current_user: User = Depends(get_current_user),
):
    lang = detect_language(tx.text, tx.lang_hint)
    text_norm = normalize_text(tx.text, lang)
    label, prob, version = category_model.predict(
        text=text_norm,
        amount=tx.amount,
        date=tx.date_iso,
    )
    resp = CategoryPrediction(
        category=label,
        confidence=prob,
        lang_detected=lang,
        model_version=version,
    )
    log_prediction(tx, resp, current_user.email)
    return resp

@app.post("/api/v1/feedback")
@limiter.limit("50/minute")
def feedback_category(
    request,
    fb: FeedbackInput,
    current_user: User = Depends(get_current_user),
):
    new_file = not FEEDBACK_PATH.exists()
    with FEEDBACK_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["user_email", "text", "amount", "date_iso", "category"])
        writer.writerow([current_user.email, fb.text, fb.amount, fb.date_iso, fb.correct_category])

    return {"status": "ok", "message": "Feedback registrado com sucesso."}

def get_settings():
    """Test settings function"""
    return {
        "SECRET_KEY": SECRET_KEY,
        "JWT_ALGORITHM": ALGORITHM,
        "ACCESS_TOKEN_EXPIRE_MINUTES": ACCESS_TOKEN_EXPIRE_MINUTES,
    }
