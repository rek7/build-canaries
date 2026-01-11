# Docker image for testing Swift payloads
# This image includes Swift and network tools for callback verification.

FROM swift:5.9-jammy

# Install network tools
RUN apt-get update && apt-get install -y curl wget git && rm -rf /var/lib/apt/lists/*

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["bash"]
