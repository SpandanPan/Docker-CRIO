# Instructor guide — 2-hour Docker for ML workshop

## Outcomes
Students will explain images/containers/registries, build an image, run ML training inside a container, calculate evaluation metrics inside that run, persist the model to their laptop with a bind mount, and tag/push/pull a version.

## 2-hour agenda
| Time | Topic | Goal |
|---|---|---|
| 00–10 | Why Docker? "works on my machine" | Motivation |
| 10–25 | Docker concepts and VM comparison | Vocabulary |
| 25–35 | Install/verify + Desktop tour | Environment ready |
| 35–45 | Docker Hub existing image | Pull and run |
| 45–60 | ML project files | Understand each file |
| 60–75 | Dockerfile line-by-line + build | Create image |
| 75–95 | Run training, evaluate, save locally | End-to-end ML demo |
| 95–108 | Inspect, logs, layers, cache, ignore | Debug and optimise |
| 108–118 | Tag, push, pull version | Share image |
| 118–120 | Recap | Reinforce |

## Before class
Start Docker Desktop. At repository root run:
```bash
docker version
docker run --rm hello-world
docker build -t crio-ml-trainer:1.0.0 -f 03-docker-image/Dockerfile .
```
Open Docker Hub: https://hub.docker.com/. Have an account/token ready only if demonstrating push. Never expose or commit the token.

## Opening talk track (0–10)
"Imagine we train a model in a notebook. We send a pickle and requirements.txt to another engineer. Their Python runtime, package versions or OS libraries differ. The code may fail, or it may run with changed behaviour. Docker packages the application and its runtime environment into an image."

Ask: "Who has seen 'it works on my machine'?" and "Does requirements.txt package Python itself?"

Clarify: requirements.txt is still useful. It records Python dependencies. Docker adds the interpreter/runtime, OS userspace, files and startup configuration.

## Concepts (10–25)
- Dockerfile = recipe/build instructions.
- Image = packaged artifact used to create containers.
- Container = isolated process created from an image.
- Registry = stores/distributes images; Docker Hub is one.
- Tag = label such as 1.0.0.
- Bind mount = maps a host path into a container.
- Port mapping = connects a host port to a container port.

A container is not a full VM: it shares the host kernel. Docker Desktop on Mac/Windows runs Linux containers through a managed Linux VM.

## Docker Desktop / installation (25–35)
Students should use:
- macOS: `00-prerequisites/install-macos.md`
- Windows: `00-prerequisites/install-windows.md`
- Ubuntu: `00-prerequisites/install-ubuntu.md`

Verify `docker version` (Client and Server) and `docker run --rm hello-world`. If someone is blocked, pair them with a working machine rather than losing the session.

## Docker Hub demo (35–45)
Open https://hub.docker.com/_/nginx. Explain image repository, tags, official/publisher details and architectures. Run:
```bash
docker pull nginx:alpine
docker image ls
docker run -d --name demo-nginx -p 8080:80 nginx:alpine
```
Open http://localhost:8080. Then:
```bash
docker ps
docker logs demo-nginx
docker stop demo-nginx
docker rm demo-nginx
```
Removing a container does not remove the image.

## Explain ML project files (45–60)
Open `02-ml-project/FILE_BY_FILE.md` and show:
- `customers.csv`: tabular synthetic examples; `defaulted` is target.
- `generate_data.py`: regenerates deterministic teaching data.
- `requirements.txt`: Python package dependencies.
- `train.py`: data loading, X/y separation, preprocessing, split, fit, evaluation, save.
- `predict.py`: loads saved pipeline and predicts one row.
- `output/`: host folder where artifacts appear through bind mount.

Stress no real personal/healthcare data is included. Explain the fitted preprocessing is saved in the same sklearn Pipeline as the model, preventing a separately fitted scaler/encoder from being lost.

## Build image (60–75)
From repository root:
```bash
docker build -t crio-ml-trainer:1.0.0 -f 03-docker-image/Dockerfile .
```
Explain final `.` is build context. Open `03-docker-image/DOCKERFILE_WALKTHROUGH.md` and explain each line. Key distinction: `RUN pip install` occurs at build time; training runs later at container runtime via `CMD`.

## Train inside Docker, save on laptop (75–95)
macOS/Linux:
```bash
docker run --rm -v "$(pwd)/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0
```
PowerShell:
```powershell
docker run --rm -v "${PWD}/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0
```
Explain `-v HOST_PATH:CONTAINER_PATH`. Training executes inside the container, but `/app/output` maps to a folder on the laptop. Show `model.joblib` and `metrics.json` in VS Code/Finder.

Optional prediction:
```bash
docker run --rm -v "$(pwd)/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0 python src/predict.py --model /app/output/model.joblib
```
PowerShell:
```powershell
docker run --rm -v "${PWD}/02-ml-project/output:/app/output" crio-ml-trainer:1.0.0 python src/predict.py --model /app/output/model.joblib
```

## Inspect and debug (95–108)
```bash
docker image ls
docker history crio-ml-trainer:1.0.0
docker image inspect crio-ml-trainer:1.0.0
```
Explain layer cache: requirements copied and installed before frequently changing source. Editing source should not force dependency installation to rerun if requirements did not change. `.dockerignore` keeps `.git`, virtualenv, output artifacts, secrets and notebooks out of build context.

Optional live shell:
```bash
docker run --name ml-debug crio-ml-trainer:1.0.0 sleep 300
docker exec -it ml-debug sh
```
Inside: `pwd`, `ls -la`, `python --version`, `pip list`, `exit`. Then `docker rm -f ml-debug`.

## Docker Hub tags/push/pull (108–118)
Follow `04-docker-hub/TAGS_AND_PUSH_PULL.md`. Create a Docker Hub repository first. Then:
```bash
docker login
docker tag crio-ml-trainer:1.0.0 YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
docker push YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
```
Prove pull:
```bash
docker image rm YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
docker pull YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
```
Run the pulled version with the same bind mount. Explain tag is a label and can be moved; digest is the content fingerprint. `docker tag` does not rebuild the image.

## Closing (118–120)
"GitHub stores the source and Dockerfile. Docker Hub stores the built image. We trained in a container, evaluated on held-out test data, and persisted the model on the host. Another machine can pull the same image version and repeat the workflow."

## Misconceptions
- Dockerfile does not calculate metrics at build time; `train.py` does at run time.
- requirements.txt remains necessary.
- Image != container.
- `--rm` removes the container after exit, not the image.
- `-v` is a bind mount in this example; `-p` is port mapping.
