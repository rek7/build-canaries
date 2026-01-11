# Docker image for testing Semgrep payloads
# This image includes Semgrep and network tools for callback verification.

FROM semgrep/semgrep:latest

USER root

# Install network tools (semgrep image is based on Alpine)
RUN apk add --no-cache curl wget bash git || apt-get update && apt-get install -y curl wget git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
