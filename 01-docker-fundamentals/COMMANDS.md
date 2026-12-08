# Docker commands

```bash
docker --version
docker version
docker info
docker pull nginx:alpine
docker image ls
docker run -d --name web-demo -p 8080:80 nginx:alpine
docker ps
docker ps -a
docker logs web-demo
docker inspect web-demo
docker stop web-demo
docker rm web-demo
docker build -t crio-ml-trainer:1.0.0 -f 03-docker-image/Dockerfile .
docker history crio-ml-trainer:1.0.0
docker exec -it ml-container bash
```

`docker run` creates and starts a new container. `docker start` starts an existing stopped container. `--rm` removes a container after exit. `-p HOST:CONTAINER` maps a port. `-v HOST:CONTAINER` mounts a host path.
