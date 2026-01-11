# Docker image for testing OPA payloads
# This image includes OPA and network tools for callback verification.

FROM alpine:3.19

# Install network tools and OPA
RUN apk add --no-cache curl wget bash git && \
    wget -qO /usr/local/bin/opa https://openpolicyagent.org/downloads/v0.60.0/opa_linux_amd64_static && \
    chmod +x /usr/local/bin/opa

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
