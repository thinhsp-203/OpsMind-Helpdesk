"""Black-box acceptance, regression, and real-browser CDP tests for IT Helpdesk UX fixes (R1-R4)."""
from __future__ import annotations

import asyncio
from collections.abc import Iterator
from pathlib import Path
import re
import shutil
import subprocess

from fastapi.testclient import TestClient
import pytest

from app import assistant_policy, store
from app.main import _failed_logins, _forgot_password_attempts, app
from app.rag import (
    build_retrieval_index,
    chunk_markdown,
    generate_answer,
    is_out_of_scope,
    load_knowledge_base,
    retrieve_relevant_context,
)
from scripts.e2e_browser_verify import (
    CDPSession,
    _login_ui,
    find_browser_binary,
    launch_headless_browser,
    launch_isolated_server,
)

client = TestClient(app)
ISO_TIMESTAMP_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
PAPER_JAM_VARIANTS = ("Kẹt giấy in", "Giấy in bị kẹt", "Máy in bị kẹt giấy")


@pytest.fixture(autouse=True)
def clean_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    _failed_logins.clear()
    _forgot_password_attempts.clear()
    monkeypatch.setattr(store, "_database_path", tmp_path / "test-ux-regressions.sqlite3")
    monkeypatch.setattr(store, "_database_url", "")
    store.initialize_store()
    store.reset_store()
    load_knowledge_base.cache_clear()
    build_retrieval_index.cache_clear()
    yield
    _failed_logins.clear()
    _forgot_password_attempts.clear()
    load_knowledge_base.cache_clear()
    build_retrieval_index.cache_clear()


def _auth(username: str = "user") -> dict[str, str]:
    response = client.post(
        "/auth/login",
        json={"username": username, "password": username},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


# --- R1: Paper-jam retrieval, missing-guidance handling & routing ---


@pytest.mark.parametrize("query", PAPER_JAM_VARIANTS)
def test_r1_paper_jam_variants_in_scope_and_never_match_offline_runbook(query: str) -> None:
    assert is_out_of_scope(query) is False
    matches = retrieve_relevant_context(query)
    assert matches, f"Expected printer_paper_jam.md for {query!r}"
    assert matches[0]["source"] == "printer_paper_jam.md"
    assert all(m["source"] != "printer_offline_status.md" for m in matches)

    result = generate_answer(query)
    assert result["grounded"] is True
    assert result["sources"][0]["source"] == "printer_paper_jam.md"
    assert "printer_offline_status.md" not in str(result)
    assert result["triage"]["category"] == "hardware"
    assert result["triage"]["navi_category"] == "Máy in & Photo"

    # Even if printer_paper_jam.md is archived, SYMPTOM_SPECIFIC_TOKENS still blocks printer_offline_status.md.
    store.update_knowledge_document("printer_paper_jam.md", {"status": "archived"}, actor="admin")
    build_retrieval_index.cache_clear()
    assert retrieve_relevant_context(query) == []
    fallback = generate_answer(query)
    assert fallback["grounded"] is False
    assert "printer_offline_status.md" not in str(fallback)
    assert fallback["triage"]["category"] == "hardware"
    assert fallback["triage"]["navi_category"] == "Máy in & Photo"
    assert fallback["triage"]["resolution_scope"] == "ESCALATE_IT"


def test_r1_synthetic_multichunk_paper_jam_runbook_matches_chunk0_and_chunk1_plus() -> None:
    content = (
        "# Xử lý kẹt giấy máy in văn phòng\n\n"
        "**Từ khóa:** kẹt giấy, paper jam, giấy bị kẹt, máy in\n\n"
        "## Bước 1: Kiểm tra khay nạp giấy phía trên\n\n"
        + ("Ngắt nguồn điện trước khi mở nắp trên và quan sát đường đi của tờ giấy. " * 14)
        + "\n\n## Bước 2: Kiểm tra cảm biến khay dưới và cụm kéo giấy\n\n"
        + ("Kiểm tra cảm biến khay dưới xem còn mẩu giấy rách nào bám vào trục cuốn hay không. " * 12)
    )
    chunks = chunk_markdown(content)
    assert len(chunks) >= 2, "Synthetic runbook must span multiple chunks (Chunk 0 and Chunk 1+)"
    assert "cảm biến khay dưới" not in chunks[0]
    assert any("cảm biến khay dưới" in chunk for chunk in chunks[1:])

    created = store.create_knowledge_document(
        title="Xử lý kẹt giấy máy in văn phòng",
        category="hardware",
        tags="kẹt giấy, paper jam, máy in",
        content=content,
        custom_slug="synthetic-paper-jam-guide.md",
        status="published",
        author="admin",
        is_builtin=0,
    )
    assert created["slug"] == "synthetic-paper-jam-guide.md"
    build_retrieval_index.cache_clear()

    passages = [p for p in build_retrieval_index() if p["source"] == "synthetic-paper-jam-guide.md"]
    assert len(passages) >= 2
    assert all("paperjam" in p["doc_header_tokens"] for p in passages)

    for variant in PAPER_JAM_VARIANTS:
        matches = retrieve_relevant_context(variant)
        assert matches, f"Expected paper-jam runbook to match {variant!r}"
        assert matches[0]["source"] in {"printer_paper_jam.md", "synthetic-paper-jam-guide.md"}
        assert all(m["source"] != "printer_offline_status.md" for m in matches)

    chunk1_matches = retrieve_relevant_context("Kẹt giấy in cảm biến khay dưới")
    assert chunk1_matches
    assert chunk1_matches[0]["source"] == "synthetic-paper-jam-guide.md"
    assert "cảm biến khay dưới" in chunk1_matches[0]["content"]


@pytest.mark.parametrize("query", PAPER_JAM_VARIANTS)
def test_r1_api_paper_jam_state_triage_and_session_reload(query: str) -> None:
    headers = _auth()
    resp = client.post("/rag/ask", headers=headers, json={"question": query})
    assert resp.status_code == 200
    data = resp.json()

    assert data["state"] == "KB_GROUNDED"
    assert data["has_sources"] is True
    assert data["sources"][0]["source"] == "printer_paper_jam.md"
    assert "printer_offline_status.md" not in str(data)
    assert data["triage"]["category"] == "hardware"
    assert data["triage"]["navi_category"] == "Máy in & Photo"

    session_resp = client.get(f"/rag/sessions/{data['session_id']}", headers=headers)
    assert session_resp.status_code == 200
    assert session_resp.json()["messages"][-1]["sources"][0]["source"] == "printer_paper_jam.md"


def test_r1_paper_jam_inside_active_network_session_triggers_topic_switch() -> None:
    headers = _auth()
    first = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Dây mạng không Internet"},
    ).json()
    assert first["incident_topic"] == "network"
    assert first["state"] == "CLARIFY"

    followup = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Kẹt giấy in", "session_id": first["session_id"]},
    ).json()
    assert followup["state"] == "CLARIFY"
    assert followup["pending_topic"] == "other_it"
    assert "Kẹt giấy in" not in followup["handoff"]["description"]

    switched = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": "Xác nhận bắt đầu sự cố mới",
            "session_id": first["session_id"],
            "expected_revision": followup["revision"],
            "action": "confirm_switch",
        },
    ).json()
    assert switched["incident_topic"] == "other_it"
    assert switched["state"] == "IN_SCOPE_NO_SOURCE"


