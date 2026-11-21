"""Electric vehicle (EV) client prototype."""

from __future__ import annotations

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

