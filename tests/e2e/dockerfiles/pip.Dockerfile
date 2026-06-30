# Docker image for testing pip/Python payloads
# This image includes Python, pip, and network tools for callback verification.

FROM python:3.11-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git

# Create workspace directory
WORKDIR /workspace

# Upgrade pip to latest version
RUN pip install --upgrade pip setuptools wheel

# Default command - can be overridden
CMD ["sh"]
