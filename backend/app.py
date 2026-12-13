from functools import lru_cache

import torch
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from transformers import AutoModelForSequenceClassification, AutoTokenizer

load_dotenv()

MODEL_ID = "savasy/bert-base-turkish-sentiment-cased"

app = FastAPI(
    title="AI NLP Project API",
    description="Backend API for the AI NLP project.",
    version="0.1.0",
)


class PredictionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10_000)


class PredictionResponse(BaseModel):
    sentiment: str
    score: float
    model: str


@lru_cache(maxsize=1)
def load_sentiment_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID)
    model.eval()
    return tokenizer, model


@app.get("/health")
def health_check() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "model_loaded": load_sentiment_model.cache_info().currsize > 0,
    }


@app.post("/predict")
def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        tokenizer, model = load_sentiment_model()
    except (OSError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=f"Could not load the Turkish sentiment model: {error}",
        ) from error

    inputs = tokenizer(
        request.text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )
    with torch.inference_mode():
        probabilities = torch.softmax(model(**inputs).logits, dim=-1)[0]

    score, label_id = torch.max(probabilities, dim=-1)
    id2label = model.config.id2label
    label = id2label.get(
        label_id.item(),
        id2label.get(str(label_id.item()), str(label_id.item())),
    ).lower()
    sentiment = {"negative": "Olumsuz", "positive": "Olumlu"}.get(label, label)
    return PredictionResponse(
        sentiment=sentiment,
        score=score.item(),
        model=MODEL_ID,
    )
