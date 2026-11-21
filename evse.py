"""Electric vehicle supply equipment (EVSE) prototype."""

from __future__ import annotations

from dataclasses import dataclass, field

from crypto import CryptoProvider
from logger import get_logger


@dataclass
class EVSE:
    """Represent the EVSE endpoint that authenticates an EV."""

    evse_id: str
    approved_sessions: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.crypto = CryptoProvider()
        self.logger = get_logger(self.evse_id)

    def authenticate(self, request: dict[str, str]) -> bool:
        """Verify an EV authentication request."""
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