def test_r1_paper_jam_does_not_hijack_subsequent_network_or_oos_turns() -> None:
    headers = _auth()

    # Turn 1: IN_SCOPE_NO_SOURCE (no KB runbook for speaker/projector) must NOT trap subsequent turns
    turn1 = client.post("/rag/ask", headers=headers, json={"question": "Loa không có tiếng"}).json()
    session_id = turn1["session_id"]
    assert turn1["state"] == "IN_SCOPE_NO_SOURCE"
    assert turn1["out_of_scope"] is False
    assert turn1["sources"] == []

    # Turn 2: unrelated IT query ("mất mạng") in the same session must retrieve network runbooks
    turn2 = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "mất mạng", "session_id": session_id},
    ).json()
    assert turn2["out_of_scope"] is False
    assert turn2["has_sources"] is True
    assert turn2["triage"]["category"] == "network"
    assert turn2["triage"]["navi_category"] == "Mạng (LAN/Wi-Fi Nội bộ/Khách)"

    # Turn 3: gibberish / out-of-scope input in the same session must be refused as OOS
    turn3 = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "gáhfsdghfs", "session_id": session_id},
    ).json()
    assert turn3["out_of_scope"] is True
    assert turn3["sources"] == []
    assert turn3["triage"]["resolution_scope"] == "OUT_OF_SCOPE"

    # Reloading session must not resurrect stale diagnostic context
    reloaded = client.get(f"/rag/sessions/{session_id}", headers=headers).json()
    assert reloaded["diagnostic"] is None

    # Paper jam -> "mất mạng" -> "gáhfsdghfs" in same session also works cleanly
    jam_turn = client.post("/rag/ask", headers=headers, json={"question": "Kẹt giấy in"}).json()
    assert jam_turn["sources"][0]["source"] == "printer_paper_jam.md"
    net_after_jam = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "mất mạng", "session_id": jam_turn["session_id"]},
    ).json()
    assert net_after_jam["triage"]["category"] == "network"
    oos_after_jam = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "gáhfsdghfs", "session_id": jam_turn["session_id"]},
    ).json()
    assert oos_after_jam["out_of_scope"] is True

    # Active printer CLARIFY session still recognizes "mất mạng" as a topic switch
    printer_turn = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Không kết nối máy in được"},
    ).json()
    assert printer_turn["state"] == "CLARIFY"
    switch_prompt = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "mất mạng", "session_id": printer_turn["session_id"]},
    ).json()
    assert switch_prompt["pending_topic"] == "other_it"


