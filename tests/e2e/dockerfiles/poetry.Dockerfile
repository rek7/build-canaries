# Docker image for testing Poetry payloads
# This image includes Python, Poetry, and network tools for callback verification.

FROM python:3.11-alpine

# Install curl, wget, and build tools for beacon callbacks
RUN apk add --no-cache curl wget git bash build-base libffi-dev

# Install poetry
RUN pip install poetry

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
