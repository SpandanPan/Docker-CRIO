# Verify Docker

```bash
docker --version
docker version
docker info
docker run --rm hello-world
docker image ls
docker ps
docker ps -a
```
Success: `docker version` shows Client and Server; hello-world prints success; image ls shows hello-world. `docker ps` may be empty because the test container exits.
