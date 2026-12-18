import os

import pytest

from app import store

DATABASE_URL = os.getenv("DATABASE_URL", "")

pytestmark = pytest.mark.skipif(not DATABASE_URL, reason="DATABASE_URL is not configured")


@pytest.fixture(autouse=True)
def setup_postgres_test(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(store, "_database_url", DATABASE_URL)
    monkeypatch.setattr(store, "DEMO_MODE", True)


def test_postgres_builtin_seed_preserves_existing_document() -> None:
    store.initialize_store()
    store.reset_store()
    with store._connect() as connection:
        original = connection.execute(
            "SELECT id, content FROM knowledge_documents WHERE is_builtin = 1 ORDER BY id LIMIT 1"
        ).fetchone()
        assert original is not None
        connection.execute(
            "UPDATE knowledge_documents SET content = ? WHERE id = ?",
            ("Synthetic stale builtin content", original["id"]),
        )
    with store._connect() as connection:
        store.seed_builtin_knowledge(connection)
        restored = connection.execute(
            "SELECT id, content FROM knowledge_documents WHERE id = ?", (original["id"],)
        ).fetchone()
    assert restored["id"] == original["id"]
    assert restored["content"] == "Synthetic stale builtin content"


def test_postgres_schema_is_idempotent_and_ticket_lifecycle_works() -> None:
    store.initialize_store()
    store.initialize_store()
    store.reset_store()

    assert {user["username"] for user in store.list_users()} == {"user", "agent", "admin"}
    ticket = store.create_ticket(
        "PostgreSQL integration test",
        "Ensure a ticket can be created and read from the PostgreSQL backend.",
        "software",
        "medium",
        "user",
    )
    assert ticket["id"] > 0
    assert ticket["status"] == "new"
    assert store.get_ticket(ticket["id"])["title"] == "PostgreSQL integration test"

    store.assign_ticket(ticket["id"], "agent", "admin")
    store.add_comment(ticket["id"], "agent", "Please confirm whether the app is still failing.")
    store.update_ticket_status(ticket["id"], "in_progress", "agent")
    store.update_ticket_status(ticket["id"], "pending_waiting_user", "agent")
    store.update_ticket_status(ticket["id"], "in_progress", "agent")
    store.update_ticket_status(ticket["id"], "pending_waiting_user", "agent")
    waiting = store.add_comment(ticket["id"], "user", "It is still failing.")
    assert waiting["status"] == "in_progress"
    store.update_ticket_fields(
        ticket["id"],
        "agent",
        {"title": "PostgreSQL ticket updated", "description": "The ticket fields were updated."},
    )
    assert store.update_ticket_status(ticket["id"], "resolved", "agent")["status"] == "resolved"
    assert store.rate_ticket(ticket["id"], 5, "Resolved", "user")["rating"] == 5

    attachment = store.add_attachment(
        ticket["id"],
        "attachment-id",
        "diagnostic.txt",
        "stored-diagnostic.txt",
        "text/plain",
        16,
        "user",
    )
    assert store.get_attachment(attachment["id"])["stored_name"] == "stored-diagnostic.txt"

    session_id = store.save_chat_exchange(
        "user",
        None,
        "How do I troubleshoot this?",
        "Check the cited internal runbook.",
        [{"title": "Network", "source": "network.md"}],
    )
    chat = store.get_chat_session("user", session_id)
    assert chat is not None
    assert chat["messages"][1]["sources"] == [{"title": "Network", "source": "network.md"}]
    assert store.set_chat_feedback("user", chat["messages"][1]["id"], "up")
    assert store.get_chat_session("user", session_id)["messages"][1]["feedback"] == "up"

    analytics = store.get_analytics()
    assert analytics["total_tickets"] == 1
    assert analytics["average_rating"] == 5
    assert analytics["agent_performance"][0]["assignee"] == "agent"
    assert store.get_ticket_audit(ticket["id"])
    assert store.list_chat_sessions("user")[0]["id"] == session_id

    # Knowledge documents on PostgreSQL/Neon
    docs = store.list_knowledge_documents()
    assert len(docs) >= 30
    assert any(doc["slug"] == "wifi_network.md" for doc in docs)

    # Custom KB document lifecycle on PostgreSQL
    new_doc = store.create_knowledge_document(
        title="Neon Database SOP",
        category="software",
        tags="database, neon, postgres",
        content="# Neon Database SOP\n\nInstructions for managing Neon serverless database.",
        author="agent",
    )
    assert new_doc["status"] == "draft"
    submitted = store.update_knowledge_document(
        new_doc["id"],
        {"status": "pending_review"},
        actor="agent",
    )
    assert submitted is not None and submitted["status"] == "pending_review"
    approved = store.review_knowledge_document(
        new_doc["id"],
        action="approve",
        reviewer="admin",
    )
    assert approved is not None and approved["status"] == "published"
    versions = store.list_knowledge_versions(new_doc["id"])
    assert len(versions) >= 1

    # Verify repeated executions work without prepared statement caching errors
    for _ in range(10):
        assert store.get_user_credentials("admin") is not None

    store.archive_ticket(ticket["id"], "admin")
    assert store.get_ticket(ticket["id"]) is None
    assert store.get_analytics()["total_tickets"] == 0
    store.reset_store()
    assert store.get_analytics()["total_tickets"] == 0
    assert {user["username"] for user in store.list_users()} == {"user", "agent", "admin"}
    assert len(store.list_knowledge_documents()) >= 30


def test_postgres_password_reset_tokens_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(store, "_database_url", DATABASE_URL)
    store.initialize_store()
    store.reset_store()

    # 1. Update user email on PostgreSQL
    store.update_user("user", {"email": "postgres.user@opsmind.internal"})
    found = store.find_user_for_password_reset("postgres.user@opsmind.internal")
    assert found is not None
    assert found["username"] == "user"

    # 2. Create password reset token on PostgreSQL
    token = store.create_password_reset_token("user", expires_minutes=15)
    assert len(token) >= 32

    # 3. Reset password using the token
    new_pass = "PostgresNewSecurePass2026!"  # noqa: S105
    reset_username = store.reset_password_with_token(token, new_pass)
    assert reset_username == "user"

    # 4. Verify new password works
    creds = store.get_user_credentials("user")
    assert creds is not None
    assert store.verify_password(new_pass, creds["password_hash"])

    # 5. Token reuse must fail (single-use enforcement)
    reused = store.reset_password_with_token(token, "AnotherPassword123!")
    assert reused is None


def test_postgres_login_lockouts_and_security(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(store, "_database_url", DATABASE_URL)
    store.initialize_store()
    store.reset_store()

    test_ip = "192.0.2.1"
    # Initially no lockout
    assert store.get_lockout_remaining_seconds(test_ip) == 0

    # Record 4 failed attempts
    for _ in range(4):
        store.record_failed_login(test_ip)
    assert store.get_lockout_remaining_seconds(test_ip) == 0

    # 5th failed attempt triggers lockout
    store.record_failed_login(test_ip)
    remaining = store.get_lockout_remaining_seconds(test_ip)
    assert remaining > 0

    # Reset clears lockout
    store.reset_failed_logins(test_ip)
    assert store.get_lockout_remaining_seconds(test_ip) == 0


def test_postgres_knowledge_version_history_and_restore(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(store, "_database_url", DATABASE_URL)
    store.initialize_store()
    store.reset_store()

    # Create document
    doc = store.create_knowledge_document(
        title="PostgreSQL SOP",
        category="software",
        tags="database, postgresql",
        content="Version 1 content for PostgreSQL.",
        author="agent",
    )
    doc_id = doc["id"]

    # Update document creates version 2
    store.update_knowledge_document(
        doc_id,
        {"content": "Version 2 updated content with new guidelines."},
        actor="agent",
        change_summary="Update guidelines",
    )

    versions = store.list_knowledge_versions(doc_id)
    assert len(versions) >= 2

    # Restore version 1
    restored = store.restore_knowledge_version(doc_id, version_number=1, actor="admin")
    assert restored is not None
    updated_doc = store.get_knowledge_document(doc_id)
    assert updated_doc is not None
    assert "Version 1 content" in updated_doc["content"]


@pytest.mark.parametrize("change", ["edit", "archive", "reject", "restore", "delete", "publish"])
def test_postgres_kb_changes_reach_independent_warm_reader(change: str, knowledge_reader_process):
    from app.rag import build_retrieval_index, generate_answer, load_knowledge_base

    store.initialize_store()
    store.reset_store()
    with store._connect() as connection:
        connection.execute("UPDATE knowledge_documents SET status = 'archived'")
    load_knowledge_base.cache_clear()
    build_retrieval_index.cache_clear()
    initial = "# VPN FortiClient\nAUD08-INITIAL FortiClient VPN troubleshooting policy"
    revised = "# VPN FortiClient\nAUD08-REVISED FortiClient VPN troubleshooting policy"
    doc = store.create_knowledge_document(
        "VPN Worker Policy", "network", initial,
        status="draft" if change == "publish" else "published", author="admin",
    )
    if change == "restore":
        store.update_knowledge_document(doc["id"], {"content": revised}, "admin")
    question = "Tôi không kết nối được VPN FortiClient"
    assert generate_answer(question)["grounded"] is (change != "publish")
    with knowledge_reader_process() as ask:
        warm = ask(question)
        assert warm["grounded"] is (change != "publish")
        if change == "edit":
            store.update_knowledge_document(doc["id"], {"content": revised}, "admin")
        elif change == "archive":
            store.update_knowledge_document(doc["id"], {"status": "archived"}, "admin")
        elif change == "reject":
            store.update_knowledge_document(doc["id"], {"status": "draft"}, "admin")
        elif change == "publish":
            store.review_knowledge_document(doc["id"], "approve", "admin")
        elif change == "restore":
            store.restore_knowledge_version(doc["id"], 1, "admin")
        else:
            store.delete_knowledge_document(doc["id"])
        # No local cache clear in either process after the committed mutation.
        parent = generate_answer(question)
        remote = ask(question)
        assert remote["pid"] == warm["pid"]
        assert remote["matches"] == parent["matches"]
        assert remote["grounded"] is (change in {"edit", "restore", "publish"})
        if remote["grounded"]:
            marker = "AUD08-REVISED" if change == "edit" else "AUD08-INITIAL"
            assert marker in remote["matches"][0]["content"]
        else:
            assert remote["matches"] == remote["sources"] == []


@pytest.mark.parametrize("operation", ["reset", "consume", "issue"])
def test_postgres_concurrent_reset_operations_have_one_winner(operation: str) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    store.initialize_store()
    store.reset_store()
    token = store.create_password_reset_token("user")
    passwords = ["AUD07-FirstPassword-2026!", "AUD07-SecondPassword-2026!"]
    gate = Barrier(3)

    def run(index):
        gate.wait(timeout=10)
        if operation == "consume":
            return store.verify_and_consume_reset_token(token)
        if operation == "issue" and index == 1:
            return store.create_password_reset_token("user")
        return store.reset_password_with_token(token, passwords[index])

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run, index) for index in range(2)]
        gate.wait(timeout=10)
        results = [future.result(timeout=20) for future in futures]
    if operation == "issue":
        assert results[0] in {None, "user"}
        assert store.reset_password_with_token(results[1], passwords[1]) == "user"
    else:
        assert results.count("user") == 1
        assert results.count(None) == 1
        if operation == "reset":
            credentials = store.get_user_credentials("user")
            winner = results.index("user")
            assert store.verify_password(passwords[winner], credentials["password_hash"])
            assert not store.verify_password(passwords[1 - winner], credentials["password_hash"])
    assert store.verify_and_consume_reset_token(token) is None


def test_postgres_atomic_reset_rolls_back_token_on_password_write_failure() -> None:
    store.initialize_store()
    store.reset_store()
    token = store.create_password_reset_token("user")
    before = store.get_user_credentials("user")
    with store._connect() as connection:
        connection.execute(
            "CREATE OR REPLACE FUNCTION aud07_fail_password_write() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AUD07 synthetic failure'; END; $$"
        )
    try:
        with store._connect() as connection:
            connection.execute(
                "CREATE TRIGGER aud07_fail_password BEFORE UPDATE OF password_hash ON users "
                "FOR EACH ROW EXECUTE FUNCTION aud07_fail_password_write()"
            )
        with pytest.raises(store.DatabaseError, match="AUD07 synthetic failure"):
            store.reset_password_with_token(token, "AUD07-ResetPassword-2026!")
        assert store.get_user_credentials("user") == before
        with store._connect() as connection:
            row = connection.execute(
                "SELECT used FROM password_reset_tokens WHERE username = 'user'"
            ).fetchone()
            assert row["used"] == 0
    finally:
        with store._connect() as connection:
            connection.execute("DROP TRIGGER IF EXISTS aud07_fail_password ON users")
            connection.execute("DROP FUNCTION aud07_fail_password_write()")
    assert store.reset_password_with_token(token, "AUD07-ResetPassword-2026!") == "user"


def test_postgres_reset_links_are_revoked_on_security_updates() -> None:
    store.initialize_store()
    store.reset_store()
    store.create_user("pg.reset", "AUD06-InitialPassword-2026!", "user")
    token = store.create_password_reset_token("pg.reset")
    store.update_user_password("pg.reset", "AUD06-NewPassword-2026!")
    assert store.verify_and_consume_reset_token(token) is None
    token = store.create_password_reset_token("pg.reset")
    store.update_user("pg.reset", {"email": "new@example.com"})
    assert store.verify_and_consume_reset_token(token) is None
    token = store.create_password_reset_token("pg.reset")
    store.update_user("pg.reset", {"is_active": False})
    store.update_user("pg.reset", {"is_active": True})
    assert store.verify_and_consume_reset_token(token) is None
    token = store.create_password_reset_token("pg.reset")
    assert store.reset_password_with_token(token, "AUD06-RecoveredPassword-2026!") == "pg.reset"
    assert store.verify_and_consume_reset_token(token) is None


def test_postgres_user_profile_and_force_password_change(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(store, "_database_url", DATABASE_URL)
    store.initialize_store()
    store.reset_store()

    # Create new user with force_password_change=1
    user = store.create_user(
        username="pg.tester",
        password="InitialPassword123!",  # noqa: S106
        role="user",
        full_name="Postgres Tester",
        email="pg.tester@opsmind.internal",
        department="QA",
        phone="0901234567",
        force_password_change=1,
    )
    assert user["username"] == "pg.tester"

    creds = store.get_user_credentials("pg.tester")
    assert creds is not None
    assert creds["force_password_change"] == 1
    assert creds["department"] == "QA"

    # Update password and clear force_password_change
    store.update_user_password("pg.tester", "UpdatedPassword123!", force_password_change=0)
    updated_creds = store.get_user_credentials("pg.tester")
    assert updated_creds is not None
    assert updated_creds["force_password_change"] == 0
    assert store.verify_password("UpdatedPassword123!", updated_creds["password_hash"])


def test_postgres_markdown_import_uses_db_versions_and_unique_slug():
    from app.rag import save_knowledge_document

    store.initialize_store()
    store.reset_store()
    imported = save_knowledge_document('aud11-pg.md', 'AUD11 PG import', '# Synthetic', author='admin')
    assert imported['source'] == 'aud11-pg.md'
    assert imported['author'] == 'admin' and not imported['is_builtin']
    assert len(store.list_knowledge_versions(imported['id'])) == 1
    with pytest.raises(FileExistsError):
        save_knowledge_document('aud11-pg.md', 'Duplicate', '# Other', author='admin')
    assert store.get_knowledge_document(imported['id'])['content'] == '# Synthetic'
    assert len(store.list_knowledge_versions(imported['id'])) == 1


def test_postgres_markdown_version_failure_rolls_back_document():
    from app.rag import save_knowledge_document

    store.initialize_store()
    store.reset_store()
    with store._connect() as connection:
        connection.execute("""CREATE OR REPLACE FUNCTION aud11_reject_version() RETURNS trigger AS $$
            BEGIN
                IF NEW.title = 'AUD11 PG rollback' THEN
                    RAISE EXCEPTION 'AUD11 synthetic version failure';
                END IF;
                RETURN NEW;
            END; $$ LANGUAGE plpgsql""")
        connection.execute("""CREATE TRIGGER aud11_fail_version BEFORE INSERT ON knowledge_versions
            FOR EACH ROW EXECUTE FUNCTION aud11_reject_version()""")
    try:
        with pytest.raises(store.DatabaseError):
            save_knowledge_document('aud11-pg-rollback.md', 'AUD11 PG rollback', '# Synthetic', author='admin')
        assert store.get_knowledge_document('aud11-pg-rollback.md') is None
    finally:
        with store._connect() as connection:
            connection.execute('DROP TRIGGER IF EXISTS aud11_fail_version ON knowledge_versions')
            connection.execute('DROP FUNCTION IF EXISTS aud11_reject_version()')


def test_postgres_outbox_claim_is_exclusive_and_schema_idempotent(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from app import notification_outbox as outbox
    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'AUD13-fake-token')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', 'AUD13-fake-chat')
    monkeypatch.delenv('DISCORD_WEBHOOK_URL', raising=False)
    store.initialize_store()
    store.reset_store()
    store.create_ticket('AUD13 PG', 'Synthetic claim test', 'general', 'low', 'user')
    store.initialize_store()
    with ThreadPoolExecutor(max_workers=2) as pool:
        claims = list(pool.map(lambda _: outbox.claim(), range(2)))
    assert sum(item is not None for item in claims) == 1
    item = next(item for item in claims if item)
    assert outbox.finish(item, 'accepted')
    # Discord is retired; exactly one supported delivery exists per event.
    deliveries = outbox.list_deliveries()
    assert [(row['channel'], row['event_type'], row['status']) for row in deliveries] == [
        ('telegram', 'created', 'accepted')]


def test_postgres_escalation_outbox_is_atomic_and_single_under_concurrency(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from app import notification_outbox as outbox
    for key in ('TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID', 'DISCORD_WEBHOOK_URL'):
        monkeypatch.delenv(key, raising=False)
    store.initialize_store()
    store.reset_store()
    doc = store.create_ticket('AUD13 PG', 'Synthetic escalation test', 'general', 'low', 'user')
    store.update_ticket_status(doc['id'], 'in_progress', 'agent')
    original = outbox.enqueue

    def fail(*args, **kwargs):
        raise RuntimeError('Synthetic outbox failure')

    monkeypatch.setattr(outbox, 'enqueue', fail)
    with pytest.raises(RuntimeError):
        store.update_ticket_status(doc['id'], 'escalated', 'agent')
    assert store.get_ticket(doc['id'])['status'] == 'in_progress'
    monkeypatch.setattr(outbox, 'enqueue', original)

    def escalate():
        try:
            store.update_ticket_status(doc['id'], 'escalated', 'agent')
            return 'ok'
        except ValueError:
            return 'conflict'

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: escalate(), range(2))) == ['conflict', 'ok']
    assert [(row['channel'], row['event_type']) for row in outbox.list_deliveries()
            if row['event_type'] == 'escalated'] == [('telegram', 'escalated')]


def test_postgres_manual_notification_retry_is_serialized(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from app import notification_outbox as outbox
    for key in ('TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID', 'DISCORD_WEBHOOK_URL'):
        monkeypatch.delenv(key, raising=False)
    store.initialize_store()
    store.reset_store()
    store.create_ticket('AUD13 PG', 'Synthetic manual retry test', 'general', 'low', 'user')
    row = next(row for row in outbox.list_deliveries() if row['channel'] == 'telegram')
    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'AUD13-fake-token')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', 'AUD13-fake-chat')

    def retry():
        try:
            outbox.retry_delivery(row['id'], 'admin')
            return 'ok'
        except ValueError:
            return 'conflict'

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: retry(), range(2))) == ['conflict', 'ok']


