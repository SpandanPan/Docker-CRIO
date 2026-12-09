"""Look at the data BEFORE training.   Run:  python explore_data.py"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
df = pd.read_csv(HERE / "data" / "qcare.csv")
features = df.drop(columns="readmitted")

print(f"{len(df)} patients, {df.shape[1]} columns = 14 features (inputs) + 1 target (answer)\n")

print("TARGET  readmitted: 1 = came back to hospital within 30 days, 0 = did not")
print(f"        {df['readmitted'].mean():.1%} of patients came back\n")

print("THE FIRST 3 PATIENTS (one column per patient)")
print(df.head(3).T.to_string(), "\n")

print("NUMBER columns:", ", ".join(features.select_dtypes("number").columns))
print("TEXT columns:  ", ", ".join(features.select_dtypes(exclude="number").columns), "\n")

print("PATIENT 1 WITHOUT THE ANSWER, written as JSON. This is what the API will receive:")
print(json.dumps(json.loads(features.iloc[[0]].to_json(orient="records"))[0], indent=2))
