# Docker image for testing detect-secrets payloads
# This image includes detect-secrets and network tools for callback verification.

FROM python:3.11-alpine

# Install network tools and detect-secrets
RUN apk add --no-cache curl wget bash git && \
    pip install --no-cache-dir detect-secrets

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
