"""
HTTP callback server for verifying payload execution.

This module provides a simple HTTP server that records incoming requests,
allowing tests to verify that payloads successfully triggered callbacks.
"""
import logging
import threading
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


@dataclass
class CallbackRecord:
    """Record of a received callback."""

    path: str
    method: str
    timestamp: float
    source_ip: str
    headers: dict = field(default_factory=dict)


class CallbackHandler(BaseHTTPRequestHandler):
    """HTTP request handler that records all incoming requests."""

    def log_message(self, format: str, *args) -> None:
        """Suppress default logging to avoid cluttering test output."""
        pass

    def _record_request(self) -> None:
        """Record the incoming request to the server's callback list."""
        record = CallbackRecord(
            path=self.path,
            method=self.command,
            timestamp=time.time(),
            source_ip=self.client_address[0],
            headers=dict(self.headers),
        )
        self.server.callbacks.append(record)  # type: ignore
        logger.debug(f"Received callback: {self.command} {self.path}")

    def do_GET(self) -> None:
        """Handle GET requests."""
        self._record_request()
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")

    def do_POST(self) -> None:
        """Handle POST requests."""
        self._record_request()
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self) -> None:
        """Handle HEAD requests."""
        self._record_request()
        self.send_response(200)
        self.end_headers()


class CallbackServer:
    """
    HTTP server for receiving and recording payload callbacks.

    Usage:
        server = CallbackServer(port=8888)
        server.start()

        # ... run payload that makes HTTP request to server ...

        # Check if callback was received
        if server.has_callback_matching("npm-preinstall"):
            print("Payload executed successfully!")

        server.stop()
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 8888):
        """
        Initialize the callback server.

        Args:
            host: Host to bind to (default: 0.0.0.0 for Docker accessibility)
            port: Port to listen on
        """
        self.host = host
        self.port = port
        self.server: Optional[HTTPServer] = None
        self.thread: Optional[threading.Thread] = None
        self.callbacks: list[CallbackRecord] = []

    def start(self) -> None:
        """Start the callback server in a background thread."""
        self.server = HTTPServer((self.host, self.port), CallbackHandler)
        self.server.callbacks = self.callbacks  # type: ignore

        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        logger.info(f"Callback server started on {self.host}:{self.port}")

    def stop(self) -> None:
        """Stop the callback server."""
        if self.server:
            self.server.shutdown()
            self.server = None
        if self.thread:
            self.thread.join(timeout=5)
            self.thread = None
        logger.info("Callback server stopped")

    def clear(self) -> None:
        """Clear all recorded callbacks."""
        self.callbacks.clear()

    def get_callbacks(self) -> list[CallbackRecord]:
        """Get all recorded callbacks."""
        return list(self.callbacks)

    def has_callback_matching(self, pattern: str) -> bool:
        """
        Check if any callback path contains the given pattern.

        Args:
            pattern: String pattern to search for in callback paths

        Returns:
            True if a matching callback was found
        """
        return any(pattern in cb.path for cb in self.callbacks)

    def wait_for_callback(
        self,
        pattern: str,
        timeout: float = 10.0,
        poll_interval: float = 0.1,
    ) -> bool:
        """
        Wait for a callback matching the pattern to be received.

        Args:
            pattern: String pattern to search for in callback paths
            timeout: Maximum time to wait in seconds
            poll_interval: How often to check for callbacks

        Returns:
            True if a matching callback was received within the timeout
        """
        start = time.time()
        while time.time() - start < timeout:
            if self.has_callback_matching(pattern):
                return True
            time.sleep(poll_interval)
        return False

    def get_beacon_url(self, category: str, name: str, run_id: str = "test") -> str:
        """
        Generate a beacon URL that will route to this server.

        The URL format matches the standard beacon format used by payloads,
        but routes to the callback server for testing.

        Args:
            category: Payload category (e.g., "npm")
            name: Payload name (e.g., "preinstall")
            run_id: Run identifier (default: "test")

        Returns:
            URL string like http://host:port/npm-preinstall-test
        """
        return f"http://host.docker.internal:{self.port}/{category}-{name}-{run_id}"

    @property
    def base_domain(self) -> str:
        """
        Get the base domain for beacon configuration.

        Returns a domain that will route requests to this callback server
        when used inside Docker containers.
        """
        return f"host.docker.internal:{self.port}"


def create_test_beacon_config(callback_server: CallbackServer) -> "BeaconConfig":
    """
    Create a BeaconConfig that routes callbacks to the test server.

    Args:
        callback_server: The callback server instance

    Returns:
        BeaconConfig configured to use the callback server
    """
    from build_canary import BeaconConfig

    # Use a modified command that ensures the request goes to our server
    # The beacon URL will have the format: http://category-name-runid.host.docker.internal:port
    return BeaconConfig(
        base_domain=callback_server.base_domain,
        run_id="e2etest",
        command="curl -s -o /dev/null {url} || wget -q -O /dev/null {url} || true",
        scheme="http",
    )
