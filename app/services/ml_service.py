"""
ML Service for category prediction
"""
from typing import Optional
from pathlib import Path

from app.core.contracts import MLPredictionRequest, MLPredictionResponse
from engine.services.models.category_clf import CategoryModel


class MLService:
    """Service for ML operations"""
    
    def __init__(self, model_path: Optional[str] = None):
        self.classifier = CategoryModel()
    
    def predict_category(self, request: MLPredictionRequest) -> MLPredictionResponse:
        """
        Predict category for a transaction

        Args:
            request: Prediction request

        Returns:
            Prediction response
        """
        label, confidence, version = self.classifier.predict(
            text=request.description,
            amount=request.amount,
            date=request.prediction_date.isoformat()
        )
        return MLPredictionResponse(
            category=label,
            confidence=confidence,
            model_version=version
        )
    
    def load_model(self, model_path: str) -> bool:
        """
        Load a trained model
        
        Args:
            model_path: Path to the model file
            
        Returns:
            True if loaded successfully
        """
        return self.classifier.load_model(model_path)


# Global ML service instance
ml_service = MLService()
