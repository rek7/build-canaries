# Docker image for testing Terrascan payloads
# This image includes Terrascan and network tools for callback verification.

FROM alpine:3.19

# Install network tools and Terrascan
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://github.com/tenable/terrascan/releases/download/v1.18.11/terrascan_1.18.11_Linux_x86_64.tar.gz | tar xz -C /usr/local/bin terrascan

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
