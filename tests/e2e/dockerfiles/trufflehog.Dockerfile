# Docker image for testing TruffleHog payloads
# This image includes TruffleHog and network tools for callback verification.

FROM alpine:3.19

# Install network tools and TruffleHog
RUN apk add --no-cache curl wget bash git && \
    wget -qO- https://github.com/trufflesecurity/trufflehog/releases/download/v3.63.5/trufflehog_3.63.5_linux_amd64.tar.gz | tar xz -C /usr/local/bin trufflehog

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
