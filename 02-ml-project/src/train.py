import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/customers.csv")
    parser.add_argument("--output", default="output")
    parser.add_argument("--test-size", type=float, default=0.25)
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def main():
    args = parse_args()
    data_path = Path(args.data)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/7] Reading CSV: {data_path}")
    df = pd.read_csv(data_path)
    target = "defaulted"
    if target not in df.columns:
        raise ValueError(f"Missing target column: {target}")
    print(f"Rows={len(df)}, columns={len(df.columns)}")
    print(df[target].value_counts().sort_index().to_string())

    print("[2/7] Separating features X and target y")
    X = df.drop(columns=[target])
    y = df[target].astype(int)

    print("[3/7] Detecting numeric and categorical features")
    numeric = X.select_dtypes(include=["number"]).columns.tolist()
    categorical = X.select_dtypes(exclude=["number"]).columns.tolist()
    print("Numeric:", numeric)
    print("Categorical:", categorical)

    print("[4/7] Defining preprocessing pipelines")
    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    prep = ColumnTransformer([
        ("numeric", numeric_pipe, numeric),
        ("categorical", categorical_pipe, categorical),
    ])
    model = Pipeline([
        ("preprocessing", prep),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])

    print("[5/7] Splitting train and test data")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=args.random_state, stratify=y
    )
    print(f"Train rows={len(X_train)}; test rows={len(X_test)}")

    print("[6/7] Fitting model and evaluating held-out test data")
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "test_size": args.test_size,
        "random_state": args.random_state,
        "estimator": "LogisticRegression",
        "target": target,
    }
    print("\nHeld-out test metrics:")
    for key in ["accuracy", "precision", "recall", "f1", "roc_auc"]:
        print(f"{key:10s}: {metrics[key]}")

    print("[7/7] Saving model and metrics")
    model_path = output_dir / "model.joblib"
    metrics_path = output_dir / "metrics.json"
    joblib.dump(model, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Model saved:   {model_path}")
    print(f"Metrics saved: {metrics_path}")
    print("Training completed successfully.")


if __name__ == "__main__":
    main()
