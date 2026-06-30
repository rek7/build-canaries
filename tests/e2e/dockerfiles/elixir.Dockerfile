# Docker image for testing Elixir/Mix payloads
FROM elixir:1.15-alpine

# Install curl, wget and git
RUN apk add --no-cache curl wget git bash

WORKDIR /workspace
CMD ["sh"]
