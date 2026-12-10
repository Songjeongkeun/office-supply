import pytest

ACCESS_MSG = "접근 권한을 확인해 주세요."
STATE_MSG = "현재 상태에서는 처리할 수 없습니다."


def _create(client, headers):
    r = client.post("/api/requests", json={"item_name": "A4 용지", "quantity": 3}, headers=headers)
    return r.json()["id"]


def _status(client, headers, rid):
    return client.get(f"/api/requests/{rid}", headers=headers).json()["status"]


@pytest.mark.parametrize("action", ["approve", "reject", "pay"])
def test_AC_004_01_AC_005_01_AC_006_01_admin_only(client, employee_headers, other_headers, admin_headers, action):
    rid = _create(client, employee_headers)
    if action == "pay":
        client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    before = _status(client, employee_headers, rid)
    assert client.post(f"/api/requests/{rid}/{action}").status_code == 401
    for h in (employee_headers, other_headers):
        r = client.post(f"/api/requests/{rid}/{action}", headers=h)
        assert r.status_code == 403
        assert r.json()["detail"] == ACCESS_MSG
    assert _status(client, employee_headers, rid) == before


def test_AC_004_02_approve(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    r = client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    assert r.status_code == 200
    assert r.json() == {"id": rid, "item_name": "A4 용지", "quantity": 3, "status": "승인 완료"}


def test_AC_005_02_reject(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    r = client.post(f"/api/requests/{rid}/reject", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "반려 완료"


def test_AC_006_02_pay_after_approve(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    r = client.post(f"/api/requests/{rid}/pay", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "지급 완료"


def test_AC_004_02_duplicate_approve_409(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    assert client.post(f"/api/requests/{rid}/approve", headers=admin_headers).status_code == 200
    r = client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    assert r.status_code == 409
    assert r.json()["detail"] == STATE_MSG
    assert _status(client, admin_headers, rid) == "승인 완료"


def test_AC_005_02_reject_after_approve_or_reject_409(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    assert client.post(f"/api/requests/{rid}/reject", headers=admin_headers).status_code == 409
    assert _status(client, admin_headers, rid) == "승인 완료"
    rid2 = _create(client, employee_headers)
    client.post(f"/api/requests/{rid2}/reject", headers=admin_headers)
    assert client.post(f"/api/requests/{rid2}/reject", headers=admin_headers).status_code == 409
    assert client.post(f"/api/requests/{rid2}/approve", headers=admin_headers).status_code == 409
    assert _status(client, admin_headers, rid2) == "반려 완료"


def test_AC_006_02_pay_requires_approved(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    r = client.post(f"/api/requests/{rid}/pay", headers=admin_headers)
    assert r.status_code == 409
    assert r.json()["detail"] == STATE_MSG
    assert _status(client, admin_headers, rid) == "신청 대기"
    client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    client.post(f"/api/requests/{rid}/pay", headers=admin_headers)
    assert client.post(f"/api/requests/{rid}/pay", headers=admin_headers).status_code == 409
    assert client.post(f"/api/requests/{rid}/approve", headers=admin_headers).status_code == 409
    assert _status(client, admin_headers, rid) == "지급 완료"


def test_cancelled_cannot_be_approved(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers)
    client.post(f"/api/requests/{rid}/cancel", headers=employee_headers)
    assert client.post(f"/api/requests/{rid}/approve", headers=admin_headers).status_code == 409
    assert _status(client, admin_headers, rid) == "취소 완료"


@pytest.mark.parametrize("action", ["approve", "reject", "pay"])
def test_not_found_404(client, admin_headers, action):
    r = client.post(f"/api/requests/999/{action}", headers=admin_headers)
    assert r.status_code == 404
