# Docker image for testing cargo/Rust payloads
# This image includes Rust, cargo, and network tools for callback verification.

FROM rust:1.75-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git musl-dev

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
