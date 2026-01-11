# Docker image for testing Meson build system payloads
FROM python:3.11-alpine

# Install meson, ninja, gcc and tools
RUN pip install --no-cache-dir meson ninja && \
    apk add --no-cache gcc g++ musl-dev curl wget git bash

WORKDIR /workspace
CMD ["sh"]
