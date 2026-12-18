from datetime import datetime, timedelta, timezone
import json
import os

from fastapi.testclient import TestClient
import pytest

from app import config, email_sender, notification_outbox as outbox, store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True, params=['sqlite', 'postgres'])
def isolated_ack_env(request, tmp_path, monkeypatch):
    database_url = os.getenv('DATABASE_URL', '') if request.param == 'postgres' else ''
    if request.param == 'postgres' and not database_url:
        pytest.skip('DATABASE_URL is not configured for PostgreSQL P1 acknowledge tests')
    monkeypatch.setattr(store, '_database_url', database_url)
    monkeypatch.setattr(store, '_database_path', tmp_path / 'p1_ack.sqlite3')
    monkeypatch.setattr(store, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'EMAIL_PROVIDER', 'console')
    monkeypatch.setattr(config, 'PUBLIC_BASE_URL', 'https://helpdesk.example.com')
    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'p1-ack-token')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', '-100111111')
    monkeypatch.delenv('TELEGRAM_CRITICAL_CHAT_ID', raising=False)
    monkeypatch.delenv('P1_ACK_TIMEOUT_MINUTES', raising=False)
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


def _capture_telegram(monkeypatch) -> list[dict]:
    captured: list[dict] = []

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
    return captured


def test_p1_acknowledge_permissions_guards_and_single_claim():
    p1 = store.create_ticket('Core router down', 'All floors offline', 'network', 'urgent', 'user')
    p2 = store.create_ticket('Printer jam floor 3', 'Paper jam in tray 2', 'hardware', 'high', 'user')
    p1_resolved = store.create_ticket('Resolved P1', 'Already fixed quickly', 'security', 'urgent', 'user')
    store.update_ticket_status(p1_resolved['id'], 'in_progress', 'agent')
    store.update_ticket_status(p1_resolved['id'], 'resolved', 'agent')

    user_hdrs = _login('user', 'user')
    agent_hdrs = _login('agent', 'agent')
    admin_hdrs = _login('admin', 'admin')

    # Requester cannot acknowledge -> 403
    assert client.post(f"/tickets/{p1['id']}/acknowledge", headers=user_hdrs).status_code == 403
    # Non-P1 ticket -> 409
    assert client.post(f"/tickets/{p2['id']}/acknowledge", headers=agent_hdrs).status_code == 409
    # Resolved P1 ticket -> 409
    assert client.post(f"/tickets/{p1_resolved['id']}/acknowledge", headers=agent_hdrs).status_code == 409

    # First staff acknowledgement -> 200
    ack_res = client.post(f"/tickets/{p1['id']}/acknowledge", headers=agent_hdrs)
    assert ack_res.status_code == 200, ack_res.text
    acked = ack_res.json()['ticket']
    assert acked['p1_acknowledged_by'] == 'agent'
    assert acked['p1_acknowledged_at']

    # Second acknowledgement (by admin or agent) -> 409 and preserves first acknowledger
    assert client.post(f"/tickets/{p1['id']}/acknowledge", headers=admin_hdrs).status_code == 409
    fetched = client.get(f"/tickets/{p1['id']}", headers=admin_hdrs).json()
    assert fetched['p1_acknowledged_by'] == 'agent'
    assert fetched['p1_acknowledged_at'] == acked['p1_acknowledged_at']

    audits = [row for row in store.get_ticket_audit(p1['id']) if row['event'] == 'p1_acknowledged']
    assert len(audits) == 1
    assert audits[0]['actor'] == 'agent'


