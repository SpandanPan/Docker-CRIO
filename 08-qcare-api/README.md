# Session 5: from data to a deployed API

By the end you have a service that anyone can call with one patient, and get a prediction back.

```text
07-qcare-model            08-qcare-api               Docker Hub        Cloud
qcare-model:0.1.0  --->   qcare-api:0.1.0   --->     push     --->     deploy
(data + training)         (model + FastAPI)
```

> This is the class demo, on synthetic data. Crio's official byte uses its own model, so its
> numbers (0.6151, 0.8130) and some field names differ from ours (0.6849, 0.9874). The steps are the same.

**You need:** Docker running, Git, and Python 3.11, 3.12 or 3.13 (`python3 --version`).
**Windows:** use WSL or Git Bash so these commands work as written.

---

## Setup

```bash
# Start from the repository root (the folder with 07-qcare-model and 08-qcare-api)
# We create and activate a Python environment, in 08-qcare-api   (Windows Git Bash: source .venv/Scripts/activate)
cd 08-qcare-api
python3 -m venv .venv
source .venv/bin/activate
python --version                   # must be 3.11, 3.12 or 3.13
pip install -r requirements-dev.txt

# We go to the model folder
cd ../07-qcare-model

# We look at the data: one row = one patient, and see it as JSON
python explore_data.py

# We TRAIN the model inside the image (--progress=plain shows the training output)
docker build --progress=plain -t qcare-model:0.1.0 .

# We run it: it scores 20 patients, then stops. Patient 1 = 0.6849
docker run --rm qcare-model:0.1.0

# Optional: push it to Docker Hub
docker tag qcare-model:0.1.0 YOUR_USERNAME/qcare-model:0.1.0
docker push YOUR_USERNAME/qcare-model:0.1.0

# We go back to the API project: every command from here runs in 08-qcare-api
cd ../08-qcare-api
```

On a Mac, if `python --version` says 3.9: `brew install python@3.12`, delete `.venv`, and create it again with `python3.12 -m venv .venv`.

### Warm-up: your first API

```bash
uvicorn hello:app --reload --port 8000
```

Open <http://localhost:8000/hello/Asha>, then <http://localhost:8000/double/five>, then <http://localhost:8000/docs>.
Press `Ctrl+C` to stop.

---

## Milestone 1: the contract

```bash
# We see what the model does with a nonsense patient when nothing checks the input
python tools/check_schema.py

# We see the real limits in the training data
python tools/show_ranges.py
```

**Edit `app/schema.py`:** add the 12 missing fields. Two patterns are all you need:

```python
age: int = Field(ge=20, le=95)     # a number, with limits
gender: Literal["F", "M"]          # text, only these exact values
```

```bash
python tools/check_schema.py       # ends with: Milestone 1 DONE
```

## Milestone 2: the predict endpoint

**Edit `app/main.py`:** TODO 2a, 2b and 2c. Then use **two terminals**, both in `08-qcare-api`.

**Terminal 1: the service**

```bash
source .venv/bin/activate

# We tell the service where the model is (repeat in every new terminal)
export QCARE_MODEL=../07-qcare-model/qcare_model.pkl
export QCARE_THRESHOLD=../07-qcare-model/threshold.json

# app.main = the file app/main.py,  :app = the FastAPI object inside it
uvicorn app.main:app --reload --port 8000
```

**Terminal 2: the caller**

```bash
# The real patient. Expect probability 0.6849
curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @data/patient.json

# The bad patient. -i shows the status: expect 422 and three errors
curl -i -X POST localhost:8000/predict -H "Content-Type: application/json" -d @data/patient_bad.json
```

Keep the `-H` part: without it FastAPI does not know the body is JSON and rejects even a good patient.

Then open <http://localhost:8000/docs> and try `POST /predict` there.

Prefer clicking to typing? **[Test it with Postman](postman/README.md)**

## Milestone 3: health checks

First, **break it on purpose** to see the problem. Terminal 1 (`Ctrl+C` first):

```bash
QCARE_MODEL=missing.pkl uvicorn app.main:app --port 8001
```

```bash
# Terminal 2. Expect 500: a crash that tells nobody anything
curl -i -X POST localhost:8001/predict -H "Content-Type: application/json" -d @data/patient.json
```

**Edit `app/main.py`:** TODO 3a and 3b. Restart the same broken service, then:

```bash
# Expect 503, and the missing file named in the answer
curl -i localhost:8001/health
curl -i -X POST localhost:8001/predict -H "Content-Type: application/json" -d @data/patient.json
```

## Milestone 4: put it in a container

Stop every `uvicorn` first (`Ctrl+C`).

```bash
# We see the one line that reuses the model image:  4:FROM qcare-model:0.1.0
grep -n '^FROM' Dockerfile.api

# We build the API image. Fast, because the model layers already exist
docker build -f Dockerfile.api -t qcare-api:0.1.0 .

# -d = in the background,  -p = laptop port : container port,  --rm = remove when stopped
docker run --rm -d -p 8000:8000 --name qcare-api qcare-api:0.1.0

# We wait until this prints: Application startup complete.
docker logs qcare-api

# model_version is now 0.1.0, not dev: the container is answering
curl localhost:8000/health
curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @data/patient.json

# We see our new layers on top of the model image's layers
docker history qcare-api:0.1.0

# We run the nine checks. Expect: 9 of 9
python tools/verify.py

docker stop qcare-api
```

Then ship it: **[DEPLOY.md](DEPLOY.md)**

## Milestone 5: takeaways

Write one sentence for each:

1. Why does a model need a contract?
2. Why load the model once, at startup?
3. Who fixes a 422? A 503? A 500?
4. If we retrain and rebuild `qcare-model`, does `qcare-api` change by itself?

---

## When something goes wrong

| You see | Why | Fix |
|---|---|---|
| `pull access denied for qcare-model` or `failed to resolve` | The model image is not on your laptop | Do Setup step 1 |
| `address already in use` / `port is already allocated` | Something else has port 8000 | `Ctrl+C` the uvicorn, or `docker stop qcare-api` |
| `container name "/qcare-api" is already in use` | An old container | `docker rm -f qcare-api` |
| `503 ... KeyError: 'QCARE_MODEL'` | New terminal, exports missing | Run both `export` lines again |
| `500` on `/predict` before Milestone 3 | Model did not load | Check both `export` lines |
| `422 ... valid dictionary or object` | `-H "Content-Type: application/json"` missing | Add it |
| `No module named 'app'` | Wrong folder | `cd 08-qcare-api` |
| `Connection refused` | Service not running, or still starting | Check Terminal 1 or `docker logs qcare-api` |
| Your code edit does nothing in the container | The image holds the old code | Build again |
| `pip install` fails on numpy or fastapi | Python is not 3.11 to 3.13 | Install 3.12, or use the container option below |

**No working Python?** Run your code inside a container. It reloads when you save:

```bash
docker build -f Dockerfile.api -t qcare-api:dev .
docker run --rm -it -p 8000:8000 -v "$(pwd)/app:/srv/app" qcare-api:dev uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

*Windows Git Bash:* put `MSYS_NO_PATHCONV=1` in front of `docker run`.
