# Docker image for testing Safety Python dependency checker payloads
# This image includes Safety CLI and network tools for callback verification.

FROM python:3.11-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git

# Create workspace directory
WORKDIR /workspace

# Upgrade pip and install safety
RUN pip install --upgrade pip setuptools wheel safety

# Default command - can be overridden
CMD ["sh"]
