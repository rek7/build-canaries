# Docker image for testing Scala/sbt payloads
FROM sbtscala/scala-sbt:eclipse-temurin-17.0.4_1.7.1_3.2.0

# Install curl, wget and git
USER root
RUN apt-get update && apt-get install -y curl wget git && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
CMD ["sh"]
