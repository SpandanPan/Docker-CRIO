# Docker Hub — image tags, versions, push and pull

## Image reference
`docker.io/USERNAME/REPOSITORY:TAG`
- `docker.io`: Docker Hub registry (often omitted).
- `USERNAME`: your Docker Hub namespace.
- `REPOSITORY`: image repository.
- `TAG`: label such as `1.0.0`.

Tags are labels and can be moved. A digest (`@sha256:...`) identifies exact image content.

## Build locally
From repository root:
```bash
docker build -t crio-ml-trainer:1.0.0 -f 03-docker-image/Dockerfile .
```

## Create a repository
Create `crio-ml-trainer` in your Docker Hub account at https://hub.docker.com/.

## Add the Docker Hub name
```bash
docker tag crio-ml-trainer:1.0.0 YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
docker image ls
```
`docker tag` does not rebuild or duplicate the image layers. It adds another reference to the same local image ID.

## Login and push
```bash
docker login
docker push YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
```
Use a personal access token if prompted/recommended. Never put the token in source, Dockerfile or Git.

## Optional latest alias
```bash
docker tag crio-ml-trainer:1.0.0 YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:latest
docker push YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:latest
```
`latest` is only a conventional tag; it is not automatically updated. Prefer explicit version tags for reproducibility.

## Pull the exact version
After push succeeds:
```bash
docker image rm YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
docker pull YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
docker image ls
```
Run the pulled image (macOS/Linux):
```bash
docker run --rm -v "$(pwd)/02-ml-project/output:/app/output" YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
```
PowerShell:
```powershell
docker run --rm -v "${PWD}/02-ml-project/output:/app/output" YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.0.0
```

## Demonstrate a second version
Make a harmless change to a printed message in `02-ml-project/src/train.py`, then rebuild:
```bash
docker build -t crio-ml-trainer:1.1.0 -f 03-docker-image/Dockerfile .
docker tag crio-ml-trainer:1.1.0 YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.1.0
docker push YOUR_DOCKERHUB_USERNAME/crio-ml-trainer:1.1.0
```
Now the registry has two tags pointing to two builds. Pull either explicit version. Do not overwrite 1.0.0 during the demo.

## GitHub vs Docker Hub
GitHub holds source code, Dockerfile, CSV and docs. Docker Hub holds the built image. Editing code does not change an image already pushed; rebuild and push a new version.
