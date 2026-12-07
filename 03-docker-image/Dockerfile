FROM python:3.12-slim

WORKDIR /app

COPY 02-ml-project/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY 02-ml-project/src/ ./src/
COPY 02-ml-project/data/ ./data/

RUN mkdir -p /app/output

ENV PYTHONUNBUFFERED=1

CMD ["python", "src/train.py", "--data", "data/customers.csv", "--output", "/app/output"]
