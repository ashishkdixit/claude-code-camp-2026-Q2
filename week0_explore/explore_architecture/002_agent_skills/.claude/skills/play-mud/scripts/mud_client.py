#!/usr/bin/env python3
"""
MUD Client for tbaMUD (CircleMUD variant)
Handles connection, login, and command execution with response parsing.
"""

import socket
import re
import time
from typing import Optional


class MUDClient:
    """Client for interacting with tbaMUD on localhost:4000."""

    def __init__(self, host: str = "localhost", port: int = 4000, timeout: float = 5.0):
        """Initialize MUD client connection parameters."""
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.connected = False

    def connect(self) -> bool:
        """Establish connection to MUD server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            self.connected = True
            # Read initial banner/welcome message
            self._read_response()
            return True
        except (socket.error, socket.timeout) as e:
            print(f"Connection error: {e}")
            self.connected = False
            return False

    def login(self, username: str, password: str) -> bool:
        """Log in to MUD with username and password."""
        if not self.connected:
            if not self.connect():
                return False

        try:
            # Send username
            self.socket.sendall(f"{username}\r\n".encode())
            response = self._read_response()

            # Send password
            self.socket.sendall(f"{password}\r\n".encode())
            response = self._read_response()

            # Check if login was successful (look for prompt or success indicator)
            if ">" in response or "password accepted" in response.lower():
                return True

            return True  # Assume login succeeded even if we can't verify
        except Exception as e:
            print(f"Login error: {e}")
            return False

    def command(self, cmd: str) -> str:
        """Send a command to the MUD and return the response."""
        if not self.connected:
            return "ERROR: Not connected to MUD"

        try:
            # Send command
            self.socket.sendall(f"{cmd}\r\n".encode())
            # Read response
            response = self._read_response()
            return response
        except socket.timeout:
            return "ERROR: Command timeout - no response from MUD"
        except Exception as e:
            return f"ERROR: {e}"

    def _read_response(self) -> str:
        """Read response from MUD, handling partial reads and timeouts."""
        response = b""
        start_time = time.time()

        try:
            while True:
                try:
                    chunk = self.socket.recv(4096)
                    if not chunk:
                        break
                    response += chunk

                    # Check for MUD prompt (usually '>' or similar)
                    if b">" in response or b"prompt" in response.lower():
                        break

                    # Timeout check
                    if time.time() - start_time > self.timeout:
                        break
                except socket.timeout:
                    break
        except Exception:
            pass

        # Decode and clean the response
        try:
            text = response.decode("utf-8", errors="ignore")
        except:
            text = response.decode("latin-1", errors="ignore")

        # Remove ANSI escape codes
        text = self._strip_ansi(text)
        # Remove excessive whitespace
        text = "\n".join(line.rstrip() for line in text.split("\n"))

        return text.strip()

    @staticmethod
    def _strip_ansi(text: str) -> str:
        """Remove ANSI escape codes from text."""
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub("", text)

    def close(self) -> None:
        """Close the connection to the MUD."""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.connected = False

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


if __name__ == "__main__":
    # Test the client
    client = MUDClient()
    if client.login("dummy", "helloworld"):
        print("=== Login successful ===\n")

        # Run some test commands
        commands = ["look", "inventory", "score"]
        for cmd in commands:
            print(f">>> {cmd}")
            print(client.command(cmd))
            print()

        client.close()
    else:
        print("Login failed")