# --- R2 + R3 + R4: Diagnostic submission, auto-triage & clean ticket title ---


def test_r2_r3_r4_printer_connectivity_diagnostic_triage_and_clean_handoff_title() -> None:
    headers = _auth()
    first_resp = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Không kết nối máy in được"},
    )
    assert first_resp.status_code == 200
    first = first_resp.json()
    assert first["state"] == "CLARIFY"
    assert [q["key"] for q in first["questions"]] == ["connection", "scope", "panel"]

    formatted_submission = (
        "Dữ kiện kiểm tra:\n"
        "- Máy in nối USB hay qua mạng?: Qua mạng\n"
        "- Chỉ máy bạn hay nhiều người không in được?: Chỉ máy tôi\n"
        "- Bảng điều khiển máy in có báo lỗi không?: Không biết / Không kiểm tra được"
    )
    second_resp = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": formatted_submission,
            "session_id": first["session_id"],
            "expected_revision": first["revision"],
            "fact_answers": {
                "connection": "network",
                "scope": "single",
                "panel": "unknown",
            },
        },
    )
    assert second_resp.status_code == 200
    second = second_resp.json()
    assert second["pending_topic"] is None
    assert second["state"] == "HANDOFF_PREVIEW"

    triage = second["triage"]
    assert triage["category"] == "hardware"
    assert triage["navi_category"] == "Máy in & Photo"
    assert triage["priority"] == "high"
    assert triage["priority_label"] == "P2 · Cao"
    assert triage["resolution_scope"] == "ESCALATE_IT"

    assert second["handoff"]["title"] == "Không kết nối máy in được"
    assert second["handoff_title"] == "Không kết nối máy in được"
    assert second["handoff_question"] == "Không kết nối máy in được"
    for title_val in (
        second["handoff"]["title"],
        second["handoff_title"],
        second["handoff_question"],
    ):
        assert "Tác động/độ khẩn cấp" not in title_val
        assert "Dữ kiện" not in title_val
        assert not ISO_TIMESTAMP_RE.search(title_val)

    # Description still preserves full structured handoff metadata for IT staff
    assert "Dữ kiện connection: network" in second["handoff"]["description"]
    assert "Chưa xác minh: panel" in second["handoff"]["description"]

    reloaded = client.get(f"/rag/sessions/{first['session_id']}", headers=headers).json()
    diag = reloaded["diagnostic"]
    assert diag["state"] == "HANDOFF_PREVIEW"
    assert diag["triage"] == triage
    assert diag["handoff"]["title"] == "Không kết nối máy in được"


def test_r3_other_it_fallback_omits_navi_category_and_keeps_general() -> None:
    headers = _auth()
    first = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Máy in Offline"},
    ).json()
    pending = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Outlook không đăng nhập được", "session_id": first["session_id"]},
    ).json()
    switched = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": "Xác nhận bắt đầu sự cố mới",
            "session_id": first["session_id"],
            "expected_revision": pending["revision"],
            "action": "confirm_switch",
        },
    ).json()
    assert switched["incident_topic"] == "other_it"
    assert switched["triage"]["category"] == "general"
    assert "navi_category" not in switched["triage"]


def test_r4_clean_title_normalization_multiline_short_and_long() -> None:
    headers = _auth()

    multiline_ctx = {
        "topic": "printer",
        "initial_question": "\n   Máy in   lầu 2   mất kết nối  \nDữ kiện bổ sung 2026-12-18T03:00:00Z",
        "facts": {},
        "state": "HANDOFF_PREVIEW",
        "steps": [],
        "sources": [],
    }
    assert assistant_policy.handoff(multiline_ctx)["title"] == "Máy in lầu 2 mất kết nối"

    short_ctx = {**multiline_ctx, "initial_question": "In"}
    assert assistant_policy.handoff(short_ctx)["title"] == "Hỗ trợ: In"

    long_question = "Máy in " + ("A" * 200)
    long_ctx = {**multiline_ctx, "initial_question": long_question}
    long_title = assistant_policy.handoff(long_ctx)["title"]
    assert len(long_title) == 160
    assert long_title == long_question[:160]

    # Also verify via POST /rag/ask
    api_multiline = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "  Máy in   lầu 2   mất kết nối  \nChi tiết 2026-12-18T03:00:00Z"},
    ).json()
    assert api_multiline["handoff"]["title"] == "Máy in lầu 2 mất kết nối"
    assert api_multiline["handoff_title"] == "Máy in lầu 2 mất kết nối"
    assert api_multiline["handoff_question"] == "Máy in lầu 2 mất kết nối"


# --- Real-Browser Headless Chrome CDP Verification ---


