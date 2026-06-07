"""
ML Service for category prediction

Conector (Opção A): se `settings.USE_ENGINE_HTTP=true`, chama o Engine via HTTP.
Fallback: predição local (keyword) caso Engine falhe.
"""

from typing import Optional, List

import httpx

from app.core.config import settings
from app.core.contracts import MLPredictionRequest, MLPredictionResponse
from engine.services.models.category_clf import CategoryModel


class MLService:
    """Service for ML operations"""

    def __init__(self, model_path: Optional[str] = None):
        # Para manter compatibilidade e fallback, mantém o modelo local inicializado.
        self.classifier = CategoryModel()
        self.model_loaded = self.classifier.pipeline is not None
        self.fallback_categories = [
            "Mercado",
            "Transporte",
            "Alimentação",
            "Lazer",
            "Saúde",
            "Educação",
            "Casa",
            "Outros",
        ]

    def predict_category(self, request: MLPredictionRequest) -> MLPredictionResponse:
        """Prediz categoria via Engine (se habilitado) ou fallback local."""
        if settings.USE_ENGINE_HTTP:
            engine_resp = self._predict_via_engine(request)
            if engine_resp is not None:
                return engine_resp

        # Fallback local (se engine estiver desligado ou falhar)
        return self._predict_local(request)

    def _predict_via_engine(self, request: MLPredictionRequest) -> Optional[MLPredictionResponse]:
        """Chama Engine HTTP: POST /api/v1/predict"""
        # ENGINE mode:
        # - engine/app/main.py (API key)   -> POST /ml/predict_category
        # - engine/app/main_secure.py (JWT)-> POST /api/v1/predict
        # We choose the API-key route when ENGINE_API_KEY is configured; otherwise we assume JWT-secure engine.
        if settings.ENGINE_API_KEY:
            url = settings.ENGINE_BASE_URL.rstrip("/") + "/ml/predict_category"
        else:
            url = settings.ENGINE_BASE_URL.rstrip("/") + "/api/v1/predict"


        headers = {}
        # engine secure no repo atual usa JWT bearer, porém também existe outro main com API Key.
        # Aqui aceitamos API_KEY apenas como X-API-Key caso o engine esteja configurado assim.
        if settings.ENGINE_API_KEY:
            headers["X-API-Key"] = settings.ENGINE_API_KEY

        payload = {
            "text": request.description,
            "amount": request.amount,
            "date_iso": request.prediction_date.isoformat(),
            "currency": "BRL",
            "lang_hint": "pt",
        }

        try:
            with httpx.Client(timeout=10) as client:
                resp = client.post(url, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()

            # O engine devolve CategoryPrediction (category/confidence/lang_detected/model_version)
            category = data.get("category")
            confidence = data.get("confidence")
            model_version = data.get("model_version") or data.get("model") or "engine"

            if not category or confidence is None:
                return None

            return MLPredictionResponse(
                category=category,
                confidence=float(confidence),
                model_version=str(model_version),
                suggested_categories=self.fallback_categories[:3],
            )
        except Exception as e:
            print(f"Engine prediction failed (fallback to local): {e}")
            return None

    def _predict_local(self, request: MLPredictionRequest) -> MLPredictionResponse:
        """Predição local (model local se disponível; senão keywords)."""
        try:
            if not self.model_loaded:
                return self._fallback_predict(request)

            label, confidence, version = self.classifier.predict(
                text=request.description,
                amount=request.amount,
                date=request.prediction_date.isoformat(),
            )
            return MLPredictionResponse(
                category=label,
                confidence=confidence,
                model_version=version,
                suggested_categories=self.fallback_categories[:3],
            )
        except Exception as e:
            print(f"Local ML prediction failed (fallback to keywords): {e}")
            return self._fallback_predict(request)

    def _fallback_predict(self, request: MLPredictionRequest) -> MLPredictionResponse:
        """Simple fallback prediction based on keywords"""
        text_lower = request.description.lower()

        if any(word in text_lower for word in ["mercado", "supermercado", "feira", "compras"]):
            category = "Mercado"
        elif any(word in text_lower for word in ["uber", "taxi", "ônibus", "metrô", "transporte"]):
            category = "Transporte"
        elif any(word in text_lower for word in ["restaurante", "lanche", "comida", "almoço", "jantar"]):
            category = "Alimentação"
        elif any(word in text_lower for word in ["cinema", "teatro", "show", "festa", "viagem"]):
            category = "Lazer"
        elif any(word in text_lower for word in ["médico", "dentista", "farmácia", "hospital"]):
            category = "Saúde"
        elif any(word in text_lower for word in ["escola", "curso", "livro", "material"]):
            category = "Educação"
        elif any(word in text_lower for word in ["aluguel", "conta", "luz", "água", "internet"]):
            category = "Casa"
        else:
            category = "Outros"

        return MLPredictionResponse(
            category=category,
            confidence=0.5,
            model_version="fallback_v1",
            suggested_categories=self.fallback_categories,
        )

    def load_model(self, model_path: str) -> bool:
        """Load a trained model"""
        success = self.classifier.load_model(model_path)
        self.model_loaded = success
        return success


# Global ML service instance
ml_service = MLService()

