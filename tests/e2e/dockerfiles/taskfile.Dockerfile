# Docker image for testing Taskfile payloads
FROM alpine:3.19

# Install task (go-task), curl, wget and git
RUN apk add --no-cache go-task curl wget git bash

WORKDIR /workspace
CMD ["sh"]
