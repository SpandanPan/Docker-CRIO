# ML project — file-by-file explanation

```text
02-ml-project/
├── data/customers.csv
├── src/generate_data.py
├── src/train.py
├── src/predict.py
├── requirements.txt
└── output/   # generated model.joblib and metrics.json
```

## customers.csv
A CSV is a comma-separated table. Each row is one synthetic example. Columns `age`, `income`, `debt_ratio`, `late_payments`, `employment_type`, `region` are input features. `defaulted` is the target label (0/1) the model learns to predict. This is synthetic teaching data, not real customer or patient data.

## generate_data.py
Creates a reproducible synthetic dataset with a fixed random seed. It is optional because the CSV is already included. Run locally (with requirements installed) from `02-ml-project/` using `python src/generate_data.py`.

## requirements.txt
Pins the Python libraries:
- pandas reads/manipulates CSV tables;
- numpy supports numerical operations;
- scikit-learn supplies split, preprocessing, model and metrics;
- joblib serializes the fitted pipeline.

It does not install Python itself or package OS libraries.

## train.py
1. Reads CSV.
2. Checks target column.
3. Separates `X` features from `y` target.
4. Detects numeric and categorical columns.
5. Builds numeric preprocessing (median imputation + standard scaling).
6. Builds categorical preprocessing (most-frequent imputation + one-hot encoding).
7. Splits into train/test with stratification and a fixed seed.
8. Fits preprocessing and logistic regression on training rows only.
9. Predicts test rows and calculates accuracy, precision, recall, F1 and ROC-AUC.
10. Saves the complete fitted pipeline to `model.joblib`.
11. Saves metric values and split metadata to `metrics.json`.

The preprocessing and classifier are one sklearn Pipeline. This means the same fitted imputer/scaler/encoder used during training are applied at prediction time. Fitting preprocessing before splitting would leak information from test data.

## predict.py
Loads `model.joblib` and predicts one example row. It shows how a separate program can reuse the trained artifact.

## output/
This folder is on the laptop and is bind-mounted to `/app/output` in the container. Training writes there, so artifacts survive container removal.
