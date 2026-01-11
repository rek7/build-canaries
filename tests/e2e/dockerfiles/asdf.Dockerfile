# Docker image for testing asdf payloads
# This image includes asdf version manager and network tools for callback verification.

FROM alpine:3.19

# Install dependencies for asdf
RUN apk add --no-cache bash curl wget git coreutils

# Install asdf
RUN git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.14.0

# Set up asdf in bash profile
RUN echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc

# Create workspace directory
WORKDIR /workspace

# Default command - can be overridden
CMD ["bash"]
