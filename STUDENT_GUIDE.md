# Student guide

1. Install Docker using the OS-specific guide in `00-prerequisites/`.
2. Verify:
   ```bash
   docker version
   docker run --rm hello-world
   ```
3. Build from repository root:
   ```bash
   docker build -t crio-ml-trainer:1.0.0 -f 03-docker-image/Dockerfile .
   ```
4. Run training (macOS/Linux):
   ```bash
   docker run --rm -v "$(pwd)/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0
   ```
   PowerShell:
   ```powershell
   docker run --rm -v "${PWD}/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0
   ```
5. Open `02-ml-project/output/`. It contains `model.joblib` and `metrics.json`.
6. Optional prediction:
   ```bash
   docker run --rm -v "$(pwd)/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0 python src/predict.py --model /app/output/model.joblib
   ```
7. For Docker Hub, follow `04-docker-hub/TAGS_AND_PUSH_PULL.md`.
