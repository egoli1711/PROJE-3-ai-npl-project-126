from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.model.sentiment import is_model_loaded, predict_sentiment

load_dotenv()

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


@app.get("/health")
def health_check() -> dict[str, str | bool]:
    return {"status": "ok", "model_loaded": is_model_loaded()}


@app.post("/predict")
def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        result = predict_sentiment(request.text)
    except (OSError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=f"Turkish sentiment model inference failed: {error}",
        ) from error

    return PredictionResponse(**result)
