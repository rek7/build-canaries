# Docker image for testing Groovy payloads
# This image includes Groovy and network tools for callback verification.

FROM groovy:4.0-jdk17-alpine

# Install network tools
USER root
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
