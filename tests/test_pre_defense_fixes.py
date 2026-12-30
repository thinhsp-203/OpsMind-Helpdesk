from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
import pytest

from app import config, notification_outbox as outbox, rag, store
from app.main import app
from app.rag import is_out_of_scope, matches_oos_pattern

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    monkeypatch.setattr(store, '_database_url', '')
    monkeypatch.setattr(store, '_database_path', tmp_path / 'pre_defense.sqlite3')
    monkeypatch.setattr(store, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'DEMO_MODE', True)
    monkeypatch.setattr(config, 'EMAIL_PROVIDER', 'console')
    store.initialize_store()
    store.reset_store()
    yield


def _auth(username: str = 'user', password: str | None = None) -> dict[str, str]:
    pwd = username if password is None else password
    res = client.post('/auth/login', json={'username': username, 'password': pwd})
    assert res.status_code == 200, res.text
    return {'Authorization': 'Bearer ' + res.json()['token']}


# --- Bug #1: OOS word-boundary, diacritics, and IT phrases ---

@pytest.mark.parametrize('question', [
    'Hướng dẫn cho tôi cách đổi mật khẩu',
    'Cài phần mềm cho tôi',
    'Máy pho to bị kẹt giấy',
    'Máy giật lag quá',
    'Máy bị đơ',
])
def test_bug1_normal_it_questions_are_not_rejected_as_oos(question):
    assert is_out_of_scope(question) is False
    res = client.post('/rag/ask', headers=_auth(), json={'question': question})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body['out_of_scope'] is False
    assert body.get('state') != 'OUT_OF_SCOPE'


def test_bug1_photocopier_paper_jam_retrieves_printer_runbook():
    # Paper jam stays in-scope (never OOS via "o to" substring) and retrieves printer_paper_jam.md (never offline runbook).
    res = client.post('/rag/ask', headers=_auth(), json={'question': 'Máy pho to bị kẹt giấy'})
    assert res.status_code == 200
    body = res.json()
    assert body['out_of_scope'] is False
    assert body['has_sources'] is True
    source_slugs = [s['source'] for s in body['sources']]
    assert source_slugs[0] == 'printer_paper_jam.md'
    assert 'printer_offline_status.md' not in source_slugs
    assert body['triage']['category'] == 'hardware'
    assert body['triage']['navi_category'] == 'Máy in & Photo'

    # Non-jam photocopier query still retrieves a printer_* runbook cleanly.
    driver_res = client.post('/rag/ask', headers=_auth(), json={'question': 'Cài driver máy pho to'})
    assert driver_res.status_code == 200
    driver_body = driver_res.json()
    assert driver_body['out_of_scope'] is False
    assert driver_body['has_sources'] is True
    driver_slugs = [s['source'] for s in driver_body['sources']]
    assert any(slug.startswith('printer_') for slug in driver_slugs)
    assert driver_slugs[0].startswith('printer_')


@pytest.mark.parametrize('question', [
    'Tư vấn mua ô tô điện',
    'Sửa máy giặt không vắt được',
    'Hôm nay thời tiết thế nào?',
])
def test_bug1_real_oos_questions_still_refused(question):
    assert matches_oos_pattern(question) is True
    assert is_out_of_scope(question) is True
    res = client.post('/rag/ask', headers=_auth(), json={'question': question})
    assert res.status_code == 200
    body = res.json()
    assert body['out_of_scope'] is True
    assert body['sources'] == []


# --- Bug #2: Printer / LAN diagnostic falls back to published KB when structured catalogue is empty ---

