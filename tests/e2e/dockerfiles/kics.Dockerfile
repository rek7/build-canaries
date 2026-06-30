# Docker image for testing KICS payloads
# This image includes KICS and network tools for callback verification.

FROM checkmarx/kics:latest

USER root

# Install network tools
RUN apk add --no-cache curl wget bash git || apt-get update && apt-get install -y curl wget git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
