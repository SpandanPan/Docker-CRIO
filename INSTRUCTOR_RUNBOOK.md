# Instructor runbook — ML-204 Session 4: Docker

## Your 30-minute pre-class sprint

**0–5 min: prepare**
- Open Docker Desktop and wait until it reports that the engine is running.
- Open this repository in VS Code.
- Open a terminal at the repository root.
- Run `docker version` and `docker run --rm hello-world`.
- Keep Docker Hub open in a browser: https://hub.docker.com/

**5–10 min: rehearse the shortest demo**
Run the commands in `01-docker-basics/COMMAND_CHEATSHEET.md` through the hello-world section.
If Docker is not working, use the fallback below; do not spend the class debugging one laptop.

**10–20 min: prepare the teaching transitions**
Use the talk track below. The uploaded 50-slide deck's core sequence is:
1. Notebook-to-production gap
2. Docker fundamentals
3. Why Docker for ML
4. Layers, cache and image size
5. Registries: tag, push, pull

**20–25 min: Docker Hub**
Open a public image page, show its tags, supported architectures, Dockerfile/source information where available, and pull command. Use `nginx:alpine` or `python:3.12-slim` as a simple example.

**25–30 min: reset**
- Ensure terminal is at repo root.
- Keep `03-python-container/` ready.
- Keep the install guides URL handy.
- Tell students with installation problems to pair up and follow the setup guide after class.

## Suggested opening (2 minutes)
"Think of a model you trained in a notebook. You send the pickle file and a requirements.txt file to a teammate. They install the packages, but they have a different Python version, different operating-system libraries, a missing file path, or a different package release. It fails — or worse, it runs and gives different predictions. Today we package the application and its runtime environment so another machine with Docker can run the same image."

Ask: "Who has heard 'it works on my machine'?"

## Why requirements.txt is not enough (3 minutes)
"`requirements.txt` describes Python package dependencies. It does not, by itself, provide the Python interpreter, operating-system libraries, system tools, environment variables, application files, model artifacts, or the exact runtime configuration. Even if versions are pinned, the target machine still needs a compatible Python runtime and system dependencies. Docker packages these pieces into an image."

Be precise: requirements.txt is useful and should still be used inside a Docker build. Docker does not replace dependency management; it adds a reproducible runtime/package boundary around it.

## Core analogies
- Dockerfile = recipe / build instructions.
- Image = packaged template / artifact.
- Container = a running instance created from an image.
- Registry (Docker Hub) = a place to store and distribute images.
- `docker build` = bake the recipe into an image.
- `docker run` = create and start a container from that image.

Avoid saying a container is a full virtual machine. A container is an isolated process environment that shares the host kernel (through Docker's platform/runtime).

## Slide-by-slide talk track (grouped by the deck's actual slide sequence)

### Slides 1–6: set context and outcomes
Say: "Sessions 2 and 3 gave us tracked runs and versioned data. Today we close another gap: the runtime environment. Our output is not just source code; it is a versioned image."
Ask who has had code fail on another laptop.
Set expectations: the deck describes a longer Docker byte; the live session introduces and demonstrates the concepts, with remaining milestones completed later.

### Slides 7–12: notebook-to-production gap
Use the deck's example: a saved model alone is not enough if the preprocessing pipeline is missing or refitted on a tiny scoring sample.
Emphasise: the model, fitted preprocessor and compatible library environment travel together.
Do not imply Docker itself fixes a missing preprocessor. First package the correct model pipeline; then package its runtime.

### Slides 13–23: Docker fundamentals
Teach the three nouns: Dockerfile, image, container.
Run `docker run --rm hello-world`.
Then show `docker images`, `docker ps`, `docker ps -a`.
Explain that a container may stop when its main process exits. This is normal, not necessarily an error.
Show the Python example in `03-python-container/`.

### Slides 24–29: why Docker for ML
Three terms: reproducibility, isolation, portability.
Explain that unpinned package names can resolve to newer releases on a later build. A model serialized by one version of scikit-learn may not be compatible with another.
Docker plus pinned dependencies helps preserve the runtime; it cannot guarantee identical predictions across every hardware/driver/nondeterministic setup automatically.

### Slides 30–34: layers, cache and size
Explain that Docker builds in layers and can reuse cached steps.
Show the Dockerfile order: copy requirements first, install dependencies, then copy frequently changing source.
Explain `.dockerignore`; never send datasets, `.venv`, Git history, secrets or patient information in the build context.
If time, run `docker history demo-python:1.0` and `docker image ls`.

### Slides 35–39: registry, tag, push, pull
Open Docker Hub in browser. Explain repository, tags, image layers, pull and push.
A tag is a human-readable label; it can be moved. A digest identifies exact content.
Demonstrate pulling a public image. Only push if students have accounts and credentials ready. Never paste a token into source code or commit it.

### Slides 40–46: quiz and close
Ask the deck's quiz questions:
1. What can go wrong if the preprocessor is refitted on scoring rows?
2. What can happen if requirements are unpinned?
3. Why might a failed container disappear before logs can be inspected?
Close: "Today the model became a portable artifact. Next session we put an interface in front of it."

### Slides 49–50: appendix
Use only if time: VM vs container, and three image-size levers (slim base, multi-stage build, `.dockerignore`).

## Live demonstration order (10–12 minutes)
1. `docker version`
2. `docker run --rm hello-world`
3. `docker pull nginx:alpine`
4. `docker image ls`
5. `docker run -d --name demo-web -p 8080:80 nginx:alpine`
6. Open http://localhost:8080
7. `docker ps`
8. `docker logs demo-web`
9. `docker stop demo-web`
10. `docker rm demo-web`
11. Build and run `03-python-container/`.

## If Docker installation fails
Do not let setup consume the session. Pair the student with a working machine; have them follow along in the deck and write commands. Give them the OS-specific setup guide and ask them to complete `docker run --rm hello-world` after class. Do not ask students to disable security software or run random privileged scripts.

## What not to promise
- Docker does not make code bug-free.
- Docker does not automatically make ML predictions deterministic.
- Docker does not replace Git, requirements.txt, model versioning, data versioning or CI/CD.
- A container is not a VM.
- Do not use real patient data in a public demo image or public repository.
