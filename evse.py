"""Electric vehicle supply equipment (EVSE) prototype."""

from __future__ import annotations

import json
import socket
from dataclasses import dataclass, field
from time import perf_counter

from crypto import CryptoProvider
from logger import get_logger, record_authentication_result


@dataclass
class EVSE:
    """Represent the EVSE endpoint that authenticates an EV."""

    evse_id: str
    approved_sessions: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.crypto = CryptoProvider()
        self.logger = get_logger(self.evse_id)

    def authenticate(self, request: dict[str, str]) -> bool:
        """Verify an EV authentication request using its signature."""
        try:
            public_key = self.crypto.deserialize_public_key(request["public_key"])
            nonce = bytes.fromhex(request["nonce"])
            signature = bytes.fromhex(request["signature"])
            valid = self.crypto.verify(nonce, signature, public_key)
        except (KeyError, ValueError):
            valid = False

        if valid:
            self.approved_sessions.append(request["ev_id"])
            self.logger.info("Authenticated EV %s", request["ev_id"])
        else:
            self.logger.warning("Authentication failed")
        return valid

    def ask_management_server(
        self,
        ev_id: str,
        host: str = "127.0.0.1",
        port: int = 5001,
    ) -> dict[str, object]:
        """Ask the central management server whether an EV ID is registered."""
        request = {"ev_id": ev_id}
        with socket.create_connection((host, port), timeout=5) as connection:
            connection.sendall((json.dumps(request) + "\n").encode("utf-8"))
            with connection.makefile("r", encoding="utf-8") as response_stream:
                response_line = response_stream.readline()

        if not response_line:
            raise ConnectionError("Management server closed the connection without replying")
        return json.loads(response_line)

    def serve(self, host: str = "127.0.0.1", port: int = 5000) -> None:
        """Listen for EV requests, check IDs with management, and reply."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind((host, port))
            listener.listen()
            self.logger.info("Listening for EV messages on %s:%s", host, port)
            print("Press Ctrl+C to stop the EVSE.")

            while True:
                connection, address = listener.accept()
                with connection:
                    started = perf_counter()
                    self.logger.info("Connection from %s:%s", *address)
                    with connection.makefile("r", encoding="utf-8") as request_stream:
                        request_line = request_stream.readline()

                    ev_id = ""
                    try:
                        request = json.loads(request_line)
                        ev_id = request["ev_id"]
                        message = request["message"]
                        if not isinstance(ev_id, str) or not ev_id:
                            raise ValueError("EV ID must be a non-empty string")
                    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                        reply = {
                            "status": "error",
                            "message": "Request must contain an EV ID and message",
                        }
                        self.logger.warning("Received a malformed EV request")
                    else:
                        self.logger.info("Received from %s: %s", ev_id, message)
                        try:
                            authorization = self.ask_management_server(ev_id)
                            if authorization.get("authorized") is True:
                                reply = {
                                    "status": "accepted",
                                    "message": "EV is registered and may proceed",
                                }
                                self.logger.info("Authorization accepted for %s", ev_id)
                            else:
                                reply = {
                                    "status": "rejected",
                                    "message": "EV is not registered",
                                }
                                self.logger.warning("Authorization rejected for %s", ev_id)
                        except (OSError, json.JSONDecodeError, AttributeError):
                            reply = {
                                "status": "unavailable",
                                "message": "Could not get an authorization decision",
                            }
                            self.logger.error("Management server could not be reached")

                    elapsed_ms = (perf_counter() - started) * 1000
                    self.logger.info("Request completed in %.2f ms", elapsed_ms)
                    try:
                        record_authentication_result(
                            evse_id=self.evse_id,
                            ev_id=ev_id,
                            status=str(reply["status"]),
                            response_time_ms=elapsed_ms,
                            message=str(reply["message"]),
                        )
                    except OSError:
                        self.logger.exception("Could not save the result to the CSV file")
                    connection.sendall((json.dumps(reply) + "\n").encode("utf-8"))


def main() -> None:
    evse = EVSE(evse_id="EVSE-001")
    try:
        evse.serve()
    except KeyboardInterrupt:
        print("\nEVSE stopped.")


if __name__ == "__main__":
    main()
