"""고정 안내 문구를 가진 예외와 오류 핸들러."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

MSG_VALIDATION = "품목명과 수량을 확인해 주세요."
MSG_ACCESS = "접근 권한을 확인해 주세요."
MSG_STATE = "현재 상태에서는 처리할 수 없습니다."
MSG_NOT_FOUND = "신청을 찾을 수 없습니다."
MSG_STORAGE = "저장하지 못했습니다. 다시 시도해 주세요."


class AppError(Exception):
    status_code = 500
    default_message = MSG_STORAGE

    def __init__(self, message: str = None, headers: dict = None):
        self.message = message or self.default_message
        self.headers = headers
        super().__init__(self.message)


class UnauthorizedError(AppError):
    status_code = 401
    default_message = MSG_ACCESS

    def __init__(self, message: str = None):
        super().__init__(message, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(AppError):
    status_code = 403
    default_message = MSG_ACCESS


class NotFoundError(AppError):
    status_code = 404
    default_message = MSG_NOT_FOUND


class InvalidStateError(AppError):
    status_code = 409
    default_message = MSG_STATE


class ValidationFailedError(AppError):
    status_code = 422
    default_message = MSG_VALIDATION


class StorageError(AppError):
    status_code = 500
    default_message = MSG_STORAGE


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError):
        in_body = any(err.get("loc") and err["loc"][0] == "body" for err in exc.errors())
        if in_body:
            return JSONResponse(status_code=422, content={"detail": MSG_VALIDATION})
        # 경로의 신청 ID가 정수가 아닌 경우 등
        return JSONResponse(status_code=404, content={"detail": MSG_NOT_FOUND})
