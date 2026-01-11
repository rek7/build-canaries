# Docker image for testing Horusec security scanner payloads
# This image includes Horusec CLI and network tools for callback verification.

FROM debian:bookworm-slim

# Install curl, wget, and dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    git \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Horusec CLI
RUN curl -fsSL https://raw.githubusercontent.com/ZupIT/horusec/main/deployments/scripts/install.sh | bash -s latest

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
