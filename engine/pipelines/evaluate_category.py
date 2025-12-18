import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from datetime import datetime

DATA_PATH = "engine/data/transactions.csv"

def build_training_frame(df: pd.DataFrame) -> pd.DataFrame:
    # Converte datas e cria colunas numéricas derivadas
    d = pd.to_datetime(df["date_iso"])
    df = df.copy()
    df["abs_amount"] = df["amount"].abs()
    df["dow"] = d.dt.weekday
    df["dom"] = d.dt.day
    df["month"] = d.dt.month
    df["is_income"] = (df["amount"] > 0).astype(int)
    return df

def evaluate():
    print("Carregando dataset para avaliação...")
    df = pd.read_csv(DATA_PATH)

    print(f"Total de linhas no dataset: {len(df)}")
    print("Distribuição por categoria:")
    print(df["category"].value_counts())
    print("-" * 50)

    df = build_training_frame(df)

    text_col = "text"
    num_cols = ["abs_amount", "dow", "dom", "month", "is_income"]

    X = df[[text_col] + num_cols]
    y = df["category"]

    print("Dividindo em treino e teste (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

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

    print("Treinando modelo no conjunto de treino...")
    pipeline.fit(X_train, y_train)

    print("Gerando predições no conjunto de teste...")
    y_pred = pipeline.predict(X_test)

    print("\n===== RELATÓRIO DE CLASSIFICAÇÃO =====")
    print(classification_report(y_test, y_pred, digits=3))

    print("\n===== MATRIZ DE CONFUSÃO (linhas = verdade, colunas = predito) =====")
    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    # imprime bonitinho
    header = "cat/   " + "  ".join(f"{l[:6]:>6}" for l in labels)
    print(header)
    for label, row in zip(labels, cm):
        row_str = "  ".join(f"{v:6d}" for v in row)
        print(f"{label[:6]:<6} {row_str}")

if __name__ == "__main__":
    evaluate()
