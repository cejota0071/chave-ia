"""
Budget management endpoints
"""
from typing import List
from datetime import date
from sqlalchemy import func

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.contracts import BudgetCreate, BudgetUpdate, BudgetResponse, TransactionCreate, TransactionResponse
from app.db.session import get_db
from app.models.user import User
from app.models.budget import Budget, Transaction

from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()

def calculate_budget_response(budget: Budget, db: Session) -> BudgetResponse:
    """Calculate budget response with current spent and remaining"""
    current_spent = db.query(func.sum(Transaction.amount)).filter(Transaction.budget_id == budget.id).scalar() or 0.0
    remaining = budget.amount - current_spent
    percentage_used = (current_spent / budget.amount) * 100 if budget.amount > 0 else 0.0
    return BudgetResponse(
        id=budget.id,
        name=budget.name,
        amount=budget.amount,
        currency=budget.currency,
        start_date=budget.start_date,
        end_date=budget.end_date,
        user_id=budget.user_id,
        current_spent=current_spent,
        remaining=remaining,
        percentage_used=percentage_used
    )

@router.post("/", response_model=BudgetResponse)
def create_budget(
    budget: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new budget"""
    db_budget = Budget(
        name=budget.name,
        amount=budget.amount,
        currency=budget.currency,
        start_date=budget.start_date,
        end_date=budget.end_date,
        user_id=current_user.id
    )
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return calculate_budget_response(db_budget, db)

@router.get("/", response_model=List[BudgetResponse])
def read_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all budgets for current user"""
    budgets = db.query(Budget).filter(Budget.user_id == current_user.id).all()
    return [calculate_budget_response(budget, db) for budget in budgets]

@router.get("/{budget_id}", response_model=BudgetResponse)
def read_budget(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get budget by ID"""
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return calculate_budget_response(budget, db)

@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_update: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update budget"""
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    update_data = budget_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(budget, field, value)
    
    db.commit()
    db.refresh(budget)
    return calculate_budget_response(budget, db)

@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete budget"""
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    db.delete(budget)
    db.commit()
    return {"message": "Budget deleted successfully"}

@router.post("/{budget_id}/transactions", response_model=TransactionResponse)
def create_transaction(
    budget_id: int,
    transaction: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new transaction"""
    # Check if budget belongs to user
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    db_transaction = Transaction(
        amount=transaction.amount,
        description=transaction.description,
        date=transaction.transaction_date,
        category=transaction.category,
        budget_id=budget_id
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    
    return TransactionResponse(
        id=db_transaction.id,
        amount=db_transaction.amount,
        description=db_transaction.description,
        transaction_date=db_transaction.date,
        category=db_transaction.category,
        budget_id=db_transaction.budget_id,
        predicted_category=db_transaction.predicted_category,
        confidence=db_transaction.confidence,
        created_at=db_transaction.created_at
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
