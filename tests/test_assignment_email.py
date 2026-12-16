import json
import os
from unittest.mock import Mock

from fastapi.testclient import TestClient
import pytest

from app import config, email_sender, notification_outbox as outbox, store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True, params=['sqlite', 'postgres'])
def isolated_assign_env(request, tmp_path, monkeypatch):
    database_url = os.getenv('DATABASE_URL', '') if request.param == 'postgres' else ''
    if request.param == 'postgres' and not database_url:
        pytest.skip('DATABASE_URL is not configured for PostgreSQL assignment email tests')
    monkeypatch.setattr(store, '_database_url', database_url)
    monkeypatch.setattr(store, '_database_path', tmp_path / 'assign_email.sqlite3')
    monkeypatch.setattr(store, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'EMAIL_PROVIDER', 'console')
    monkeypatch.setattr(config, 'PUBLIC_BASE_URL', 'https://helpdesk.example.com')
    for key in ('TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID', 'TELEGRAM_CRITICAL_CHAT_ID'):
        monkeypatch.delenv(key, raising=False)
    email_sender.clear_outbox()
    store.initialize_store()
    store.reset_store()
    yield
    email_sender.clear_outbox()
    store.close_database_pool()


def _login(username: str, password: str) -> dict[str, str]:
    res = client.post('/auth/login', json={'username': username, 'password': password})
    assert res.status_code == 200, res.text
    return {'Authorization': 'Bearer ' + res.json()['token']}


