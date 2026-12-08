"""Train the readmission model. Already done for you: qcare_model.pkl is in this folder."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).resolve().parent
CATEGORICAL = ["gender", "insurance", "department", "discharge_to"]
THRESHOLD = 0.3  # lower than 0.5: missing a patient who comes back is the costly mistake


def main():
    df = pd.read_csv(HERE / "data" / "qcare.csv")
    X, y = df.drop(columns="readmitted"), df["readmitted"]
    numeric = [c for c in X.columns if c not in CATEGORICAL]

    # Preprocessing and model are ONE object, so they are saved and loaded together.
    model = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), numeric),
            # handle_unknown="ignore": an unseen category becomes all zeros, silently.
            # This is why the API needs a contract.
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ])),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model.fit(X_tr, y_tr)
    p = model.predict_proba(X_te)[:, 1]
    print(f"ROC AUC {roc_auc_score(y_te, p):.3f} | recall at {THRESHOLD}: {recall_score(y_te, p >= THRESHOLD):.3f}")

    joblib.dump(model, HERE / "qcare_model.pkl")
    (HERE / "threshold.json").write_text(json.dumps({"threshold": THRESHOLD}) + "\n")


if __name__ == "__main__":
    main()
