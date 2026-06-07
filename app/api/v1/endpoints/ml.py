"""
ML prediction endpoints
"""
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session


from app.core.contracts import MLPredictionRequest, MLPredictionResponse
from app.db.session import get_db
from app.services.ml_service import ml_service


router = APIRouter()

@router.post("/predict", response_model=MLPredictionResponse)
def predict_category(
    request: MLPredictionRequest,
    db: Session = Depends(get_db),
):
    """
    Predict category for a transaction
    """

    try:
        result = ml_service.predict_category(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.post("/feedback")
def submit_feedback(
    feedback_data: dict,  # Simplified for now
    db: Session = Depends(get_db)
):
    """
    Submit feedback for ML model improvement
    """
    # Mock implementation - replace with actual feedback handling
    return {"status": "ok", "message": "Feedback received"}
