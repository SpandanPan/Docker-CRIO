"""Print what the training data looks like, so the contract comes from the data."""
from pathlib import Path

import pandas as pd

df = pd.read_csv(Path(__file__).resolve().parents[2] / "07-qcare-model" / "data" / "qcare.csv")
df = df.drop(columns="readmitted")

print("NUMERIC FIELDS         type    min     max   (set your limits a little wider)")
for c in df.select_dtypes("number"):
    kind = "int" if df[c].dtype.kind == "i" else "float"
    print(f"  {c:<20} {kind:<6} {df[c].min():>5}   {df[c].max():>5}")

print("\nCATEGORICAL FIELDS     allowed values (copy the spelling exactly)")
for c in df.select_dtypes(exclude="number"):
    print(f"  {c:<20} {sorted(df[c].unique())}")
