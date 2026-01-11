# Docker image for testing Polaris payloads
# This image includes Polaris and network tools for callback verification.

FROM alpine:3.19

# Install network tools and Polaris
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://github.com/FairwindsOps/polaris/releases/download/8.5.4/polaris_linux_amd64.tar.gz | tar xz -C /usr/local/bin polaris

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
