import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer(auto_error=False)


def require_admin(
    request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]
) -> None:
    """Admin actions need `Authorization: Bearer <ADMIN_TOKEN>`; with no token configured they are disabled."""
    expected = request.app.state.settings.admin_token
    if expected is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin actions are disabled")
    if credentials is None or not secrets.compare_digest(
        credentials.credentials.encode(), expected.get_secret_value().encode()
    ):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Invalid or missing admin token", headers={"WWW-Authenticate": "Bearer"}
        )
