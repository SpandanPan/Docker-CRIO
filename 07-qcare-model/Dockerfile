# The MODEL image: the data goes in, and the model is TRAINED during the build.
# Build:  docker build --progress=plain -t qcare-model:0.1.0 .

FROM python:3.12-slim

WORKDIR /srv

# 1. Libraries first: they change rarely, so Docker reuses this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. The data and the training code
COPY data/ ./data/
COPY train.py score.py ./

# 3. Train INSIDE the image. This creates qcare_model.pkl and threshold.json in /srv
RUN python train.py

# 4. Tell the code where the model lives inside the image
ENV QCARE_MODEL=/srv/qcare_model.pkl \
    QCARE_THRESHOLD=/srv/threshold.json \
    PYTHONUNBUFFERED=1

# 5. Do not run as root. chmod first: let the new user read the files we copied in
#RUN chmod -R a+rX /srv && useradd --create-home appuser
#USER appuser

# 6. When switched on: score 20 patients from a file, then stop
CMD ["python", "score.py"]
