from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.auth.security import read_access_token
from app.core.database import get_db
from app.users.models import User

UNIT = "Unit"
CONTROL_OFFICER = "Control Officer"
STORE_KEEPER = "Store Keeper"
OPERATIONS = "Operations"
ADMIN = "Admin"
ALL_ROLES = (UNIT, CONTROL_OFFICER, STORE_KEEPER, OPERATIONS, ADMIN)

_bearer = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(token: str = Depends(_bearer), db: Session = Depends(get_db)) -> User:
    username = read_access_token(token)
    # The role is read from the database each time, so a change applies immediately
    user = db.query(User).filter(User.username == username).first() if username else None
    if not user or not user.role:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please sign in",
                            headers={"WWW-Authenticate": "Bearer"})
    return user


def require(*roles: str):
    """Allow only these roles. Admin is always allowed."""

    def check(user: User = Depends(get_current_user)) -> User:
        if user.role.name not in (*roles, ADMIN):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"This needs the role: {' or '.join(roles)}")
        return user

    return check