def test_bug2_printer_and_lan_fallback_to_published_kb_after_clarify(tmp_path, monkeypatch):
    from app import assistant_policy

    catalogue = tmp_path / 'empty-runbooks.json'
    catalogue.write_text('{"runbooks": []}', encoding='utf-8')
    monkeypatch.setattr(assistant_policy, 'CATALOGUE', catalogue)
    headers = _auth()

    # Printer: Turn 1 asks 3 clarify questions -> Turn 2 falls back to KB runbook
    p1 = client.post('/rag/ask', headers=headers, json={'question': 'Máy in Offline dù đã bật nguồn'}).json()
    assert p1['state'] == 'CLARIFY'
    p2 = client.post('/rag/ask', headers=headers, json={
        'question': 'Đã chọn dữ kiện',
        'session_id': p1['session_id'],
        'expected_revision': p1['revision'],
        'fact_answers': {'connection': 'usb', 'scope': 'single', 'panel': 'no_error'},
    }).json()
    assert p2['state'] == 'HANDOFF_PREVIEW'
    assert p2['has_sources'] is True
    assert any('printer' in s['source'] for s in p2['sources'])
    assert 'Chưa có bước thao tác được phê duyệt' not in p2['answer']

    # LAN: Turn 1 asks 3 clarify questions -> Turn 2 falls back to KB runbook
    n1 = client.post('/rag/ask', headers=headers, json={'question': 'Cắm dây mạng LAN không vào được Internet'}).json()
    assert n1['state'] == 'CLARIFY'
    n2 = client.post('/rag/ask', headers=headers, json={
        'question': 'Đã chọn dữ kiện',
        'session_id': n1['session_id'],
        'expected_revision': n1['revision'],
        'fact_answers': {'link': 'connected', 'scope': 'single', 'internal': 'works'},
    }).json()
    assert n2['state'] == 'HANDOFF_PREVIEW'
    assert n2['has_sources'] is True
    assert len(n2['sources']) >= 1


# --- Bug #3: Ransomware / security & hazard incidents triage to urgent (P1) ---

def test_bug3_ransomware_triages_as_p1_urgent_and_triggers_p1_alert():
    headers = _auth()
    res = client.post('/rag/ask', headers=headers, json={
        'question': 'Máy tính nhiễm ransomware, toàn công ty bị mã hóa file',
    })
    assert res.status_code == 200
    body = res.json()
    assert body['safety_stop'] is True
    assert body['triage']['category'] == 'security'
    assert body['triage']['priority'] == 'urgent'

    # Creating ticket using assistant triage triggers P1 critical outbox event
    ticket_res = client.post('/tickets', headers=headers, json={
        'title': body['handoff']['title'],
        'description': body['handoff']['description'],
        'category': body['triage']['category'],
        'priority': body['triage']['priority'],
    })
    assert ticket_res.status_code == 201
    ticket_id = ticket_res.json()['ticket']['id']
    p1_events = [r for r in outbox.list_deliveries() if r['ticket_id'] == ticket_id and r['event_type'] == 'p1_critical']
    assert len(p1_events) >= 1


def test_bug3_hardware_hazard_triages_as_p1_urgent():
    res = client.post('/rag/ask', headers=_auth(), json={
        'question': 'Ổ cắm máy tính bốc khói khét có tia lửa',
    })
    assert res.status_code == 200
    body = res.json()
    assert body['safety_stop'] is True
    assert body['triage']['category'] == 'hardware'
    assert body['triage']['priority'] == 'urgent'


# --- Bug #4: Shared-IP admin login not locked out & concurrent race closed ---

def test_bug4_failed_logins_for_other_users_on_shared_ip_do_not_lock_out_admin():
    for i in range(30):
        res = client.post('/auth/login', json={'username': f'wronguser_{i % 10}', 'password': 'bad-password'})
        assert res.status_code in (401, 429)

    admin_res = client.post('/auth/login', json={'username': 'admin', 'password': 'admin'})
    assert admin_res.status_code == 200, admin_res.text
    assert 'token' in admin_res.json()


def test_bug4_concurrent_wrong_logins_strictly_enforces_limit_of_5():
    def attempt(_):
        return client.post('/auth/login', json={'username': 'user', 'password': 'wrong-password'}).status_code

    with ThreadPoolExecutor(max_workers=12) as pool:
        statuses = list(pool.map(attempt, range(24)))

    assert statuses.count(401) == 5, f'Expected exactly 5 401s, got: {statuses}'
    assert statuses.count(429) == 19, f'Expected exactly 19 429s, got: {statuses}'


# --- Bug #5: Agent editing a published KB article keeps it live while revision awaits admin review ---

