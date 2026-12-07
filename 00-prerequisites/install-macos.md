# Install Docker Desktop on macOS

Official guide: https://docs.docker.com/desktop/setup/install/mac-install/

1. In Terminal run `uname -m`: `arm64` = Apple Silicon; `x86_64` = Intel.
2. Download the matching installer from the official guide.
3. Open the `.dmg`, move Docker to Applications if prompted, and launch Docker.
4. Accept terms and wait until Docker Desktop says the engine is running.
5. Verify:
   ```bash
   docker --version
   docker version
   docker run --rm hello-world
   ```
If Client works but Server is unavailable, wait for Docker Desktop to finish starting. Prefer multi-architecture images on Apple Silicon.
