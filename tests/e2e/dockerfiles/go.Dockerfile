# Docker image for testing Go payloads
# This image includes Go and network tools for callback verification.

FROM golang:1.21-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
