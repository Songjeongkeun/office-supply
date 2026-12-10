import pytest

from app import services
from app.database import (
    STATUS_APPROVED,
    STATUS_CANCELLED,
    STATUS_PAID,
    STATUS_PENDING,
    STATUS_REJECTED,
    connect,
    init_db,
)
from app.errors import ForbiddenError, InvalidStateError, NotFoundError, StorageError


@pytest.fixture
def conn(tmp_path):
    path = str(tmp_path / "svc.db")
    init_db(path)
    c = connect(path)
    yield c
    c.close()


def _new(conn, owner="emp1"):
    return services.create_request(conn, owner, "A4 용지", 3)["id"]


def _in_state(conn, state):
    rid = _new(conn)
    if state == STATUS_APPROVED:
        services.approve_request(conn, rid)
    elif state == STATUS_REJECTED:
        services.reject_request(conn, rid)
    elif state == STATUS_CANCELLED:
        services.cancel_request(conn, "emp1", rid)
    elif state == STATUS_PAID:
        services.approve_request(conn, rid)
        services.pay_request(conn, rid)
    return rid


def _status(conn, rid):
    return services.get_request_for(conn, "emp1", True, rid)["status"]


def test_AC_001_01_create_saved_as_pending(conn):
    row = services.create_request(conn, "emp1", "볼펜", 5)
    assert row["status"] == STATUS_PENDING
    assert row["item_name"] == "볼펜"
    assert row["quantity"] == 5
    assert row["requester_account_id"] == "emp1"


def test_AC_002_02_update_keeps_pending(conn):
    rid = _new(conn)
    row = services.update_request(conn, "emp1", rid, "마커", 10)
    assert (row["item_name"], row["quantity"], row["status"]) == ("마커", 10, STATUS_PENDING)


def test_update_by_other_forbidden(conn):
    rid = _new(conn)
    with pytest.raises(ForbiddenError):
        services.update_request(conn, "emp2", rid, "마커", 10)
    assert services.get_request_for(conn, "emp1", True, rid)["item_name"] == "A4 용지"


def test_update_non_pending_rejected(conn):
    rid = _in_state(conn, STATUS_APPROVED)
    with pytest.raises(InvalidStateError):
        services.update_request(conn, "emp1", rid, "마커", 10)
    assert services.get_request_for(conn, "emp1", True, rid)["item_name"] == "A4 용지"


def test_AC_003_02_cancel(conn):
    rid = _new(conn)
    assert services.cancel_request(conn, "emp1", rid)["status"] == STATUS_CANCELLED


def test_cancel_by_other_forbidden(conn):
    rid = _new(conn)
    with pytest.raises(ForbiddenError):
        services.cancel_request(conn, "emp2", rid)
    assert _status(conn, rid) == STATUS_PENDING


def test_AC_004_02_approve(conn):
    rid = _new(conn)
    assert services.approve_request(conn, rid)["status"] == STATUS_APPROVED


def test_AC_005_02_reject(conn):
    rid = _new(conn)
    assert services.reject_request(conn, rid)["status"] == STATUS_REJECTED


def test_AC_006_02_pay(conn):
    rid = _in_state(conn, STATUS_APPROVED)
    assert services.pay_request(conn, rid)["status"] == STATUS_PAID


@pytest.mark.parametrize("state", [STATUS_APPROVED, STATUS_REJECTED, STATUS_CANCELLED, STATUS_PAID])
def test_not_pending_cannot_cancel_approve_reject(conn, state):
    rid = _in_state(conn, state)
    for action in (
        lambda: services.cancel_request(conn, "emp1", rid),
        lambda: services.approve_request(conn, rid),
        lambda: services.reject_request(conn, rid),
    ):
        with pytest.raises(InvalidStateError):
            action()
    assert _status(conn, rid) == state


@pytest.mark.parametrize("state", [STATUS_PENDING, STATUS_REJECTED, STATUS_CANCELLED, STATUS_PAID])
def test_only_approved_can_be_paid(conn, state):
    rid = _in_state(conn, state)
    with pytest.raises(InvalidStateError):
        services.pay_request(conn, rid)
    assert _status(conn, rid) == state


def test_not_found(conn):
    with pytest.raises(NotFoundError):
        services.approve_request(conn, 999)
    with pytest.raises(NotFoundError):
        services.cancel_request(conn, "emp1", 999)
    with pytest.raises(NotFoundError):
        services.get_request_for(conn, "emp1", True, 10**30)


def test_list_order_and_filter(conn):
    a = _new(conn, "emp1")
    b = _new(conn, "emp2")
    c = _new(conn, "emp1")
    assert [r["id"] for r in services.list_requests_for(conn, "x", True)] == [c, b, a]
    assert [r["id"] for r in services.list_requests_for(conn, "emp1", False)] == [c, a]


def test_rollback_on_update_failure(conn):
    rid = _new(conn)
    conn.execute(
        "CREATE TRIGGER fail_upd BEFORE UPDATE ON supply_requests "
        "BEGIN SELECT RAISE(ABORT, 'boom'); END"
    )
    with pytest.raises(StorageError):
        services.approve_request(conn, rid)
    conn.execute("DROP TRIGGER fail_upd")
    assert _status(conn, rid) == STATUS_PENDING


def test_rollback_on_insert_failure(conn):
    conn.execute(
        "CREATE TRIGGER fail_ins BEFORE INSERT ON supply_requests "
        "BEGIN SELECT RAISE(ABORT, 'boom'); END"
    )
    with pytest.raises(StorageError):
        services.create_request(conn, "emp1", "볼펜", 1)
    conn.execute("DROP TRIGGER fail_ins")
    assert services.list_requests_for(conn, "emp1", True) == []
