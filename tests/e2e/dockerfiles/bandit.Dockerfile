# Docker image for testing Bandit payloads
# This image includes Bandit and network tools for callback verification.

FROM python:3.11-alpine

# Install network tools and Bandit
RUN apk add --no-cache curl wget bash git && \
    pip install --no-cache-dir bandit

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