def test_bug5_agent_edit_keeps_published_kb_live_until_admin_reviews():
    user_hdrs = _auth('user')
    agent_hdrs = _auth('agent')
    admin_hdrs = _auth('admin')

    initial_user_kb = client.get('/knowledge', headers=user_hdrs).json()
    assert len(initial_user_kb) == 31
    target = next(d for d in initial_user_kb if d['slug'] == 'vpn_forticlient.md')
    original_content = target['content']

    # Agent submits an edit on the published article
    proposed_content = original_content + '\n\n## Ghi chú bổ sung bởi Agent\nKiểm tra thêm cổng UDP 443.'
    edit_res = client.put(
        '/knowledge/vpn_forticlient.md',
        headers=agent_hdrs,
        json={'content': proposed_content, 'change_summary': 'Bổ sung lưu ý UDP 443'},
    )
    assert edit_res.status_code == 200, edit_res.text
    edit_body = edit_res.json()
    assert edit_body['status'] == 'published'
    assert edit_body['has_pending_revision'] is True
    assert edit_body['pending_revision']['content'] == proposed_content.strip()

    # Users STILL see all 31 published articles with the original live content and NO pending draft leak
    after_edit_user_kb = client.get('/knowledge', headers=user_hdrs).json()
    assert len(after_edit_user_kb) == 31
    live_for_user = next(d for d in after_edit_user_kb if d['slug'] == 'vpn_forticlient.md')
    assert live_for_user['content'] == original_content
    assert 'pending_revision' not in live_for_user

    # Admin's pending_review tab lists this published doc with pending revision
    pending_list = client.get('/knowledge?status=pending_review', headers=admin_hdrs).json()
    assert any(d['slug'] == 'vpn_forticlient.md' and d['has_pending_revision'] for d in pending_list)

    # Admin rejects -> pending revision cleared, article remains published with original content
    rej = client.post(
        '/knowledge/vpn_forticlient.md/review',
        headers=admin_hdrs,
        json={'action': 'reject', 'feedback': 'Chưa cần thêm cổng UDP'},
    )
    assert rej.status_code == 200
    assert rej.json()['status'] == 'published'
    assert rej.json()['has_pending_revision'] is False
    assert rej.json()['content'] == original_content
    assert len(client.get('/knowledge', headers=user_hdrs).json()) == 31

    # Agent submits again and Admin approves -> live content updates
    client.put(
        '/knowledge/vpn_forticlient.md',
        headers=agent_hdrs,
        json={'content': proposed_content, 'change_summary': 'Bổ sung lưu ý UDP 443 (đã kiểm)'},
    )
    app_res = client.post(
        '/knowledge/vpn_forticlient.md/review',
        headers=admin_hdrs,
        json={'action': 'approve'},
    )
    assert app_res.status_code == 200
    assert app_res.json()['status'] == 'published'
    assert app_res.json()['has_pending_revision'] is False
    assert 'Kiểm tra thêm cổng UDP 443.' in app_res.json()['content']

    live_after_approve = client.get('/knowledge/vpn_forticlient.md', headers=user_hdrs).json()
    assert 'Kiểm tra thêm cổng UDP 443.' in live_after_approve['content']


def test_bug5_double_reject_admin_tag_edit_and_archive_approve_guards():
    agent_hdrs = _auth('agent')
    admin_hdrs = _auth('admin')
    user_hdrs = _auth('user')

    target = client.get('/knowledge/vpn_forticlient.md', headers=admin_hdrs).json()
    original_content = target['content']
    proposed_content = original_content + '\n\n## Ghi chú chờ duyệt\nNội dung mới từ agent.'

    # 1. Agent stages a pending revision; double reject must NOT demote published article to draft
    stage_res = client.put(
        '/knowledge/vpn_forticlient.md',
        headers=agent_hdrs,
        json={'content': proposed_content, 'change_summary': 'Đề xuất mới'},
    )
    assert stage_res.status_code == 200
    assert stage_res.json()['has_pending_revision'] is True

    rej1 = client.post(
        '/knowledge/vpn_forticlient.md/review',
        headers=admin_hdrs,
        json={'action': 'reject', 'feedback': 'Từ chối lần 1'},
    )
    assert rej1.status_code == 200
    assert rej1.json()['status'] == 'published'
    assert rej1.json()['has_pending_revision'] is False

    rej2 = client.post(
        '/knowledge/vpn_forticlient.md/review',
        headers=admin_hdrs,
        json={'action': 'reject', 'feedback': 'Từ chối lần 2'},
    )
    assert rej2.status_code == 409
    still_live = client.get('/knowledge/vpn_forticlient.md', headers=user_hdrs)
    assert still_live.status_code == 200
    assert still_live.json()['status'] == 'published'

    # 2. Admin editing tags on published doc preserves agent's pending revision and syncs updated tags
    client.put(
        '/knowledge/vpn_forticlient.md',
        headers=agent_hdrs,
        json={'content': proposed_content, 'change_summary': 'Đề xuất lần 2'},
    )
    tag_edit = client.put(
        '/knowledge/vpn_forticlient.md',
        headers=admin_hdrs,
        json={'tags': 'vpn, forticlient, remote, ssl-vpn'},
    )
    assert tag_edit.status_code == 200
    assert tag_edit.json()['has_pending_revision'] is True
    assert 'Nội dung mới từ agent.' in tag_edit.json()['pending_revision']['content']
    assert tag_edit.json()['pending_revision']['tags'] == 'vpn, forticlient, remote, ssl-vpn'

    # 3. Archiving clears pending_revision and subsequent approve returns 409 (never republishes old content)
    arch = client.put(
        '/knowledge/vpn_forticlient.md',
        headers=admin_hdrs,
        json={'status': 'archived'},
    )
    assert arch.status_code == 200
    assert arch.json()['status'] == 'archived'
    assert arch.json()['has_pending_revision'] is False

    bad_approve = client.post(
        '/knowledge/vpn_forticlient.md/review',
        headers=admin_hdrs,
        json={'action': 'approve'},
    )
    assert bad_approve.status_code == 409
    assert client.get('/knowledge/vpn_forticlient.md', headers=admin_hdrs).json()['status'] == 'archived'


