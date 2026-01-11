# Docker image for testing Apache Ant payloads
FROM eclipse-temurin:17-jdk-alpine

# Install ant, curl, wget and git
RUN apk add --no-cache apache-ant curl wget git bash

WORKDIR /workspace
CMD ["sh"]
