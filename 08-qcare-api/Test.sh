
cd ../07-qcare-model

python explore_data.py

docker build --progress=plain -t qcare-model:0.1.0 .     # look for: ROC AUC 0.709

docker run --rm qcare-model:0.1.0                        # patient 1 = 0.6849

docker run --rm qcare-model:0.1.0 ls /srv                # qcare_model.pkl made inside the image

docker login

docker tag qcare-model:0.1.0 YOUR_USERNAME/qcare-model:0.1.0

docker push YOUR_USERNAME/qcare-model:0.1.0

cd ../08-qcare-api



\# See the min, max and allowed values in the training data

python tools/show_ranges.py

cp ../Doc/session-5-fastapi/checkpoints/m1/schema.py app/schema.py

python tools/check_schema.py

\# Predict the endpoint  after completing main.py

\
&#x20;\
&#x20;cp ../Doc/session-5-fastapi/checkpoints/m2/main.py app/main.py



export QCARE_MODEL=../07-qcare-model/qcare_model.pkl

export QCARE_THRESHOLD=../07-qcare-model/threshold.json

uvicorn app.main:app --reload --port 8000

\#Wait for Application startup complete. **Terminal 2** is the caller. It's a new terminal, so set it up first:

cd \~/CRIO/ML-204/Docker-CRIO/Docker-CRIO/08-qcare-api

source .venv/bin/activate

curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @data/patient.json

\# {"label":1,"probability":0.6849,"threshold_used":0.3,"model_version":"dev"}

curl -i -X POST localhost:8000/predict -H "Content-Type: application/json" -d @data/patient_bad.json

\# HTTP/1.1 422 ... three errors

**Step 3: Milestone 3 (health)**

**Terminal 1:** press Ctrl+C, then start a broken service:

QCARE_MODEL=missing.pkl uvicorn app.main:app --port 8001

Terminal 2:

curl -i -X POST localhost:8001/predict -H "Content-Type: application/json" -d @data/patient.json

\# 500 Internal Server Error   (the "before")

Now apply the fix. In **Terminal 2**:

cp ../Doc/session-5-fastapi/checkpoints/m3/main.py app/main.py

In **Terminal 1**, press Ctrl+C and start it again:

QCARE_MODEL=missing.pkl uvicorn app.main:app --port 8001

Then in **Terminal 2**:

curl -i localhost:8001/health

curl -i -X POST localhost:8001/predict -H "Content-Type: application/json" -d @data/patient.json

\# both 503, naming missing.pkl

**Step 4: Build the model image (skip if docker images qcare-model:0.1.0 already shows a row)**

**Terminal 2:**

bash

cd ../07-qcare-model

docker build -t qcare-model:0.1.0 .

docker run --rm qcare-model:0.1.0        # patient 1 = 0.6849

cd ../08-qcare-api


**Step 5: Milestone 4 (the API container)**

bash

docker build -f Dockerfile.api -t qcare-api:0.1.0 .

docker run --rm -d -p 8000:8000 --name qcare-api qcare-api:0.1.0

docker logs qcare-api                    # wait for: Application startup complete.

curl localhost:8000/health

\# {"status":"ok","model_loaded":true,"model_version":"0.1.0"}

docker history qcare-api:0.1.0

python tools/verify.py         


docker stop qcare-api

git checkout -- app/          # back to the TODO starter code

cd ..

git add .gitignore README.md 07-qcare-model 08-qcare-api

git commit -m "Add Session 5: QCare model image and FastAPI service"

git push

cd 08-qcare-api

git checkout -- app/

