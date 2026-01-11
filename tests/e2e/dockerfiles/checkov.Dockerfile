# Docker image for testing Checkov payloads
# This image includes Checkov and network tools for callback verification.

FROM bridgecrew/checkov:latest

USER root

# Install network tools
RUN apt-get update && apt-get install -y curl wget git && rm -rf /var/lib/apt/lists/* || \
    apk add --no-cache curl wget git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
