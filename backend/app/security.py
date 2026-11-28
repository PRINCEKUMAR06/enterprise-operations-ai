import os
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError, VerificationError

_password_hasher = PasswordHasher()
ALGORITHM = "HS256"

def hash_password(password: str) -> str:
    return _password_hasher.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    try:
        return _password_hasher.verify(hashed, password)
    except (InvalidHashError, VerifyMismatchError, VerificationError):
        return False

def create_access_token(user_id: int, role: str) -> str:
    secret = os.getenv("JWT_SECRET", "local-development-secret-change-before-deploy")
    expiry = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "role": role, "iat": now, "exp": now + timedelta(minutes=expiry)}
    return jwt.encode(payload, secret, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    secret = os.getenv("JWT_SECRET", "local-development-secret-change-before-deploy")
    return jwt.decode(token, secret, algorithms=[ALGORITHM])
