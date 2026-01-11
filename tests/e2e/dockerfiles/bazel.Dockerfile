# Docker image for testing Bazel payloads
# This image includes Bazel and network tools for callback verification.

FROM gcr.io/bazel-public/bazel:latest

USER root

# Install network tools
RUN apt-get update && apt-get install -y curl wget git && rm -rf /var/lib/apt/lists/*

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["bash"]
