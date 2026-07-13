import os
import secrets

from fastapi import Header, HTTPException, status


def require_api_key(x_api_key: str = Header(default="")) -> None:
    """Reject the request unless it carries the shared API key.

    Fails closed: if API_KEY is unset the endpoint is unreachable rather than
    open, so a misconfigured deploy cannot silently expose the data.
    """
    # Read per-request rather than at import so tests can set the key.
    expected = os.getenv("API_KEY", "")

    # compare_digest takes the same time whether the first byte differs or the
    # last, which stops an attacker recovering the key one character at a time.
    if not expected or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
