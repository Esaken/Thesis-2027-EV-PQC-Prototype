"""Electric vehicle (EV) client prototype."""

from __future__ import annotations

import argparse
import json
import socket
from dataclasses import dataclass

from crypto import CryptoProvider
from logger import get_logger


@dataclass
class EV:
    """Represent an EV participating in a charging session."""

    ev_id: str

    def __post_init__(self) -> None:
        self.crypto = CryptoProvider()
        self.logger = get_logger(self.ev_id)
        self.public_key, self.private_key = self.crypto.generate_keypair()

    def create_auth_request(self, nonce: bytes) -> dict[str, str]:
        """Create a signed authentication request."""
        signature = self.crypto.sign(nonce, self.private_key)
        return {
            "ev_id": self.ev_id,
            "nonce": nonce.hex(),
            "public_key": self.crypto.serialize_public_key(self.public_key),
            "signature": signature.hex(),
        }

    def send_message(self, host: str = "127.0.0.1", port: int = 5000) -> dict[str, object]:
        """Send an EV ID to the EVSE over TCP and return its response."""
        request = {"ev_id": self.ev_id, "message": "Hello, EVSE!"}
        with socket.create_connection((host, port), timeout=5) as connection:
            connection.sendall((json.dumps(request) + "\n").encode("utf-8"))
            with connection.makefile("r", encoding="utf-8") as response_stream:
                response_line = response_stream.readline()

        if not response_line:
            raise ConnectionError("EVSE closed the connection without replying")
        return json.loads(response_line)


def main() -> None:
    parser = argparse.ArgumentParser(description="Send a message to the EVSE.")
    parser.add_argument("ev_id", nargs="?", default="EV-001", help="vehicle ID (default: EV-001)")
    args = parser.parse_args()

    ev = EV(ev_id=args.ev_id)
    try:
        response = ev.send_message()
    except OSError as error:
        print(f"Could not reach a required server: {error}")
        print("Start server.py and evse.py in separate terminals first.")
        return

    print(f"EV sent a request: {ev.ev_id}")
    print(f"EVSE decision: {response.get('status', 'unknown')}")
    print(f"EVSE reply: {response.get('message', 'No message in response')}")


if __name__ == "__main__":
    main()
