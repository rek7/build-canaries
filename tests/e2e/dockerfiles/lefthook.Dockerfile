# Docker image for testing lefthook payloads
# This image includes lefthook and network tools for callback verification.

FROM alpine:3.19

# Install dependencies
RUN apk add --no-cache bash curl wget git

# Install lefthook
RUN wget -qO- https://github.com/evilmartians/lefthook/releases/download/v1.6.1/lefthook_1.6.1_Linux_x86_64 -O /usr/local/bin/lefthook && \
    chmod +x /usr/local/bin/lefthook

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