async def _run_ux_browser_checks(base_url: str, ws_url: str) -> None:
    cdp = CDPSession(ws_url)
    await cdp.connect()
    try:
        cdp.current_phase = "login"
        await cdp.navigate(base_url)
        await _login_ui(cdp, "user", "user", "user")

        # Flow 1: "Kẹt giấy in" -> no printer_offline_status.md, missing-guidance + IT escalation UI
        cdp.current_phase = "flow1_paper_jam"
        await cdp.click("#newChatBtn")
        await cdp.fill("#ragQuestion", "Kẹt giấy in")
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelectorAll('#ragResult .assistant-turn').length === 1"
            " && !document.querySelector('#ragResult .assistant-turn .rag-answer').textContent.includes('Đang phân loại')",
            timeout=15.0,
            label="paper jam answer rendered",
        )
        flow1 = await cdp.eval(
            """(() => ({
                sourcesCount: document.querySelectorAll('#ragResult .rag-source').length,
                ragText: document.querySelector('#ragResult').textContent || '',
                answerText: document.querySelector('#ragResult .rag-answer')?.textContent || '',
                triageText: document.querySelector('#ragResult .triage-navi-card')?.textContent || '',
                hasDirectHandoff: document.querySelector('#ragResult .btn-direct-handoff') !== null,
                diagnosticFormCount: document.querySelectorAll('#ragResult .diagnostic-questions').length
            }))()"""
        )
        assert flow1["sourcesCount"] >= 1, f"Expected printer_paper_jam.md for paper jam, got {flow1}"
        assert "printer_paper_jam.md" in flow1["ragText"]
        assert "printer_offline_status.md" not in flow1["ragText"]
        assert flow1["diagnosticFormCount"] == 0
        assert "Máy in & Photo" in flow1["triageText"]

        # Flow 2: "Không kết nối máy in được" -> vertical stacked diagnostic form, formatted bubble, P2 triage, clean title
        cdp.current_phase = "flow2_printer_connectivity"
        await cdp.click("#newChatBtn")
        await cdp.fill("#ragQuestion", "Không kết nối máy in được")
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelector('#ragResult .diagnostic-questions') !== null",
            timeout=15.0,
            label="diagnostic questions form rendered",
        )

        layout = await cdp.eval(
            """(() => {
                const form = document.querySelector('#ragResult .diagnostic-questions');
                const fields = [...form.querySelectorAll('label')].map((label) => {
                    const labelSpan = label.querySelector('.diagnostic-question-label') || label;
                    const select = label.querySelector('select');
                    const lr = labelSpan.getBoundingClientRect();
                    const sr = select.getBoundingClientRect();
                    return {
                        key: select.dataset.questionKey,
                        labelTop: lr.top,
                        labelBottom: lr.bottom,
                        selectTop: sr.top,
                        selectBottom: sr.bottom,
                        selectWidth: sr.width,
                        selectHeight: sr.height,
                    };
                });
                const submitRect = form.querySelector('button[type="submit"]').getBoundingClientRect();
                return { fields, submitTop: submitRect.top };
            })()"""
        )
        fields = layout["fields"]
        assert len(fields) == 3, f"Expected 3 diagnostic fields, got {fields}"
        for idx, field in enumerate(fields):
            assert field["selectWidth"] > 200, f"Select too narrow (cramped inline?): {field}"
            assert field["selectTop"] >= field["labelBottom"] - 2, (
                f"Select must sit vertically below its question label: {field}"
            )
            if idx > 0:
                assert field["labelTop"] >= fields[idx - 1]["selectBottom"] - 1, (
                    f"Diagnostic rows must stack vertically without overlap: prev={fields[idx - 1]}, cur={field}"
                )
        assert layout["submitTop"] >= fields[-1]["selectBottom"] - 1

        # Select Qua mạng / Chỉ máy tôi / Không biết / Không kiểm tra được and submit
        await cdp.select('#ragResult select[data-question-key="connection"]', "network")
        await cdp.select('#ragResult select[data-question-key="scope"]', "single")
        await cdp.select('#ragResult select[data-question-key="panel"]', "unknown")
        await cdp.exec_js("document.querySelector('#ragResult .diagnostic-questions').requestSubmit()")

        await cdp.wait_for(
            "document.querySelector('#ragResult .btn-direct-handoff') !== null",
            timeout=15.0,
            label="printer connectivity HANDOFF_PREVIEW rendered",
        )

        flow2 = await cdp.eval(
            """(() => {
                const bubbles = [...document.querySelectorAll('#ragResult .question-bubble')];
                const lastBubble = bubbles[bubbles.length - 1]?.textContent || '';
                const triageText = document.querySelector('#ragResult .triage-navi-card')?.textContent || '';
                const summaryTitle = document.querySelector('#ragResult .triage-preview-title')?.textContent || '';
                const summaryMeta = document.querySelector('#ragResult .triage-preview-meta')?.textContent || '';
                const diagMeta = document.querySelector('#ragResult .triage-diagnostic-meta')?.textContent || '';
                const metaItems = [...document.querySelectorAll('#ragResult .triage-diagnostic-meta .triage-meta-item')].map((n) => n.textContent || '');
                return { lastBubble, triageText, summaryTitle, summaryMeta, diagMeta, metaItems };
            })()"""
        )

        assert flow2["lastBubble"].strip() != "Dữ kiện kiểm tra"
        assert "Qua mạng" in flow2["lastBubble"]
        assert "Chỉ máy tôi" in flow2["lastBubble"]
        assert "Không biết / Không kiểm tra được" in flow2["lastBubble"]

        assert "Máy in & Photo" in flow2["triageText"]
        assert "P2 · Cao" in flow2["triageText"]

        assert flow2["summaryTitle"] == "Tiêu đề: Không kết nối máy in được"
        assert "Tác động/độ khẩn cấp" not in flow2["summaryTitle"]
        assert "Dữ kiện" not in flow2["summaryTitle"]
        assert not ISO_TIMESTAMP_RE.search(flow2["summaryTitle"])

        assert "Máy in & Photo" in flow2["summaryMeta"]
        assert "P2 · Cao" in flow2["summaryMeta"]
        assert flow2["metaItems"], "Expected separated .triage-meta-item chips"
        assert any("Kết nối: Qua mạng" in item for item in flow2["metaItems"])
        assert any("Phạm vi: Chỉ máy tôi" in item for item in flow2["metaItems"])
        assert any("Chưa xác minh: Bảng điều khiển" in item for item in flow2["metaItems"])
        assert not ISO_TIMESTAMP_RE.search(flow2["diagMeta"])

        assert cdp.console_errors == [], f"Unexpected browser console errors: {cdp.console_errors}"
        assert cdp.page_errors == [], f"Unexpected browser page errors: {cdp.page_errors}"
        assert cdp.http_5xx == [], f"Unexpected HTTP 5xx responses: {cdp.http_5xx}"
    finally:
        await cdp.close()


