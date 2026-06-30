# Docker image for testing Maven payloads
# This image includes Maven, Java, and network tools for callback verification.

FROM maven:3.9-eclipse-temurin-17-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
