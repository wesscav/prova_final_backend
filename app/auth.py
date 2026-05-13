from functools import lru_cache
from typing import Iterable

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from jose.exceptions import JWTError

from app.config import settings

bearer_scheme = HTTPBearer(auto_error=True)


@lru_cache(maxsize=1)
def _get_jwks() -> dict:
    url = f"https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json"
    resp = httpx.get(url, timeout=10.0)
    resp.raise_for_status()
    return resp.json()


def _find_signing_key(token: str) -> dict:
    try:
        unverified_header = jwt.get_unverified_header(token)
    except JWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido") from exc

    kid = unverified_header.get("kid")
    for key in _get_jwks().get("keys", []):
        if key.get("kid") == kid:
            return key
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    token = creds.credentials
    signing_key = _find_signing_key(token)
    try:
        payload = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            audience=settings.AUTH0_AUDIENCE,
            issuer=f"https://{settings.AUTH0_DOMAIN}/",
        )
    except JWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido") from exc

    roles = payload.get(settings.AUTH0_ROLES_CLAIM, []) or []
    return {
        "sub": payload.get("sub"),
        "email": payload.get("email"),
        "roles": [r.upper() for r in roles],
    }


def require_role(*allowed: str):
    allowed_upper = {r.upper() for r in allowed}

    def _dep(user: dict = Depends(get_current_user)) -> dict:
        user_roles: Iterable[str] = user.get("roles", [])
        if not allowed_upper.intersection(user_roles):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Acesso negado")
        return user

    return _dep
