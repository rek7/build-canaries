# Docker image for testing Grype payloads
# This image includes Grype and network tools for callback verification.

FROM anchore/grype:latest

USER root

# The grype image is based on busybox, install from Alpine
FROM alpine:3.19

# Install Grype and network tools
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
