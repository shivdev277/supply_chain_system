"""
Cryptographic helpers — checksum verification for downloaded package artifacts.
All hashing operations must use SHA-256 or stronger.
"""

import hashlib


def sha256_of_bytes(data: bytes) -> str:
    """Return the hex-encoded SHA-256 digest of a byte string."""
    return hashlib.sha256(data).hexdigest()


def verify_sha256(data: bytes, expected_hex: str) -> bool:
    """
    Return True if the SHA-256 of `data` matches `expected_hex`.
    Comparison is done in constant time to prevent timing attacks.
    """
    actual = sha256_of_bytes(data)
    return hmac_compare(actual, expected_hex)


def hmac_compare(a: str, b: str) -> bool:
    """Constant-time string comparison to mitigate timing side-channels."""
    import hmac as _hmac
    return _hmac.compare_digest(a.lower(), b.lower())
