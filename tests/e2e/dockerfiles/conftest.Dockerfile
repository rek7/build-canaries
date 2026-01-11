# Docker image for testing Conftest payloads
# This image includes Conftest and network tools for callback verification.

FROM alpine:3.19

# Install network tools and Conftest
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://github.com/open-policy-agent/conftest/releases/download/v0.48.0/conftest_0.48.0_Linux_x86_64.tar.gz | tar xz -C /usr/local/bin conftest

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
