"""Score a FILE of patients (batch). Session 5 turns this into an API that scores ONE patient."""
import json
import os

import joblib
import pandas as pd

model = joblib.load(os.environ.get("QCARE_MODEL", "qcare_model.pkl"))
with open(os.environ.get("QCARE_THRESHOLD", "threshold.json")) as f:
    threshold = json.load(f)["threshold"]

patients = pd.read_csv("data/patients.csv")
probabilities = model.predict_proba(patients)[:, 1]

print(f"Scored {len(patients)} patients (threshold {threshold})")
for i, p in enumerate(probabilities, start=1):
    print(f"patient {i:>2}  probability {p:.4f}  label {int(p >= threshold)}")
