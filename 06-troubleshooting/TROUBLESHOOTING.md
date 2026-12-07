# Troubleshooting

- Engine not running: start Docker Desktop and retry `docker version`.
- Build cannot find files: run build from repo root; final `.` is build context.
- Output missing: check bind mount path and that training completed.
- Prediction says model missing: train first and mount output folder.
- Port conflict: map another host port, e.g. `-p 8081:80`.
- Container exited: finite training job is expected to exit; inspect `docker ps -a` and logs if it failed.
- Push denied: check login, namespace, repository permissions. Never share token.
