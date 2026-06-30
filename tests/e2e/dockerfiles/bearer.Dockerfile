# Docker image for testing Bearer security scanner payloads
# This image includes Bearer CLI and network tools for callback verification.

FROM debian:bookworm-slim

# Install curl, wget, and dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    git \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Bearer CLI
RUN curl -sfL https://raw.githubusercontent.com/Bearer/bearer/main/contrib/install.sh | sh

# Add bearer to PATH
ENV PATH="/root/.bearer/bin:${PATH}"

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
