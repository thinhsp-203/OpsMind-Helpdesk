from __future__ import annotations

import json
import secrets
import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    from app.main import _failed_logins, _forgot_password_attempts

    _failed_logins.clear()
    _forgot_password_attempts.clear()
    database = tmp_path / "td04-audit.sqlite3"
    monkeypatch.setattr(store, "_database_path", database)
    monkeypatch.setattr(store, "_database_url", "")
    store.initialize_store()
    store.reset_store()
    yield database
    _failed_logins.clear()
    _forgot_password_attempts.clear()


def _login(username: str, password: str | None = None) -> str:
    res = client.post("/auth/login", json={"username": username, "password": password or username})
    assert res.status_code == 200, res.text
    return res.json()["token"]


def _headers(username: str, password: str | None = None) -> dict[str, str]:
    return {"Authorization": f"Bearer {_login(username, password)}"}


def test_all_seven_account_audit_flows_and_api_filtering() -> None:
    admin_hdrs = _headers("admin")

    # 1. account_created via POST /admin/users
    initial_pw = f"Init-{secrets.token_urlsafe(12)}"
    create_res = client.post(
        "/admin/users",
        headers=admin_hdrs,
        json={
            "username": "audit_staff",
            "password": initial_pw,
            "role": "user",
            "full_name": "Audit Staff",
            "email": "staff1@opsmind.internal",
            "department": "IT",
        },
    )
    assert create_res.status_code == 201, create_res.text

    # 2 & 3. role_changed & active_status_changed (multi-field atomic update)
    patch_res = client.patch(
        "/admin/users/audit_staff",
        headers=admin_hdrs,
        json={"role": "agent", "is_active": False},
    )
    assert patch_res.status_code == 200

    # Re-enable so user can log in
    assert (
        client.patch(
            "/admin/users/audit_staff",
            headers=admin_hdrs,
            json={"is_active": True},
        ).status_code
        == 200
    )

    # 4a. email_changed via PATCH /admin/users/{username}
    assert (
        client.patch(
            "/admin/users/audit_staff",
            headers=admin_hdrs,
            json={"email": "staff2@opsmind.internal"},
        ).status_code
        == 200
    )

    # 5. admin_password_reset via POST /admin/users/{username}/reset-password
    admin_set_pw = f"Admin-{secrets.token_urlsafe(12)}"
    reset_res = client.post(
        "/admin/users/audit_staff/reset-password",
        headers=admin_hdrs,
        json={"new_password": admin_set_pw, "force_change": False},
    )
    assert reset_res.status_code == 200

    # 6a. password_changed via POST /auth/change-password
    self_pw = f"Self-{secrets.token_urlsafe(12)}"
    staff_hdrs = _headers("audit_staff", admin_set_pw)
    change_res = client.post(
        "/auth/change-password",
        headers=staff_hdrs,
        json={"old_password": admin_set_pw, "new_password": self_pw},
    )
    assert change_res.status_code == 200

    # 4b. email_changed via PATCH /auth/profile
    staff_hdrs = _headers("audit_staff", self_pw)
    profile_res = client.patch(
        "/auth/profile",
        headers=staff_hdrs,
        json={
            "email": "staff3@opsmind.internal",
            "current_password": self_pw,
        },
    )
    assert profile_res.status_code == 200

    # 6b. password_reset_by_token via POST /auth/reset-password
    token_res = client.post("/admin/users/audit_staff/create-reset-token", headers=admin_hdrs)
    assert token_res.status_code == 200
    raw_token = token_res.json()["token"]
    token_new_pw = f"Token-{secrets.token_urlsafe(12)}"
    token_reset_res = client.post(
        "/auth/reset-password",
        json={"token": raw_token, "new_password": token_new_pw},
    )
    assert token_reset_res.status_code == 200

    # 7a. account_deleted (admin mode)
    del_admin_res = client.request(
        "DELETE",
        "/admin/users/audit_staff",
        headers=admin_hdrs,
        json={"confirm_username": "audit_staff"},
    )
    assert del_admin_res.status_code == 200

    # 7b. account_deleted (self mode via DELETE /auth/me)
    del_self_res = client.delete("/auth/me", headers=_headers("user"))
    assert del_self_res.status_code == 200

    # Query GET /admin/account-audit-logs
    logs_res = client.get("/admin/account-audit-logs?limit=50", headers=admin_hdrs)
    assert logs_res.status_code == 200
    logs = logs_res.json()
    assert [entry["id"] for entry in logs] == sorted((entry["id"] for entry in logs), reverse=True)

    # Verify audit records for audit_staff persist even after deletion
    staff_logs_res = client.get(
        "/admin/account-audit-logs?target_user=audit_staff&limit=50",
        headers=admin_hdrs,
    )
    assert staff_logs_res.status_code == 200
    staff_logs = staff_logs_res.json()
    actions = [entry["action"] for entry in staff_logs]
    for expected_action in (
        "account_created",
        "role_changed",
        "active_status_changed",
        "email_changed",
        "admin_password_reset",
        "password_changed",
        "password_reset_by_token",
        "account_deleted",
    ):
        assert expected_action in actions

    created_log = next(e for e in staff_logs if e["action"] == "account_created")
    assert created_log["actor"] == "admin"
    assert created_log["details"] == {
        "role": "user",
        "email_configured": True,
        "force_password_change": True,
    }

    role_log = next(e for e in staff_logs if e["action"] == "role_changed")
    assert role_log["actor"] == "admin"
    assert role_log["details"] == {"from_role": "user", "to_role": "agent"}

    email_logs = [e for e in staff_logs if e["action"] == "email_changed"]
    assert any(
        e["actor"] == "admin"
        and e["details"] == {"from_email": "staff1@opsmind.internal", "to_email": "staff2@opsmind.internal"}
        for e in email_logs
    )
    assert any(
        e["actor"] == "audit_staff"
        and e["details"] == {"from_email": "staff2@opsmind.internal", "to_email": "staff3@opsmind.internal"}
        for e in email_logs
    )

    admin_del_log = next(e for e in staff_logs if e["action"] == "account_deleted")
    assert admin_del_log["actor"] == "admin"
    assert admin_del_log["details"]["mode"] == "admin"
    assert admin_del_log["details"]["anonymized_as"] == store.ANONYMIZED_USER

    self_del_res = client.get(
        "/admin/account-audit-logs?target_user=user&action=account_deleted",
        headers=admin_hdrs,
    )
    assert self_del_res.status_code == 200
    self_del_logs = self_del_res.json()
    assert len(self_del_logs) == 1
    assert self_del_logs[0]["actor"] == "user"
    assert self_del_logs[0]["details"]["mode"] == "self"

    # Security invariant: zero passwords, hashes, or raw tokens in audit details
    serialized_logs = json.dumps(logs, ensure_ascii=False)
    for sensitive in (initial_pw, admin_set_pw, self_pw, token_new_pw, raw_token, "pbkdf2_sha256"):
        assert sensitive not in serialized_logs


