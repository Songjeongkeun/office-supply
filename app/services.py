"""신청 상태 전이 서비스.

허용 전이: 신청 대기 -> 취소/승인/반려 완료, 승인 완료 -> 지급 완료.
각 작업은 트랜잭션 안에서 수행하며 실패 시 롤백한다.
"""
import sqlite3

from app import repository
from app.database import (
    STATUS_APPROVED,
    STATUS_CANCELLED,
    STATUS_PAID,
    STATUS_PENDING,
    STATUS_REJECTED,
)
from app.errors import (
    AppError,
    ForbiddenError,
    InvalidStateError,
    NotFoundError,
    StorageError,
)


def _run(conn: sqlite3.Connection, fn):
    try:
        with conn:  # 정상이면 커밋, 예외면 롤백
            return fn()
    except AppError:
        raise
    except sqlite3.Error as exc:
        raise StorageError() from exc


def _require_existing(conn, request_id: int) -> dict:
    row = repository.get_request(conn, request_id)
    if row is None:
        raise NotFoundError()
    return row


def create_request(conn, account_id: str, item_name: str, quantity: int) -> dict:
    def work():
        new_id = repository.insert_request(conn, item_name, quantity, account_id)
        return repository.get_request(conn, new_id)

    return _run(conn, work)


def _owner_change(conn, account_id: str, request_id: int, apply):
    """소유권 확인 후 신청 대기 상태에서만 변경한다."""

    def work():
        row = _require_existing(conn, request_id)
        if row["requester_account_id"] != account_id:
            raise ForbiddenError()
        if apply(row) == 0:
            raise InvalidStateError()
        return repository.get_request(conn, request_id)

    return _run(conn, work)


def update_request(conn, account_id: str, request_id: int, item_name: str, quantity: int) -> dict:
    return _owner_change(
        conn,
        account_id,
        request_id,
        lambda row: repository.update_item(conn, request_id, account_id, item_name, quantity),
    )


def cancel_request(conn, account_id: str, request_id: int) -> dict:
    return _owner_change(
        conn,
        account_id,
        request_id,
        lambda row: repository.transition_status(
            conn, request_id, STATUS_PENDING, STATUS_CANCELLED, requester=account_id
        ),
    )


def _admin_transition(conn, request_id: int, from_status: str, to_status: str) -> dict:
    def work():
        _require_existing(conn, request_id)
        if repository.transition_status(conn, request_id, from_status, to_status) == 0:
            raise InvalidStateError()
        return repository.get_request(conn, request_id)

    return _run(conn, work)


def approve_request(conn, request_id: int) -> dict:
    return _admin_transition(conn, request_id, STATUS_PENDING, STATUS_APPROVED)


def reject_request(conn, request_id: int) -> dict:
    return _admin_transition(conn, request_id, STATUS_PENDING, STATUS_REJECTED)


def pay_request(conn, request_id: int) -> dict:
    return _admin_transition(conn, request_id, STATUS_APPROVED, STATUS_PAID)


def list_requests_for(conn, account_id: str, is_admin: bool) -> list:
    try:
        return repository.list_requests(conn, None if is_admin else account_id)
    except sqlite3.Error as exc:
        raise StorageError() from exc


def get_request_for(conn, account_id: str, is_admin: bool, request_id: int) -> dict:
    try:
        row = _require_existing(conn, request_id)
    except sqlite3.Error as exc:
        raise StorageError() from exc
    if not is_admin and row["requester_account_id"] != account_id:
        raise ForbiddenError()
    return row
