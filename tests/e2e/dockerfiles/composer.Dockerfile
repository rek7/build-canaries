# Docker image for testing composer/PHP payloads
# This image includes PHP, composer, and network tools for callback verification.

FROM composer:2

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
