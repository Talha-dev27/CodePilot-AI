import base64
import hashlib
import secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def new_state() -> str:
    return secrets.token_urlsafe(32)


def state_digest(state: str) -> str:
    return hashlib.sha256(state.encode()).hexdigest()


def encrypt_token(token: str, key: str) -> bytes:
    raw_key = base64.urlsafe_b64decode(key + "=" * (-len(key) % 4))
    if len(raw_key) != 32:
        raise ValueError("TOKEN_ENCRYPTION_KEY must decode to 32 bytes")
    nonce = secrets.token_bytes(12)
    return nonce + AESGCM(raw_key).encrypt(nonce, token.encode(), None)


def decrypt_token(ciphertext: bytes, key: str) -> str:
    raw_key = base64.urlsafe_b64decode(key + "=" * (-len(key) % 4))
    if len(raw_key) != 32 or len(ciphertext) < 29:
        raise ValueError("Invalid encryption key or ciphertext")
    return AESGCM(raw_key).decrypt(ciphertext[:12], ciphertext[12:], None).decode()
