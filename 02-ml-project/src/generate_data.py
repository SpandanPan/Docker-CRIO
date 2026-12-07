from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification


def main():
    project_dir = Path(__file__).resolve().parents[1]
    data_dir = project_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    X, y = make_classification(
        n_samples=1200, n_features=4, n_informative=3, n_redundant=0,
        weights=[0.72, 0.28], class_sep=0.9, random_state=42
    )
    rng = np.random.default_rng(42)
    df = pd.DataFrame(X, columns=["age_signal", "income_signal", "debt_signal", "payment_signal"])
    df["age"] = np.clip((df.pop("age_signal") * 12 + 40).round(), 18, 75).astype(int)
    df["income"] = np.clip((df.pop("income_signal") * 18000 + 65000).round(), 12000, 180000)
    df["debt_ratio"] = np.clip(df.pop("debt_signal") * 0.12 + 0.38, 0.02, 0.95).round(3)
    df["late_payments"] = np.clip((df.pop("payment_signal") * 1.8 + 2).round(), 0, 10).astype(int)
    df["employment_type"] = rng.choice(["salaried", "self_employed", "contract"], len(df), p=[0.65, 0.25, 0.10])
    df["region"] = rng.choice(["north", "south", "east", "west"], len(df))
    df["defaulted"] = y.astype(int)
    for col in ["income", "debt_ratio"]:
        df.loc[rng.choice(df.index, 18, replace=False), col] = np.nan
    output = data_dir / "customers.csv"
    df.to_csv(output, index=False)
    print(f"Created {len(df)} synthetic rows at {output}")


if __name__ == "__main__":
    main()