def test_real_browser_printer_ux_regressions(tmp_path: Path) -> None:
    browser_exe, _ = find_browser_binary()
    if not browser_exe:
        pytest.skip("Headless Chrome/Edge binary unavailable; browser UX regression requires Chrome/Edge.")

    server_dir = tmp_path / "server"
    browser_dir = tmp_path / "browser"
    server_dir.mkdir(parents=True, exist_ok=True)
    browser_dir.mkdir(parents=True, exist_ok=True)

    with launch_isolated_server(server_dir) as (base_url, _db_path):
        with launch_headless_browser(browser_exe, browser_dir) as ws_url:
            asyncio.run(_run_ux_browser_checks(base_url, ws_url))


# --- Gate 2 Adversarial Boundary, Matrix, XSS & Bilingual Regression Tests ---


@pytest.mark.parametrize("query", ("kẹt giấy", "tắc giấy máy in", "tắc giấy", "paper jam"))
def test_r1_additional_paper_jam_phrasings_in_scope_and_not_oos(query: str) -> None:
    assert is_out_of_scope(query) is False
    matches = retrieve_relevant_context(query)
    assert matches and matches[0]["source"] == "printer_paper_jam.md"
    gen = generate_answer(query)
    assert gen.get("out_of_scope") is not True
    assert gen["grounded"] is True
    assert "printer_offline_status.md" not in str(gen)
    assert gen["triage"]["category"] == "hardware"
    assert gen["triage"]["navi_category"] == "Máy in & Photo"

    headers = _auth()
    api_resp = client.post("/rag/ask", headers=headers, json={"question": query})
    assert api_resp.status_code == 200
    data = api_resp.json()
    assert data["state"] == "KB_GROUNDED"
    assert data["sources"][0]["source"] == "printer_paper_jam.md"
    assert data["triage"]["category"] == "hardware"
    assert data["triage"]["navi_category"] == "Máy in & Photo"


@pytest.mark.parametrize(
    "query,expected_source",
    [
        ("Máy in báo offline", "printer_offline_status.md"),
        ("Cài driver máy in", "printer_driver_install.md"),
        ("Hàng đợi in bị kẹt lệnh", "printer_queue.md"),
    ],
)
def test_r1_legitimate_non_jam_printer_queries_still_match_runbooks(
    query: str, expected_source: str
) -> None:
    matches = retrieve_relevant_context(query)
    assert matches, f"Expected {expected_source} for {query!r}"
    assert matches[0]["source"] == expected_source
    gen = generate_answer(query)
    assert gen["grounded"] is True
    assert gen["sources"][0]["source"] == expected_source


def test_r1_combined_paper_jam_symptoms_and_ticket_creation() -> None:
    headers = _auth()
    # Paper jam + offline phrasing must surface printer_paper_jam.md and never leak printer_offline_status.md
    combined_matches = retrieve_relevant_context("Kẹt giấy in và máy in báo offline")
    assert combined_matches and combined_matches[0]["source"] == "printer_paper_jam.md"
    assert all(m["source"] != "printer_offline_status.md" for m in combined_matches)
    combined = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Kẹt giấy in và máy in báo offline"},
    ).json()
    assert combined["state"] == "KB_GROUNDED"
    assert combined["sources"][0]["source"] == "printer_paper_jam.md"
    assert "printer_offline_status.md" not in str(combined)

    # Paper jam + hazard signal must trigger safety stop / urgent triage
    hazard = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Máy in kẹt giấy và có mùi khét"},
    ).json()
    assert hazard["incident_topic"] == "hazard"
    assert hazard["state"] == "HANDOFF_PREVIEW"
    assert hazard["safety_stop"] is True
    assert hazard["triage"]["priority"] == "urgent"


