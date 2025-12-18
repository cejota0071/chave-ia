import pandas as pd
from datetime import datetime

def build_features(text: str, amount: float, date: str):
    d = datetime.fromisoformat(date)
    return pd.DataFrame([{
        "text": text,
        "abs_amount": abs(amount),
        "dow": d.weekday(),
        "dom": d.day,
        "month": d.month,
        "is_income": 1 if amount > 0 else 0,
    }])
