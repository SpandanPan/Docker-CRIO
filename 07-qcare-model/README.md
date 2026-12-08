# QCare model image

Predicts whether a patient will be readmitted to hospital. The data is **synthetic**: no real patients.

| File | What it is |
|---|---|
| `qcare_model.pkl` | The trained model, with its preprocessing inside |
| `threshold.json` | Probability at or above this (0.3) means "likely to be readmitted" |
| `score.py` | Scores a file of 20 patients |
| `Dockerfile` | Packages all of the above into `qcare-model:0.1.0` |
| `make_data.py`, `train.py` | How the data and model were made. No need to run them |

```bash
docker build -t qcare-model:0.1.0 .
docker run --rm qcare-model:0.1.0
```

Patient 1 should score **0.6849**. Next: [`08-qcare-api`](../08-qcare-api/README.md).
