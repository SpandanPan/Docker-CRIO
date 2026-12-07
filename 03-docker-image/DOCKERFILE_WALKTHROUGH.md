# Dockerfile — line-by-line walkthrough

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY 02-ml-project/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY 02-ml-project/src/ ./src/
COPY 02-ml-project/data/ ./data/
RUN mkdir -p /app/output
ENV PYTHONUNBUFFERED=1
CMD ["python", "src/train.py", "--data", "data/customers.csv", "--output", "/app/output"]
```

## What is a Dockerfile?
A text file of build instructions. It defines the image filesystem/runtime and default command. It does not itself calculate model metrics.

## `FROM python:3.12-slim`
Selects a base image that already contains Python 3.12 and a slim Debian-based userspace. Docker downloads it from a registry if it is not cached. Starting from a base image saves us from assembling an OS and Python manually.

## `WORKDIR /app`
Sets the working directory inside the image. It creates `/app` if needed. This is not a folder on the host laptop; it is inside the container filesystem.

## `COPY 02-ml-project/requirements.txt ./requirements.txt`
Copies the dependency manifest from the build context into `/app/requirements.txt`. The final `.` in our build command is the build context (repository root). We copy requirements separately because it changes less often than source code.

## `RUN pip install --no-cache-dir -r requirements.txt`
Runs during image build. `pip install` installs the listed Python packages into the image. `-r` reads a requirements file. `--no-cache-dir` avoids retaining pip's download cache in this image layer. This does not train the model.

## `COPY 02-ml-project/src/ ./src/`
Copies Python source files into `/app/src/`. That includes training and prediction scripts.

## `COPY 02-ml-project/data/ ./data/`
Copies the small synthetic CSV into `/app/data/`. For production, large or confidential datasets are usually fetched from secure storage or mounted at runtime rather than baked into an image.

## `RUN mkdir -p /app/output`
Creates the destination folder for model artifacts. `-p` does not fail if the folder already exists.

## `ENV PYTHONUNBUFFERED=1`
Sets an environment variable in the image. Python output is flushed promptly, making training progress visible in terminal output and `docker logs`.

## `CMD [...]`
Defines the default command when a container starts. JSON/exec form passes arguments directly. It launches `train.py`; the script reads the CSV, splits data, preprocesses, fits, calculates metrics and saves artifacts.

## Build time vs run time

| During `docker build` | During `docker run` |
|---|---|
| FROM chooses base runtime | CMD starts Python training |
| COPY adds files | CSV is read |
| RUN pip install installs packages | Train/test split and preprocessing |
| Produces an image | Fits model, calculates metrics, writes model.joblib and metrics.json |

**Important:** F1/recall are calculated by Python code in `train.py` while the container runs. They are not calculated by Dockerfile instructions.

## Why instruction order matters
Requirements are copied and installed before source/data. If only a Python source file changes, Docker can reuse the dependency installation layer. If requirements change, Docker rebuilds that layer and later layers.

## What this simple teaching file leaves out
Production images should consider non-root execution, image scanning, pinned base-image digests, secrets management, multi-stage builds and resource limits. First understand this small Dockerfile, then add hardening.

## `.dockerignore` placement
Our build command uses the repository root as build context (`.`), so `.dockerignore` belongs at the repository root. It excludes `.git`, local virtual environments, generated output, secrets and notebooks from the build context. A `.dockerignore` nested beside this Dockerfile would not govern this root-context build.
