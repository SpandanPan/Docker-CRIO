# Docker-CRIO — ML-204 Session 4 companion

Beginner-friendly Docker workshop materials for **ML-204: Model Deployment I — Docker**.

> Main idea: "It works on my machine" is not a deployment.

## Start here (instructor)
1. Read `INSTRUCTOR_RUNBOOK.md` — the 30-minute preparation plan and live-session flow.
2. Share `00-prerequisites/` with students before class.
3. Use `01-docker-basics/COMMAND_CHEATSHEET.md` during the live demo.
4. Use `02-docker-hub/DOCKER_HUB_DEMO.md` for the registry demonstration.
5. Use `03-python-container/` for a safe, self-contained demo that does not require the CRIO QCare data.

## Session 5: FastAPI

Put an API in front of a model, package it, and deploy it.

1. [`07-qcare-model/`](07-qcare-model/README.md): the model image, `qcare-model:0.1.0`
2. [`08-qcare-api/`](08-qcare-api/README.md): **start here.** Setup and Milestones 1 to 5
3. [`08-qcare-api/DEPLOY.md`](08-qcare-api/DEPLOY.md): push to Docker Hub and deploy to the cloud

## Student setup
Choose the guide for your operating system:
- [macOS](00-prerequisites/install-macos.md)
- [Windows + WSL 2](00-prerequisites/install-windows.md)
- [Ubuntu Linux](00-prerequisites/install-ubuntu.md)
- [Verify installation](00-prerequisites/verify-installation.md)

## Important distinction
The small FastAPI-free Python example in `03-python-container/` is a teaching demo only. It is not the CRIO QCare model and does not replace the ML-203 artifacts, preprocessing pipeline, model card, or the official Docker byte. Use the CRIO-provided repository/artifacts for the QCare milestones.

## Prerequisites
- Docker Desktop (Mac/Windows) or Docker Engine (Linux)
- Git
- A terminal
- Optional: VS Code

## Repository contents
- `INSTRUCTOR_RUNBOOK.md`: what to say, demo order, timing, fallback plan.
- `00-prerequisites/`: installation and verification.
- `01-docker-basics/`: concepts and commands.
- `02-docker-hub/`: pull, inspect, tag, login and push demonstration.
- `03-python-container/`: runnable example Dockerfile.
- `04-ml-and-requirements/`: teaching notes on why requirements.txt is not enough.
- `05-troubleshooting/`: common beginner problems.
- `06-student-exercises/`: quick practice and questions.

## Safety and privacy
Never put passwords, access tokens, private keys, `.env` files, patient data, or confidential datasets into a Docker image or public Git repository. Use `.dockerignore`, and use synthetic data for demonstrations.
