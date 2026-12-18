from datetime import datetime, timedelta, timezone
import json
import os

from fastapi.testclient import TestClient
import pytest

from app import config, notification_outbox as outbox, store
from app.main import app
from app.routers.admin import _sla_scan_attempts

client = TestClient(app)


@pytest.fixture(autouse=True, params=['sqlite', 'postgres'])
def isolated_sla_store(request, tmp_path, monkeypatch):
    database_url = os.getenv('DATABASE_URL', '') if request.param == 'postgres' else ''
    if request.param == 'postgres' and not database_url:
        pytest.skip('DATABASE_URL is not configured for PostgreSQL SLA tests')
    monkeypatch.setattr(store, '_database_path', tmp_path / 'sla.sqlite3')
    monkeypatch.setattr(store, '_database_url', database_url)
    monkeypatch.setattr(store, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'DEMO_MODE', True)
    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'sla-test-token')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', 'sla-test-chat')
    _sla_scan_attempts.clear()
    store.initialize_store()
    store.reset_store()
    yield
    _sla_scan_attempts.clear()


def _admin_headers():
    res = client.post('/auth/login', json={'username': 'admin', 'password': 'admin'})
    assert res.status_code == 200
    return {'Authorization': 'Bearer ' + res.json()['token']}


def test_sla_scan_enqueues_due_soon_and_overdue_once_and_skips_closed(monkeypatch):
    t_ok = store.create_ticket('Normal SLA ticket', 'Still has plenty of time', 'network', 'medium', 'user')
    t_soon = store.create_ticket('Soon SLA ticket', '20 minutes left', 'software', 'urgent', 'user')
    t_overdue = store.create_ticket('Overdue SLA ticket', 'Already late', 'security', 'urgent', 'user')
    t_closed = store.create_ticket('Resolved SLA ticket', 'Already resolved', 'hardware', 'urgent', 'user')
    store.assign_ticket(t_soon['id'], 'agent', 'admin')
    store.assign_ticket(t_overdue['id'], 'agent', 'admin')

    now = datetime.now(timezone.utc)
    with store._connect() as conn:
        conn.execute('DELETE FROM notification_outbox')
        conn.execute('UPDATE tickets SET sla_deadline = ? WHERE id = ?', ((now + timedelta(hours=5)).isoformat(), t_ok['id']))
        conn.execute('UPDATE tickets SET sla_deadline = ? WHERE id = ?', ((now + timedelta(minutes=20)).isoformat(), t_soon['id']))
        conn.execute('UPDATE tickets SET sla_deadline = ? WHERE id = ?', ((now - timedelta(minutes=15)).isoformat(), t_overdue['id']))
        conn.execute(
            "UPDATE tickets SET status = 'resolved', sla_deadline = ? WHERE id = ?",
            ((now - timedelta(minutes=30)).isoformat(), t_closed['id']),
        )

    assert outbox.scan_sla_alerts(now_dt=now) == 2
    # Chạy quét lần 2 tại cùng mốc không được tạo bản ghi trùng
    assert outbox.scan_sla_alerts(now_dt=now) == 0

    rows = outbox.list_deliveries()
    by_ticket = {r['ticket_id']: r for r in rows}
    assert set(by_ticket.keys()) == {t_soon['id'], t_overdue['id']}
    assert by_ticket[t_soon['id']]['event_type'] == 'sla_due_soon'
    assert by_ticket[t_overdue['id']]['event_type'] == 'sla_overdue'

    for ticket_id, expected_event in ((t_soon['id'], 'sla_due_soon'), (t_overdue['id'], 'sla_overdue')):
        sla_audits = [row for row in store.get_ticket_audit(ticket_id) if row['event'] == expected_event]
        assert len(sla_audits) == 1
        assert sla_audits[0]['actor'] == 'system'

    assert 'system' not in {u['username'] for u in store.list_users()}
    with pytest.raises(ValueError):
        store.delete_user_and_anonymize('system')

    sent_texts = []
    def fake_send(payload):
        sent_texts.append(payload)
        return True

    monkeypatch.setattr('app.notifications.notify_telegram', fake_send)
    assert outbox.process_notification_outbox() == 2
    assert {p['notification_event'] for p in sent_texts} == {'sla_due_soon', 'sla_overdue'}


def test_admin_sla_scan_endpoint_and_telegram_message_format(monkeypatch):
    t_overdue = store.create_ticket('VPN gateway down', 'Critical incident', 'network', 'urgent', 'user')
    past_deadline = (datetime.now(timezone.utc) - timedelta(minutes=45)).isoformat()
    with store._connect() as conn:
        conn.execute('DELETE FROM notification_outbox')
        conn.execute('UPDATE tickets SET sla_deadline = ? WHERE id = ?', (past_deadline, t_overdue['id']))

    captured = []
    class DummyResp:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return b'{"ok": true}'

    def fake_urlopen(req, timeout=10):
        captured.append(json.loads(req.data.decode('utf-8')))
        return DummyResp()

    monkeypatch.setattr('app.notifications.urlopen', fake_urlopen)
    resp = client.post('/admin/notifications/sla-scan', headers=_admin_headers())
    assert resp.status_code == 200
    assert resp.json() == {'enqueued': 1, 'processed': 1}
    assert len(captured) == 1
    assert 'CẢNH BÁO QUÁ HẠN SLA' in captured[0]['text']
    assert f"#{t_overdue['id']}" in captured[0]['text']

    sla_audits = [row for row in store.get_ticket_audit(t_overdue['id']) if row['event'] == 'sla_overdue']
    assert len(sla_audits) == 1
    assert sla_audits[0]['actor'] == 'system'


def test_admin_sla_scan_requires_admin_auth():
    assert client.post('/admin/notifications/sla-scan').status_code == 401
    for role in ('user', 'agent'):
        res = client.post('/auth/login', json={'username': role, 'password': role})
        assert res.status_code == 200
        tok = {'Authorization': 'Bearer ' + res.json()['token']}
        assert client.post('/admin/notifications/sla-scan', headers=tok).status_code == 403


def test_admin_sla_scan_rate_limit():
    headers = _admin_headers()
    for _ in range(5):
        resp = client.post('/admin/notifications/sla-scan', headers=headers)
        assert resp.status_code == 200
    limited = client.post('/admin/notifications/sla-scan', headers=headers)
    assert limited.status_code == 429

    store.create_user('admin2', 'AdminTwoPassword123!', 'admin')
    login2 = client.post('/auth/login', json={'username': 'admin2', 'password': 'AdminTwoPassword123!'})
    assert login2.status_code == 200
    headers2 = {'Authorization': 'Bearer ' + login2.json()['token']}
    assert client.post('/admin/notifications/sla-scan', headers=headers2).status_code == 200