@pytest.mark.parametrize('status', ['resolved', 'closed'])
def test_postgres_completed_assignment_is_frozen(status):
    store.initialize_store()
    store.reset_store()
    doc = store.create_ticket('AUD14 PG', 'Synthetic assignment test', 'general', 'low', 'user')
    store.assign_ticket(doc['id'], 'agent', 'admin')
    store.update_ticket_status(doc['id'], 'in_progress', 'agent')
    store.update_ticket_status(doc['id'], 'resolved', 'agent')
    if status == 'closed':
        store.update_ticket_status(doc['id'], 'closed', 'user')
    audit = store.get_ticket_audit(doc['id'])
    with pytest.raises(ValueError):
        store.assign_ticket(doc['id'], 'admin', 'admin')
    assert store.get_ticket(doc['id'])['assignee'] == 'agent'
    assert store.get_ticket_audit(doc['id']) == audit
    assert store.get_agent_analytics('agent')['resolved_tickets'] == 1


def test_postgres_assignment_serializes_with_resolution(monkeypatch):
    from test_assignment_policy import assert_assignment_serializes_with_resolution
    store.initialize_store()
    store.reset_store()
    assert_assignment_serializes_with_resolution(monkeypatch)


@pytest.mark.parametrize('changes', [({'is_active': False}, {'is_active': True}), ({'role': 'agent'}, {'role': 'user'})])
def test_postgres_old_sessions_do_not_resurrect(changes):
    from fastapi.testclient import TestClient
    from app.main import app
    store.initialize_store()
    store.reset_store()
    client = TestClient(app)
    token = client.post('/auth/login', json={'username': 'user', 'password': 'user'}).json()['token']
    for change in changes:
        store.update_user('user', change)
        assert client.get('/auth/me', headers={'Authorization': 'Bearer ' + token}).status_code == 401
    fresh = client.post('/auth/login', json={'username': 'user', 'password': 'user'}).json()['token']
    assert client.get('/auth/me', headers={'Authorization': 'Bearer ' + fresh}).status_code == 200


