# Docker image for testing Kubescape payloads
# This image includes Kubescape and network tools for callback verification.

FROM alpine:3.19

# Install network tools and Kubescape
RUN apk add --no-cache curl wget bash git && \
    curl -s https://raw.githubusercontent.com/kubescape/kubescape/master/install.sh | /bin/bash

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
