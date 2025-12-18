"""
Contratos Pydantic para validação de dados
Compatível com Pydantic v2
"""
from datetime import date, datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field, field_validator


# -------------------------
# USUÁRIO
# -------------------------

class UserBase(BaseModel):
    email: str = Field(..., description="Email do usuário")
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Senha com mínimo 8 caracteres")


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


# -------------------------
# AUTH
# -------------------------

class Token(BaseModel):
    access_token: str
    token_type: str = Field(default="bearer")
    expires_in: int


class TokenData(BaseModel):
    user_id: Optional[int] = None
    email: Optional[str] = None


# -------------------------
# ORÇAMENTO
# -------------------------

class BudgetBase(BaseModel):
    name: str = Field(..., max_length=100)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="BRL")
    start_date: date
    end_date: date


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0)
    is_active: Optional[bool] = None


class BudgetResponse(BudgetBase):
    id: int
    user_id: int
    current_spent: float
    remaining: float
    percentage_used: float

    model_config = {
        "from_attributes": True
    }


# -------------------------
# TRANSAÇÕES
# -------------------------

class TransactionBase(BaseModel):
    amount: float = Field(..., gt=0)
    description: str = Field(..., max_length=200)
    transaction_date: date = Field(default_factory=lambda: date.today())
    category: Optional[str] = None


class TransactionCreate(TransactionBase):
    pass


class TransactionResponse(TransactionBase):
    id: int
    budget_id: int
    predicted_category: Optional[str] = None
    confidence: Optional[float] = None
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


# -------------------------
# ML
# -------------------------

class MLPredictionRequest(BaseModel):
    description: str
    amount: float
    prediction_date: date = Field(default_factory=lambda: date.today())

    @field_validator("description")
    @classmethod
    def description_not_empty(cls, v: str):
        if not v or not v.strip():
            raise ValueError("Descrição não pode ser vazia")
        return v.strip()


class MLPredictionResponse(BaseModel):
    category: str
    confidence: float
    model_version: str
    suggested_categories: List[str] = Field(default_factory=list)


# -------------------------
# HEALTH
# -------------------------

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
    checks: Dict = Field(default_factory=dict)