def test_postgres_session_epoch_cas_and_initializer_preserve_new_sessions():
    from concurrent.futures import ThreadPoolExecutor
    store.initialize_store()
    store.reset_store()
    epoch = store.get_user_credentials('user')['session_epoch']
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: store.revoke_user_sessions('user', epoch), range(2))) == [False, True]
    current = store.get_user_credentials('user')['session_epoch']
    assert len(current) == 64 and current != epoch
    store.initialize_store()
    assert store.get_user_credentials('user')['session_epoch'] == current


def test_postgres_session_epoch_rolls_back_with_account_change(monkeypatch):
    store.initialize_store()
    store.reset_store()
    epoch = store.get_user_credentials('user')['session_epoch']

    def fail(*args):
        raise RuntimeError('AUD15 synthetic account rollback')

    monkeypatch.setattr(store, '_revoke_password_reset_tokens', fail)
    with pytest.raises(RuntimeError):
        store.update_user('user', {'is_active': False})
    user = store.get_user_credentials('user')
    assert user['is_active'] == 1 and user['session_epoch'] == epoch


@pytest.mark.parametrize('scenario', ['csat', 'comment', 'status', 'kb_partial', 'kb_review', 'kb_restore', 'unique'])
def test_postgres_aud23_concurrent_business_writes(monkeypatch, scenario):
    from test_aud23_concurrency import (
        assert_csat_one_winner, assert_comment_does_not_undo_resolution,
        assert_status_one_winner, assert_kb_partial_updates_preserved,
        test_kb_all_version_writers_lock_current_document,
        test_database_rejects_duplicate_kb_version,
    )
    store.initialize_store()
    store.reset_store()
    actions = {
        'csat': lambda: assert_csat_one_winner(monkeypatch),
        'comment': lambda: assert_comment_does_not_undo_resolution(monkeypatch),
        'status': lambda: assert_status_one_winner(monkeypatch),
        'kb_partial': lambda: assert_kb_partial_updates_preserved(monkeypatch),
        'kb_review': lambda: test_kb_all_version_writers_lock_current_document(monkeypatch, 'review'),
        'kb_restore': lambda: test_kb_all_version_writers_lock_current_document(monkeypatch, 'restore'),
        'unique': test_database_rejects_duplicate_kb_version,
    }
    actions[scenario]()


