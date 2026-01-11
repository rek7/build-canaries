# Docker image for testing Trivy payloads
# This image includes Trivy and network tools for callback verification.

FROM aquasec/trivy:latest

USER root

# Install network tools
RUN apk add --no-cache curl wget bash git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
