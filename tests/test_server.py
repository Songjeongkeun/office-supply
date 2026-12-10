def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_version(client):
    r = client.get("/version")
    assert r.status_code == 200
    assert r.json() == {"sha": "test-sha"}


def test_root_serves_index_html(client):
    r = client.get("/")
    assert r.status_code == 200
    assert 'id="root"' in r.text


def test_static_asset_served(client):
    r = client.get("/assets/app.js")
    assert r.status_code == 200
    assert "console.log" in r.text


def test_static_path_traversal_blocked(client):
    r = client.get("/../test.db")
    assert r.status_code in (404, 400)


def test_unknown_api_not_html(client):
    r = client.get("/api/unknown")
    assert r.status_code == 404
