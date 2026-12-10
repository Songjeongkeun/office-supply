"""OIDC JWT 액세스 토큰 검증과 역할 기반 접근 제어(RBAC) 의존성.

기본은 설정된 키로 네트워크 없이 검증한다. OIDC_JWKS_URI가 있으면 HTTPX로 공개키를 가져온다.
"""
import time
from dataclasses import dataclass

import httpx
from authlib.jose import JsonWebKey, JsonWebToken
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.errors import ForbiddenError, UnauthorizedError

ROLE_EMPLOYEE = "employee"
ROLE_ADMIN = "admin"

_bearer = HTTPBearer(auto_error=False)

_JWKS_TTL_SECONDS = 300
_jwks_cache: dict = {}


@dataclass(frozen=True)
class CurrentUser:
    account_id: str
    role: str  # ROLE_EMPLOYEE 또는 ROLE_ADMIN


def _load_key(settings):
    if settings.oidc_jwks_uri:
        cached = _jwks_cache.get(settings.oidc_jwks_uri)
        if cached and time.time() - cached[0] < _JWKS_TTL_SECONDS:
            return cached[1]
        response = httpx.get(settings.oidc_jwks_uri, timeout=5.0)
        response.raise_for_status()
        key_set = JsonWebKey.import_key_set(response.json())
        _jwks_cache[settings.oidc_jwks_uri] = (time.time(), key_set)
        return key_set
    return settings.oidc_key


def _resolve_role(raw, settings):
    if raw is None:
        return None
    values = [raw] if isinstance(raw, str) else list(raw) if isinstance(raw, (list, tuple)) else []
    if any(v in settings.admin_roles for v in values):
        return ROLE_ADMIN
    if any(v in settings.employee_roles for v in values):
        return ROLE_EMPLOYEE
    return None


def verify_token(token: str, settings) -> CurrentUser:
    """서명·만료·발급자·대상을 검증한다. 실패하면 401, 허용 역할이 없으면 403."""
    try:
        key = _load_key(settings)
        jwt = JsonWebToken(list(settings.oidc_algorithms))
        claims = jwt.decode(token, key, claims_options={"exp": {"essential": True}})
        claims.validate()
    except Exception:
        raise UnauthorizedError()

    if claims.get("iss") != settings.oidc_issuer:
        raise UnauthorizedError()
    aud = claims.get("aud")
    audiences = [aud] if isinstance(aud, str) else list(aud) if isinstance(aud, (list, tuple)) else []
    if settings.oidc_audience not in audiences:
        raise UnauthorizedError()

    account_id = claims.get(settings.account_claim)
    if not isinstance(account_id, str) or not account_id.strip():
        raise UnauthorizedError()

    role = _resolve_role(claims.get(settings.role_claim), settings)
    if role is None:
        raise ForbiddenError()
    return CurrentUser(account_id=account_id, role=role)


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> CurrentUser:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError()
    return verify_token(credentials.credentials, request.app.state.settings)


def require_employee(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if user.role != ROLE_EMPLOYEE:
        raise ForbiddenError()
    return user


def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if user.role != ROLE_ADMIN:
        raise ForbiddenError()
    return user
