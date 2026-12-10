ACCESS_MSG = "접근 권한을 확인해 주세요."
STATE_MSG = "현재 상태에서는 처리할 수 없습니다."


def _create_request(client, headers, item_name="A4 용지", quantity=3):
    res = client.post(
        "/api/requests",
        json={"item_name": item_name, "quantity": quantity},
        headers=headers,
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_AC_001_01_create_request_saves_pending(client, employee_headers):
    response = client.post(
        "/api/requests",
        json={"item_name": "  A4 용지  ", "quantity": 5},
        headers=employee_headers,
    )
    assert response.status_code == 201
    created = response.json()
    assert isinstance(created["id"], int) and created["id"] > 0
    assert created["item_name"] == "A4 용지"
    assert created["quantity"] == 5
    assert created["status"] == "신청 대기"

    saved = client.get(f"/api/requests/{created['id']}", headers=employee_headers)
    assert saved.status_code == 200
    assert saved.json() == {
        "id": created["id"],
        "item_name": "A4 용지",
        "quantity": 5,
        "status": "신청 대기",
    }


def test_AC_001_01_create_request_rejects_invalid_input(client, employee_headers):
    res = client.post(
        "/api/requests",
        json={"item_name": "  볼펜  ", "quantity": 5},
        headers=employee_headers,
    )
    assert res.status_code == 201
    body = res.json()
    assert set(body.keys()) == {"id", "item_name", "quantity", "status"}
    assert isinstance(body["id"], int) and body["id"] > 0
    assert body["item_name"] == "볼펜"
    assert body["quantity"] == 5
    assert body["status"] == "신청 대기"

    detail = client.get(f"/api/requests/{body['id']}", headers=employee_headers)
    assert detail.status_code == 200
    assert detail.json() == body

    min_res = client.post(
        "/api/requests",
        json={"item_name": "a", "quantity": 1},
        headers=employee_headers,
    )
    assert min_res.status_code == 201
    assert min_res.json()["status"] == "신청 대기"

    max_res = client.post(
        "/api/requests",
        json={"item_name": "가" * 100, "quantity": 100},
        headers=employee_headers,
    )
    assert max_res.status_code == 201
    assert max_res.json()["item_name"] == "가" * 100
    assert max_res.json()["quantity"] == 100
    assert max_res.json()["status"] == "신청 대기"

    listed = client.get("/api/requests", headers=employee_headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 3
    assert all(item["status"] == "신청 대기" for item in listed.json())


def test_AC_002_01_owner_updates_pending_request(client, employee_headers):
    create_resp = client.post(
        "/api/requests",
        json={"item_name": "볼펜", "quantity": 3},
        headers=employee_headers,
    )
    assert create_resp.status_code == 201
    rid = create_resp.json()["id"]

    update_resp = client.patch(
        f"/api/requests/{rid}",
        json={"item_name": "  형광펜  ", "quantity": 10},
        headers=employee_headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json() == {
        "id": rid,
        "item_name": "형광펜",
        "quantity": 10,
        "status": "신청 대기",
    }

    detail_resp = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert detail_resp.status_code == 200
    assert detail_resp.json() == {
        "id": rid,
        "item_name": "형광펜",
        "quantity": 10,
        "status": "신청 대기",
    }


def test_AC_002_01_rejects_update_by_non_owner_or_non_pending(
    client, employee_headers, other_headers, admin_headers
):
    access_msg = "접근 권한을 확인해 주세요."
    state_msg = "현재 상태에서는 처리할 수 없습니다."

    created = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert created.status_code == 201
    rid = created.json()["id"]

    # 미인증, 타인 직원, 총무 관리자는 수정할 수 없다.
    unauth = client.patch(
        f"/api/requests/{rid}",
        json={"item_name": "볼펜", "quantity": 2},
    )
    assert unauth.status_code == 401
    assert unauth.json()["detail"] == access_msg

    for headers in (other_headers, admin_headers):
        res = client.patch(
            f"/api/requests/{rid}",
            json={"item_name": "볼펜", "quantity": 2},
            headers=headers,
        )
        assert res.status_code == 403
        assert res.json()["detail"] == access_msg

    unchanged = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert unchanged.status_code == 200
    assert unchanged.json() == {
        "id": rid,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "신청 대기",
    }

    # 본인 신청 대기 내역은 품목명과 수량을 수정할 수 있다.
    updated = client.patch(
        f"/api/requests/{rid}",
        json={"item_name": "  보드마커  ", "quantity": 5},
        headers=employee_headers,
    )
    assert updated.status_code == 200
    assert updated.json() == {
        "id": rid,
        "item_name": "보드마커",
        "quantity": 5,
        "status": "신청 대기",
    }

    # 취소 완료 상태에서는 수정이 거부되고 기존 값과 상태가 유지된다.
    assert client.post(f"/api/requests/{rid}/cancel", headers=employee_headers).status_code == 200
    res_cancelled = client.patch(
        f"/api/requests/{rid}",
        json={"item_name": "수정시도", "quantity": 1},
        headers=employee_headers,
    )
    assert res_cancelled.status_code == 409
    assert res_cancelled.json()["detail"] == state_msg
    assert client.get(f"/api/requests/{rid}", headers=employee_headers).json() == {
        "id": rid,
        "item_name": "보드마커",
        "quantity": 5,
        "status": "취소 완료",
    }

    # 승인 완료 및 지급 완료 상태에서는 수정이 거부된다.
    rid2 = client.post(
        "/api/requests",
        json={"item_name": "클립", "quantity": 4},
        headers=employee_headers,
    ).json()["id"]
    assert client.post(f"/api/requests/{rid2}/approve", headers=admin_headers).status_code == 200
    res_approved = client.patch(
        f"/api/requests/{rid2}",
        json={"item_name": "수정시도", "quantity": 1},
        headers=employee_headers,
    )
    assert res_approved.status_code == 409
    assert res_approved.json()["detail"] == state_msg
    assert client.get(f"/api/requests/{rid2}", headers=employee_headers).json() == {
        "id": rid2,
        "item_name": "클립",
        "quantity": 4,
        "status": "승인 완료",
    }

    assert client.post(f"/api/requests/{rid2}/pay", headers=admin_headers).status_code == 200
    res_paid = client.patch(
        f"/api/requests/{rid2}",
        json={"item_name": "수정시도", "quantity": 1},
        headers=employee_headers,
    )
    assert res_paid.status_code == 409
    assert res_paid.json()["detail"] == state_msg
    assert client.get(f"/api/requests/{rid2}", headers=employee_headers).json() == {
        "id": rid2,
        "item_name": "클립",
        "quantity": 4,
        "status": "지급 완료",
    }

    # 반려 완료 상태에서는 수정이 거부된다.
    rid3 = client.post(
        "/api/requests",
        json={"item_name": "노트", "quantity": 2},
        headers=employee_headers,
    ).json()["id"]
    assert client.post(f"/api/requests/{rid3}/reject", headers=admin_headers).status_code == 200
    res_rejected = client.patch(
        f"/api/requests/{rid3}",
        json={"item_name": "수정시도", "quantity": 1},
        headers=employee_headers,
    )
    assert res_rejected.status_code == 409
    assert res_rejected.json()["detail"] == state_msg
    assert client.get(f"/api/requests/{rid3}", headers=employee_headers).json() == {
        "id": rid3,
        "item_name": "노트",
        "quantity": 2,
        "status": "반려 완료",
    }


def test_AC_002_02_update_preserves_pending_status(client, employee_headers):
    create_res = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["status"] == "신청 대기"
    request_id = created["id"]

    update_res = client.patch(
        f"/api/requests/{request_id}",
        json={"item_name": "  보드마카  ", "quantity": 10},
        headers=employee_headers,
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated == {
        "id": request_id,
        "item_name": "보드마카",
        "quantity": 10,
        "status": "신청 대기",
    }

    detail_res = client.get(f"/api/requests/{request_id}", headers=employee_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["status"] == "신청 대기"
    assert detail_res.json()["item_name"] == "보드마카"
    assert detail_res.json()["quantity"] == 10


def test_AC_003_01_owner_cancels_pending_request(
    client, employee_headers, other_headers, admin_headers
):
    pending_res = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert pending_res.status_code == 201
    pending_id = pending_res.json()["id"]

    # 미인증, 타 직원, 총무 관리자는 취소할 수 없다.
    unauth = client.post(f"/api/requests/{pending_id}/cancel")
    assert unauth.status_code == 401
    assert unauth.json()["detail"] == "접근 권한을 확인해 주세요."

    for headers in (other_headers, admin_headers):
        forbidden = client.post(f"/api/requests/{pending_id}/cancel", headers=headers)
        assert forbidden.status_code == 403
        assert forbidden.json()["detail"] == "접근 권한을 확인해 주세요."

    assert client.get(f"/api/requests/{pending_id}", headers=employee_headers).json()["status"] == "신청 대기"

    # 신청 대기 상태가 아닌 내역(승인 완료 등)은 본인이라도 취소할 수 없다.
    approved_res = client.post(
        "/api/requests",
        json={"item_name": "볼펜", "quantity": 2},
        headers=employee_headers,
    )
    assert approved_res.status_code == 201
    approved_id = approved_res.json()["id"]
    assert client.post(f"/api/requests/{approved_id}/approve", headers=admin_headers).status_code == 200

    non_pending = client.post(f"/api/requests/{approved_id}/cancel", headers=employee_headers)
    assert non_pending.status_code == 409
    assert non_pending.json()["detail"] == "현재 상태에서는 처리할 수 없습니다."
    assert client.get(f"/api/requests/{approved_id}", headers=employee_headers).json()["status"] == "승인 완료"

    # 신청한 직원 본인은 신청 대기 내역을 취소할 수 있다.
    cancelled = client.post(f"/api/requests/{pending_id}/cancel", headers=employee_headers)
    assert cancelled.status_code == 200
    assert cancelled.json() == {
        "id": pending_id,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "취소 완료",
    }
    assert client.get(f"/api/requests/{pending_id}", headers=employee_headers).json()["status"] == "취소 완료"

    # 이미 취소 완료된 내역을 다시 취소할 수 없다.
    duplicate_cancel = client.post(f"/api/requests/{pending_id}/cancel", headers=employee_headers)
    assert duplicate_cancel.status_code == 409
    assert duplicate_cancel.json()["detail"] == "현재 상태에서는 처리할 수 없습니다."
    assert client.get(f"/api/requests/{pending_id}", headers=employee_headers).json()["status"] == "취소 완료"


def test_AC_003_01_rejects_cancel_by_non_owner_or_non_pending(
    client, employee_headers, other_headers, admin_headers
):
    pending_id = _create_request(client, employee_headers)

    unauth_res = client.post(f"/api/requests/{pending_id}/cancel")
    assert unauth_res.status_code == 401
    assert unauth_res.json()["detail"] == ACCESS_MSG

    for forbidden_headers in (other_headers, admin_headers):
        res = client.post(
            f"/api/requests/{pending_id}/cancel",
            headers=forbidden_headers,
        )
        assert res.status_code == 403
        assert res.json()["detail"] == ACCESS_MSG

    assert (
        client.get(f"/api/requests/{pending_id}", headers=employee_headers).json()["status"]
        == "신청 대기"
    )

    approved_id = _create_request(client, employee_headers)
    assert (
        client.post(f"/api/requests/{approved_id}/approve", headers=admin_headers).status_code
        == 200
    )
    res_approved = client.post(
        f"/api/requests/{approved_id}/cancel",
        headers=employee_headers,
    )
    assert res_approved.status_code == 409
    assert res_approved.json()["detail"] == STATE_MSG
    assert (
        client.get(f"/api/requests/{approved_id}", headers=employee_headers).json()["status"]
        == "승인 완료"
    )

    paid_id = _create_request(client, employee_headers)
    assert (
        client.post(f"/api/requests/{paid_id}/approve", headers=admin_headers).status_code
        == 200
    )
    assert (
        client.post(f"/api/requests/{paid_id}/pay", headers=admin_headers).status_code
        == 200
    )
    res_paid = client.post(
        f"/api/requests/{paid_id}/cancel",
        headers=employee_headers,
    )
    assert res_paid.status_code == 409
    assert res_paid.json()["detail"] == STATE_MSG
    assert (
        client.get(f"/api/requests/{paid_id}", headers=employee_headers).json()["status"]
        == "지급 완료"
    )

    rejected_id = _create_request(client, employee_headers)
    assert (
        client.post(f"/api/requests/{rejected_id}/reject", headers=admin_headers).status_code
        == 200
    )
    res_rejected = client.post(
        f"/api/requests/{rejected_id}/cancel",
        headers=employee_headers,
    )
    assert res_rejected.status_code == 409
    assert res_rejected.json()["detail"] == STATE_MSG
    assert (
        client.get(f"/api/requests/{rejected_id}", headers=employee_headers).json()["status"]
        == "반려 완료"
    )

    first_cancel = client.post(
        f"/api/requests/{pending_id}/cancel",
        headers=employee_headers,
    )
    assert first_cancel.status_code == 200
    assert first_cancel.json()["status"] == "취소 완료"

    duplicate_cancel = client.post(
        f"/api/requests/{pending_id}/cancel",
        headers=employee_headers,
    )
    assert duplicate_cancel.status_code == 409
    assert duplicate_cancel.json()["detail"] == STATE_MSG
    assert (
        client.get(f"/api/requests/{pending_id}", headers=employee_headers).json()["status"]
        == "취소 완료"
    )


def test_AC_003_02_cancel_changes_status_to_cancelled(client, employee_headers):
    created = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert created.status_code == 201
    rid = created.json()["id"]
    assert created.json()["status"] == "신청 대기"

    res = client.post(f"/api/requests/{rid}/cancel", headers=employee_headers)
    assert res.status_code == 200
    assert res.json() == {
        "id": rid,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "취소 완료",
    }

    detail = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert detail.status_code == 200
    assert detail.json()["status"] == "취소 완료"

    dup = client.post(f"/api/requests/{rid}/cancel", headers=employee_headers)
    assert dup.status_code == 409
    assert dup.json()["detail"] == "현재 상태에서는 처리할 수 없습니다."
    assert (
        client.get(f"/api/requests/{rid}", headers=employee_headers).json()["status"]
        == "취소 완료"
    )
