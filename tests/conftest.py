import time

import pytest
from authlib.jose import jwt
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

TEST_KEY = "test-secret-key-for-unit-tests-0123456789"
TEST_ISSUER = "https://oidc.test"
TEST_AUDIENCE = "office-supply-test"


@pytest.fixture
def settings(tmp_path):
    static = tmp_path / "static"
    (static / "assets").mkdir(parents=True)
    (static / "index.html").write_text(
        '<!doctype html><html><body><div id="root"></div></body></html>', encoding="utf-8"
    )
    (static / "assets" / "app.js").write_text("console.log('ok');", encoding="utf-8")
    return Settings(
        db_path=str(tmp_path / "test.db"),
        static_dir=str(static),
        git_sha="test-sha",
        oidc_issuer=TEST_ISSUER,
        oidc_audience=TEST_AUDIENCE,
        oidc_key=TEST_KEY,
    )


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings))


@pytest.fixture
def make_token(settings):
    def _make(sub="emp1", roles=("employee",), key=TEST_KEY, **overrides):
        now = int(time.time())
        payload = {
            "sub": sub,
            "iss": settings.oidc_issuer,
            "aud": settings.oidc_audience,
            "iat": now,
            "exp": now + 3600,
            "roles": list(roles) if roles is not None else None,
        }
        payload.update(overrides)
        payload = {k: v for k, v in payload.items() if v is not None}
        return jwt.encode({"alg": "HS256"}, payload, key).decode()

    return _make


@pytest.fixture
def make_headers(make_token):
    def _make(*args, **kwargs):
        return {"Authorization": "Bearer " + make_token(*args, **kwargs)}

    return _make


@pytest.fixture
def employee_headers(make_headers):
    return make_headers("emp1", ("employee",))


@pytest.fixture
def other_headers(make_headers):
    return make_headers("emp2", ("employee",))


@pytest.fixture
def admin_headers(make_headers):
    return make_headers("adm1", ("admin",))