def test_bug4_ip_username_spray_blocked_and_admin_not_locked_by_five_wrong_attempts():
    # 5 wrong attempts on admin from shared IP must NOT lock out admin
    for _ in range(5):
        r = client.post('/auth/login', json={'username': 'admin', 'password': 'wrong-password'})
        assert r.status_code == 401
    admin_ok = client.post('/auth/login', json={'username': 'admin', 'password': 'admin'})
    assert admin_ok.status_code == 200, admin_ok.text

    # Spraying 100 distinct usernames from 1 IP must get rate-limited with 429
    statuses = [
        client.post('/auth/login', json={'username': f'spray_user_{i}', 'password': 'wrong-password'}).status_code
        for i in range(100)
    ]
    assert 429 in statuses, f'Expected 429 during 100-username spray, got: {set(statuses)}'
    assert statuses.count(401) <= 40


def test_bug4_forgot_password_shared_ip_does_not_block_other_users_and_blocks_spray():
    store.update_user('user', {'email': 'employee@opsmind.internal'})
    store.update_user('agent', {'email': 'agent@opsmind.internal'})

    # Exhaust 5 attempts for "user" on shared IP -> 6th attempt for "user" gets 429
    for _ in range(5):
        assert client.post('/auth/forgot-password', json={'identifier': 'user'}).status_code == 200
    assert client.post('/auth/forgot-password', json={'identifier': 'user'}).status_code == 429

    # Another user on the same shared IP is NOT blocked
    other = client.post('/auth/forgot-password', json={'identifier': 'agent'})
    assert other.status_code == 200

    # Spraying many different identifiers from 1 IP eventually hits the IP cap (30/15m)
    spray_statuses = [
        client.post('/auth/forgot-password', json={'identifier': f'target_{i}@opsmind.internal'}).status_code
        for i in range(40)
    ]
    assert 429 in spray_statuses


