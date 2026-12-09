# QCare model: data -> training -> image

Predicts whether a patient will be readmitted to hospital. The data is **synthetic**: no real patients.

| File | What it is |
|---|---|
| `data/qcare.csv` | 4,000 patients: 14 features + `readmitted` (the answer) |
| `explore_data.py` | Look at the data, and see one patient as JSON |
| `train.py` | Trains preprocessing + model as one object, saves `qcare_model.pkl` and `threshold.json` |
| `score.py` | Scores a file of 20 patients |
| `Dockerfile` | Trains the model **inside** the image: `qcare-model:0.1.0` |
| `qcare_model.pkl` | A copy trained the same way, for running the API on your laptop (Session 5) |
| `make_data.py` | How the synthetic data was made. No need to run it |

Run from this folder, with the Python environment from `08-qcare-api` active.

## 1. Look at the data

```bash
python explore_data.py
```

One row = one patient. The API will receive exactly the 14 feature columns, as JSON.

## 2. Train inside a Docker image

```bash
# --progress=plain shows the training output during the build
docker build --progress=plain -t qcare-model:0.1.0 .
```

Look for `ROC AUC 0.709 | recall at 0.3: 0.619` in the build output.

```bash
# Run it: scores 20 patients, then stops. Patient 1 = 0.6849
docker run --rm qcare-model:0.1.0

# The trained files are inside the image
docker run --rm qcare-model:0.1.0 ls /srv
```

## 3. Push it to Docker Hub

```bash
docker login
docker tag qcare-model:0.1.0 YOUR_USERNAME/qcare-model:0.1.0
docker push YOUR_USERNAME/qcare-model:0.1.0
```

The data is synthetic, so a public image is fine. **Never** put real patient data in a public image.

Next: [`08-qcare-api`](../08-qcare-api/README.md), which builds the API on top of this image.
