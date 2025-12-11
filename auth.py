# auth.py
import os
import hashlib
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
import jwt

# Use bcrypt_sha256 (pre-hashes with SHA-256) to avoid bcrypt's 72-byte limit.
pwd_ctx = CryptContext(schemes=["bcrypt_sha256", "bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("JWT_SECRET", "change-this-secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

security = HTTPBearer()


def _prehash_password(password: str) -> str:
    if password is None:
        raise ValueError("Password cannot be None")
    # SHA-256 hex digest (pre-hash) -> safe length for bcrypt
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def hash_password(password: str) -> str:
    safe_pw = _prehash_password(password)
    return pwd_ctx.hash(safe_pw)


def verify_password(plain: str, hashed: str) -> bool:
    if plain is None or hashed is None:
        return False
    safe_pw = _prehash_password(plain)
    return pwd_ctx.verify(safe_pw, hashed)


def create_access_token(data: dict, expires_delta: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def jwt_required(func):
    from functools import wraps
    from fastapi import Depends as _Depends

    @wraps(func)
    def wrapper(*args, token_data=_Depends(decode_token), **kwargs):
        return func(*args, token_data=token_data, **kwargs)

    return wrapper
