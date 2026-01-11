# Docker image for testing CMake payloads
# This image includes CMake and network tools for callback verification.

FROM alpine:3.19

# Install cmake, curl, wget and build tools
RUN apk add --no-cache cmake make gcc g++ curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
