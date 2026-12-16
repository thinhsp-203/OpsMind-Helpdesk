import json
import os

from fastapi.testclient import TestClient
import pytest

from app import config, email_sender, notification_outbox as outbox, store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True, params=['sqlite', 'postgres'])
def isolated_p1_env(request, tmp_path, monkeypatch):
    database_url = os.getenv('DATABASE_URL', '') if request.param == 'postgres' else ''
    if request.param == 'postgres' and not database_url:
        pytest.skip('DATABASE_URL is not configured for PostgreSQL P1 alert tests')
    monkeypatch.setattr(store, '_database_url', database_url)
    monkeypatch.setattr(store, '_database_path', tmp_path / 'p1_alerts.sqlite3')
    monkeypatch.setattr(store, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'EMAIL_PROVIDER', 'console')
    monkeypatch.setattr(config, 'PUBLIC_BASE_URL', 'https://helpdesk.example.com')
    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'p1-test-token')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', '-100111111')
    monkeypatch.delenv('TELEGRAM_CRITICAL_CHAT_ID', raising=False)
    email_sender.clear_outbox()
    store.initialize_store()
    store.reset_store()
    store.update_user('admin', {'email': 'admin1@opsmind.internal'}, actor='admin')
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


def test_p1_creation_sends_single_critical_telegram_and_admin_emails(monkeypatch):
    store.create_user('admin2', 'StrongPass123!', 'admin', email='admin2@opsmind.internal')
    store.create_user('admin_inactive', 'StrongPass123!', 'admin', email='inactive@opsmind.internal')
    store.update_user('admin_inactive', {'is_active': False}, actor='admin')
    store.create_user('admin_nomail', 'StrongPass123!', 'admin')
    captured = _capture_telegram(monkeypatch)

    private_desc = 'PRIVATE_RANSOMWARE_DETAILS_999'
    res = client.post(
        '/tickets',
        headers=_login('user', 'user'),
        json={
            'title': 'Nghi ngo ma doc toan he thong',
            'description': private_desc,
            'category': 'security',
            'priority': 'urgent',
        },
    )
    assert res.status_code == 201, res.text
    ticket_id = res.json()['ticket']['id']

    deliveries = outbox.list_deliveries()
    tg_rows = [r for r in deliveries if r['channel'] == 'telegram']
    email_rows = [r for r in deliveries if r['channel'] == 'email']

    # Exactly ONE Telegram delivery (p1_critical replaces created)
    assert len(tg_rows) == 1
    assert tg_rows[0]['event_type'] == 'p1_critical'
    assert tg_rows[0]['status'] == 'accepted'
    assert len(captured) == 1
    assert captured[0]['chat_id'] == '-100111111'
    assert '🚨🚨 SỰ CỐ NGHIÊM TRỌNG · P1' in captured[0]['text']
    assert f"#{ticket_id}" in captured[0]['text']
    assert 'Chưa có xác nhận nhân viên tiếp nhận' in captured[0]['text']
    assert f"https://helpdesk.example.com/#ticket-{ticket_id}" in captured[0]['text']
    assert private_desc not in captured[0]['text']

    # Active admins notified; inactive excluded; admin without email recorded as skipped
    by_recipient = {r['recipient']: r for r in email_rows}
    assert set(by_recipient.keys()) == {'admin', 'admin2', 'admin_nomail'}
    assert by_recipient['admin']['status'] == 'accepted'
    assert by_recipient['admin2']['status'] == 'accepted'
    assert by_recipient['admin_nomail']['status'] == 'skipped'
    assert by_recipient['admin_nomail']['last_error'] == 'recipient_missing_email'

    sent = email_sender.get_outbox()
    assert {m['to'] for m in sent} == {'admin1@opsmind.internal', 'admin2@opsmind.internal'}
    for msg in sent:
        assert f"#{ticket_id}" in msg['subject']
        assert 'P1' in msg['subject']
        assert private_desc not in msg['body']
        assert f"https://helpdesk.example.com/#ticket-{ticket_id}" in msg['body']


def test_p2_ticket_keeps_standard_created_telegram_and_no_admin_email(monkeypatch):
    captured = _capture_telegram(monkeypatch)
    res = client.post(
        '/tickets',
        headers=_login('user', 'user'),
        json={
            'title': 'May in tang 2 ket giay',
            'description': 'Giay ket khay duoi',
            'category': 'hardware',
            'priority': 'high',
        },
    )
    assert res.status_code == 201
    deliveries = outbox.list_deliveries()
    assert [(r['event_type'], r['channel'], r['status']) for r in deliveries] == [
        ('created', 'telegram', 'accepted'),
    ]
    assert len(captured) == 1
    assert 'Có yêu cầu hỗ trợ mới' in captured[0]['text']
    assert 'SỰ CỐ NGHIÊM TRỌNG' not in captured[0]['text']
    assert email_sender.get_outbox() == []


