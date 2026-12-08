"""Milestone 1 checker: what happens WITHOUT a contract, and WITH yours."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.schema import PatientRecord  # noqa: E402

model = joblib.load(ROOT.parent / "07-qcare-model" / "qcare_model.pkl")
good = json.loads((ROOT / "data" / "patient.json").read_text())
bad = json.loads((ROOT / "data" / "patient_bad.json").read_text())

print("WITHOUT a contract, the model answers anything:")
for name, rec in (("real patient", good), ("three typos ", bad)):
    print(f"  {name}  probability {model.predict_proba(pd.DataFrame([rec]))[0, 1]:.4f}")

print("\nWITH your contract:")
missing = [f for f in good if f not in PatientRecord.model_fields]
if missing:
    print(f"  Not finished: {14 - len(missing)} of 14 fields written. Still to add: {', '.join(missing)}")
    sys.exit(1)

ok = True
for name, rec, should_pass in (("patient.json", good, True), ("patient_bad.json", bad, False)):
    try:
        PatientRecord(**rec)
        print(f"  {name}: accepted")
        ok &= should_pass
    except ValidationError as e:
        print(f"  {name}: REJECTED, {e.error_count()} error(s)")
        for err in e.errors():
            print(f"     {err['loc'][0]}: {err['msg']} (got {err['input']!r})")
        ok &= not should_pass
print("\nMilestone 1 DONE" if ok else "\nNot yet: patient.json must be accepted and patient_bad.json rejected")
sys.exit(0 if ok else 1)
