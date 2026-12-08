from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security.tokens import JWTTokenProvider

bearer_scheme = HTTPBearer(auto_error=False)

_token_provider = JWTTokenProvider()


def get_token_provider() -> JWTTokenProvider:
    return _token_provider


async def require_staff(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    tokens: JWTTokenProvider = Depends(get_token_provider),
) -> None:
    payload = None
    if credentials is not None:
        payload = tokens.decode(credentials.credentials, expected_type="access")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not payload.get("is_staff"):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Staff only")
