from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"


def _read(rel: str) -> str:
    return (SRC / rel).read_text(encoding="utf-8")


def test_AC_001_02_request_form_shows_detail_after_save():
    form_text = _read("screens/RequestForm.jsx")
    app_text = _read("App.jsx")
    detail_text = _read("screens/RequestDetail.jsx")

    create_call = "const created = await createRequest(name, qty);"
    nav_call = "navigate(`/requests/${created.id}`);"
    assert create_call in form_text
    assert nav_call in form_text
    assert form_text.index(create_call) < form_text.index(nav_call)

    assert "<RequestForm" in app_text
    assert "navigate={navigate}" in app_text
    assert r"hash.match(/^\/requests\/(\d+)$/)" in app_text
    assert "name: 'detail'" in app_text
    assert "route.name === 'detail'" in app_text
    assert "<RequestDetail" in app_text
    assert "id={route.id}" in app_text

    assert "getRequest(id)" in detail_text
    assert "신청 상세" in detail_text
    for field in ("data.item_name", "data.quantity", "data.status"):
        assert field in detail_text


def test_AC_007_02_list_and_detail_screens_render_fields():
    list_screen = _read("screens/RequestList.jsx")
    for token in [
        "listRequests()",
        "<th>품목명</th>",
        "<th>수량</th>",
        "<th>신청 상태</th>",
        "{item.item_name}",
        "{item.quantity}",
        "{item.status}",
    ]:
        assert token in list_screen

    detail_screen = _read("screens/RequestDetail.jsx")
    for token in [
        "getRequest(id)",
        "{data.status}",
        "<dt>품목명</dt>",
        "<dd>{data.item_name}</dd>",
        "<dt>수량</dt>",
        "<dd>{data.quantity}</dd>",
    ]:
        assert token in detail_screen

    app_source = _read("App.jsx")
    assert "<RequestList" in app_source
    assert "<RequestDetail" in app_source

    api_source = _read("api.js")
    assert "listRequests = () => request('/api/requests')" in api_source
    assert "getRequest = (id) => request(`/api/requests/${id}`)" in api_source
