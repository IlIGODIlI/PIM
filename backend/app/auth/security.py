from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings

ALGORITHM = "HS256"
_DUMMY_HASH = bcrypt.hashpw(b"no such user", bcrypt.gensalt())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str | None) -> bool:
    """Do the same work for unknown users, so timing doesn't reveal who exists."""
    encoded = password.encode()
    if len(encoded) > 72:  # bcrypt's limit
        return False
    matches = bcrypt.checkpw(encoded, hashed.encode() if hashed else _DUMMY_HASH)
    return matches and hashed is not None


def create_access_token(username: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": username, "exp": expires}, settings.SECRET_KEY, algorithm=ALGORITHM)


def read_access_token(token: str) -> str | None:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM],
                          options={"require": ["exp", "sub"]})["sub"]
    except jwt.PyJWTError:
        return None
