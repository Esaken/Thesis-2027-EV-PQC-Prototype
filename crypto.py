"""Cryptographic primitives used by the EV-PQC prototype."""

from __future__ import annotations

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


class CryptoProvider:
    """A classical-RSA implementation used as the prototype baseline."""

    def generate_keypair(self) -> tuple[rsa.RSAPublicKey, rsa.RSAPrivateKey]:
        private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        return private_key.public_key(), private_key

    def sign(self, message: bytes, private_key: rsa.RSAPrivateKey) -> bytes:
        return private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )

    def verify(
        self,
        message: bytes,
        signature: bytes,
        public_key: rsa.RSAPublicKey,
    ) -> bool:
        try:
            public_key.verify(
                signature,
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH,
                ),
                hashes.SHA256(),
            )
            return True
        except Exception:
            return False

    def serialize_public_key(self, public_key: rsa.RSAPublicKey) -> str:
        return public_key.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("ascii")

    def deserialize_public_key(self, data: str) -> rsa.RSAPublicKey:
        public_key = serialization.load_pem_public_key(data.encode("ascii"))
        if not isinstance(public_key, rsa.RSAPublicKey):
            raise ValueError("Only RSA public keys are supported")
        return public_key

