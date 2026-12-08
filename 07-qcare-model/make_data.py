"""Create SYNTHETIC hospital data. No real patients. You do not need to run this in class."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def main():
    rng = np.random.default_rng(204)
    n = 4000
    df = pd.DataFrame({
        # 10 numeric columns
        "age": np.clip(rng.normal(60, 16, n).round(), 22, 93).astype(int),
        "los_days": np.clip(rng.gamma(2.0, 3.0, n) + 1, 1.0, 39.5).round(1),
        "charlson_idx": np.clip(rng.poisson(2, n), 0, 8).astype(int),
        "prior_admissions": np.clip(rng.poisson(1.2, n), 0, 9).astype(int),
        "emergency_visits": np.clip(rng.poisson(0.8, n), 0, 7).astype(int),
        "num_medications": np.clip(rng.poisson(9, n), 1, 28).astype(int),
        "num_procedures": np.clip(rng.poisson(1.5, n), 0, 8).astype(int),
        "num_lab_tests": np.clip(rng.normal(42, 14, n).round(), 2, 95).astype(int),
        "systolic_bp": np.clip(rng.normal(130, 18, n).round(), 85, 195).astype(int),
        "hba1c": np.clip(rng.normal(6.3, 1.2, n), 4.2, 12.5).round(1),
        # 4 categorical columns
        "gender": rng.choice(["F", "M"], n),
        "insurance": rng.choice(["Medicaid", "Medicare", "Private", "Self-pay"], n, p=[.2, .4, .3, .1]),
        "department": rng.choice(["Cardiology", "General", "Orthopedics", "Surgery"], n),
        "discharge_to": rng.choice(["Home", "Home-care", "Nursing-facility"], n, p=[.65, .2, .15]),
    })
    z = (
        -3.4 + 0.018 * (df.age - 60) + 0.06 * df.los_days + 0.28 * df.charlson_idx
        + 0.42 * df.prior_admissions + 0.30 * df.emergency_visits + 0.04 * df.num_medications
        + 0.10 * (df.hba1c - 6) + 0.35 * (df.insurance == "Medicare")
        + 0.45 * (df.discharge_to == "Nursing-facility") + 0.2 * (df.department == "Cardiology")
    )
    df["readmitted"] = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)

    (HERE / "data").mkdir(exist_ok=True)
    df.to_csv(HERE / "data" / "qcare.csv", index=False)
    print(f"Wrote {len(df)} synthetic patients, {df.readmitted.mean():.1%} readmitted")


if __name__ == "__main__":
    main()