def test_rag_returns_full_actionable_steps_not_only_opening_symptom_chunk():
    headers = _auth('user', 'user')
    # 1. Direct KB_GROUNDED flow via /rag/ask (exact case where Chunk 0 had no steps)
    resp = client.post(
        '/rag/ask',
        headers=headers,
        json={'question': 'Mất mạng, biểu tượng quả cầu gạch chéo trên taskbar'},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body['has_sources'] is True, body
    top_match = body['matches'][0]
    assert top_match['source'] == 'ethernet_cable_disconnect.md'
    assert 'Các bước tự khắc phục nhanh' in top_match['content']
    assert 'ncpa.cpl' in top_match['content']
    assert 'Khi nào cần chuyển thẳng cho IT' in top_match['content']
    assert 'Phê duyệt chuyên môn' not in top_match['content']
    assert top_match.get('matched_excerpt')

    # 2. Diagnostic CLARIFY -> KB fallback flow for LAN cable unplugged
    turn1 = client.post(
        '/rag/ask',
        headers=headers,
        json={'question': 'Máy tính mất kết nối mạng dây LAN, báo Cable Unplugged ở cổng RJ45'},
    )
    assert turn1.status_code == 200, turn1.text
    t1 = turn1.json()
    assert t1.get('state') == 'CLARIFY'
    turn2 = client.post(
        '/rag/ask',
        headers=headers,
        json={
            'question': 'Dữ kiện kiểm tra',
            'session_id': t1['session_id'],
            'expected_revision': t1['revision'],
            'fact_answers': {
                'link': 'disconnected',
                'scope': 'single',
                'internal': 'fails',
            },
        },
    )
    assert turn2.status_code == 200, turn2.text
    t2 = turn2.json()
    assert t2['has_sources'] is True, t2
    assert t2['matches'][0]['source'] == 'ethernet_cable_disconnect.md'
    assert 'Các bước tự khắc phục nhanh' in t2['matches'][0]['content']
    assert 'ncpa.cpl' in t2['matches'][0]['content']

    # 3. Direct retrieval for other runbooks whose opening chunk had no steps.
    for query, expected_source, expected_step_token in [
        ('Tài khoản Active Directory bị khóa đăng nhập sai nhiều lần', 'ad_account_lockout.md', 'Các bước'),
        ('VPN FortiClient báo lỗi không kết nối được', 'vpn_forticlient.md', 'Các bước'),
        ('File OST của Outlook bị lỗi corruption không mở được', 'outlook_ost_corruption.md', 'Các bước'),
    ]:
        matches = rag.retrieve_relevant_context(query, top_k=3)
        assert matches and matches[0]['source'] == expected_source, (query, matches)
        assert expected_step_token in matches[0]['content'], (expected_source, matches[0]['content'])
        assert 'Phê duyệt chuyên môn' not in matches[0]['content']


def test_rag_extract_guidance_bounds_large_custom_documents():
    long_doc = (
        "# Hướng dẫn dài\n\n"
        + ("Đoạn mô tả nền rất dài. " * 260)
        + "\n\n## Các bước xử lý\n1. Khởi động lại dịch vụ Print Spooler.\n"
    )
    excerpt = "## Các bước xử lý\n1. Khởi động lại dịch vụ Print Spooler."
    result = rag._extract_guidance_content(long_doc, excerpt, max_chars=1200)
    assert len(result) <= 1220
    assert "Print Spooler" in result


def test_frontend_primary_rag_source_card_opens_by_default():
    from pathlib import Path

    app_js = (Path(__file__).resolve().parent.parent / 'app' / 'static' / 'app.js').read_text(encoding='utf-8')
    assert 'if (index === 0) card.open = true;' in app_js


@pytest.mark.parametrize("question, expected", [
    ("Bật máy in thấy đèn xanh ổn định nhưng Windows hiện Offline", "printer_offline_status.md"),
    ("Cáp LAN cắm rồi, biểu tượng mạng gạch chéo, không truy cập được web nội bộ", "ethernet_cable_disconnect.md"),
])
def test_initial_observations_offer_only_published_symptoms(question, expected):
    data = client.post('/rag/ask', headers=_auth(), json={'question': question}).json()
    assert data["state"] == "KB_GROUNDED" and data["reference_only"]
    assert [s["source"] for s in data["sources"]] == [expected]
    assert not data["llm_generated"] and not data.get("steps") and not data.get("facts")
    assert data["triage"]["resolution_scope"] == "ESCALATE_IT"
    match = data["matches"][0]
    assert match["content"] == match["matched_excerpt"]
    assert "##" not in match["content"] and "Phê duyệt" not in match["content"]


def test_observation_preserves_clarify_when_source_unavailable_or_scope_uncertain(monkeypatch):
    from app.routers import rag as router
    headers = _auth()
    question = "Máy in Offline, đèn xanh bình thường"
    many = client.post('/rag/ask', headers=headers, json={'question': question + ', nhiều người không in được'}).json()
    assert many['state'] == 'CLARIFY' and not many['matches']
    monkeypatch.setattr(router, 'retrieve_relevant_context', lambda *a, **kw: [])
    result = client.post('/rag/ask', headers=headers, json={'question': question}).json()
    assert result['state'] == 'CLARIFY' and not result['matches']


@pytest.mark.parametrize("question, expected", [
    ("Trình duyệt lỗi proxy khi mở web nội bộ.", "proxy_pac_bypass.md"),
    ("Windows Update báo lỗi khi tải bản vá.", "windows_update.md"),
    ("Màn hình xanh yêu cầu nhập BitLocker Recovery Key", "bitlocker_recovery_key.md"),
    ("Mở báo cáo kế toán bị màn hình xanh và treo máy", "windows_bsod_crash.md"),
    ("Máy in chia sẻ báo 0x0000011b khi cài driver", "printer_driver_install.md"),
])
def test_specific_fault_excludes_unrelated_repair_instructions(question, expected):
    data = client.post('/rag/ask', headers=_auth(), json={'question': question}).json()
    assert [item["source"] for item in data["matches"]] == [expected]


def test_printer_reference_with_competing_published_article():
    # A second, valid article can outrank the structured symptom reference.
    from app.routers.rag import _symptom_reference
    title = "Xử lý lỗi máy in báo Offline không in được"
    doc = store.create_knowledge_document(
        title=title, category="hardware", status="published", author="admin",
        content=f"# {title}\n\n## Dấu hiệu\nMáy in dùng chung vẫn bật nguồn sáng đèn xanh "
                "bình thường nhưng máy tính hiện trạng thái Offline không in được.\n"
                "## Cách xử lý\nThay đổi cấu hình máy in.",
    )
    rag.load_knowledge_base.cache_clear()
    question = "Máy in dùng chung vẫn bật nguồn sáng đèn xanh bình thường nhưng máy tính hiện trạng thái Offline không in được."
    ranked = rag.retrieve_relevant_context(question)
    assert ranked[0]["source"] == doc["slug"]
    assert ranked[1]["source"] == "printer_offline_status.md"
    data = client.post("/rag/ask", headers=_auth(), json={"question": question}).json()
    assert data["state"] == "KB_GROUNDED" and data["reference_only"]
    assert data["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert [item["source"] for item in data["matches"]] == ["printer_offline_status.md"]
    assert data["matches"][0]["retrieval_rank"] == 2
    assert "Offline" in data["matches"][0]["content"]
    assert "SNMP" not in str(data) and "Thay đổi cấu hình" not in str(data)
    assert _symptom_reference(question + ", nhiều người không in được", "printer") is None


@pytest.mark.parametrize("content", [None, "# Máy in Offline\n## Các bước xử lý\nĐổi cổng IP."])
def test_printer_reference_fails_closed_without_usable_symptoms(monkeypatch, content):
    from app.routers import rag as router
    matches = [{"source": "alternative.md", "content": "Hướng dẫn khác"}]
    if content:
        matches.append({"source": "printer_offline_status.md", "content": content})
    monkeypatch.setattr(router, "retrieve_relevant_context", lambda *a, **kw: matches)
    result = client.post("/rag/ask", headers=_auth(), json={
        "question": "Máy in hiện Offline, đèn xanh ổn định",
    }).json()
    assert result["state"] == "CLARIFY" and not result["matches"]


@pytest.mark.parametrize(
    "question, expected_source",
    [
        (
            "Máy photocopy đa năng ở hành lang hôm nay bấm Scan to Folder gửi tài liệu về máy tính của tôi toàn báo lỗi kết nối thất bại.",
            "scanner_smb_folder.md",
        ),
        (
            "Tôi cắm đầu đọc mã vạch USB vào cổng máy tính nhưng máy không nhận thiết bị và báo lỗi USB Device Not Recognized.",
            "usb_peripheral_not_recognized.md",
        ),
        (
            "Laptop của tôi sau khi gập màn hình để chế độ Sleep mở lại thì bộ chuyển đổi USB-C không xuất được hình ra màn hình phụ nữa.",
            "usb_peripheral_not_recognized.md",
        ),
    ],
)
def test_scanner_and_usb_queries_rank_expected_runbook_without_printer_offline(question, expected_source):
    ranked = rag.retrieve_relevant_context(question, top_k=3)
    ranked_sources = [m["source"] for m in ranked]
    assert ranked_sources and ranked_sources[0] == expected_source
    assert "printer_offline_status.md" not in ranked_sources

    res = client.post("/rag/ask", headers=_auth(), json={"question": question})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["has_sources"] is True
    match_sources = [m["source"] for m in body["matches"]]
    source_slugs = [s["source"] for s in body["sources"]]
    assert match_sources and match_sources[0] == expected_source
    assert source_slugs and source_slugs[0] == expected_source
    assert "printer_offline_status.md" not in match_sources
    assert "printer_offline_status.md" not in source_slugs


def test_usb_filter_preserves_q18_certificate_token_and_printer_usb_queries():
    q18_sources = [
        m["source"]
        for m in rag.retrieve_relevant_context(
            "USB signing token is not recognized after connecting",
            top_k=3,
        )
    ]
    assert "certificate_signature.md" in q18_sources

    printer_usb_sources = [
        m["source"]
        for m in rag.retrieve_relevant_context(
            "Máy in để bàn cắm USB báo trạng thái Offline",
            top_k=3,
        )
    ]
    assert "printer_offline_status.md" in printer_usb_sources
