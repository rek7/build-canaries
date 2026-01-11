# Docker image for testing Deno payloads
# This image includes Deno runtime and network tools for callback verification.

FROM denoland/deno:alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
