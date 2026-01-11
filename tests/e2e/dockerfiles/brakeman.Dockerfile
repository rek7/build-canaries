# Docker image for testing Brakeman payloads
# This image includes Brakeman and network tools for callback verification.

FROM ruby:3.2-alpine

# Install network tools and Brakeman
RUN apk add --no-cache curl wget bash git build-base && \
    gem install brakeman --no-document

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
