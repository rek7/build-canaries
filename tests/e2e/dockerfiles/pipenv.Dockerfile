# Docker image for testing Pipenv payloads
FROM python:3.11-alpine

# Install pipenv, curl, wget and git
RUN pip install --no-cache-dir pipenv && \
    apk add --no-cache curl wget git bash

WORKDIR /workspace
CMD ["sh"]
