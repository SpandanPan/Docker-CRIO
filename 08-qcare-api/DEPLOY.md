# From your laptop to the internet

`build` -> `tag` -> `push` -> `pull and run somewhere else`

Replace `YOUR_USERNAME` with your Docker Hub username everywhere.

## 1. Push to Docker Hub

```bash
# We log in (use an access token; never put it in a file)
docker login

# We give the image its full name: where it goes + what it is + which version
docker tag qcare-api:0.1.0 YOUR_USERNAME/qcare-api:0.1.0

# We upload it
docker push YOUR_USERNAME/qcare-api:0.1.0
```

The image is public. That is fine here because the data is synthetic. Never push a model trained on real patients to a public registry.

## 2. Run it on "another machine"

This is what a server does. It needs Docker, and nothing else: no Python, no code, no model file.

```bash
docker rmi YOUR_USERNAME/qcare-api:0.1.0
docker run --rm -d -p 8000:8000 --name qcare-live YOUR_USERNAME/qcare-api:0.1.0
curl localhost:8000/health
docker stop qcare-live
```

## 3. Deploy to the cloud (Render)

**Mac with an M-series chip: do this first.** Cloud servers use a different chip type (`linux/amd64`), so we build for that. Windows and Intel users skip to the dashboard steps.

```bash
# We build the model image for cloud chips, from the repository root
docker build --platform linux/amd64 -t qcare-model:0.1.0-amd64 07-qcare-model

# We build the API image on top of THAT model image (sed swaps the name in the FROM line)
cd 08-qcare-api
sed 's/^FROM qcare-model:0.1.0$/FROM qcare-model:0.1.0-amd64/' Dockerfile.api \
  | docker build --platform linux/amd64 -f - -t YOUR_USERNAME/qcare-api:0.1.0-amd64 .

docker push YOUR_USERNAME/qcare-api:0.1.0-amd64
```

In the [Render dashboard](https://dashboard.render.com):

1. **+ New**, then **Web Service**, then **Existing Image**
2. Image URL: `docker.io/YOUR_USERNAME/qcare-api:0.1.0-amd64` (or `:0.1.0` if you skipped the Mac step), then **Connect**
3. Pick a name, and the **Free** instance type
4. Under **Advanced**, set the health check path to `/health`
5. **Deploy**, and wait for the logs to say `Application startup complete.`

```bash
# Your API, from anywhere in the world
curl https://YOUR-SERVICE.onrender.com/health
curl -X POST https://YOUR-SERVICE.onrender.com/predict -H "Content-Type: application/json" -d @data/patient.json
```

A free service sleeps when idle, so the first call can be slow. Anyone with the link can call it: delete the service when you are done.

## 4. Release a new version

New code or model = new tag. Never reuse `0.1.0`.

```bash
# Change the code, set MODEL_VERSION=0.2.0 in Dockerfile.api, then:
docker build -f Dockerfile.api -t qcare-api:0.2.0 .
docker tag qcare-api:0.2.0 YOUR_USERNAME/qcare-api:0.2.0
docker push YOUR_USERNAME/qcare-api:0.2.0
```

If the **model** changed, rebuild `qcare-model` first with its own new tag, and update the `FROM` line.
Render does not notice a new image by itself: change the tag in the service settings and deploy again.
