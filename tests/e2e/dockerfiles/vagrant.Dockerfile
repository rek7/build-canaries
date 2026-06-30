# Docker image for testing Vagrant payloads
# This image includes Ruby for Vagrantfile parsing and network tools for callback verification.

FROM ruby:3.2-alpine

# Install dependencies
RUN apk add --no-cache bash curl wget git

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
