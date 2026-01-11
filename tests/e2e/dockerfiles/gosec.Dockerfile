# Docker image for testing Gosec security scanner payloads
# This image includes Gosec and network tools for callback verification.

FROM golang:1.21-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git bash

# Install gosec
RUN go install github.com/securego/gosec/v2/cmd/gosec@latest

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
