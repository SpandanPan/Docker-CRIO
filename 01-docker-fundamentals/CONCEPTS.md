# Docker fundamentals

- Dockerfile: text instructions for building an image.
- Image: packaged artifact used to create containers.
- Container: isolated process created from an image.
- Registry: stores/distributes images; Docker Hub is a popular registry.
- Tag: human-readable label such as `1.0.0`.
- Bind mount: maps a host path into a container.
- Port mapping: maps a host port to a container port.
- Build context: files Docker can access during build; final `.` in our build command means current repository folder.

A VM boots a guest OS. Containers share the host kernel and isolate processes/filesystems. Docker Desktop on Mac/Windows runs Linux containers through a managed Linux VM.

Docker does not replace Git, requirements.txt, model/data versioning, testing or ML pipeline correctness.
