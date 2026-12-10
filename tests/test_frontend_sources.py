from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"


def _read(rel):
    return (SRC / rel).read_text(encoding="utf-8")


def test_AC_007_02_list_screen_columns_and_texts():
    text = _read("screens/RequestList.jsx")
    for s in ["신청 목록", "신규 신청", "품목명", "수량", "신청 상태", "role === 'employee'"]:
        assert s in text


def test_AC_007_01_list_screen_navigates_to_detail():
    assert "/requests/" in _read("screens/RequestList.jsx")


def test_AC_001_02_form_screen_texts_and_navigation():
    text = _read("screens/RequestForm.jsx")
    for s in ["신청 등록", "품목명", "수량", "등록", "navigate(`/requests/${created.id}`)", "disabled={submitting}"]:
        assert s in text


def test_AC_002_01_AC_003_01_AC_004_01_AC_005_01_AC_006_01_detail_buttons():
    text = _read("screens/RequestDetail.jsx")
    for s in ["신청 상세", "저장", "수정", "취소", "승인", "반려", "지급 확인"]:
        assert s in text
    assert "role === 'employee' && pending" in text
    assert "role === 'admin' && pending" in text
    assert "role === 'admin' && approved" in text


def test_AC_007_02_detail_shows_name_quantity_status():
    text = _read("screens/RequestDetail.jsx")
    for s in ["data.status", "data.item_name", "data.quantity"]:
        assert s in text


def test_fixed_messages_in_api():
    text = _read("api.js")
    for s in [
        "품목명과 수량을 확인해 주세요.",
        "접근 권한을 확인해 주세요.",
        "현재 상태에서는 처리할 수 없습니다.",
    ]:
        assert s in text


def test_frontend_project_files_exist():
    root = SRC.parent
    for name in ["package.json", "vite.config.js", "index.html"]:
        assert (root / name).is_file()
    assert (SRC / "main.jsx").is_file() and (SRC / "App.jsx").is_file() and (SRC / "styles.css").is_file()
