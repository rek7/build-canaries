# Docker image for testing Gradle payloads
# This image includes Java, Gradle, and network tools for callback verification.

FROM gradle:8-jdk17-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
