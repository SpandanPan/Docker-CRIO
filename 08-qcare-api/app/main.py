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
    # TODO Milestone 2a: load the model and the threshold into state.
    #   The file paths are in os.environ["QCARE_MODEL"] and os.environ["QCARE_THRESHOLD"]
    # TODO Milestone 2b: if loading fails, do NOT crash. Keep the reason in state["error"].
    yield


app = FastAPI(title="QServe prediction service", lifespan=lifespan)


@app.get("/health")
def health():
    # TODO Milestone 3a: 200 when the model is loaded, 503 with the reason when it is not.
    return {"status": "TODO"}


@app.post("/predict", response_model=Prediction)
def predict(record: PatientRecord):
    # TODO Milestone 3b: if no model is loaded, answer 503 instead of crashing.

    # TODO Milestone 2c: score one patient and return a Prediction. Four steps:
    #   1. turn the record into a one-row table
    #   2. ask the model for the probability
    #   3. compare it with the threshold to get the label
    #   4. return a Prediction
    raise HTTPException(status_code=501, detail="TODO: finish Milestone 2")
