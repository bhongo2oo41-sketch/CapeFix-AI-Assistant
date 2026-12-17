"""Access tokens for anonymous chat conversations.

Customers don't log in, so each conversation gets a random secret token.
The browser keeps the token; the database keeps only its SHA-256 hash, so a
database leak does not reveal tokens that could be used to read chats.

SHA-256 (rather than a slow password hash like bcrypt) is appropriate here:
the token is 256 bits of randomness, so it cannot be brute-forced. Slow hashes
exist to protect *human-chosen*, guessable passwords.
"""

import hashlib
import hmac
import secrets


def generate_token() -> str:
    """Return a new URL-safe token with 256 bits of randomness."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def verify_token(token: str, expected_hash: str) -> bool:
    """Check a token against a stored hash in constant time.

    ``hmac.compare_digest`` takes the same time whether the first or last
    character differs, so attackers cannot learn the hash from response timing.
    """
    return hmac.compare_digest(hash_token(token), expected_hash)
