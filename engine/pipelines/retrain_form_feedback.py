import os
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[2]  # .../chave-ia
DATA_PATH = BASE_DIR / "engine" / "data" / "transactions.csv"
FEEDBACK_PATH = BASE_DIR / "engine" / "data" / "feedback_category.csv"
MODEL_PATH = BASE_DIR / "engine" / "artifacts" / "models" / "category_clf.joblib"

def build_training_frame(df: pd.DataFrame) -> pd.DataFrame:
    d = pd.to_datetime(df["date_iso"])
    df = df.copy()
    df["abs_amount"] = df["amount"].abs()
    df["dow"] = d.dt.weekday
    df["dom"] = d.dt.day
    df["month"] = d.dt.month
    df["is_income"] = (df["amount"] > 0).astype(int)
    return df

def load_base_and_feedback() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Base principal não encontrada em {DATA_PATH}")

    base_df = pd.read_csv(DATA_PATH)

    if FEEDBACK_PATH.exists():
        fb_df = pd.read_csv(FEEDBACK_PATH)
        print(f"Carregando {len(fb_df)} linhas de feedback...")
        all_df = pd.concat([base_df, fb_df], ignore_index=True)
    else:
        print("Nenhum feedback encontrado, usando apenas base principal.")
        all_df = base_df

    return all_df

def retrain():
    print("Carregando base + feedback...")
    df = load_base_and_feedback()

    print(f"Total de linhas para treino: {len(df)}")
    df = build_training_frame(df)

    text_col = "text"
    num_cols = ["abs_amount", "dow", "dom", "month", "is_income"]

    X = df[[text_col] + num_cols]
    y = df["category"]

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

    print("Treinando modelo com feedback incorporado...")
    pipeline.fit(X, y)

    os.makedirs(MODEL_PATH.parent, exist_ok=True)
    import joblib
    joblib.dump(pipeline, MODEL_PATH)

    print(f"Modelo re-treinado salvo em {MODEL_PATH}")

if __name__ == "__main__":
    retrain()
