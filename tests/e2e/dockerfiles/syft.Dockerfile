# Docker image for testing Syft SBOM scanner payloads
# This image includes Syft and network tools for callback verification.

FROM alpine:3.19

# Install curl, wget, and dependencies
RUN apk add --no-cache curl wget git bash

# Install Syft
RUN curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b /usr/local/bin

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
