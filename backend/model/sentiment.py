from functools import lru_cache

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL_ID = "savasy/bert-base-turkish-sentiment-cased"


@lru_cache(maxsize=1)
def load_sentiment_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID)
    model.eval()
    return tokenizer, model


def is_model_loaded() -> bool:
    return load_sentiment_model.cache_info().currsize > 0


def predict_sentiment(text: str) -> dict[str, str | float]:
    tokenizer, model = load_sentiment_model()
    inputs = tokenizer(
        text,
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
    return {
        "sentiment": sentiment,
        "score": float(score.item()),
        "model": MODEL_ID,
    }
