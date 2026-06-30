"""Pytest fixtures for Attribute Sensor Helper tests."""
import pytest
import socket

# This fixture is required to load custom components in tests
@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations."""
    yield

# Save the original, unmocked Python socket class at module import time
original_socket_class = socket.socket

# Custom socketpair implementation using the raw unmocked socket class
def patched_socketpair(family=socket.AF_INET, type=socket.SOCK_STREAM, proto=0):
    """A socketpair implementation for Windows that bypasses pytest-socket."""
    current_socket = socket.socket
    socket.socket = original_socket_class
    try:
        # Create listening server socket
        server = socket.socket(family, type, proto)
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        
        # Create client socket and connect
        client = socket.socket(family, type, proto)
        client.setblocking(False)
        try:
            client.connect(("127.0.0.1", port))
        except BlockingIOError:
            pass
            
        # Accept client connection on server
        server_conn, _ = server.accept()
        client.setblocking(True)
        server.close()
        
        return client, server_conn
    finally:
        socket.socket = current_socket

# Patch socketpair globally
socket.socketpair = patched_socketpair
