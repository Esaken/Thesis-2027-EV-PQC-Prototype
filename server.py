"""Central management server for basic EV authorization."""

from __future__ import annotations

import json
import socket

from logger import get_logger


HOST = "127.0.0.1"
PORT = 5001
REGISTERED_EV_IDS = {"EV-001"}
logger = get_logger("ManagementServer")


def handle_connection(connection: socket.socket) -> None:
    """Read an EV ID and reply with its authorization decision."""
    with connection.makefile("r", encoding="utf-8") as request_stream:
        request_line = request_stream.readline()

    try:
        request = json.loads(request_line)
        ev_id = request["ev_id"]
        if not isinstance(ev_id, str) or not ev_id:
            raise ValueError("EV ID must be a non-empty string")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        response = {"authorized": False, "message": "Invalid authorization request"}
        logger.warning("Rejected a malformed authorization request")
    else:
        authorized = ev_id in REGISTERED_EV_IDS
        response = {
            "authorized": authorized,
            "message": "EV is registered" if authorized else "EV is not registered",
        }
        if authorized:
            logger.info("Authorized EV %s", ev_id)
        else:
            logger.warning("Rejected unregistered EV %s", ev_id)

    connection.sendall((json.dumps(response) + "\n").encode("utf-8"))


def serve(host: str = HOST, port: int = PORT) -> None:
    """Listen for authorization requests from the EVSE."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((host, port))
        listener.listen()
        logger.info("Management server listening on %s:%s", host, port)
        print("Press Ctrl+C to stop the management server.")

        while True:
            connection, address = listener.accept()
            with connection:
                logger.info("Authorization request from %s:%s", *address)
                handle_connection(connection)


def main() -> None:
    try:
        serve()
    except KeyboardInterrupt:
        print("\nManagement server stopped.")


if __name__ == "__main__":
    main()
