import os
from datetime import datetime

import joblib
import pandas as pd

MODEL_PATH = "engine/artifacts/models/category_clf.joblib"

class CategoryModel:
    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Modelo não encontrado em {MODEL_PATH}. Rode o treino primeiro.")
        print(f"Carregando modelo de ML híbrido de {MODEL_PATH} ...")
        self.pipeline = joblib.load(MODEL_PATH)
        self.version = "clf_hibrido_v1"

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

category_model = CategoryModel()