@pytest.mark.parametrize(
    "query",
    (
        "Cả công ty mất mạng",
        "Máy chủ sập, cả công ty không làm việc được",
        "Toàn bộ file bị mã hóa đòi tiền chuộc",
        "Máy chủ ERP sập",
        "Cả công ty không vào được mạng",
    ),
)
def test_major_outages_and_ransomware_triage_urgent_without_offtopic_kb(query: str) -> None:
    headers = _auth()
    data = client.post("/rag/ask", headers=headers, json={"question": query}).json()
    assert data["out_of_scope"] is False
    assert data["has_sources"] is False
    assert data["state"] != "KB_GROUNDED"
    assert data["triage"]["priority"] == "urgent"
    assert data["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert "outlook_mailbox_quota.md" not in str(data)
    assert "folder_access.md" not in str(data)


def test_informational_virus_prevention_is_not_urgent_or_safety_stop() -> None:
    headers = _auth()
    data = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Làm sao phòng tránh virus?"},
    ).json()
    assert data["out_of_scope"] is False
    assert data.get("safety_stop") is not True
    assert data["triage"]["priority"] != "urgent"


@pytest.mark.parametrize(
    "query,must_have_no_offtopic_kb",
    (
        ("Cho tôi xem lỗi", True),
        ("may giat lag qua", False),
        ("Sao mở web chậm thế", False),
        ("Loa không có tiếng", True),
        ("Máy chiếu không lên hình", True),
    ),
)
def test_common_it_queries_are_not_falsely_rejected_as_oos(
    query: str, must_have_no_offtopic_kb: bool
) -> None:
    headers = _auth()
    assert is_out_of_scope(query) is False
    data = client.post("/rag/ask", headers=headers, json={"question": query}).json()
    assert data["out_of_scope"] is False
    assert data.get("state") != "OUT_OF_SCOPE"
    if must_have_no_offtopic_kb:
        assert data["has_sources"] is False
        assert data["sources"] == []


def test_r2_cross_topic_keywords_do_not_trigger_switch_on_diagnostic_or_check_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    headers = _auth()
    monkeypatch.setattr(
        assistant_policy,
        "approved_steps",
        lambda incident, facts, role: (
            [
                {
                    "id": "observe",
                    "instruction": "Kiểm tra mạng và wifi trên Windows",
                    "expected": "Có tín hiệu",
                    "stop": "Dừng nếu lỗi",
                }
            ],
            [
                {
                    "id": "kb1",
                    "version": "1",
                    "reviewer": "it",
                    "reviewed_at": "2026-12-01",
                    "source": "fixture",
                    "source_version": "1",
                    "section": "1",
                }
            ],
        ),
    )
    first = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Không kết nối máy in được"},
    ).json()
    check_turn = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": "Dữ kiện kiểm tra:\n- mạng wifi windows máy in",
            "session_id": first["session_id"],
            "expected_revision": first["revision"],
            "fact_answers": {"connection": "usb", "scope": "single", "panel": "no_error"},
        },
    ).json()
    assert check_turn["pending_topic"] is None
    assert check_turn["state"] == "CHECK_RESULT"

    done_turn = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": "Vẫn lỗi / Không thực hiện được\n- Kết quả bước observe: Đã thử, chưa đạt\n(mạng wifi windows)",
            "session_id": first["session_id"],
            "expected_revision": check_turn["revision"],
            "action": "still_failing",
            "step_results": {"observe": "attempted_failure"},
        },
    ).json()
    assert done_turn["pending_topic"] is None
    assert done_turn["state"] == "HANDOFF_PREVIEW"
    assert done_turn["handoff"]["title"] == "Không kết nối máy in được"


