from __future__ import annotations

import hashlib
import json
from pathlib import Path
import secrets
import sys

import httpx

from scripts import evaluate_independent_30 as eval30

EXPECTED_LF_SHA256 = "b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e"


def test_audit_dataset_frozen_independent_30() -> None:
    payload, audit = eval30.audit_dataset(eval30.DEFAULT_DATASET)

    assert len(payload["test_cases"]) == 30
    assert audit["metadata"]["version"] == "1.0.0-frozen"
    assert audit["metadata"]["frozen_date"] == "07/12/2026"
    assert audit["lf_bytes"] == 24994
    assert audit["lf_sha256"] == EXPECTED_LF_SHA256
    assert audit["distinct_runbooks_covered"] == 18
    assert audit["total_kb_runbooks"] == 31

    eval01_warnings = [w for w in audit["warnings"] if w.get("case_id") == "EVAL-01"]
    assert eval01_warnings == []


def test_summarize_results_frozen_and_draft_limitations() -> None:
    payload, audit = eval30.audit_dataset(eval30.DEFAULT_DATASET)
    records = eval30.evaluate_local(payload)

    summary = eval30.summarize_results(records, audit, mode="local_offline_precheck")
    limitations_text = "\n".join(summary["limitations"])

    assert summary["dataset"]["version"] == "1.0.0-frozen"
    assert summary["dataset"]["frozen_date"] == "07/12/2026"
    assert "policy_intercepted" in summary["retrieval_metrics"]
    assert summary["retrieval_metrics"]["policy_intercepted"] == 0
    assert "1.0.0-frozen" in limitations_text
    assert "18/31 KB runbooks" in limitations_text
    assert "1.0.0-draft" not in limitations_text
    assert "17/30" not in limitations_text

    draft_audit = json.loads(json.dumps(audit))
    draft_audit["metadata"]["version"] = "1.0.0-draft"
    draft_audit["metadata"].pop("frozen_date", None)
    draft_summary = eval30.summarize_results(records, draft_audit, mode="local_offline_precheck")
    assert "1.0.0-draft (pre-freeze)" in "\n".join(draft_summary["limitations"])


def test_render_scoring_sheet_keeps_all_30_manual_columns_blank() -> None:
    payload, audit = eval30.audit_dataset(eval30.DEFAULT_DATASET)
    records = eval30.evaluate_local(payload)
    summary = eval30.summarize_results(records, audit, mode="local_offline_precheck")

    sheet = eval30.render_scoring_sheet(records, summary)
    assert "1.0.0-frozen" in sheet
    assert "chẩn đoán trước khóa bộ ca" not in sheet

    eval_rows = [line for line in sheet.splitlines() if line.startswith("| `EVAL-")]
    assert len(eval_rows) == 30
    for row in eval_rows:
        assert row.count("`[Trống]`") == 5

    remote_summary = eval30.summarize_results(records, audit, mode="remote_live_rag:https://example.test")
    remote_sheet = eval30.render_scoring_sheet(records, remote_summary)
    assert "assistant_policy" in remote_sheet
    assert "independent-30-local" in remote_sheet


