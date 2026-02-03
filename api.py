from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import google.generativeai as genai
from dotenv import load_dotenv
import os

from inference import HierarchicalSeverityPredictor

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("WARNING: GEMINI_API_KEY not found in environment variables.")
else:
    genai.configure(api_key=api_key)

ARTIFACT_DIR = Path("artifacts")

app = FastAPI(title="DDI Severity Predictor", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_predictor: Optional[HierarchicalSeverityPredictor] = None


class PredictRequest(BaseModel):
    drug_id_1: str = Field(..., min_length=1, max_length=128)
    drug_id_2: str = Field(..., min_length=1, max_length=128)


class PredictResponse(BaseModel):
    predicted_severity: str
    confidence: float
    probabilities: Dict[str, float]
    explanation: Optional[str] = None


@app.on_event("startup")
def _load_models() -> None:
    global _predictor
    try:
        _predictor = HierarchicalSeverityPredictor.load(ARTIFACT_DIR)
    except FileNotFoundError as e:
        # Fail fast: service cannot function without artifacts
        raise RuntimeError(
            f"Missing model artifacts in '{ARTIFACT_DIR.resolve()}'. Train/export the model artifacts first."
        ) from e


@app.get("/health")
def health() -> Dict[str, str]:
    if _predictor is None:
        return {"status": "starting"}
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    if _predictor is None:
        raise HTTPException(status_code=503, detail="Model is not loaded yet")

    try:
        result = _predictor.predict(req.drug_id_1, req.drug_id_2)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Do not leak internals
        raise HTTPException(status_code=500, detail="Prediction failed") from e

    probs = result.get("probabilities", {})
    if not isinstance(probs, dict) or not probs:
        raise HTTPException(status_code=500, detail="Invalid model output")

    # Confidence: use model-provided confidence (stage-aware). Fallback to max prob if missing.
    confidence = float(result.get("confidence", max(probs.values())))
    
    predicted_severity = str(result.get("predicted_severity"))
    explanation = None
    try:
        model = genai.GenerativeModel("gemini-flash-latest")
        prompt = (
            f"Explain the potential side effects and interaction mechanism between drugs "
            f"{req.drug_id_1} and {req.drug_id_2}. "
            f"The predicted severity is {predicted_severity}. "
            f"Keep it concise (2-3 sentences max)."
        )
        response = model.generate_content(prompt)
        explanation = response.text
    except Exception as e:
        print(f"Warning: Failed to generate explanation: {e}")
        # Return the actual error to the user for debugging
        explanation = f"Explanation unavailable. Debug Error: {str(e)}"

    return PredictResponse(
        predicted_severity=predicted_severity,
        confidence=confidence,
        probabilities={k: float(v) for k, v in probs.items()},
        explanation=explanation
    )


@app.exception_handler(Exception)
def _unhandled_exception_handler(_, exc: Exception):
    # Last-resort safety net.
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