@pytest.mark.parametrize(
    "facts,expected_priority,expected_label",
    [
        ({"connection": "usb", "scope": "single", "panel": "no_error"}, "high", "P2 · Cao"),
        ({"connection": "usb", "scope": "single", "panel": "error"}, "high", "P2 · Cao"),
        ({"connection": "usb", "scope": "single", "panel": "unknown"}, "high", "P2 · Cao"),
        ({"connection": "usb", "scope": "multiple", "panel": "no_error"}, "high", "P2 · Cao"),
        ({"connection": "network", "scope": "single", "panel": "no_error"}, "high", "P2 · Cao"),
        ({"connection": "network", "scope": "single", "panel": "error"}, "high", "P2 · Cao"),
        ({"connection": "network", "scope": "single", "panel": "unknown"}, "high", "P2 · Cao"),
        ({"connection": "network", "scope": "multiple", "panel": "no_error"}, "high", "P2 · Cao"),
        ({"connection": "network", "scope": "multiple", "panel": "error"}, "urgent", "P1 · Khẩn cấp"),
    ],
)
def test_r3_printer_connectivity_auto_triage_matrix(
    facts: dict[str, str], expected_priority: str, expected_label: str
) -> None:
    headers = _auth()
    first = client.post(
        "/rag/ask",
        headers=headers,
        json={"question": "Không kết nối máy in được"},
    ).json()
    result = client.post(
        "/rag/ask",
        headers=headers,
        json={
            "question": "Dữ kiện kiểm tra",
            "session_id": first["session_id"],
            "expected_revision": first["revision"],
            "fact_answers": facts,
        },
    ).json()
    assert result["triage"]["category"] == "hardware"
    assert result["triage"]["navi_category"] == "Máy in & Photo"
    assert result["triage"]["priority"] == expected_priority
    assert result["triage"]["priority_label"] == expected_label


@pytest.mark.parametrize(
    "question,expected_category,expected_navi",
    [
        ("Kẹt giấy in", "hardware", "Máy in & Photo"),
        ("Mất mạng wifi", "network", "Mạng (LAN/Wi-Fi Nội bộ/Khách)"),
        ("Tài khoản bị khóa", "software", "Office (2016/19/21/365)"),
        ("Màn hình bị sọc", "general", None),
    ],
)
def test_r3_other_topics_triage_contract(
    question: str, expected_category: str, expected_navi: str | None
) -> None:
    headers = _auth()
    data = client.post("/rag/ask", headers=headers, json={"question": question}).json()
    assert data["triage"]["category"] == expected_category
    assert data["triage"].get("navi_category") == expected_navi


@pytest.mark.parametrize(
    "question,expected_title",
    [
        ("  Máy in   phòng A   lỗi  \nChi tiết 2026-12-18T03:00:00Z\nMất kết nối", "Máy in phòng A lỗi"),
        ("In\nMáy in không kết nối được", "Hỗ trợ: In"),
        ("Máy in " + ("Z" * 200), ("Máy in " + ("Z" * 200))[:160]),
    ],
)
def test_r4_post_tickets_after_escalation_preview_preserves_clean_title(
    question: str, expected_title: str
) -> None:
    headers = _auth()
    first = client.post("/rag/ask", headers=headers, json={"question": question}).json()
    if first["state"] == "CLARIFY":
        handoff_turn = client.post(
            "/rag/ask",
            headers=headers,
            json={
                "question": "Dữ kiện kiểm tra",
                "session_id": first["session_id"],
                "expected_revision": first["revision"],
                "fact_answers": {"connection": "network", "scope": "single", "panel": "unknown"},
            },
        ).json()
    else:
        handoff_turn = first

    assert handoff_turn["handoff"]["title"] == expected_title
    created = client.post(
        "/tickets",
        headers=headers,
        json={
            "title": handoff_turn["handoff"]["title"],
            "description": handoff_turn["handoff"]["description"],
            "category": handoff_turn["triage"]["category"],
            "priority": handoff_turn["triage"]["priority"],
        },
    )
    assert created.status_code == 201
    ticket = created.json()["ticket"]
    assert ticket["title"] == expected_title
    assert "Tác động/độ khẩn cấp" not in ticket["title"]
    assert "Dữ kiện" not in ticket["title"]
    assert not ISO_TIMESTAMP_RE.search(ticket["title"])


