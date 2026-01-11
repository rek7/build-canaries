# Docker image for testing Conda payloads
# This image includes Conda/Miniconda and network tools for callback verification.

FROM continuumio/miniconda3:latest

# Install network tools
RUN apt-get update && apt-get install -y curl wget git && rm -rf /var/lib/apt/lists/*

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["bash"]
