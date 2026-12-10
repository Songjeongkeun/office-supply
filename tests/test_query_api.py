ACCESS_MSG = "접근 권한을 확인해 주세요."


def _create(client, headers, name, qty=1):
    return client.post("/api/requests", json={"item_name": name, "quantity": qty}, headers=headers).json()["id"]


def test_AC_007_01_employee_sees_only_own(client, employee_headers, other_headers):
    a = _create(client, employee_headers, "A")
    b = _create(client, other_headers, "B")
    c = _create(client, employee_headers, "C")
    ids = [r["id"] for r in client.get("/api/requests", headers=employee_headers).json()]
    assert ids == [c, a]
    ids2 = [r["id"] for r in client.get("/api/requests", headers=other_headers).json()]
    assert ids2 == [b]


def test_AC_007_01_admin_sees_all_desc(client, employee_headers, other_headers, admin_headers):
    a = _create(client, employee_headers, "A")
    b = _create(client, other_headers, "B")
    c = _create(client, employee_headers, "C")
    ids = [r["id"] for r in client.get("/api/requests", headers=admin_headers).json()]
    assert ids == [c, b, a]


def test_AC_007_01_detail_permissions(client, employee_headers, other_headers, admin_headers):
    rid = _create(client, employee_headers, "A")
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).status_code == 200
    assert client.get(f"/api/requests/{rid}", headers=admin_headers).status_code == 200
    r = client.get(f"/api/requests/{rid}", headers=other_headers)
    assert r.status_code == 403
    assert r.json() == {"detail": ACCESS_MSG}


def test_AC_007_01_unauthenticated_401_no_data(client, employee_headers):
    rid = _create(client, employee_headers, "A")
    r = client.get("/api/requests")
    assert r.status_code == 401
    assert r.json() == {"detail": ACCESS_MSG}
    r = client.get(f"/api/requests/{rid}")
    assert r.status_code == 401
    assert "A" != r.json().get("item_name")


def test_AC_007_01_unknown_role_403(client, employee_headers, make_headers):
    _create(client, employee_headers, "A")
    r = client.get("/api/requests", headers=make_headers("x", ("guest",)))
    assert r.status_code == 403


def test_detail_not_found(client, admin_headers):
    r = client.get("/api/requests/999", headers=admin_headers)
    assert r.status_code == 404
    assert r.json()["detail"] == "신청을 찾을 수 없습니다."


def test_AC_007_02_fields_name_quantity_status(client, employee_headers, admin_headers):
    rid = _create(client, employee_headers, "볼펜", 4)
    client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    item = client.get("/api/requests", headers=employee_headers).json()[0]
    assert item == {"id": rid, "item_name": "볼펜", "quantity": 4, "status": "승인 완료"}
    detail = client.get(f"/api/requests/{rid}", headers=employee_headers).json()
    assert detail == item
