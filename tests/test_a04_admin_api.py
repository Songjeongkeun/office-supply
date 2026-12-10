ACCESS_MSG = "접근 권한을 확인해 주세요."
STATE_MSG = "현재 상태에서는 처리할 수 없습니다."


def _create_pending_request(client, headers, item_name="A4 용지", quantity=3):
    res = client.post(
        "/api/requests",
        json={"item_name": item_name, "quantity": quantity},
        headers=headers,
    )
    assert res.status_code == 201
    return res.json()["id"]


def _get_status(client, headers, request_id):
    res = client.get(f"/api/requests/{request_id}", headers=headers)
    assert res.status_code == 200
    return res.json()["status"]


def test_AC_004_01_admin_approves_pending_request(
    client, employee_headers, other_headers, admin_headers, make_headers
):
    create_res = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert create_res.status_code == 201
    rid = create_res.json()["id"]
    assert create_res.json()["status"] == "신청 대기"

    unauth_res = client.post(f"/api/requests/{rid}/approve")
    assert unauth_res.status_code == 401
    assert unauth_res.json()["detail"] == "접근 권한을 확인해 주세요."

    for non_admin_headers in (
        employee_headers,
        other_headers,
        make_headers("guest1", ("guest",)),
    ):
        forbidden_res = client.post(f"/api/requests/{rid}/approve", headers=non_admin_headers)
        assert forbidden_res.status_code == 403
        assert forbidden_res.json()["detail"] == "접근 권한을 확인해 주세요."

    still_pending = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert still_pending.status_code == 200
    assert still_pending.json()["status"] == "신청 대기"

    approve_res = client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    assert approve_res.status_code == 200
    assert approve_res.json() == {
        "id": rid,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "승인 완료",
    }

    detail_res = client.get(f"/api/requests/{rid}", headers=admin_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["status"] == "승인 완료"


def test_AC_004_01_rejects_approve_by_non_admin_or_non_pending(
    client, employee_headers, other_headers, admin_headers, make_headers
):
    pending_id = _create_pending_request(client, employee_headers)

    unauth_res = client.post(f"/api/requests/{pending_id}/approve")
    assert unauth_res.status_code == 401
    assert unauth_res.json()["detail"] == ACCESS_MSG

    guest_headers = make_headers("guest1", ("guest",))
    for non_admin_headers in (employee_headers, other_headers, guest_headers):
        res = client.post(f"/api/requests/{pending_id}/approve", headers=non_admin_headers)
        assert res.status_code == 403
        assert res.json()["detail"] == ACCESS_MSG

    assert _get_status(client, admin_headers, pending_id) == "신청 대기"

    approved_res = client.post(f"/api/requests/{pending_id}/approve", headers=admin_headers)
    assert approved_res.status_code == 200
    assert approved_res.json()["status"] == "승인 완료"

    dup_approve_res = client.post(f"/api/requests/{pending_id}/approve", headers=admin_headers)
    assert dup_approve_res.status_code == 409
    assert dup_approve_res.json()["detail"] == STATE_MSG
    assert _get_status(client, admin_headers, pending_id) == "승인 완료"

    assert client.post(f"/api/requests/{pending_id}/pay", headers=admin_headers).status_code == 200
    paid_approve_res = client.post(f"/api/requests/{pending_id}/approve", headers=admin_headers)
    assert paid_approve_res.status_code == 409
    assert paid_approve_res.json()["detail"] == STATE_MSG
    assert _get_status(client, admin_headers, pending_id) == "지급 완료"

    rejected_id = _create_pending_request(client, employee_headers, "볼펜", 2)
    assert client.post(f"/api/requests/{rejected_id}/reject", headers=admin_headers).status_code == 200
    rejected_approve_res = client.post(f"/api/requests/{rejected_id}/approve", headers=admin_headers)
    assert rejected_approve_res.status_code == 409
    assert rejected_approve_res.json()["detail"] == STATE_MSG
    assert _get_status(client, admin_headers, rejected_id) == "반려 완료"

    cancelled_id = _create_pending_request(client, employee_headers, "마커", 1)
    assert client.post(f"/api/requests/{cancelled_id}/cancel", headers=employee_headers).status_code == 200
    cancelled_approve_res = client.post(f"/api/requests/{cancelled_id}/approve", headers=admin_headers)
    assert cancelled_approve_res.status_code == 409
    assert cancelled_approve_res.json()["detail"] == STATE_MSG
    assert _get_status(client, admin_headers, cancelled_id) == "취소 완료"


def test_AC_004_02_approve_changes_status_to_approved(client, employee_headers, admin_headers):
    create_resp = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    rid = created["id"]
    assert created["status"] == "신청 대기"

    approve_resp = client.post(f"/api/requests/{rid}/approve", headers=admin_headers)
    assert approve_resp.status_code == 200
    assert approve_resp.json() == {
        "id": rid,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "승인 완료",
    }

    detail_resp = client.get(f"/api/requests/{rid}", headers=admin_headers)
    assert detail_resp.status_code == 200
    assert detail_resp.json()["status"] == "승인 완료"


def test_AC_005_01_admin_rejects_pending_request(
    client, employee_headers, other_headers, admin_headers, make_headers
):
    created = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert created.status_code == 201
    rid = created.json()["id"]
    assert created.json()["status"] == "신청 대기"

    unauth = client.post(f"/api/requests/{rid}/reject")
    assert unauth.status_code == 401
    assert unauth.json()["detail"] == "접근 권한을 확인해 주세요."

    for headers in (
        employee_headers,
        other_headers,
        make_headers("guest1", ("guest",)),
    ):
        forbidden = client.post(f"/api/requests/{rid}/reject", headers=headers)
        assert forbidden.status_code == 403
        assert forbidden.json()["detail"] == "접근 권한을 확인해 주세요."

    still_pending = client.get(f"/api/requests/{rid}", headers=employee_headers)
    assert still_pending.status_code == 200
    assert still_pending.json()["status"] == "신청 대기"

    rejected = client.post(f"/api/requests/{rid}/reject", headers=admin_headers)
    assert rejected.status_code == 200
    assert rejected.json() == {
        "id": rid,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "반려 완료",
    }

    detail = client.get(f"/api/requests/{rid}", headers=admin_headers)
    assert detail.status_code == 200
    assert detail.json()["status"] == "반려 완료"


def test_AC_005_01_rejects_reject_by_non_admin_or_non_pending(
    client, employee_headers, other_headers, admin_headers
):
    access_msg = "접근 권한을 확인해 주세요."
    state_msg = "현재 상태에서는 처리할 수 없습니다."

    def create_pending():
        res = client.post(
            "/api/requests",
            json={"item_name": "A4 용지", "quantity": 3},
            headers=employee_headers,
        )
        assert res.status_code == 201
        return res.json()["id"]

    def get_status(rid):
        res = client.get(f"/api/requests/{rid}", headers=admin_headers)
        assert res.status_code == 200
        return res.json()["status"]

    rid_pending = create_pending()

    unauth_res = client.post(f"/api/requests/{rid_pending}/reject")
    assert unauth_res.status_code == 401
    assert unauth_res.json()["detail"] == access_msg
    assert get_status(rid_pending) == "신청 대기"

    for headers in (employee_headers, other_headers):
        forbidden_res = client.post(f"/api/requests/{rid_pending}/reject", headers=headers)
        assert forbidden_res.status_code == 403
        assert forbidden_res.json()["detail"] == access_msg
        assert get_status(rid_pending) == "신청 대기"

    rid_approved = create_pending()
    assert client.post(f"/api/requests/{rid_approved}/approve", headers=admin_headers).status_code == 200
    res_approved = client.post(f"/api/requests/{rid_approved}/reject", headers=admin_headers)
    assert res_approved.status_code == 409
    assert res_approved.json()["detail"] == state_msg
    assert get_status(rid_approved) == "승인 완료"

    assert client.post(f"/api/requests/{rid_approved}/pay", headers=admin_headers).status_code == 200
    res_paid = client.post(f"/api/requests/{rid_approved}/reject", headers=admin_headers)
    assert res_paid.status_code == 409
    assert res_paid.json()["detail"] == state_msg
    assert get_status(rid_approved) == "지급 완료"

    rid_cancelled = create_pending()
    assert client.post(f"/api/requests/{rid_cancelled}/cancel", headers=employee_headers).status_code == 200
    res_cancelled = client.post(f"/api/requests/{rid_cancelled}/reject", headers=admin_headers)
    assert res_cancelled.status_code == 409
    assert res_cancelled.json()["detail"] == state_msg
    assert get_status(rid_cancelled) == "취소 완료"

    ok_res = client.post(f"/api/requests/{rid_pending}/reject", headers=admin_headers)
    assert ok_res.status_code == 200
    assert ok_res.json()["status"] == "반려 완료"

    res_already_rejected = client.post(f"/api/requests/{rid_pending}/reject", headers=admin_headers)
    assert res_already_rejected.status_code == 409
    assert res_already_rejected.json()["detail"] == state_msg
    assert get_status(rid_pending) == "반려 완료"


def test_AC_005_02_reject_changes_status_to_rejected(client, employee_headers, admin_headers):
    create_res = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["status"] == "신청 대기"
    request_id = created["id"]

    reject_res = client.post(
        f"/api/requests/{request_id}/reject",
        headers=admin_headers,
    )
    assert reject_res.status_code == 200
    assert reject_res.json() == {
        "id": request_id,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "반려 완료",
    }

    detail_res = client.get(f"/api/requests/{request_id}", headers=admin_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["status"] == "반려 완료"


def test_AC_006_01_admin_pays_approved_request(client, employee_headers, other_headers, admin_headers):
    create_resp = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 5},
        headers=employee_headers,
    )
    assert create_resp.status_code == 201
    request_id = create_resp.json()["id"]

    approve_resp = client.post(f"/api/requests/{request_id}/approve", headers=admin_headers)
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "승인 완료"

    unauth_resp = client.post(f"/api/requests/{request_id}/pay")
    assert unauth_resp.status_code == 401
    assert unauth_resp.json()["detail"] == "접근 권한을 확인해 주세요."

    for non_admin_headers in (employee_headers, other_headers):
        forbidden_resp = client.post(f"/api/requests/{request_id}/pay", headers=non_admin_headers)
        assert forbidden_resp.status_code == 403
        assert forbidden_resp.json()["detail"] == "접근 권한을 확인해 주세요."

    still_approved = client.get(f"/api/requests/{request_id}", headers=admin_headers)
    assert still_approved.status_code == 200
    assert still_approved.json()["status"] == "승인 완료"

    pay_resp = client.post(f"/api/requests/{request_id}/pay", headers=admin_headers)
    assert pay_resp.status_code == 200
    assert pay_resp.json() == {
        "id": request_id,
        "item_name": "A4 용지",
        "quantity": 5,
        "status": "지급 완료",
    }

    detail_resp = client.get(f"/api/requests/{request_id}", headers=employee_headers)
    assert detail_resp.status_code == 200
    assert detail_resp.json()["status"] == "지급 완료"


