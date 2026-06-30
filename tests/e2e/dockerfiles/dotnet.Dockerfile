# Docker image for testing .NET payloads
FROM mcr.microsoft.com/dotnet/sdk:8.0-alpine

# Install curl, wget and git
RUN apk add --no-cache curl wget git bash

WORKDIR /workspace
CMD ["sh"]
