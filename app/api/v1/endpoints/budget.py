"""
Budget management endpoints
"""
from typing import List
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.contracts import BudgetCreate, BudgetUpdate, BudgetResponse, TransactionCreate, TransactionResponse
from app.db.session import get_db
from app.models.user import User

from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=BudgetResponse)
def create_budget(
    budget: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new budget"""
    # Mock implementation - replace with actual DB operations
    return BudgetResponse(
        id=1,
        name=budget.name,
        amount=budget.amount,
        currency=budget.currency,
        start_date=budget.start_date,
        end_date=budget.end_date,
        user_id=1,  # Mock user ID
        current_spent=0.0,
        remaining=budget.amount,
        percentage_used=0.0
    )

@router.get("/", response_model=List[BudgetResponse])
def read_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all budgets for current user"""
    # Mock implementation
    return []

@router.get("/{budget_id}", response_model=BudgetResponse)
def read_budget(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get budget by ID"""
    # Mock implementation
    raise HTTPException(status_code=404, detail="Budget not found")

@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_update: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update budget"""
    # Mock implementation
    raise HTTPException(status_code=404, detail="Budget not found")

@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete budget"""
    # Mock implementation
    raise HTTPException(status_code=404, detail="Budget not found")

@router.post("/{budget_id}/transactions", response_model=TransactionResponse)
def create_transaction(
    budget_id: int,
    transaction: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new transaction"""
    # Mock implementation
    return TransactionResponse(
        id=1,
        amount=transaction.amount,
        description=transaction.description,
        date=transaction.date,
        category=transaction.category,
        budget_id=budget_id,
        predicted_category=None,
        confidence=None,
        created_at=date.today()
    )

@router.get("/{budget_id}/transactions", response_model=List[TransactionResponse])
def read_transactions(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all transactions for a budget"""
    # Mock implementation
    return []