@pytest.mark.parametrize('scenario',['claim','accepted','superseded'])
def test_postgres_durable_credential_email(monkeypatch,scenario):
    from app import config, email_outbox
    from test_email_delivery import (
        test_exclusive_claim_and_stale_lease_cannot_acknowledge,
        test_provider_acceptance_is_terminal_and_not_a_read_receipt,
        test_new_link_supersedes_prior_job_and_token,
    )
    monkeypatch.setattr(config,'DEMO_MODE',True)
    monkeypatch.setattr(config,'EMAIL_PROVIDER','console')
    monkeypatch.setattr(config,'PUBLIC_BASE_URL','')
    store.initialize_store()
    store.reset_store()
    actions={
        'claim':lambda:test_exclusive_claim_and_stale_lease_cannot_acknowledge(),
        'accepted':lambda:test_provider_acceptance_is_terminal_and_not_a_read_receipt(monkeypatch),
        'superseded':lambda:test_new_link_supersedes_prior_job_and_token(),
    }
    actions[scenario]()
    assert email_outbox.list_deliveries()


def test_postgres_email_enqueue_failure_rolls_back_account(monkeypatch):
    from app import config, email_outbox
    monkeypatch.setattr(config,'DEMO_MODE',True)
    monkeypatch.setattr(config,'EMAIL_PROVIDER','console')
    store.initialize_store()
    store.reset_store()

    def fail(*args):
        raise RuntimeError('Synthetic enqueue failure')

    monkeypatch.setattr(email_outbox,'enqueue',fail)
    import secrets
    with pytest.raises(RuntimeError,match='Synthetic'):
        store.create_user('emailrollback',secrets.token_urlsafe(24),'user',email='user@example.invalid',
                          invitation_base_url='http://testserver')
    assert store.get_user_credentials('emailrollback') is None


