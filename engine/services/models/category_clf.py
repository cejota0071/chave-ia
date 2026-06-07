import os
from datetime import datetime

import joblib
import pandas as pd

MODEL_PATH = "engine/artifacts/models/category_clf.joblib"

class CategoryModel:
    def __init__(self):
        self.pipeline = None
        self.version = "clf_hibrido_v1"
        self.load_model()
    
    def load_model(self):
        """Load the ML model with error handling"""
        try:
            if not os.path.exists(MODEL_PATH):
                print(f"Warning: Model file not found at {MODEL_PATH}. Model will not be available.")
                return False
            print(f"Loading ML hybrid model from {MODEL_PATH} ...")
            self.pipeline = joblib.load(MODEL_PATH)
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            self.pipeline = None
            return False

    def _build_input_frame(self, text: str, amount: float, date: str) -> pd.DataFrame:
        d = datetime.fromisoformat(date)
        return pd.DataFrame([{
            "text": text,
            "amount": amount,
            "abs_amount": abs(amount),
            "dow": d.weekday(),
            "dom": d.day,
            "month": d.month,
            "is_income": 1 if amount > 0 else 0,
        }])

    def predict(self, text: str, amount: float, date: str):
        X = self._build_input_frame(text, amount, date)
        proba_vec = self.pipeline.predict_proba(X)[0]
        idx = proba_vec.argmax()
        label = self.pipeline.classes_[idx]
        confidence = float(proba_vec[idx])
        return label, confidence, self.version

# NOTE: Instância global com lazy-load + fallback.
# Os testes importam `category_model` e chamam `.predict(...)` imediatamente.
# Então o objeto precisa existir mesmo se sklearn/numpy/joblib não estiverem disponíveis.

class FallbackCategoryModel:
    def __init__(self):
        self.version = "fallback_v1"

    def predict(self, text: str, amount: float, date: str):
        text_lower = (text or "").lower()
        if any(word in text_lower for word in ["mercado", "supermercado", "feira", "compras"]):
            label = "Mercado"
        elif any(word in text_lower for word in ["uber", "taxi", "ônibus", "metrô", "transporte"]):
            label = "Transporte"
        elif any(word in text_lower for word in ["restaurante", "lanche", "comida", "almoço", "jantar"]):
            label = "Alimentação"
        elif any(word in text_lower for word in ["cinema", "teatro", "show", "festa", "viagem"]):
            label = "Lazer"
        elif any(word in text_lower for word in ["médico", "dentista", "farmácia", "hospital"]):
            label = "Saúde"
        elif any(word in text_lower for word in ["escola", "curso", "livro", "material"]):
            label = "Educação"
        elif any(word in text_lower for word in ["aluguel", "conta", "luz", "água", "internet"]):
            label = "Casa"
        else:
            label = "Outros"

        confidence = 0.5
        version = self.version
        return label, confidence, version


def _get_category_model():
    # Tenta carregar o modelo de verdade; se falhar, retorna fallback.
    try:
        model = CategoryModel()
        if getattr(model, "pipeline", None) is None:
            return FallbackCategoryModel()
        return model
    except Exception:
        return FallbackCategoryModel()


category_model = _get_category_model()

