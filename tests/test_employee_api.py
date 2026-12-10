import sqlite3

import pytest

VALIDATION_MSG = "품목명과 수량을 확인해 주세요."
ACCESS_MSG = "접근 권한을 확인해 주세요."
STATE_MSG = "현재 상태에서는 처리할 수 없습니다."


def _create(client, headers, name="A4 용지", qty=3):
    return client.post("/api/requests", json={"item_name": name, "quantity": qty}, headers=headers)


def test_AC_001_01_create_valid_saved_pending(client, employee_headers):
    r = _create(client, employee_headers, "  볼펜  ", 5)
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "신청 대기"
    assert body["item_name"] == "볼펜"  # 앞뒤 공백 제거 후 저장
    assert body["quantity"] == 5
    assert set(body) == {"id", "item_name", "quantity", "status"}


def test_AC_001_01_boundaries_accepted(client, employee_headers):
    assert _create(client, employee_headers, "a", 1).status_code == 201
    assert _create(client, employee_headers, "a" * 100, 100).status_code == 201


def test_AC_001_01_client_cannot_set_status_or_requester(client, employee_headers, other_headers):
    r = client.post(
        "/api/requests",
        json={"item_name": "볼펜", "quantity": 1, "status": "지급 완료", "requester_account_id": "emp2"},
        headers=employee_headers,
    )
    assert r.status_code == 201
    assert r.json()["status"] == "신청 대기"
    rid = r.json()["id"]
    assert client.get(f"/api/requests/{rid}", headers=other_headers).status_code == 403


@pytest.mark.parametrize(
    "payload",
    [
        {"item_name": "   ", "quantity": 1},
        {"item_name": "", "quantity": 1},
        {"item_name": "a" * 101, "quantity": 1},
        {"item_name": "볼펜", "quantity": 0},
        {"item_name": "볼펜", "quantity": 101},
        {"item_name": "볼펜", "quantity": 1.5},
        {"item_name": "볼펜", "quantity": "3"},
        {"item_name": "볼펜", "quantity": True},
        {"item_name": "볼펜"},
        {"quantity": 1},
        {"item_name": 123, "quantity": 1},
    ],
)
def test_AC_001_01_invalid_input_422_not_saved(client, employee_headers, payload):
    r = client.post("/api/requests", json=payload, headers=employee_headers)
    assert r.status_code == 422
    assert r.json()["detail"] == VALIDATION_MSG
    assert client.get("/api/requests", headers=employee_headers).json() == []


def test_AC_001_02_response_id_opens_detail(client, employee_headers):
    rid = _create(client, employee_headers, "볼펜", 2).json()["id"]
    r = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert r.status_code == 200
    assert r.json() == {"id": rid, "item_name": "볼펜", "quantity": 2, "status": "신청 대기"}


def test_create_auth(client, admin_headers):
    assert client.post("/api/requests", json={"item_name": "a", "quantity": 1}).status_code == 401
    r = _create(client, admin_headers)
    assert r.status_code == 403
    assert r.json()["detail"] == ACCESS_MSG
    assert client.get("/api/requests", headers=admin_headers).json() == []


def test_AC_001_01_save_failure_500_rolls_back(client, settings, employee_headers):
    conn = sqlite3.connect(settings.db_path)
    conn.execute(
        "CREATE TRIGGER fail_ins BEFORE INSERT ON supply_requests "
        "BEGIN SELECT RAISE(ABORT, 'boom'); END"
    )
    conn.commit()
    r = _create(client, employee_headers)
    assert r.status_code == 500
    assert r.json()["detail"] == "저장하지 못했습니다. 다시 시도해 주세요."
    conn.execute("DROP TRIGGER fail_ins")
    conn.commit()
    conn.close()
    assert client.get("/api/requests", headers=employee_headers).json() == []


def test_AC_002_01_AC_002_02_update_own_pending_keeps_status(client, employee_headers):
    rid = _create(client, employee_headers).json()["id"]
    r = client.patch(
        f"/api/requests/{rid}", json={"item_name": " 마커 ", "quantity": 7}, headers=employee_headers
    )
    assert r.status_code == 200
    assert r.json() == {"id": rid, "item_name": "마커", "quantity": 7, "status": "신청 대기"}
    got = client.get(f"/api/requests/{rid}", headers=employee_headers).json()
    assert got["item_name"] == "마커" and got["status"] == "신청 대기"


def test_AC_002_01_update_invalid_422_keeps_data(client, employee_headers):
    rid = _create(client, employee_headers).json()["id"]
    r = client.patch(
        f"/api/requests/{rid}", json={"item_name": "  ", "quantity": 7}, headers=employee_headers
    )
    assert r.status_code == 422
    assert r.json()["detail"] == VALIDATION_MSG
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).json()["item_name"] == "A4 용지"


def test_AC_002_01_update_permissions(client, employee_headers, other_headers, admin_headers):
    rid = _create(client, employee_headers).json()["id"]
    body = {"item_name": "x", "quantity": 1}
    assert client.patch(f"/api/requests/{rid}", json=body).status_code == 401
    for h in (other_headers, admin_headers):
        r = client.patch(f"/api/requests/{rid}", json=body, headers=h)
        assert r.status_code == 403
        assert r.json()["detail"] == ACCESS_MSG
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).json()["item_name"] == "A4 용지"


def test_update_not_found(client, employee_headers):
    r = client.patch("/api/requests/999", json={"item_name": "x", "quantity": 1}, headers=employee_headers)
    assert r.status_code == 404


def test_AC_002_02_update_non_pending_409(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers).json()["id"]
    client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    r = client.patch(f"/api/requests/{rid}", json={"item_name": "x", "quantity": 1}, headers=employee_headers)
    assert r.status_code == 409
    assert r.json()["detail"] == STATE_MSG
    got = client.get(f"/api/requests/{rid}", headers=employee_headers).json()
    assert got["status"] == "승인 완료" and got["item_name"] == "A4 용지"


def test_AC_003_01_AC_003_02_cancel_own_pending(client, employee_headers):
    rid = _create(client, employee_headers).json()["id"]
    r = client.post(f"/api/requests/{rid}/cancel", headers=employee_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "취소 완료"
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).json()["status"] == "취소 완료"


def test_AC_003_01_cancel_permissions(client, employee_headers, other_headers, admin_headers):
    rid = _create(client, employee_headers).json()["id"]
    assert client.post(f"/api/requests/{rid}/cancel").status_code == 401
    for h in (other_headers, admin_headers):
        r = client.post(f"/api/requests/{rid}/cancel", headers=h)
        assert r.status_code == 403
        assert r.json()["detail"] == ACCESS_MSG
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).json()["status"] == "신청 대기"


def test_AC_003_01_cancel_non_pending_409(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers).json()["id"]
    assert client.post(f"/api/requests/{rid}/cancel", headers=employee_headers).status_code == 200
    r = client.post(f"/api/requests/{rid}/cancel", headers=employee_headers)
    assert r.status_code == 409
    assert r.json()["detail"] == STATE_MSG
    rid2 = _create(client, employee_headers).json()["id"]
    client.post(f"/api/requests/{rid2}/reject", headers=admin_headers)
    assert client.post(f"/api/requests/{rid2}/cancel", headers=employee_headers).status_code == 409
    assert client.get(f"/api/requests/{rid2}", headers=employee_headers).json()["status"] == "반려 완료"


def test_cancel_not_found(client, employee_headers):
    assert client.post("/api/requests/999/cancel", headers=employee_headers).status_code == 404
