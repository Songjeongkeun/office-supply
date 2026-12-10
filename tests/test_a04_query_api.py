def test_AC_007_01_employee_queries_only_own_requests(
    client, employee_headers, other_headers, admin_headers
):
    r1 = client.post(
        "/api/requests",
        json={"item_name": "볼펜", "quantity": 2},
        headers=employee_headers,
    )
    assert r1.status_code == 201
    req1 = r1.json()

    r2 = client.post(
        "/api/requests",
        json={"item_name": "노트", "quantity": 3},
        headers=other_headers,
    )
    assert r2.status_code == 201
    req2 = r2.json()

    r3 = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 5},
        headers=employee_headers,
    )
    assert r3.status_code == 201
    req3 = r3.json()

    # 직원(emp1) 목록 조회: 본인 신청만 id 내림차순으로 반환
    emp1_list = client.get("/api/requests", headers=employee_headers)
    assert emp1_list.status_code == 200
    assert emp1_list.json() == [req3, req1]

    # 다른 직원(emp2) 목록 조회: 본인 신청만 반환
    emp2_list = client.get("/api/requests", headers=other_headers)
    assert emp2_list.status_code == 200
    assert emp2_list.json() == [req2]

    # 직원 상세 조회: 본인 신청은 200, 타인 신청은 403 및 데이터 미반환
    own_detail = client.get(f"/api/requests/{req1['id']}", headers=employee_headers)
    assert own_detail.status_code == 200
    assert own_detail.json() == req1

    other_detail = client.get(f"/api/requests/{req2['id']}", headers=employee_headers)
    assert other_detail.status_code == 403
    assert other_detail.json() == {"detail": "접근 권한을 확인해 주세요."}

    # 총무 관리자 목록 조회: 전체 신청을 id 내림차순으로 반환
    admin_list = client.get("/api/requests", headers=admin_headers)
    assert admin_list.status_code == 200
    assert admin_list.json() == [req3, req2, req1]

    # 총무 관리자 상세 조회: 모든 직원의 신청 조회 가능
    for req in (req1, req2, req3):
        admin_detail = client.get(f"/api/requests/{req['id']}", headers=admin_headers)
        assert admin_detail.status_code == 200
        assert admin_detail.json() == req

    # 미인증 요청은 401 및 데이터 미반환
    unauth_list = client.get("/api/requests")
    assert unauth_list.status_code == 401
    assert unauth_list.json() == {"detail": "접근 권한을 확인해 주세요."}

    unauth_detail = client.get(f"/api/requests/{req1['id']}")
    assert unauth_detail.status_code == 401
    assert unauth_detail.json() == {"detail": "접근 권한을 확인해 주세요."}


def test_AC_007_01_admin_queries_all_requests(
    client, employee_headers, other_headers, admin_headers
):
    r1 = client.post(
        "/api/requests",
        json={"item_name": "볼펜", "quantity": 2},
        headers=employee_headers,
    )
    r2 = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 5},
        headers=other_headers,
    )
    r3 = client.post(
        "/api/requests",
        json={"item_name": "노트", "quantity": 3},
        headers=employee_headers,
    )
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 201

    id1 = r1.json()["id"]
    id2 = r2.json()["id"]
    id3 = r3.json()["id"]

    emp1_list = client.get("/api/requests", headers=employee_headers)
    assert emp1_list.status_code == 200
    assert [item["id"] for item in emp1_list.json()] == [id3, id1]

    emp2_list = client.get("/api/requests", headers=other_headers)
    assert emp2_list.status_code == 200
    assert [item["id"] for item in emp2_list.json()] == [id2]

    admin_list = client.get("/api/requests", headers=admin_headers)
    assert admin_list.status_code == 200
    assert [item["id"] for item in admin_list.json()] == [id3, id2, id1]

    assert client.get(f"/api/requests/{id1}", headers=employee_headers).status_code == 200
    forbidden = client.get(f"/api/requests/{id2}", headers=employee_headers)
    assert forbidden.status_code == 403
    assert forbidden.json() == {"detail": "접근 권한을 확인해 주세요."}

    for rid, expected_name in ((id1, "볼펜"), (id2, "A4 용지"), (id3, "노트")):
        detail = client.get(f"/api/requests/{rid}", headers=admin_headers)
        assert detail.status_code == 200
        assert detail.json()["item_name"] == expected_name


def test_AC_007_02_query_api_returns_item_quantity_status(client, employee_headers, admin_headers):
    def create(item_name, quantity):
        resp = client.post(
            "/api/requests",
            json={"item_name": item_name, "quantity": quantity},
            headers=employee_headers,
        )
        assert resp.status_code == 201
        return resp.json()["id"]

    id_pending = create("모니터 받침대", 2)

    id_approved = create("A4 용지", 10)
    assert client.post(f"/api/requests/{id_approved}/approve", headers=admin_headers).status_code == 200

    id_rejected = create("노트북 거치대", 1)
    assert client.post(f"/api/requests/{id_rejected}/reject", headers=admin_headers).status_code == 200

    id_cancelled = create("형광펜", 5)
    assert client.post(f"/api/requests/{id_cancelled}/cancel", headers=employee_headers).status_code == 200

    id_paid = create("무선 마우스", 3)
    assert client.post(f"/api/requests/{id_paid}/approve", headers=admin_headers).status_code == 200
    assert client.post(f"/api/requests/{id_paid}/pay", headers=admin_headers).status_code == 200

    expected = [
        {"id": id_paid, "item_name": "무선 마우스", "quantity": 3, "status": "지급 완료"},
        {"id": id_cancelled, "item_name": "형광펜", "quantity": 5, "status": "취소 완료"},
        {"id": id_rejected, "item_name": "노트북 거치대", "quantity": 1, "status": "반려 완료"},
        {"id": id_approved, "item_name": "A4 용지", "quantity": 10, "status": "승인 완료"},
        {"id": id_pending, "item_name": "모니터 받침대", "quantity": 2, "status": "신청 대기"},
    ]

    emp_list = client.get("/api/requests", headers=employee_headers)
    assert emp_list.status_code == 200
    assert emp_list.json() == expected

    admin_list = client.get("/api/requests", headers=admin_headers)
    assert admin_list.status_code == 200
    assert admin_list.json() == expected

    for item in expected:
        assert set(item.keys()) == {"id", "item_name", "quantity", "status"}

        emp_detail = client.get(f"/api/requests/{item['id']}", headers=employee_headers)
        assert emp_detail.status_code == 200
        assert emp_detail.json() == item

        admin_detail = client.get(f"/api/requests/{item['id']}", headers=admin_headers)
        assert admin_detail.status_code == 200
        assert admin_detail.json() == item
