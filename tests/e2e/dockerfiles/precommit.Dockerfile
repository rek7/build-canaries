# Docker image for testing pre-commit payloads
# This image includes pre-commit framework and network tools for callback verification.

FROM python:3.11-alpine

# Install dependencies
RUN apk add --no-cache bash curl wget git

# Install pre-commit
RUN pip install pre-commit

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