def test_p1_critical_chat_id_routing_and_rotation(monkeypatch):
    monkeypatch.setenv('TELEGRAM_CRITICAL_CHAT_ID', '-100999999')
    captured = _capture_telegram(monkeypatch)

    # P1 uses dedicated critical chat; P4 uses default chat
    res_p1 = client.post(
        '/tickets',
        headers=_login('user', 'user'),
        json={'title': 'Mat ket noi Core Switch', 'description': 'Toan van phong mat mang', 'category': 'network', 'priority': 'urgent'},
    )
    assert res_p1.status_code == 201, res_p1.text
    res_p4 = client.post(
        '/tickets',
        headers=_login('user', 'user'),
        json={'title': 'Loi chuot khong day', 'description': 'Chuot khong day het pin can thay moi', 'category': 'hardware', 'priority': 'low'},
    )
    assert res_p4.status_code == 201, res_p4.text
    assert [c['chat_id'] for c in captured] == ['-100999999', '-100111111']

    # Rotating TELEGRAM_CRITICAL_CHAT_ID stops pending P1 delivery with config_changed
    store.create_ticket('Pending P1 rotation test', 'Desc', 'security', 'urgent', 'user')
    monkeypatch.setenv('TELEGRAM_CRITICAL_CHAT_ID', '-100888888')
    outbox.process_notification_outbox()
    tg_p1 = [r for r in outbox.list_deliveries() if r['channel'] == 'telegram' and r['event_type'] == 'p1_critical']
    assert any(r['status'] == 'config_changed' for r in tg_p1)


def test_priority_upgrade_to_p1_fires_once_and_downgrade_reupgrade_does_not_repeat(monkeypatch):
    captured = _capture_telegram(monkeypatch)
    staff_hdrs = _login('agent', 'agent')

    create_res = client.post(
        '/tickets',
        headers=_login('user', 'user'),
        json={
            'title': 'Server ke toan cham bat thuong',
            'description': 'Dang cham dan tu sang',
            'category': 'software',
            'priority': 'medium',
        },
    )
    assert create_res.status_code == 201
    ticket_id = create_res.json()['ticket']['id']
    assert len(captured) == 1  # initial 'created'
    assert email_sender.get_outbox() == []

    # Upgrade medium -> urgent fires p1_critical once (Telegram + admin email)
    up_res = client.put(f'/tickets/{ticket_id}', headers=staff_hdrs, json={'priority': 'urgent'})
    assert up_res.status_code == 200
    assert len(captured) == 2
    assert '🚨🚨 SỰ CỐ NGHIÊM TRỌNG · P1' in captured[1]['text']
    assert len(email_sender.get_outbox()) == 1
    assert email_sender.get_outbox()[0]['to'] == 'admin1@opsmind.internal'

    # Downgrade urgent -> high, then upgrade high -> urgent again -> MUST NOT re-fire
    assert client.put(f'/tickets/{ticket_id}', headers=staff_hdrs, json={'priority': 'high'}).status_code == 200
    assert client.put(f'/tickets/{ticket_id}', headers=staff_hdrs, json={'priority': 'urgent'}).status_code == 200
    assert len(captured) == 2
    assert len(email_sender.get_outbox()) == 1


def test_admin_creating_p1_excludes_self_from_email_but_notifies_other_admins_and_telegram(monkeypatch):
    store.create_user('admin2', 'StrongPass123!', 'admin', email='admin2@opsmind.internal')
    captured = _capture_telegram(monkeypatch)

    res = client.post(
        '/tickets',
        headers=_login('admin', 'admin'),
        json={
            'title': 'Su co bao mat do Admin bao cao',
            'description': 'Phat hien truy cap la',
            'category': 'security',
            'priority': 'urgent',
        },
    )
    assert res.status_code == 201
    assert len(captured) == 1
    assert '🚨🚨 SỰ CỐ NGHIÊM TRỌNG · P1' in captured[0]['text']
    sent = email_sender.get_outbox()
    assert [m['to'] for m in sent] == ['admin2@opsmind.internal']


def test_deleting_two_notified_admins_on_same_p1_event_has_no_unique_collision():
    store.create_user('admin2', 'StrongPass123!', 'admin', email='admin2@opsmind.internal')
    store.create_user('admin3', 'StrongPass123!', 'admin', email='admin3@opsmind.internal')
    store.create_ticket('Multi-admin P1', 'Desc', 'security', 'urgent', 'user')

    store.delete_user_and_anonymize('admin2', actor='admin')
    store.delete_user_and_anonymize('admin3', actor='admin')

    p1_emails = [r for r in outbox.list_deliveries() if r['event_type'] == 'p1_critical' and r['channel'] == 'email']
    assert len(p1_emails) == 3
    assert all('admin2' not in r['recipient'] and 'admin3' not in r['recipient'] for r in p1_emails)
