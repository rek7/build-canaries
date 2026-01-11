# Docker image for testing tfsec payloads
# This image includes tfsec and network tools for callback verification.

FROM alpine:3.19

# Install network tools and tfsec
RUN apk add --no-cache curl wget bash git && \
    wget -qO /usr/local/bin/tfsec https://github.com/aquasecurity/tfsec/releases/download/v1.28.4/tfsec-linux-amd64 && \
    chmod +x /usr/local/bin/tfsec

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
