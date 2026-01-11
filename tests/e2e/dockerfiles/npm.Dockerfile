# Docker image for testing npm/Node.js payloads
# This image includes Node.js, npm, and network tools for callback verification.

FROM node:20-alpine

# Install curl and wget for beacon callbacks
RUN apk add --no-cache curl wget git

# Create workspace directory
WORKDIR /workspace

# Set npm to allow running lifecycle scripts
# (Some security-conscious defaults might disable them)
RUN npm config set ignore-scripts false

# Default command - can be overridden
CMD ["sh"]
