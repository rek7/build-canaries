# Docker image for testing Gitleaks payloads
# This image includes Gitleaks and network tools for callback verification.

FROM alpine:3.19

# Install network tools and Gitleaks
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://github.com/gitleaks/gitleaks/releases/download/v8.18.1/gitleaks_8.18.1_linux_x64.tar.gz | tar xz -C /usr/local/bin gitleaks

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
