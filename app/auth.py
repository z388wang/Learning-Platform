from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.security import decode_access_token

# tokenUrl is what puts the "Authorize" button in /docs, pointed at the login
# route, so Swagger can log in and attach the token for you.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def _credentials_error() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """Resolve the bearer token to a real user, or reject the request."""
    user_id = decode_access_token(token)
    if user_id is None:
        raise _credentials_error()

    user = db.get(models.User, user_id)
    if user is None:
        # Correctly signed token for an account that has since been deleted.
        raise _credentials_error()

    return user
