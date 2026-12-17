"""Unit tests for conversation access tokens."""

from app.core.security import generate_token, hash_token, verify_token


def test_generated_tokens_are_long_and_unique():
    tokens = {generate_token() for _ in range(100)}

    assert len(tokens) == 100
    assert all(len(token) >= 43 for token in tokens)  # 32 random bytes, base64url


def test_hash_is_deterministic_and_does_not_contain_token():
    token = generate_token()

    assert hash_token(token) == hash_token(token)
    assert token not in hash_token(token)
    assert len(hash_token(token)) == 64  # SHA-256 in hex


def test_verify_token_accepts_correct_and_rejects_wrong_token():
    token = generate_token()
    stored_hash = hash_token(token)

    assert verify_token(token, stored_hash) is True
    assert verify_token(generate_token(), stored_hash) is False
