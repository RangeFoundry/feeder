# Environment

All builds and tests run in the dev container (`.devcontainer/`).

| Component | Version | Source |
|---|---|---|
| Base image | `mcr.microsoft.com/devcontainers/python:3.14-bookworm`, pinned by digest in `.devcontainer/Dockerfile` | Microsoft dev container images |
| Python | 3.14 | base image tag |

Python packages: every pin in `requirements.txt` (the top-level ones also in `pyproject.toml`), the full lock with hashes in `pylock.toml`.

Git is used on the host.
