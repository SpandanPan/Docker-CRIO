# The MODEL image: Python + pinned libraries + the trained model.
# Build:  docker build -t qcare-model:0.1.0 .

FROM python:3.12-slim

WORKDIR /srv

# Libraries first: they change rarely, so Docker can reuse this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then our files: they change often
COPY qcare_model.pkl threshold.json score.py ./
COPY data/patients.csv ./data/patients.csv

# Tell the code where the model lives inside the image
ENV QCARE_MODEL=/srv/qcare_model.pkl \
    QCARE_THRESHOLD=/srv/threshold.json \
    PYTHONUNBUFFERED=1

# Do not run as root
RUN useradd --create-home appuser
USER appuser

CMD ["python", "score.py"]
