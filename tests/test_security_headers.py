from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import config, store
from app.main import app

EXPECTED_CSP = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self' data:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'; "
    "form-action 'self'"
)


@pytest.fixture
def isolated_client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(store, "_database_url", "")
    monkeypatch.setattr(store, "_database_path", tmp_path / "security-headers.sqlite3")
    store.initialize_store()
    return TestClient(app)


@pytest.mark.parametrize(
    ("path", "expected_status"),
    [
        ("/", 200),
        ("/config", 200),
        ("/health", 200),
        ("/static/app.js", 200),
        ("/auth/me", 401),
        ("/nonexistent-security-header-probe", 404),
    ],
)
def test_security_headers_applied_across_routes(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    expected_status: int,
) -> None:
    monkeypatch.setattr(config, "DEMO_MODE", True)
    response = isolated_client.get(path)
    assert response.status_code == expected_status
    assert response.headers.get("x-content-type-options") == "nosniff"
    assert response.headers.get("x-frame-options") == "DENY"
    assert response.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    assert response.headers.get("content-security-policy") == EXPECTED_CSP
    assert "strict-transport-security" not in response.headers


def test_hsts_header_depends_on_demo_mode_and_https(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 1. DEMO_MODE=True omits HSTS even when x-forwarded-proto is https
    monkeypatch.setattr(config, "DEMO_MODE", True)
    demo_https = isolated_client.get("/config", headers={"x-forwarded-proto": "https"})
    assert demo_https.status_code == 200
    assert demo_https.json() == {"demo_mode": True}
    assert "strict-transport-security" not in demo_https.headers

    # 2. DEMO_MODE=False on plain HTTP omits HSTS
    monkeypatch.setattr(config, "DEMO_MODE", False)
    prod_http = isolated_client.get("/config")
    assert prod_http.status_code == 200
    assert prod_http.json() == {"demo_mode": False}
    assert "strict-transport-security" not in prod_http.headers

    # 3. DEMO_MODE=False with x-forwarded-proto=https sets HSTS (comma-separated proxy header supported)
    prod_forwarded_https = isolated_client.get(
        "/config",
        headers={"x-forwarded-proto": "https, http"},
    )
    assert prod_forwarded_https.status_code == 200
    assert prod_forwarded_https.headers.get("strict-transport-security") == (
        "max-age=31536000; includeSubDomains"
    )

    # 4. DEMO_MODE=False with direct https scheme sets HSTS
    https_client = TestClient(app, base_url="https://testserver")
    prod_direct_https = https_client.get("/health")
    assert prod_direct_https.status_code == 200
    assert prod_direct_https.headers.get("strict-transport-security") == (
        "max-age=31536000; includeSubDomains"
    )
