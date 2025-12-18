from pydantic import BaseModel
from typing import Optional

class TransactionInput(BaseModel):
    text: str
    amount: float
    date_iso: str
    currency: str = "BRL"
    lang_hint: Optional[str] = None

class CategoryPrediction(BaseModel):
    category: str
    confidence: float
    lang_detected: str
    model_version: str
from pydantic import BaseModel
from typing import Optional

class TransactionInput(BaseModel):
    text: str
    amount: float
    date_iso: str
    currency: str = "BRL"
    lang_hint: Optional[str] = None

class CategoryPrediction(BaseModel):
    category: str
    confidence: float
    lang_detected: str
    model_version: str

class FeedbackInput(BaseModel):
    text: str
    amount: float
    date_iso: str
    currency: str = "BRL"
    correct_category: str
