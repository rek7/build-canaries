# Docker image for testing Ruby/Bundler/Rake payloads
# This image includes Ruby, Bundler, Rake, and network tools for callback verification.

FROM ruby:3.2-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash build-base

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
