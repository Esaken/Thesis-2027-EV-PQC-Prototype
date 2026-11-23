"""Local simulation entry point for EV-EVSE authentication."""

from __future__ import annotations

import os

from ev import EV
from evse import EVSE


def run_simulation() -> None:
    ev = EV(ev_id="EV-001")
    evse = EVSE(evse_id="EVSE-001")
    nonce = os.urandom(32)

    request = ev.create_auth_request(nonce)
    authenticated = evse.authenticate(request)
    print(f"Authentication successful: {authenticated}")


if __name__ == "__main__":
    run_simulation()

