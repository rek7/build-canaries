# Docker image for testing Just task runner payloads
FROM alpine:3.19

# Install just, curl, wget and git
RUN apk add --no-cache just curl wget git bash

WORKDIR /workspace
CMD ["sh"]