def test_AC_006_01_rejects_pay_by_non_admin_or_non_approved(
    client, employee_headers, other_headers, admin_headers, make_headers
):
    access_msg = "접근 권한을 확인해 주세요."
    state_msg = "현재 상태에서는 처리할 수 없습니다."

    def create_request():
        res = client.post(
            "/api/requests",
            json={"item_name": "A4 용지", "quantity": 3},
            headers=employee_headers,
        )
        assert res.status_code == 201
        return res.json()["id"]

    def get_status(rid):
        res = client.get(f"/api/requests/{rid}", headers=admin_headers)
        assert res.status_code == 200
        return res.json()["status"]

    approved_id = create_request()
    assert client.post(f"/api/requests/{approved_id}/approve", headers=admin_headers).status_code == 200

    unauth_res = client.post(f"/api/requests/{approved_id}/pay")
    assert unauth_res.status_code == 401
    assert unauth_res.json()["detail"] == access_msg

    for non_admin_headers in (
        employee_headers,
        other_headers,
        make_headers("guest1", ("guest",)),
    ):
        forbidden_res = client.post(f"/api/requests/{approved_id}/pay", headers=non_admin_headers)
        assert forbidden_res.status_code == 403
        assert forbidden_res.json()["detail"] == access_msg

    assert get_status(approved_id) == "승인 완료"

    pending_id = create_request()
    pending_res = client.post(f"/api/requests/{pending_id}/pay", headers=admin_headers)
    assert pending_res.status_code == 409
    assert pending_res.json()["detail"] == state_msg
    assert get_status(pending_id) == "신청 대기"

    rejected_id = create_request()
    assert client.post(f"/api/requests/{rejected_id}/reject", headers=admin_headers).status_code == 200
    rejected_res = client.post(f"/api/requests/{rejected_id}/pay", headers=admin_headers)
    assert rejected_res.status_code == 409
    assert rejected_res.json()["detail"] == state_msg
    assert get_status(rejected_id) == "반려 완료"

    cancelled_id = create_request()
    assert client.post(f"/api/requests/{cancelled_id}/cancel", headers=employee_headers).status_code == 200
    cancelled_res = client.post(f"/api/requests/{cancelled_id}/pay", headers=admin_headers)
    assert cancelled_res.status_code == 409
    assert cancelled_res.json()["detail"] == state_msg
    assert get_status(cancelled_id) == "취소 완료"

    paid_res = client.post(f"/api/requests/{approved_id}/pay", headers=admin_headers)
    assert paid_res.status_code == 200
    assert paid_res.json()["status"] == "지급 완료"

    duplicate_paid_res = client.post(f"/api/requests/{approved_id}/pay", headers=admin_headers)
    assert duplicate_paid_res.status_code == 409
    assert duplicate_paid_res.json()["detail"] == state_msg
    assert get_status(approved_id) == "지급 완료"


def test_AC_006_02_pay_changes_status_to_paid(client, employee_headers, admin_headers):
    create_res = client.post(
        "/api/requests",
        json={"item_name": "A4 용지", "quantity": 3},
        headers=employee_headers,
    )
    assert create_res.status_code == 201
    request_id = create_res.json()["id"]

    approve_res = client.post(
        f"/api/requests/{request_id}/approve",
        headers=admin_headers,
    )
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "승인 완료"

    pay_res = client.post(
        f"/api/requests/{request_id}/pay",
        headers=admin_headers,
    )
    assert pay_res.status_code == 200
    assert pay_res.json() == {
        "id": request_id,
        "item_name": "A4 용지",
        "quantity": 3,
        "status": "지급 완료",
    }

    detail_res = client.get(f"/api/requests/{request_id}", headers=admin_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["status"] == "지급 완료"
