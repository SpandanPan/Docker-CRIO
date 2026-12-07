import argparse
from pathlib import Path
import joblib
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="output/model.joblib")
    args = parser.parse_args()
    model_path = Path(args.model)
    if not model_path.exists():
        raise FileNotFoundError(f"{model_path} not found. Run training and mount output/ first.")
    model = joblib.load(model_path)
    sample = pd.DataFrame([{
        "age": 34, "income": 42000, "debt_ratio": 0.62, "late_payments": 5,
        "employment_type": "contract", "region": "east"
    }])
    prediction = int(model.predict(sample)[0])
    probability = float(model.predict_proba(sample)[0, 1])
    print(f"Predicted class: {prediction}")
    print(f"Positive-class probability: {probability:.4f}")


if __name__ == "__main__":
    main()
