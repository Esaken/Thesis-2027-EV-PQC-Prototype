from crypto import CryptoProvider


def test_rsa_signature_round_trip() -> None:
    crypto = CryptoProvider()
    public_key, private_key = crypto.generate_keypair()
    message = b"EV charging authentication"

    signature = crypto.sign(message, private_key)

    assert crypto.verify(message, signature, public_key)


def test_tampered_message_fails_verification() -> None:
    crypto = CryptoProvider()
    public_key, private_key = crypto.generate_keypair()

    signature = crypto.sign(b"original message", private_key)

    assert not crypto.verify(b"tampered message", signature, public_key)

