# Docker image for testing Hadolint payloads
# This image includes Hadolint and network tools for callback verification.

FROM hadolint/hadolint:latest-alpine

# Install network tools
RUN apk add --no-cache curl wget bash git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
