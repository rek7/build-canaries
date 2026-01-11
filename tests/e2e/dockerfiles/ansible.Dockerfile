# Docker image for testing Ansible payloads
# This image includes Ansible and network tools for callback verification.

FROM alpine:3.19

# Install Python and Ansible
RUN apk add --no-cache python3 py3-pip curl wget git bash && \
    pip3 install --break-system-packages ansible

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["sh"]