def test_account_audit_rbac_and_limit_bounds() -> None:
    assert client.get("/admin/account-audit-logs").status_code == 401
    assert client.get("/admin/account-audit-logs", headers=_headers("user")).status_code == 403
    assert client.get("/admin/account-audit-logs", headers=_headers("agent")).status_code == 403

    admin_hdrs = _headers("admin")
    assert client.get("/admin/account-audit-logs?limit=0", headers=admin_hdrs).status_code == 422
    assert client.get("/admin/account-audit-logs?limit=201", headers=admin_hdrs).status_code == 422
    assert client.get("/admin/account-audit-logs?limit=1", headers=admin_hdrs).status_code == 200

    with pytest.raises(ValueError):
        store.list_account_audit_logs(limit=0)
    with pytest.raises(ValueError):
        store.list_account_audit_logs(limit=201)


def test_missing_user_and_noop_updates_emit_no_audit_rows() -> None:
    before = len(store.list_account_audit_logs(limit=200))

    store.update_user_password("nonexistent_user", "ValidLongPass1234!")
    store.admin_reset_password("nonexistent_user", "ValidLongPass1234!", actor="admin")
    assert store.update_user("nonexistent_user", {"role": "agent"}, actor="admin") is None
    assert len(store.list_account_audit_logs(limit=200)) == before

    # Set email once, then repeat no-op updates differing only in case/whitespace
    store.update_user("user", {"email": "UserOne@OpsMind.Internal"}, actor="admin")
    after_first_email = len(store.list_account_audit_logs(limit=200))
    assert after_first_email == before + 1

    store.update_user(
        "user",
        {"role": "user", "is_active": True, "email": "  userone@opsmind.internal  ", "full_name": "Same Name"},
        actor="admin",
    )
    assert len(store.list_account_audit_logs(limit=200)) == after_first_email


def test_account_deletion_rollback_also_rolls_back_audit_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = len(store.list_account_audit_logs(target_user="user", action="account_deleted", limit=50))

    # Inject a failure during notification_outbox payload scanning or password reset deletion
    original_connect = store._connect

    class FailingDeleteConnection:
        def __init__(self) -> None:
            self._real = original_connect()

        def __enter__(self) -> FailingDeleteConnection:
            self._real.__enter__()
            return self

        def __exit__(self, *args: object) -> bool | None:
            return self._real.__exit__(*args)

        def execute(self, sql: str, parameters: object = ()) -> sqlite3.Cursor:
            if "DELETE FROM users WHERE username" in sql:
                raise RuntimeError("Simulated mid-transaction failure during user deletion")
            return self._real.execute(sql, parameters)

        def __getattr__(self, name: str) -> object:
            return getattr(self._real, name)

    monkeypatch.setattr(store, "_connect", lambda: FailingDeleteConnection())
    with pytest.raises(RuntimeError, match="Simulated mid-transaction failure"):
        store.delete_user_and_anonymize("user", actor="admin")
    monkeypatch.setattr(store, "_connect", original_connect)

    assert store.get_user_credentials("user") is not None
    after = len(store.list_account_audit_logs(target_user="user", action="account_deleted", limit=50))
    assert after == before


def test_legacy_sqlite_migration_adds_account_audit_logs_and_preserves_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    legacy_db = tmp_path / "legacy-td04.sqlite3"
    conn = sqlite3.connect(legacy_db)
    conn.executescript(
        """
        CREATE TABLE users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('user', 'agent', 'admin'))
        );
        INSERT INTO users (username, password_hash, role)
        VALUES ('legacy_admin', 'legacy-hash', 'admin');
        """
    )
    conn.close()

    monkeypatch.setattr(store, "_database_path", legacy_db)
    monkeypatch.setattr(store, "_database_url", "")
    monkeypatch.setattr(store, "DEMO_MODE", True)
    store.initialize_store()

    with sqlite3.connect(legacy_db) as migrated:
        tables = {
            row[0]
            for row in migrated.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        legacy_row = migrated.execute(
            "SELECT username, role FROM users WHERE username = 'legacy_admin'"
        ).fetchone()

    assert "account_audit_logs" in tables
    assert legacy_row == ("legacy_admin", "admin")

    store.update_user("legacy_admin", {"email": "legacy@opsmind.internal"}, actor="legacy_admin")
    logs = store.list_account_audit_logs(target_user="legacy_admin")
    assert len(logs) == 1
    assert logs[0]["action"] == "email_changed"