def test_p1_unacknowledged_reminder_fires_once_after_timeout_and_skips_acked_or_closed(monkeypatch):
    monkeypatch.setenv('TELEGRAM_CRITICAL_CHAT_ID', '-100777777')
    captured = _capture_telegram(monkeypatch)

    t_unacked = store.create_ticket('Unacked P1 incident', 'Still waiting for IT', 'security', 'urgent', 'user')
    t_acked = store.create_ticket('Acked P1 incident', 'Already picked up', 'security', 'urgent', 'user')
    t_closed = store.create_ticket('Resolved P1 incident', 'Fixed before 15m', 'security', 'urgent', 'user')
    store.acknowledge_p1_ticket(t_acked['id'], 'agent')
    store.update_ticket_status(t_closed['id'], 'in_progress', 'agent')
    store.update_ticket_status(t_closed['id'], 'resolved', 'agent')

    now = datetime.now(timezone.utc)
    past_created = (now - timedelta(minutes=16)).isoformat()
    future_sla = (now + timedelta(hours=1, minutes=40)).isoformat()

    with store._connect() as conn:
        conn.execute('DELETE FROM notification_outbox')
        for tid in (t_unacked['id'], t_acked['id'], t_closed['id']):
            conn.execute(
                'UPDATE tickets SET created_at = ?, sla_deadline = ? WHERE id = ?',
                (past_created, future_sla, tid),
            )

    # At -6 minutes (10 min after creation, < 15 min timeout) -> no reminder
    assert outbox.scan_sla_alerts(now_dt=now - timedelta(minutes=6)) == 0

    # At now (16 min after creation, >= 15 min timeout) -> exactly 1 reminder for t_unacked
    assert outbox.scan_sla_alerts(now_dt=now) == 1
    # Running again later -> must NOT duplicate
    assert outbox.scan_sla_alerts(now_dt=now + timedelta(minutes=15)) == 0

    reminders = [r for r in outbox.list_deliveries() if r['event_type'] == 'p1_ack_reminder']
    assert len(reminders) == 1
    assert reminders[0]['ticket_id'] == t_unacked['id']
    assert reminders[0]['channel'] == 'telegram'

    reminder_audits = [row for row in store.get_ticket_audit(t_unacked['id']) if row['event'] == 'p1_ack_reminder']
    assert len(reminder_audits) == 1
    assert reminder_audits[0]['actor'] == 'system'

    assert outbox.process_notification_outbox() == 1
    assert len(captured) == 1
    assert captured[0]['chat_id'] == '-100777777'
    assert 'NHẮC TIẾP NHẬN SỰ CỐ P1' in captured[0]['text']
    assert f"#{t_unacked['id']}" in captured[0]['text']
    assert 'Đã tiếp nhận' in captured[0]['text']


def test_upgraded_ticket_waits_full_ack_timeout_from_p1_upgrade():
    t = store.create_ticket('Slow ERP morning', 'Gradual slowdown', 'software', 'medium', 'user')
    old_created = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    with store._connect() as conn:
        conn.execute('UPDATE tickets SET created_at = ? WHERE id = ?', (old_created, t['id']))
        conn.execute('DELETE FROM notification_outbox')

    # Upgrade to P1 now -> p1_critical outbox row timestamp is "now"
    store.update_ticket_fields(t['id'], 'agent', {'priority': 'urgent'})
    p1_rows = [r for r in outbox.list_deliveries() if r['event_type'] == 'p1_critical' and r['channel'] == 'telegram']
    assert len(p1_rows) == 1
    upgrade_dt = datetime.fromtimestamp(p1_rows[0]['created_at'], timezone.utc)
    # Push sla_deadline forward so SLA due-soon does not interfere with this reminder check
    with store._connect() as conn:
        conn.execute(
            'UPDATE tickets SET sla_deadline = ? WHERE id = ?',
            ((upgrade_dt + timedelta(hours=2)).isoformat(), t['id']),
        )

    # 5 minutes after upgrade -> must NOT fire prematurely despite 2h old ticket creation
    assert outbox.scan_sla_alerts(now_dt=upgrade_dt + timedelta(minutes=5)) == 0
    # 16 minutes after upgrade -> fires reminder
    assert outbox.scan_sla_alerts(now_dt=upgrade_dt + timedelta(minutes=16)) == 1


def test_deleting_acknowledging_staff_anonymizes_p1_acknowledged_by():
    store.create_user('it-ack-del', 'StrongPass123!', 'agent', email='it-ack@opsmind.internal')
    p1 = store.create_ticket('Firewall outage', 'Gateway unreachable', 'network', 'urgent', 'user')
    store.acknowledge_p1_ticket(p1['id'], 'it-ack-del')

    store.delete_user_and_anonymize('it-ack-del', actor='admin')
    refreshed = store.get_ticket(p1['id'])
    assert refreshed['p1_acknowledged_by'] == store.ANONYMIZED_USER
    assert refreshed['p1_acknowledged_at'] is not None