def test_assign_ticket_sends_minimal_email_and_excludes_sensitive_fields():
    store.create_user('it-nhan', 'StrongPass123!', 'agent', email='it-nhan@opsmind.internal')
    private_desc = 'INTERNAL_INCIDENT_BODY_DO_NOT_EMAIL_12345'
    ticket = store.create_ticket('VPN khong ket noi duoc', private_desc, 'network', 'high', 'user')

    res = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=_login('admin', 'admin'),
        json={'assignee': 'it-nhan'},
    )
    assert res.status_code == 200, res.text

    deliveries = [r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']
    assert len(deliveries) == 1
    assert deliveries[0]['channel'] == 'email'
    assert deliveries[0]['recipient'] == 'it-nhan'
    assert deliveries[0]['status'] == 'accepted'

    # Outbox payload must not persist raw email address, ticket description, or requester.
    with store._connect() as conn:
        raw_payload = conn.execute(
            'SELECT payload FROM notification_outbox WHERE id = ?',
            (deliveries[0]['id'],),
        ).fetchone()['payload']
    parsed = json.loads(raw_payload)
    assert 'description' not in parsed
    assert 'requester' not in parsed
    assert private_desc not in raw_payload
    assert 'it-nhan@opsmind.internal' not in raw_payload

    sent = email_sender.get_outbox()
    assert len(sent) == 1
    assert sent[0]['to'] == 'it-nhan@opsmind.internal'
    assert f"#{ticket['id']}" in sent[0]['subject']
    assert 'P2 · Cao' in sent[0]['subject']
    assert 'VPN khong ket noi duoc' in sent[0]['body']
    assert f"https://helpdesk.example.com/#ticket-{ticket['id']}" in sent[0]['body']
    assert '(GMT+7)' in sent[0]['body']
    assert private_desc not in sent[0]['body']
    assert 'user' not in sent[0]['body'].lower().split('opsmind')[0]


def test_self_assign_and_duplicate_assign_do_not_send_email():
    store.create_user('it-self', 'StrongPass123!', 'agent', email='it-self@opsmind.internal')
    store.create_user('it-other', 'StrongPass123!', 'agent', email='it-other@opsmind.internal')
    ticket = store.create_ticket('May in bao loi spooler', 'Spooler stops printing', 'hardware', 'medium', 'user')

    # Self-assign: agent assigns to themselves -> no email
    res_self = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=_login('it-self', 'StrongPass123!'),
        json={'assignee': 'it-self'},
    )
    assert res_self.status_code == 200
    assert [r for r in outbox.list_deliveries() if r['event_type'] == 'assigned'] == []
    assert email_sender.get_outbox() == []

    # Admin assigns to it-other -> 1 email
    admin_hdrs = _login('admin', 'admin')
    res_first = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=admin_hdrs,
        json={'assignee': 'it-other'},
    )
    assert res_first.status_code == 200
    assert len([r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']) == 1
    assert len(email_sender.get_outbox()) == 1

    # Re-assigning to the same assignee -> still 1 email
    res_dup = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=admin_hdrs,
        json={'assignee': 'it-other'},
    )
    assert res_dup.status_code == 200
    assert len([r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']) == 1
    assert len(email_sender.get_outbox()) == 1

    # Re-assigning to a different assignee (it-self, done by admin) -> sends 2nd email
    res_switch = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=admin_hdrs,
        json={'assignee': 'it-self'},
    )
    assert res_switch.status_code == 200
    assert len([r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']) == 2
    assert len(email_sender.get_outbox()) == 2
    assert email_sender.get_outbox()[-1]['to'] == 'it-self@opsmind.internal'


def test_assignee_without_email_is_skipped_and_retryable_after_email_added():
    store.create_user('it-no-mail', 'StrongPass123!', 'agent')
    ticket = store.create_ticket('Outlook khong dong bo', 'Sync stuck', 'software', 'medium', 'user')
    admin_hdrs = _login('admin', 'admin')

    res = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=admin_hdrs,
        json={'assignee': 'it-no-mail'},
    )
    assert res.status_code == 200
    assert email_sender.get_outbox() == []

    rows = client.get('/admin/notifications/deliveries?status=skipped', headers=admin_hdrs).json()
    assert len(rows) == 1
    assert rows[0]['event_type'] == 'assigned'
    assert rows[0]['recipient'] == 'it-no-mail'
    assert rows[0]['last_error'] == 'recipient_missing_email'

    # Retrying while email is still missing returns 409
    assert client.post(f"/admin/notifications/deliveries/{rows[0]['id']}/retry", headers=admin_hdrs).status_code == 409

    # Add email address then retry -> accepted
    store.update_user('it-no-mail', {'email': 'it-now@opsmind.internal'}, actor='admin')
    retry_res = client.post(f"/admin/notifications/deliveries/{rows[0]['id']}/retry", headers=admin_hdrs)
    assert retry_res.status_code == 200
    assert len(email_sender.get_outbox()) == 1
    assert email_sender.get_outbox()[0]['to'] == 'it-now@opsmind.internal'


def test_email_provider_exception_does_not_fail_assignment_api_or_leak_secret(monkeypatch):
    store.create_user('it-err', 'StrongPass123!', 'agent', email='it-err@opsmind.internal')
    ticket = store.create_ticket('WiFi chap chon', 'Intermittent drop', 'network', 'medium', 'user')
    monkeypatch.setattr(
        email_sender,
        'dispatch_email',
        Mock(side_effect=RuntimeError('https://secret-api-key.example/send failed')),
    )

    res = client.put(
        f"/tickets/{ticket['id']}/assignment",
        headers=_login('admin', 'admin'),
        json={'assignee': 'it-err'},
    )
    assert res.status_code == 200
    rows = [r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']
    assert len(rows) == 1
    assert rows[0]['last_error'] == 'provider_exception'
    assert 'secret-api-key' not in str(rows)


def test_deleting_assignee_before_delivery_scrubs_recipient_and_skips_send():
    store.create_user('it-del', 'StrongPass123!', 'agent', email='it-del@opsmind.internal')
    ticket = store.create_ticket('Windows Update treo', 'Stuck at 80%', 'software', 'medium', 'user')
    store.assign_ticket(ticket['id'], 'it-del', 'admin')

    store.delete_user_and_anonymize('it-del', actor='admin')
    assert outbox.process_notification_outbox() == 0
    assert email_sender.get_outbox() == []

    rows = [r for r in outbox.list_deliveries() if r['event_type'] == 'assigned']
    assert len(rows) == 1
    assert rows[0]['status'] == 'skipped'
    assert rows[0]['last_error'] == 'recipient_deleted'
    assert 'it-del' not in rows[0]['recipient']
