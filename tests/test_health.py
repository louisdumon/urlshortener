from shortener.main import api

from fastapi.testclient import TestClient

def test_health():
    with TestClient(api) as client:
        r = client.get("/health")
        assert r.status_code == 200

def test_invalid_link():
    with TestClient(api) as client:
        r = client.get("/supercool")
        assert r.status_code == 404

def test_link_creation():
    with TestClient(api) as client:
        url = "https://example.com/"
        r = client.post("/links", headers={"Content-Type": "application/json"}, json={"url":url})
        assert r.status_code == 201
        code = r.json()["code"]
        print(code)
        r = client.get(f"/{code}", follow_redirects=False)
        assert r.status_code == 307
        assert r.headers["location"] == url