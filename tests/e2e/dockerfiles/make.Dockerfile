# Docker image for testing make/Makefile payloads
# This image includes make and network tools for callback verification.

FROM alpine:3.19

# Install make, curl, and wget for beacon callbacks
RUN apk add --no-cache make curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
