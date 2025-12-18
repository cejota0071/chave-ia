from pathlib import Path
from datetime import datetime
import csv
import os

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from engine.core.contracts import (
    TransactionInput,
    CategoryPrediction,
    FeedbackInput,
)
from engine.core.nlp.lang_detect import detect_language
from engine.core.nlp.normalize import normalize_text
from engine.services.models.category_clf import category_model
from fastapi.middleware.cors import CORSMiddleware


# ================== METADADOS DA API (Swagger bonito) ==================

app = FastAPI(
    title="Chaves I.A. Engine",
    version="0.2.0",
    description="""
Motor cognitivo financeiro para classificação de transações.

Funcionalidades principais:

- Classificação automática de transações por categoria (estilo fintech)
- Pipeline híbrido (texto + valor + data)
- Coleta de feedback para re-treino supervisionado
- Logs de predições para auditoria/monitoramento

⚠️ **Segurança**  
O acesso aos endpoints de Machine Learning é protegido por API Key no header:

`X-API-Key: SUA_CHAVE_AQUI`

O endpoint `/health` permanece público para monitoramento.
""",
    contact={
        "name": "Chaves I.A.",
        "url": "https://example.com",  # depois você põe seu domínio
        "email": "contato@chaves-ia.local",
    },
    license_info={
        "name": "Uso interno / estudo",
    },
    openapi_tags=[
        {
            "name": "health",
            "description": "Status do motor.",
        },
        {
            "name": "ml",
            "description": "Endpoints de Machine Learning (classificação + feedback).",
        },
    ],
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # em produção você restringe
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================== SEGURANÇA: API KEY ==================

API_KEY = os.getenv("API_KEY", "dev-key-trocar-isto")  # TROCA ISSO DEPOIS
API_KEY_NAME = "X-API-Key"

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


async def get_api_key(x_api_key: str = Depends(api_key_header)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida ou ausente.",
        )
    return x_api_key


# ================== CAMINHOS E LOGS ==================

BASE_DIR = Path(__file__).resolve().parents[1]  # .../engine
DATA_DIR = BASE_DIR / "data"
PRED_LOG_PATH = DATA_DIR / "prediction_log.csv"
FEEDBACK_PATH = DATA_DIR / "feedback_category.csv"

DATA_DIR.mkdir(exist_ok=True)


def log_prediction(tx: TransactionInput, resp: CategoryPrediction):
    new_file = not PRED_LOG_PATH.exists()
    with PRED_LOG_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(
                [
                    "timestamp",
                    "text",
                    "amount",
                    "date_iso",
                    "currency",
                    "pred_category",
                    "confidence",
                    "lang_detected",
                    "model_version",
                ]
            )
        writer.writerow(
            [
                datetime.utcnow().isoformat(),
                tx.text,
                tx.amount,
                tx.date_iso,
                tx.currency,
                resp.category,
                resp.confidence,
                resp.lang_detected,
                resp.model_version,
            ]
        )


# ================== ROTAS ==================

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.post(
    "/ml/predict_category",
    response_model=CategoryPrediction,
    tags=["ml"],
    summary="Predizer categoria de transação",
)
def predict_category(
    tx: TransactionInput,
    api_key: str = Depends(get_api_key),
):
    """
    Recebe uma transação (texto + valor + data) e retorna:

    - `category`: categoria prevista (ex: Alimentacao, Transporte, etc.)
    - `confidence`: confiança do modelo (0–1)
    - `lang_detected`: idioma detectado (por enquanto fixo `pt`)
    - `model_version`: versão do modelo em uso
    """
    lang = detect_language(tx.text, tx.lang_hint)
    text_norm = normalize_text(tx.text, lang)
    label, prob, version = category_model.predict(
        text=text_norm,
        amount=tx.amount,
        date=tx.date_iso,
    )
    resp = CategoryPrediction(
        category=label,
        confidence=prob,
        lang_detected=lang,
        model_version=version,
    )
    log_prediction(tx, resp)
    return resp


@app.post(
    "/ml/feedback_category",
    tags=["ml"],
    summary="Registrar feedback de categoria corrigida",
)
def feedback_category(
    fb: FeedbackInput,
    api_key: str = Depends(get_api_key),
):
    """
    Endpoint para registrar correções manuais feitas pelo usuário.

    Use quando:
    - o modelo previu uma categoria,
    - o usuário escolheu outra correta.

    Esses dados alimentam o re-treino supervisionado.
    """
    new_file = not FEEDBACK_PATH.exists()
    with FEEDBACK_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["text", "amount", "date_iso", "category"])
        writer.writerow([fb.text, fb.amount, fb.date_iso, fb.correct_category])

    return {"status": "ok", "message": "Feedback registrado com sucesso."}
