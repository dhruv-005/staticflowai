"""StaticFlowAI Security Helpers"""

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

password_hasher = PasswordHasher()


def verify_password_hash(hashed: str, plain: str) -> bool:
    """Verify a password against its hash."""
    try:
        password_hasher.verify(hashed, plain)
        return True
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def get_password_hash(plain: str) -> str:
    """Hash a plaintext password."""
    return password_hasher.hash(plain)