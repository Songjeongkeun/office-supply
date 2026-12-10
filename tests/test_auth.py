import time

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.auth import CurrentUser, get_current_user, require_admin, require_employee
from app.errors import register_handlers

MSG = "접근 권한을 확인해 주세요."


@pytest.fixture
def auth_client(settings):
    app = FastAPI()
    app.state.settings = settings
    register_handlers(app)

    @app.get("/me")
    def me(user: CurrentUser = Depends(get_current_user)):
        return {"account_id": user.account_id, "role": user.role}

    @app.get("/emp")
    def emp(user: CurrentUser = Depends(require_employee)):
        return {"ok": True}

    @app.get("/adm")
    def adm(user: CurrentUser = Depends(require_admin)):
        return {"ok": True}

    return TestClient(app)


def test_no_token_401(auth_client):
    r = auth_client.get("/me")
    assert r.status_code == 401
    assert r.json()["detail"] == MSG


def test_forged_signature_401(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(key="another-secret-key-0123456789-abcdef"))
    assert r.status_code == 401


def test_garbage_token_401(auth_client):
    r = auth_client.get("/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert r.status_code == 401


def test_expired_401(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(exp=int(time.time()) - 10))
    assert r.status_code == 401


def test_missing_exp_401(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(exp=None))
    assert r.status_code == 401


def test_wrong_issuer_401(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(iss="https://evil.example"))
    assert r.status_code == 401


def test_wrong_audience_401(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(aud="other-app"))
    assert r.status_code == 401


def test_audience_list_accepted(auth_client, make_headers, settings):
    r = auth_client.get("/me", headers=make_headers(aud=["x", settings.oidc_audience]))
    assert r.status_code == 200


def test_unknown_role_403(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(roles=("guest",)))
    assert r.status_code == 403
    assert r.json()["detail"] == MSG


def test_no_role_403(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers(roles=None))
    assert r.status_code == 403


def test_valid_employee_user_extracted(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers("emp9", ("employee",)))
    assert r.status_code == 200
    assert r.json() == {"account_id": "emp9", "role": "employee"}


def test_valid_admin_user_extracted(auth_client, make_headers):
    r = auth_client.get("/me", headers=make_headers("adm9", ("admin",)))
    assert r.json() == {"account_id": "adm9", "role": "admin"}


def test_role_dependencies(auth_client, employee_headers, admin_headers):
    assert auth_client.get("/emp", headers=employee_headers).status_code == 200
    assert auth_client.get("/emp", headers=admin_headers).status_code == 403
    assert auth_client.get("/adm", headers=admin_headers).status_code == 200
    assert auth_client.get("/adm", headers=employee_headers).status_code == 403
    assert auth_client.get("/adm").status_code == 401
