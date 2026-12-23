import datetime
from uuid import uuid4

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.error_handlers import register_exception_handlers
from app.core.exceptions import PermissionDeniedException
from app.services.auth_service import AuthService


def test_issue_access_token_with_claims_and_eight_hour_lifetime(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")
    user_id = uuid4()
    before = datetime.datetime.now(datetime.timezone.utc)

    token = AuthService.create_access_token(user_id, "ADMIN")
    claims = jwt.decode(token, "test-secret", algorithms=["HS256"])

    assert claims["sub"] == str(user_id)
    assert claims["role"] == "ADMIN"
    expiration = datetime.datetime.fromtimestamp(claims["exp"], datetime.timezone.utc)
    elapsed = expiration - before
    assert datetime.timedelta(minutes=479) <= elapsed <= datetime.timedelta(minutes=481)


def test_decode_valid_access_token(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    user_id = uuid4()
    token = AuthService.create_access_token(user_id, "ADMIN")

    claims = AuthService.decode_access_token(token)

    assert claims["sub"] == str(user_id)
    assert claims["role"] == "ADMIN"


@pytest.mark.parametrize("token_kind", ["invalid_signature", "expired", "malformed"])
def test_reject_invalid_access_token(monkeypatch, token_kind):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")

    if token_kind == "invalid_signature":
        token = jwt.encode(
            {"sub": "user", "role": "ADMIN", "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5)},
            "wrong-secret",
            algorithm="HS256",
        )
    elif token_kind == "expired":
        token = jwt.encode(
            {"sub": "user", "role": "ADMIN", "exp": datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=1)},
            "test-secret",
            algorithm="HS256",
        )
    else:
        token = "not-a-jwt"

    with pytest.raises(jwt.PyJWTError):
        AuthService.decode_access_token(token)


def test_signing_secret_is_runtime_configuration(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "runtime-secret")

    assert AuthService._secret_key() == "runtime-secret"


def test_allowed_role_permission():
    AuthService.validate_role_permission("ADMIN", ["ADMIN", "SCRUM_MASTER"])


def test_denied_role_permission_has_structured_details():
    with pytest.raises(PermissionDeniedException) as exc_info:
        AuthService.validate_role_permission(
            "DEVELOPER",
            ["ADMIN"],
            user_id="user-1",
            action="delete project",
        )

    assert exc_info.value.details == {
        "user_id": "user-1",
        "required_role": "ADMIN",
        "action": "delete project",
    }


def test_permission_denial_is_translated_at_api_boundary():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/deny")
    def deny():
        raise PermissionDeniedException("user-1", "ADMIN", "delete")

    response = TestClient(app).get("/deny")

    assert response.status_code == 403
    assert response.json()["error"] == "PERMISSION_DENIED"
