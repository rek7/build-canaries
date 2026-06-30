#!/bin/bash
# Install dependencies for 'canary discover' command

set -e

echo "Installing discover dependencies..."
poetry install

echo "Installing Playwright browser..."
poetry run playwright install chromium

echo "Done! You can now run: poetry run canary discover --url <docs-url> --dry-run"