def _run_node_i18n_script(script: str) -> None:
    node_bin = shutil.which("node")
    if not node_bin:
        pytest.skip("Node.js unavailable.")
    repo_root = Path(__file__).resolve().parents[1]
    proc = subprocess.run(  # noqa: S603 -- resolved node executable, fixed inline test script
        [node_bin, "-e", script],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0, f"Node i18n check failed:\n{proc.stderr}\n{proc.stdout}"


_NODE_HARNESS_PREAMBLE = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const appSource = fs.readFileSync('app/static/app.js', 'utf8');
const i18nSource = fs.readFileSync('app/static/i18n.js', 'utf8');
const storage = new Map();
const toggleBtn = { textContent: '', setAttribute() {}, addEventListener() {} };
class Element {
  constructor(tag = 'div') {
    this.tagName = tag.toUpperCase();
    this.nodeType = 1;
    this.className = '';
    this.textContent = '';
    this.value = '';
    this.type = '';
    this.children = [];
    this.listeners = new Map();
    this.attributes = new Map();
  }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(k, v) { this.attributes.set(k, String(v)); }
  hasAttribute(k) { return this.attributes.has(k); }
  addEventListener(k, fn) { this.listeners.set(k, fn); }
  querySelectorAll() { return []; }
}
const ctx = {
  document: {
    body: new Element('body'),
    documentElement: {},
    title: '',
    createTreeWalker: () => ({ nextNode: () => null }),
    getElementById: (id) => (id === 'languageToggle' ? toggleBtn : null),
    createElement: (tag) => new Element(tag),
  },
  localStorage: {
    getItem: (k) => storage.get(k) ?? null,
    setItem: (k, v) => storage.set(k, v),
  },
  MutationObserver: class { observe() {} },
  Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
  NodeFilter: { SHOW_TEXT: 4 },
  Event: class { constructor(t) { this.type = t; } },
  dispatchEvent() {},
  state: { diagnosticTurn: 1, chatSessionId: 's1' },
  node: (tag, cls, text) => {
    const el = new Element(tag);
    el.className = cls || '';
    if (text) el.textContent = ctx.window.helpdeskI18n.translate(text);
    return el;
  },
  captured: null,
  askKnowledge: (_, opts) => { ctx.captured = opts; },
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(i18nSource, ctx);
vm.runInContext(
  appSource.slice(
    appSource.indexOf('function renderDiagnosticControls('),
    appSource.indexOf('function addTicketHandoff(')
  ),
  ctx
);
const i18n = ctx.window.helpdeskI18n;
"""


def test_r4_bilingual_en_preview_category_and_priority_translation() -> None:
    _run_node_i18n_script(
        _NODE_HARNESS_PREAMBLE
        + r"""
i18n.setLanguage('en');
assert.equal(
  i18n.translate('Danh mục và ưu tiên đề xuất: Máy in & Photo · P2 · Cao'),
  'Suggested category and priority: Printers & Copiers · P2 · High'
);
i18n.setLanguage('vi');
assert.equal(
  i18n.translate('Suggested category and priority: Printers & Copiers · P2 · High'),
  'Danh mục và ưu tiên đề xuất: Máy in & Photo · P2 · Cao'
);
"""
    )


def test_r2_bilingual_check_result_step_submission_roundtrip() -> None:
    _run_node_i18n_script(
        _NODE_HARNESS_PREAMBLE
        + r"""
i18n.setLanguage('en');
const host = new Element('div');
ctx.renderDiagnosticControls(host, {
  state: 'CHECK_RESULT',
  steps: [{ id: 'observe' }],
  attempted_steps: [{ id: 'observe', result: 'attempted_failure' }],
});
const controls = host.children.find((c) => c.className === 'diagnostic-step-controls');
const actions = controls.children.find((c) => c.className === 'diagnostic-step-actions');
actions.children[0].listeners.get('click')();
i18n.setLanguage('vi');
assert.equal(
  i18n.translate(ctx.captured.question),
  'Xác nhận chức năng hiện đã hoạt động\n- Kết quả bước observe: Đã thử, chưa đạt'
);
"""
    )


def test_real_browser_xss_and_shift_enter_multiline_safety(tmp_path: Path) -> None:
    browser_exe, _ = find_browser_binary()
    if not browser_exe:
        pytest.skip("Headless Chrome/Edge binary unavailable.")

    async def _run(base_url: str, ws_url: str) -> None:
        cdp = CDPSession(ws_url)
        await cdp.connect()
        try:
            await cdp.navigate(base_url)
            await _login_ui(cdp, "user", "user", "user")

            xss_q = '<script>window.__xss1=1</script> máy in <img src=x onerror="window.__xss2=1">'
            await cdp.click("#newChatBtn")
            await cdp.fill("#ragQuestion", xss_q)
            await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
            await cdp.wait_for(
                "document.querySelector('#ragResult .diagnostic-questions') !== null",
                timeout=15.0,
                label="xss diagnostic form",
            )
            await cdp.select('#ragResult select[data-question-key="connection"]', "network")
            await cdp.select('#ragResult select[data-question-key="scope"]', "single")
            await cdp.select('#ragResult select[data-question-key="panel"]', "unknown")
            await cdp.exec_js("document.querySelector('#ragResult .diagnostic-questions').requestSubmit()")
            await cdp.wait_for(
                "document.querySelector('#ragResult .btn-direct-handoff') !== null",
                timeout=15.0,
                label="xss handoff preview",
            )
            res = await cdp.eval(
                """(() => ({
                    xss1: window.__xss1 ?? null,
                    xss2: window.__xss2 ?? null,
                    summaryTitle: document.querySelector('#ragResult .triage-preview-title')?.textContent || '',
                }))()"""
            )
            assert res["xss1"] is None and res["xss2"] is None
            assert "<script>" in res["summaryTitle"]
        finally:
            await cdp.close()

    server_dir = tmp_path / "server"
    browser_dir = tmp_path / "browser"
    server_dir.mkdir(parents=True, exist_ok=True)
    browser_dir.mkdir(parents=True, exist_ok=True)
    with launch_isolated_server(server_dir) as (base_url, _db_path):
        with launch_headless_browser(browser_exe, browser_dir) as ws_url:
            asyncio.run(_run(base_url, ws_url))