def test_evaluate_remote_policy_interception_and_http_errors(monkeypatch) -> None:
    payload = {
        "metadata": {"version": "1.0.0-frozen", "total_cases": 4},
        "test_cases": [
            {
                "case_id": "EVAL-01",
                "category": "Network",
                "difficulty": "Easy",
                "user_query": "Mất mạng LAN",
                "expected_runbook": "ethernet_cable_disconnect.md",
                "expected_keywords": ["LAN"],
                "ground_truth_steps": ["Kiểm tra dây mạng"],
            },
            {
                "case_id": "EVAL-02",
                "category": "Application",
                "difficulty": "Medium",
                "user_query": "Lỗi Outlook .ost",
                "expected_runbook": "outlook_ost_corruption.md",
                "expected_keywords": ["ost"],
                "ground_truth_steps": ["Chạy SCANPST.EXE"],
            },
            {
                "case_id": "EVAL-03",
                "category": "Hardware",
                "difficulty": "Easy",
                "user_query": "Máy in kẹt giấy",
                "expected_runbook": "printer_paper_jam.md",
                "expected_keywords": ["kẹt giấy"],
                "ground_truth_steps": ["Gỡ giấy kẹt"],
            },
            {
                "case_id": "EVAL-04",
                "category": "Account",
                "difficulty": "Hard",
                "user_query": "Tài khoản bị khóa",
                "expected_runbook": "ad_account_lockout.md",
                "expected_keywords": ["khóa"],
                "ground_truth_steps": ["Liên hệ IT"],
            },
        ],
    }

    call_index = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal call_index
        if request.url.path == "/auth/login":
            return httpx.Response(200, json={"token": "fake-jwt-token"})
        if request.url.path == "/rag/ask":
            idx = call_index
            call_index += 1
            if idx == 0:
                return httpx.Response(
                    200,
                    json={
                        "answer": "Vui lòng cho biết trạng thái đèn cổng LAN.",
                        "sources": [],
                        "grounded": False,
                        "state": "CLARIFY",
                        "incident_topic": "network",
                        "out_of_scope": False,
                        "mode": "policy",
                    },
                )
            if idx == 1:
                return httpx.Response(
                    200,
                    json={
                        "answer": "Vui lòng cung cấp thêm thông tin lỗi Outlook.",
                        "sources": [],
                        "grounded": False,
                        "state": "IN_SCOPE_NO_SOURCE",
                        "incident_topic": "other_it",
                        "out_of_scope": False,
                        "mode": "policy",
                    },
                )
            if idx == 2:
                return httpx.Response(500, text="Internal Server Error")
            return httpx.Response(
                200,
                json={
                    "answer": "Ngoài phạm vi hỗ trợ.",
                    "sources": [],
                    "grounded": False,
                    "state": None,
                    "incident_topic": None,
                    "out_of_scope": True,
                    "mode": "refusal",
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    real_client = httpx.Client

    def client_factory(**kwargs):
        kwargs["transport"] = transport
        return real_client(**kwargs)

    monkeypatch.setattr(httpx, "Client", client_factory)

    records = eval30.evaluate_remote(
        payload,
        base_url="https://example.test",
        username="thinh",
        password=secrets.token_hex(8),
    )

    assert len(records) == 4
    assert records[0]["policy_state"] == "CLARIFY"
    assert records[0]["policy_intercepted"] is True
    assert records[0]["false_refusal"] is False

    assert records[1]["policy_state"] == "IN_SCOPE_NO_SOURCE"
    assert records[1]["policy_intercepted"] is True
    assert records[1]["false_refusal"] is False

    assert records[2]["http_error"] == "HTTP 500"
    assert records[2]["false_refusal"] is False
    assert records[2]["policy_intercepted"] is False

    assert records[3]["out_of_scope"] is True
    assert records[3]["policy_intercepted"] is False
    assert records[3]["false_refusal"] is True


def test_cli_writes_all_outputs_aliases_and_manifest(tmp_path: Path, monkeypatch) -> None:
    out_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        ["evaluate_independent_30.py", "--output-dir", str(out_dir)],
    )

    rc = eval30.main()
    assert rc == 0

    expected_files = (
        "dataset_audit.json",
        "cases_results.jsonl",
        "raw_responses.jsonl",
        "summary.json",
        "results.json",
        "SCORING_SHEET.md",
    )
    for name in expected_files:
        assert (out_dir / name).is_file(), f"Missing {name}"

    assert (out_dir / "raw_responses.jsonl").read_bytes() == (out_dir / "cases_results.jsonl").read_bytes()
    assert (out_dir / "results.json").read_bytes() == (out_dir / "summary.json").read_bytes()

    manifest = json.loads((out_dir / "MANIFEST_SHA256.json").read_text(encoding="utf-8"))
    assert set(manifest.keys()) == set(expected_files)
    for name, entry in manifest.items():
        data = (out_dir / name).read_bytes()
        assert entry["bytes"] == len(data)
        assert entry["sha256"] == hashlib.sha256(data).hexdigest()


def test_audit_extended_dataset_counts_oos_without_phantom_runbook() -> None:
    dataset = eval30.ROOT / 'data/evaluation/independent_30_plus_oos_cases.json'
    payload, audit = eval30.audit_dataset(dataset)

    assert len(payload['test_cases']) == 36
    assert audit['in_scope_cases'] == 30
    assert audit['out_of_scope_cases'] == 6
    assert audit['distinct_runbooks_covered'] == 18
    oos_audits = [row for row in audit['per_case_audit'] if row['expected_out_of_scope']]
    assert len(oos_audits) == 6
    assert all(row['expected_runbook'] is None for row in oos_audits)
    assert all(row['runbook_exists'] is None for row in oos_audits)
    assert not any(w.get('case_id', '').startswith('OOS') for w in audit['warnings'])
    assert sum(audit['difficulty_counts'].values()) == 30


def test_mixed_run_summary_and_sheet_use_separate_denominators() -> None:
    dataset = eval30.ROOT / 'data/evaluation/independent_30_plus_oos_cases.json'
    _, audit = eval30.audit_dataset(dataset)
    records_path = (eval30.ROOT / 'docs/verification/2026-12-15/'
                    'week10-render-36cases-live/raw_responses.jsonl')
    records = [json.loads(line) for line in records_path.read_text().splitlines()]
    summary = eval30.summarize_results(records, audit, mode='remote_live_rag:https://example.test')

    assert summary['dataset']['in_scope_cases'] == 30
    assert summary['dataset']['out_of_scope_cases'] == 6
    assert summary['dataset']['distinct_runbooks_covered'] == 18
    assert summary['dataset']['frozen_date'] is None
    assert summary['dataset']['source_frozen_date'] == '07/12/2026'
    assert summary['in_scope_metrics']['hit_at_1'] == 22
    assert summary['in_scope_metrics']['hit_at_3'] == 27
    assert summary['in_scope_metrics']['hit_at_3_rate'] == 0.9
    assert summary['oos_metrics']['correctly_refused'] == 6
    assert summary['retrieval_metrics_scope'] == 'all_cases_legacy_aggregate'
    assert all(not row['case_id'].startswith('OOS') for row in summary['hit3_misses'])
    assert {row['case_id'] for row in summary['hit3_misses']} == {'EVAL-01', 'EVAL-10', 'EVAL-20'}
    notes = '\n'.join(summary['limitations'])
    assert '30 in-scope cases' in notes and '6 out-of-scope cases' in notes
    assert '19/30' not in notes and 'pre-freeze' not in notes

    sheet = eval30.render_scoring_sheet(records, summary)
    assert 'Bộ 36 ca' in sheet
    assert 'independent_30_plus_oos_cases.json' in sheet
    assert '`27/30` (`90.0%`)' in sheet
    assert 'từ chối đúng `6/6`' in sheet
    assert 'ghi 30 phiên' not in sheet
    assert '## Bảng đối chiếu 36 ca' in sheet
    case_rows = [line for line in sheet.splitlines() if line.startswith(('| `EVAL-', '| `OOS-'))]
    assert len(case_rows) == 36
    assert all(row.count('`[Trống]`') == 5 for row in case_rows)
    assert all('| N/A | N/A |' in row for row in case_rows if row.startswith('| `OOS-'))

    # Expected scope must not be inferred from the system's refusal prediction.
    assert not eval30._is_expected_oos_record({'case_id': 'EVAL-X', 'out_of_scope': True})
    changed = json.loads(json.dumps(records))
    changed[-1]['out_of_scope'] = False
    changed[-1]['policy_state'] = 'KB_GROUNDED'
    changed[-1]['retrieved_sources'] = ['wifi_network.md']
    failed = eval30.summarize_results(changed, audit, mode='remote_live_rag:https://example.test')
    assert failed['oos_metrics']['total_cases'] == 6
    assert failed['oos_metrics']['correctly_refused'] == 5
    assert failed['oos_metrics']['false_accept_count'] == 1
    assert failed['in_scope_metrics'] == summary['in_scope_metrics']


def test_oos_optional_fields_do_not_hide_invalid_in_scope_labels(tmp_path, monkeypatch) -> None:
    payload = json.loads(eval30.DEFAULT_DATASET.read_text())
    payload['test_cases'][0]['expected_runbook'] = None
    path = tmp_path / 'invalid.json'
    path.write_text(json.dumps(payload))
    monkeypatch.setattr(eval30, 'ROOT', tmp_path)
    _, audit = eval30.audit_dataset(path)
    warnings = [w for w in audit['warnings'] if w.get('case_id') == 'EVAL-01']
    assert any(w['type'] == 'missing_fields' for w in warnings)
    assert any(w['type'] == 'missing_runbook' for w in warnings)
    assert audit['out_of_scope_cases'] == 0


def test_published_week10_metadata_and_review_states_are_consistent() -> None:
    verification = eval30.ROOT / 'docs/verification'
    review = verification / '2026-12-14/semantic-review'
    pairs = [json.loads(line) for line in (review / 'case_evidence.jsonl').read_text().splitlines()]
    review_summary = json.loads((review / 'audit_summary.json').read_text())
    assert len(pairs) == 120
    for pair in pairs:
        assert pair['review_assignment']['status'] == pair['review_result']['status']
    completed = sum(p['review_result']['status'] == 'reviewed_confirmed' for p in pairs)
    assert review_summary['new_human_reviews_completed'] == completed
    assert review_summary['historical_passages_recovered'] is False

    live = verification / '2026-12-15/week10-render-36cases-live'
    summary = json.loads((live / 'summary.json').read_text())
    audit = json.loads((live / 'dataset_audit.json').read_text())
    assert summary['dataset']['out_of_scope_cases'] == audit['out_of_scope_cases'] == 6
    assert summary['dataset']['in_scope_cases'] == audit['in_scope_cases'] == 30
    assert summary['dataset']['distinct_runbooks_covered'] == audit['distinct_runbooks_covered'] == 18
    assert summary['in_scope_metrics']['hit_at_3_rate'] == 0.9
    assert summary['oos_metrics']['correctly_refused'] == 6
    assert summary['metadata_correction']['request_records_sha256'] == hashlib.sha256(
        (live / 'raw_responses.jsonl').read_bytes().replace(b'\r\n', b'\n')
    ).hexdigest()

    for folder in [review, live, verification / '2026-12-15/week10-eval-full-http-v3']:
        manifest = json.loads((folder / 'MANIFEST_SHA256.json').read_text())
        for name, entry in manifest.items():
            content = (folder / name).read_bytes().replace(b'\r\n', b'\n')
            assert len(content) == entry['bytes']
            assert hashlib.sha256(content).hexdigest() == entry['sha256']
        if folder != review:
            assert (
                (folder / 'summary.json').read_bytes().replace(b'\r\n', b'\n')
                == (folder / 'results.json').read_bytes().replace(b'\r\n', b'\n')
            )


def test_followup_review_and_deployment_metadata():
    base = eval30.ROOT / "docs/verification/2026-12-16/week10-render-followup"
    run = base / "independent-36-post-kb-sync"
    ctx = json.loads((run / "summary.json").read_text())["followup_context"]
    assert (run / "summary.json").read_bytes() == (run / "results.json").read_bytes()
    assert ctx["human_scoring_status"] == "reviewed_confirmed"
    review = ctx["human_review"]
    rows = [line.split("|") for line in (run / review["source"]).read_text().splitlines()
            if line.startswith("|") and f'xác nhận {review["date"]}' in line]
    assert len(rows) == len({row[1] for row in rows}) == review["confirmed_cases"] == 36
    for i, metric in enumerate(("faithfulness", "actionability", "safety"), 9):
        scores = [int(row[i]) for row in rows if row[i].strip().isdigit()]
        stats = review["scores"][metric]
        assert (sum(scores), len(scores)) == (stats["total"], stats["valid_cases"])
        assert round(sum(scores) / len(scores), 4) == stats["mean"]
    before = json.loads((base / "deployment-observation.json").read_text())
    after = json.loads((base / "deployment-after-observation.json").read_text())
    assert all(before[key] == after[key] for key in ("service_id", "deploy_id", "live_sha"))
    for directory in (base, run):
        for name, entry in json.loads((directory / "MANIFEST_SHA256.json").read_text()).items():
            content = (directory / name).read_bytes()
            if name.endswith((".json", ".md", ".jsonl", ".py")):
                content = content.replace(b"\r\n", b"\n")
            assert len(content) == entry["bytes"]
            assert hashlib.sha256(content).hexdigest() == entry["sha256"]
