# Docker image for testing Conan payloads
# This image includes Conan C++ package manager and network tools for callback verification.

FROM python:3.11-alpine

# Install build dependencies and network tools
RUN apk add --no-cache bash curl wget git gcc g++ cmake make

# Install Conan
RUN pip install conan

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