push to Docker Hub\
\
\`\`\`bash\
docker login                                          # use an access token\
docker tag qcare-api:0.1.0 YOUR_USERNAME/qcare-api:0.1.0\
docker push YOUR_USERNAME/qcare-api:0.1.0\
\`\`\`\
\
\*\*Prove it runs from the registry alone\*\* (what any server does):\
\
\`\`\`bash\
docker stop qcare-api\
docker rmi YOUR_USERNAME/qcare-api:0.1.0\
docker run --rm -d -p 8000:8000 --name qcare-live YOUR_USERNAME/qcare-api:0.1.0\
curl localhost:8000/health\
docker stop qcare-live\
\`\`\`\
\
\---\
\
\## Phase 9: deploy to Render (do this the night before)\
\
\*\*Your Mac has an ARM chip; Render needs \`linux/amd64\`.\*\* Build both images for amd64:\
\
\`\`\`bash\
cd \~/CRIO/ML-204/Docker-CRIO/Docker-CRIO\
\
\# 1. Model image for amd64\
docker build --platform linux/amd64 -t qcare-model:0.1.0-amd64 07-qcare-model\
\
\# 2. API image on top of THAT (sed swaps only the FROM line)\
cd 08-qcare-api\
sed 's/^FROM qcare-model:0.1.0$/FROM qcare-model:0.1.0-amd64/' Dockerfile.api \\\
&#x20; \| docker build --platform linux/amd64 -f - -t YOUR_USERNAME/qcare-api:0.1.0-amd64 .\
\
\# 3. Upload\
docker push YOUR_USERNAME/qcare-api:0.1.0-amd64\
\`\`\`\
\
In \<https\://dashboard.render.com>:\
\
1\. \*\*+ New\*\* -> \*\*Web Service\*\* -> \*\*Existing Image\*\*\
2\. Image URL: \`docker.io/YOUR_USERNAME/qcare-api:0.1.0-amd64\` -> \*\*Connect\*\*\
3\. Name it, choose the \*\*Free\*\* instance\
4\. \*\*Advanced\*\* -> Health Check Path: \`/health\`\
5\. \*\*Deploy\*\*; wait for \`Application startup complete.\` in the logs\
\
Our \`CMD\` reads \`$PORT\`, so whatever port Render gives works without changes.\
\
\`\`\`bash\
curl https\://YOUR-SERVICE.onrender.com/health\
curl -X POST https\://YOUR-SERVICE.onrender.com/predict \\\
&#x20; -H "Content-Type: application/json" -d @data/patient.json\
\`\`\`\
\
Share \`https\://YOUR-SERVICE.onrender.com/docs\` in class. Free services sleep, so open it once 15 min before class.\
Delete the service after the course: anyone with the link can call it.\
\
\---\
\
\## Phase 10: a new version (the Milestone 5 question, shown for real)\
\
"I retrain. Does the live API change?" No. Prove it:\
\
\`\`\`bash\
cd \~/CRIO/ML-204/Docker-CRIO/Docker-CRIO/07-qcare-model\
\
\# 1. Change something, e.g. THRESHOLD = 0.4 in train.py\
\# 2. New model image, NEW tag: the build retrains it\
docker build --progress=plain -t qcare-model:0.2.0 .\
\
\# 3. Point the API at it: in Dockerfile.api set\
\#      FROM qcare-model:0.2.0\
\#      ENV MODEL_VERSION=0.2.0\
cd ../08-qcare-api\
docker build -f Dockerfile.api -t qcare-api:0.2.0 .\
docker run --rm -d -p 8000:8000 --name qcare-api qcare-api:0.2.0\
curl localhost:8000/health          # model_version 0.2.0, threshold_used 0.4 on /predict\
docker stop qcare-api\
\
\# 4. Ship: tag, push, then change the image tag in Render's settings and deploy\
docker tag qcare-api:0.2.0 YOUR_USERNAME/qcare-api:0.2.0\
docker push YOUR_USERNAME/qcare-api:0.2.0\
\`\`\`\
\
Afterwards \*\*undo the changes\*\* (\`git checkout -- 07-qcare-model/train.py 08-qcare-api/Dockerfile.api\`). \`tools/verify.py\` checks 0.1.0 only.\
\
\---\
\
\## Reset after every rehearsal\
\
\`\`\`bash\
cd \~/CRIO/ML-204/Docker-CRIO/Docker-CRIO\
docker rm -f qcare-api qcare-broken qcare-live 2>/dev/null\
lsof -i :8000                              # must print nothing\
git checkout -- 08-qcare-api/app/          # back to the TODO starter code\
git status                                 # clean\
\`\`\`\
\
Keep \`qcare-model:0.1.0\` and \`qcare-api:0.1.0\`: deleting them makes the class wait for a full build.\
\
\---\
\
\## Fast rehearsal: everything in one go (about 3 min)\
\
Uses the checkpoints instead of typing. Run from the repository root, venv active.\
\
\`\`\`bash\
cd 07-qcare-model && docker build -q -t qcare-model:0.1.0 . && docker run --rm qcare-model:0.1.0 | head -2\
cd ../08-qcare-api\
C=../Doc/session-5-fastapi/checkpoints\
cp $C/m1/schema.py app/schema.py && python tools/check_schema.py | tail -1\
cp $C/m3/main.py app/main.py\
docker build -q -f Dockerfile.api -t qcare-api:0.1.0 .\
docker rm -f qcare-api 2>/dev/null; docker run --rm -d -p 8000:8000 --name qcare-api qcare-api:0.1.0\
sleep 5 && curl -s localhost:8000/health && echo\
python tools/verify.py | tail -1\
docker stop qcare-api && git checkout -- app/\
\`\`\`\
\
Expected last lines: \`patient  1  probability 0.6849  label 1\`, \`Milestone 1 DONE\`, \`{"status":"ok",...,"model_version":"0.1.0"}\`, \`verify: 9 of 9 checks pass\`.\
\
\---\
\
\## If something breaks\
\
\| Symptom | Fix |\
\|---|---|\
\| \`pull access denied for qcare-model\` | Phase 2 not done: build \`qcare-model:0.1.0\` |\
\| \`port is already allocated\` / \`address already in use\` | \`Ctrl+C\` uvicorn, \`docker rm -f qcare-api\` |\
\| 500 on \`/predict\` on the laptop | The two \`export\` lines are missing in this terminal |\
\| 422 "valid dictionary" for a good patient | Missing \`-H "Content-Type: application/json"\` |\
\| Container edit not showing | Rebuild the image; it holds the old code |\
\| Render: \`exec format error\` | Pushed the ARM image: use the Phase 9 amd64 build |\
\| Render shows "no open ports" | \`CMD\` must keep \`--host 0.0.0.0 --port ${PORT:-8000}\` |\
\| \`git checkout -- app/\` says "did not match" | Files not committed yet: do Phase 0's commit |\