def test_postgres_request_key_and_incident_persistence():
    from concurrent.futures import ThreadPoolExecutor
    store.initialize_store()
    store.reset_store()
    args = ('Postgres request test', 'Synthetic request description', 'hardware', 'medium', 'user')
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: store.create_ticket(*args, request_key='pg-request-key-00001'), range(2)))
    assert results[0]['id'] == results[1]['id']
    assert store.get_ticket_request('user', 'pg-request-key-00001')['id'] == results[0]['id']
    assert store.get_ticket_request('admin', 'pg-request-key-00001') is None
    with pytest.raises(ValueError):
        store.create_ticket('Other request title', *args[1:], request_key='pg-request-key-00001')
    context = {'topic': 'printer', 'facts': {}}
    session = store.save_chat_exchange('user', None, 'Máy in Offline', 'Cần dữ kiện', [], incident_context=context)
    assert store.get_incident_context('user', session) == context
    assert store.get_incident_context('admin', session) is None


def test_postgres_list_tickets_batched_constant_queries_and_parity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store.initialize_store()
    store.reset_store()

    executed: list[str] = []
    original_execute = store._PostgresConnection.execute

    def counting_execute(self, query: str, parameters=()):
        executed.append(query.strip())
        return original_execute(self, query, parameters)

    monkeypatch.setattr(store._PostgresConnection, "execute", counting_execute)

    # N = 0 -> 1 query
    executed.clear()
    assert store.list_tickets("admin", "admin") == []
    assert len(executed) == 1

    # Seed 5 tickets with multiple comments & attachments (plus 1 with 0 relations)
    monkeypatch.setattr(store._PostgresConnection, "execute", original_execute)
    ticket_ids: list[int] = []
    for idx in range(5):
        ticket = store.create_ticket(
            f"PG Batched Ticket {idx}",
            f"Synthetic PG batched query test {idx}",
            "network",
            "medium",
            "user",
        )
        tid = ticket["id"]
        ticket_ids.append(tid)
        if idx > 0:
            store.add_comment(tid, "user", f"PG comment 1 ({tid})")
            store.add_comment(tid, "agent", f"PG comment 2 ({tid})")
            store.add_attachment(
                tid,
                f"pg-att-{tid}-1",
                f"pg_{tid}_1.txt",
                f"pg_stored_{tid}_1.txt",
                "text/plain",
                64,
                "user",
            )
            store.add_attachment(
                tid,
                f"pg-att-{tid}-2",
                f"pg_{tid}_2.png",
                f"pg_stored_{tid}_2.png",
                "image/png",
                512,
                "agent",
            )

    monkeypatch.setattr(store._PostgresConnection, "execute", counting_execute)
    executed.clear()
    listed = store.list_tickets("admin", "admin")
    assert len(listed) == 5
    assert len(executed) <= 3, f"Expected <= 3 PG queries for N=5, got {len(executed)}: {executed}"
    assert any("ANY(" in sql and "::int[]" in sql for sql in executed)

    monkeypatch.setattr(store._PostgresConnection, "execute", original_execute)
    assert [(t["updated_at"], t["id"]) for t in listed] == sorted(
        [(t["updated_at"], t["id"]) for t in listed],
        reverse=True,
    )
    for item in listed:
        assert store.get_ticket(item["id"]) == item


def test_postgres_account_audit_logs_and_reset_store() -> None:
    store.initialize_store()
    store.reset_store()

    store.create_user(
        "pg_audit_user",
        "PgAuditPass2026!",
        "user",
        email="pg1@opsmind.internal",
        actor="admin",
    )
    store.update_user(
        "pg_audit_user",
        {"role": "agent", "is_active": False, "email": "pg2@opsmind.internal"},
        actor="admin",
    )
    store.admin_reset_password("pg_audit_user", "PgAdminReset2026!", actor="admin")
    store.update_user_password("pg_audit_user", "PgSelfChange2026!", actor="pg_audit_user")
    store.delete_user_and_anonymize("pg_audit_user", actor="admin")

    logs = store.list_account_audit_logs(target_user="pg_audit_user", limit=50)
    actions = {entry["action"] for entry in logs}
    assert {
        "account_created",
        "role_changed",
        "active_status_changed",
        "email_changed",
        "admin_password_reset",
        "password_changed",
        "account_deleted",
    }.issubset(actions)

    store.reset_store()
    assert store.list_account_audit_logs(limit=50) == []
