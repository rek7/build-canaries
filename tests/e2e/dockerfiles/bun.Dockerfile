# Docker image for testing Bun payloads
# This image includes Bun runtime and network tools for callback verification.

FROM oven/bun:alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
