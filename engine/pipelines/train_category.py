import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler
import joblib

DATA_PATH = "engine/data/transactions.csv"
MODEL_PATH = "engine/artifacts/models/category_clf.joblib"

def build_training_frame(df: pd.DataFrame) -> pd.DataFrame:
    # Converte datas
    d = pd.to_datetime(df["date_iso"])
    df = df.copy()
    df["abs_amount"] = df["amount"].abs()
    df["dow"] = d.dt.weekday
    df["dom"] = d.dt.day
    df["month"] = d.dt.month
    df["is_income"] = (df["amount"] > 0).astype(int)
    return df

def train():
    print("Carregando dataset...")
    df = pd.read_csv(DATA_PATH)

    df = build_training_frame(df)

    text_col = "text"
    num_cols = ["abs_amount", "dow", "dom", "month", "is_income"]

    X = df[[text_col] + num_cols]
    y = df["category"]

    print("Montando pipeline híbrido (texto + numérico)...")

    preprocessor = ColumnTransformer(
        transformers=[
            ("text", TfidfVectorizer(), text_col),
            ("num", StandardScaler(), num_cols),
        ]
    )

    clf = LogisticRegression(max_iter=1000)

    pipeline = Pipeline([
        ("preprocess", preprocessor),
        ("clf", clf),
    ])

    print("Treinando modelo real...")
    pipeline.fit(X, y)

    print("Salvando modelo...")
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)

    print(f"Modelo salvo em {MODEL_PATH}")

if __name__ == "__main__":
    train()
