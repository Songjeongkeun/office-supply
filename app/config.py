"""환경 변수에서 설정을 읽는다. 없으면 기본값으로 동작한다."""
import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _split(value: str) -> tuple:
    return tuple(item.strip() for item in value.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    db_path: str = "office_supply.db"
    static_dir: str = str(BASE_DIR / "static")
    git_sha: str = "unknown"
    port: int = 8000

    # TODO(결정 필요): 사내 OIDC 제공자의 실제 발급자·대상·클레임 이름·역할 값은 기획에 없다.
    # 아래는 환경 변수로 바꿀 수 있는 기본값이다.
    oidc_issuer: str = "https://oidc.example.internal"
    oidc_audience: str = "office-supply"
    # 개발용 기본 키. 운영에서는 반드시 OIDC_JWT_KEY(또는 OIDC_JWKS_URI)로 교체한다.
    oidc_key: str = "dev-only-insecure-key-change-me-in-production"
    oidc_algorithms: tuple = ("HS256",)
    oidc_jwks_uri: str = ""
    account_claim: str = "sub"
    role_claim: str = "roles"
    employee_roles: tuple = ("employee",)
    admin_roles: tuple = ("admin",)

    @classmethod
    def from_env(cls) -> "Settings":
        env = os.environ
        d = cls()
        return cls(
            db_path=env.get("DB_PATH", d.db_path),
            static_dir=env.get("STATIC_DIR", d.static_dir),
            git_sha=env.get("GIT_SHA", d.git_sha),
            port=int(env.get("PORT", d.port)),
            oidc_issuer=env.get("OIDC_ISSUER", d.oidc_issuer),
            oidc_audience=env.get("OIDC_AUDIENCE", d.oidc_audience),
            oidc_key=env.get("OIDC_JWT_KEY", d.oidc_key).replace("\\n", "\n"),
            oidc_algorithms=_split(env.get("OIDC_ALGORITHMS", "")) or d.oidc_algorithms,
            oidc_jwks_uri=env.get("OIDC_JWKS_URI", d.oidc_jwks_uri),
            account_claim=env.get("OIDC_ACCOUNT_CLAIM", d.account_claim),
            role_claim=env.get("OIDC_ROLE_CLAIM", d.role_claim),
            employee_roles=_split(env.get("OIDC_EMPLOYEE_ROLES", "")) or d.employee_roles,
            admin_roles=_split(env.get("OIDC_ADMIN_ROLES", "")) or d.admin_roles,
        )
