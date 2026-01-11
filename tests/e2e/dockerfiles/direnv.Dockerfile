# Docker image for testing direnv payloads
FROM alpine:3.19

# Install direnv, bash, curl and tools
RUN apk add --no-cache direnv bash curl wget git

WORKDIR /workspace
CMD ["sh"]
