import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.core.security.tokens import JWTTokenProvider
from app.db.redis import RedisDep

bearer_scheme = HTTPBearer(auto_error=False)

_token_provider = JWTTokenProvider()


def get_token_provider() -> JWTTokenProvider:
    return _token_provider


async def get_token_payload(
    redis: RedisDep,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    tokens: JWTTokenProvider = Depends(get_token_provider),
) -> dict:
    payload = None
    if credentials is not None:
        payload = tokens.decode(credentials.credentials, expected_type="access")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if await redis.sismember(settings.BLOCKED_USERS_KEY, payload["user_id"]):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User is blocked")
    return payload


async def get_current_user(payload: dict = Depends(get_token_payload)) -> uuid.UUID:
    return uuid.UUID(payload["user_id"])


async def require_admin(payload: dict = Depends(get_token_payload)) -> None:
    if payload.get("role") != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admins only")
