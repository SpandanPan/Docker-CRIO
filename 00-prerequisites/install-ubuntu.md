# Install Docker Engine on Ubuntu

Follow the current official guide: https://docs.docker.com/engine/install/ubuntu/

Use Docker's official apt repository steps. Install Docker Engine, CLI, containerd and Buildx/Compose plugins as required by the current guide. Avoid old third-party one-line install scripts.

Verify:
```bash
sudo docker version
sudo docker run --rm hello-world
```
Adding a user to the `docker` group grants root-equivalent privileges; read Docker's security warning before doing this.
