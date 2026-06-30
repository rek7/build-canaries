# Docker image for testing mise payloads
# This image includes mise version manager and network tools for callback verification.

FROM alpine:3.19

# Install dependencies
RUN apk add --no-cache bash curl wget git coreutils

# Install mise
RUN curl https://mise.run | sh
ENV PATH="/root/.local/bin:$PATH"

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["bash"]
