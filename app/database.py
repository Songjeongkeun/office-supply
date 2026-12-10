"""SQLite 연결과 스키마. 신청 내역은 삭제하지 않고 계속 보관한다(삭제 기능 없음)."""
import os
import sqlite3

from fastapi import Request

STATUS_PENDING = "신청 대기"
STATUS_APPROVED = "승인 완료"
STATUS_REJECTED = "반려 완료"
STATUS_CANCELLED = "취소 완료"
STATUS_PAID = "지급 완료"
STATUSES = (STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED, STATUS_CANCELLED, STATUS_PAID)

_status_list = ", ".join("'%s'" % s for s in STATUSES)

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS supply_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL CHECK (length(item_name) BETWEEN 1 AND 100),
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 100),
    requester_account_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT '{STATUS_PENDING}' CHECK (status IN ({_status_list}))
);
"""


def connect(db_path: str) -> sqlite3.Connection:
    # FastAPI가 동기 엔드포인트를 스레드 풀에서 실행하므로 check_same_thread를 끈다.
    conn = sqlite3.connect(db_path, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    parent = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent, exist_ok=True)
    conn = connect(db_path)
    try:
        with conn:
            conn.executescript(SCHEMA)
    finally:
        conn.close()


def get_db(request: Request):
    """요청마다 연결을 열고 응답 후 닫는 FastAPI 의존성."""
    conn = connect(request.app.state.settings.db_path)
    try:
        yield conn
    finally:
        conn.close()
