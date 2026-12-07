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
    assert audit["total_kb_runbooks"] == 30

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
    assert "18/30 KB runbooks" in limitations_text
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
