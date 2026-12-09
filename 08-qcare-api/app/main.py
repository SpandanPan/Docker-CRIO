"""The QServe prediction service."""
import json
import os
from contextlib import asynccontextmanager

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.schema import PatientRecord, Prediction

MODEL_VERSION = os.environ.get("MODEL_VERSION", "dev")  # "dev" on a laptop, "0.1.0" in the image

# Everything the service remembers between requests
state = {"model": None, "threshold": None, "error": None}


def read_threshold(path):
    with open(path) as f:
        return json.load(f)["threshold"]


@asynccontextmanager
async def lifespan(app):
    # Code before "yield" runs ONCE, when the service starts
    try:
        state["model"] = joblib.load(os.environ["QCARE_MODEL"])
        state["threshold"] = read_threshold(os.environ["QCARE_THRESHOLD"])
    except Exception as e:
        state["error"] = f"{type(e).__name__}: {e}"  # keep the reason, do not crash
    yield


app = FastAPI(title="QServe prediction service", lifespan=lifespan)


@app.get("/health")
def health():
    # TODO Milestone 3a: 200 when the model is loaded, 503 with the reason when it is not.
    return {"status": "TODO"}


@app.post("/predict", response_model=Prediction)
def predict(record: PatientRecord):
    # TODO Milestone 3b: if no model is loaded, answer 503 instead of crashing.

    row = pd.DataFrame([record.model_dump()])                        # 1. one-row table
    probability = float(state["model"].predict_proba(row)[0, 1])     # 2. ask the model
    label = int(probability >= state["threshold"])                   # 3. decide
    return Prediction(                                               # 4. answer
        label=label,
        probability=round(probability, 4),
        threshold_used=state["threshold"],
        model_version=MODEL_VERSION,
    )
