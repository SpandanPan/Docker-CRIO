# Student exercises

1. Open the CSV. Identify features and target. Why must target not be part of X?
2. Build `crio-ml-trainer:1.0.0`.
3. Run training with the output bind mount. Find model.joblib and metrics.json on your host.
4. Run predict.py using the saved model.
5. Explain `FROM`, `WORKDIR`, `COPY`, `RUN`, `ENV` and `CMD`.
6. Explain why requirements are copied before source code.
7. Tag the image as `1.0.0` and `latest`. Are these separate builds?
8. Push and pull the explicit `1.0.0` tag.
9. What is the difference between a tag and a digest?
