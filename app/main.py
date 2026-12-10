"""FastAPI 진입점. API와 화면(React 빌드 결과)을 같은 서버가 제공한다."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import Settings
from app.database import init_db
from app.errors import MSG_NOT_FOUND, NotFoundError, register_handlers
from app.routers import api_router


def create_app(settings: Settings = None) -> FastAPI:
    settings = settings or Settings.from_env()
    init_db(settings.db_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        print(f"서버 접속 주소: http://localhost:{settings.port}", flush=True)
        yield

    app = FastAPI(title="사내 사무용품 신청 관리", lifespan=lifespan)
    app.state.settings = settings
    register_handlers(app)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/version")
    def version():
        return {"sha": settings.git_sha}

    app.include_router(api_router)

    static_dir = Path(settings.static_dir)

    @app.get("/", include_in_schema=False)
    def index():
        index_file = static_dir / "index.html"
        if not index_file.is_file():
            raise NotFoundError("화면 파일(index.html)을 찾을 수 없습니다.")
        return FileResponse(index_file)

    # 화면이 쓰는 JS/CSS 등 (Vite 빌드 결과: assets/)
    app.mount(
        "/assets",
        StaticFiles(directory=str(static_dir / "assets"), check_dir=False),
        name="assets",
    )

    # 그 밖의 루트 정적 파일(favicon 등). 존재하는 파일만 제공한다.
    @app.get("/{file_path:path}", include_in_schema=False)
    def static_file(file_path: str):
        root = static_dir.resolve()
        target = (root / file_path).resolve()
        if root in target.parents and target.is_file():
            return FileResponse(target)
        raise NotFoundError(MSG_NOT_FOUND)

    return app


app = create_app()
