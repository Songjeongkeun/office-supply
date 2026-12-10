"""신청 저장소. 모든 갱신은 현재 상태 조건부 UPDATE로 수행한다. 삭제 함수는 없다."""
import sqlite3
from typing import Optional

from app.database import STATUS_PENDING

_COLUMNS = "id, item_name, quantity, requester_account_id, status"
_MAX_ID = 2**63 - 1


def _to_dict(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


def insert_request(conn: sqlite3.Connection, item_name: str, quantity: int, requester: str) -> int:
    cur = conn.execute(
        "INSERT INTO supply_requests (item_name, quantity, requester_account_id, status) "
        "VALUES (?, ?, ?, ?)",
        (item_name, quantity, requester, STATUS_PENDING),
    )
    return cur.lastrowid


def get_request(conn: sqlite3.Connection, request_id: int) -> Optional[dict]:
    if request_id < 1 or request_id > _MAX_ID:
        return None
    row = conn.execute(
        f"SELECT {_COLUMNS} FROM supply_requests WHERE id = ?", (request_id,)
    ).fetchone()
    return _to_dict(row) if row else None


def list_requests(conn: sqlite3.Connection, requester: Optional[str] = None) -> list:
    if requester is None:
        rows = conn.execute(f"SELECT {_COLUMNS} FROM supply_requests ORDER BY id DESC").fetchall()
    else:
        rows = conn.execute(
            f"SELECT {_COLUMNS} FROM supply_requests "
            "WHERE requester_account_id = ? ORDER BY id DESC",
            (requester,),
        ).fetchall()
    return [_to_dict(r) for r in rows]


def update_item(
    conn: sqlite3.Connection, request_id: int, requester: str, item_name: str, quantity: int
) -> int:
    """본인 소유이며 신청 대기인 경우에만 수정한다. 변경된 행 수를 반환한다."""
    cur = conn.execute(
        "UPDATE supply_requests SET item_name = ?, quantity = ? "
        "WHERE id = ? AND requester_account_id = ? AND status = ?",
        (item_name, quantity, request_id, requester, STATUS_PENDING),
    )
    return cur.rowcount


def transition_status(
    conn: sqlite3.Connection,
    request_id: int,
    from_status: str,
    to_status: str,
    requester: Optional[str] = None,
) -> int:
    """현재 상태가 from_status일 때만 to_status로 변경한다. 변경된 행 수를 반환한다."""
    sql = "UPDATE supply_requests SET status = ? WHERE id = ? AND status = ?"
    params = [to_status, request_id, from_status]
    if requester is not None:
        sql += " AND requester_account_id = ?"
        params.append(requester)
    return conn.execute(sql, params).rowcount
