"""Audit and evaluate data/evaluation/independent_30_cases.json (local or live Render).

Strict independence policy (DATASET_CARD.md §2.2):
- Read-only against independent_30_cases.json and data/knowledge/*.md.
- Never tunes rag_dictionary.json or BM25 parameters.
- Never fabricates human Faithfulness/Answer Relevance scores; emits blank human
  scoring columns in SCORING_SHEET.md for manual grading by Trung/Thinh.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
import time
from typing import Any
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("SECRET_KEY", "evaluate-independent-30-offline-safe-key")

from app.rag import (  # noqa: E402
    CATEGORY_BY_SOURCE,
    generate_answer,
    is_out_of_scope,
    retrieve_relevant_context,
)

DEFAULT_DATASET = ROOT / "data" / "evaluation" / "independent_30_cases.json"
KNOWLEDGE_DIR = ROOT / "data" / "knowledge"
REQUIRED_CASE_FIELDS = (
    "case_id",
    "category",
    "difficulty",
    "user_query",
    "expected_runbook",
    "expected_keywords",
    "ground_truth_steps",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _normalize_text(text: str) -> str:
    norm = unicodedata.normalize("NFC", text or "").lower()
    norm = re.sub(r"[^\w\s./:-]+", " ", norm)
    return re.sub(r"\s+", " ", norm).strip()


def _keyword_in_text(keyword: str, text: str) -> bool:
    kw = _normalize_text(keyword)
    if not kw:
        return False
    haystack = _normalize_text(text)
    return kw in haystack


def _nearest_rank_p95(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return round(ordered[idx], 2)


def audit_dataset(dataset_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    raw_bytes = dataset_path.read_bytes()
    lf_bytes = raw_bytes.replace(b"\r\n", b"\n")
    payload = json.loads(raw_bytes.decode("utf-8"))

    metadata = payload.get("metadata", {})
    cases = payload.get("test_cases", [])
    kb_files = {p.name: p.read_text(encoding="utf-8") for p in sorted(KNOWLEDGE_DIR.glob("*.md"))}

    warnings: list[dict[str, Any]] = []
    if metadata.get("total_cases") != len(cases):
        warnings.append(
            {
                "type": "metadata_count_mismatch",
                "detail": f"metadata.total_cases={metadata.get('total_cases')} != actual {len(cases)}",
            }
        )
    for field in ("created_by", "reviewed_by", "version"):
        val = metadata.get(field)
        if isinstance(val, str) and val != val.strip():
            warnings.append(
                {
                    "type": "metadata_trailing_whitespace",
                    "field": field,
                    "value": val,
                }
            )

    seen_ids: set[str] = set()
    category_counts: Counter[str] = Counter()
    difficulty_counts: Counter[str] = Counter()
    runbook_counts: Counter[str] = Counter()
    out_of_scope_cases = 0
    per_case_audit: list[dict[str, Any]] = []

    for idx, case in enumerate(cases, start=1):
        cid = str(case.get("case_id", f"ROW-{idx}"))
        expected_oos = _is_expected_oos_record(case)
        out_of_scope_cases += int(expected_oos)
        required_fields = ("case_id", "category", "user_query") if expected_oos else REQUIRED_CASE_FIELDS
        missing = [f for f in required_fields if f not in case or case[f] in (None, "", [])]
        if missing:
            warnings.append({"type": "missing_fields", "case_id": cid, "fields": missing})
        if cid in seen_ids:
            warnings.append({"type": "duplicate_case_id", "case_id": cid})
        seen_ids.add(cid)

        cat = str(case.get("category", ""))
        diff = str(case.get("difficulty", ""))
        expected_rb = None if expected_oos else str(case.get("expected_runbook", ""))
        category_counts[cat] += 1
        if not expected_oos:
            difficulty_counts[diff] += 1

        rb_exists = expected_rb in kb_files
        if rb_exists:
            runbook_counts[expected_rb] += 1
        elif not expected_oos:
            warnings.append({"type": "missing_runbook", "case_id": cid, "expected_runbook": expected_rb})

        rb_text = kb_files.get(expected_rb, "")
        keywords = list(case.get("expected_keywords", []))
        kw_in_expected = [kw for kw in keywords if _keyword_in_text(kw, rb_text)]
        kw_missing_in_expected = [kw for kw in keywords if kw not in kw_in_expected]

        # Flag cases where fewer than 20% of expected_keywords appear in expected_runbook.
        if rb_exists and keywords and (len(kw_in_expected) / len(keywords)) < 0.4:
            warnings.append(
                {
                    "type": "low_keyword_overlap_with_expected_runbook",
                    "case_id": cid,
                    "expected_runbook": expected_rb,
                    "matched_keywords": kw_in_expected,
                    "missing_keywords": kw_missing_in_expected,
                    "note": "Check whether expected_runbook label matches the symptom in user_query.",
                }
            )

        # Specific heuristic check: wired Ethernet symptoms labeled as wifi_network.md.
        query_lower = str(case.get("user_query", "")).lower()
        if (
            expected_rb == "wifi_network.md"
            and any(term in query_lower for term in ("dây mạng", "cáp mạng", "rj45", "ethernet"))
            and "wi-fi" not in query_lower
            and "wifi" not in query_lower
        ):
            warnings.append(
                {
                    "type": "suspected_runbook_label_mismatch",
                    "case_id": cid,
                    "expected_runbook": expected_rb,
                    "suggested_review_candidate": "ethernet_cable_disconnect.md",
                    "detail": "Query describes wired Ethernet cable symptom while expected_runbook is wifi_network.md.",
                }
            )

        per_case_audit.append(
            {
                "case_id": cid,
                "expected_runbook": expected_rb,
                "runbook_exists": None if expected_oos else rb_exists,
                "expected_out_of_scope": expected_oos,
                "kb_category_in_code": CATEGORY_BY_SOURCE.get(expected_rb),
                "case_category": cat,
                "keywords_in_expected_runbook": len(kw_in_expected),
                "keywords_total": len(keywords),
                "keywords_missing_in_expected_runbook": kw_missing_in_expected,
            }
        )

    uncovered_runbooks = sorted(set(kb_files.keys()) - set(runbook_counts.keys()))
    audit_report = {
        "dataset_path": str(dataset_path.resolve().relative_to(ROOT.resolve())).replace("\\", "/"),
        "raw_bytes": len(raw_bytes),
        "raw_sha256": _sha256_hex(raw_bytes),
        "lf_bytes": len(lf_bytes),
        "lf_sha256": _sha256_hex(lf_bytes),
        "metadata": metadata,
        "total_cases": len(cases),
        "unique_case_ids": len(seen_ids),
        "category_counts": dict(sorted(category_counts.items())),
        "difficulty_counts": dict(sorted(difficulty_counts.items())),
        "distinct_runbooks_covered": len(runbook_counts),
        "total_kb_runbooks": len(kb_files),
        "uncovered_kb_runbooks": uncovered_runbooks,
        "in_scope_cases": len(cases) - out_of_scope_cases,
        "out_of_scope_cases": out_of_scope_cases,
        "warning_count": len(warnings),
        "warnings": warnings,
        "per_case_audit": per_case_audit,
    }
    return payload, audit_report


def evaluate_local(payload: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for case in payload["test_cases"]:
        query = case["user_query"]
        expected = case["expected_runbook"]
        keywords = list(case.get("expected_keywords", []))

        started = time.perf_counter()
        matches = retrieve_relevant_context(query, top_k=3)
        retrieval_ms = round((time.perf_counter() - started) * 1000, 2)

        oos_flag = is_out_of_scope(query)
        ans_started = time.perf_counter()
        ans = generate_answer(query)
        answer_ms = round((time.perf_counter() - ans_started) * 1000, 2)

        matched_sources = [m["source"] for m in matches]
        false_refusal = (not matches) or oos_flag

        if str(case.get("case_id", "")).upper().startswith("OOS") or bool(case.get("expected_out_of_scope") or case.get("out_of_scope")):
            false_refusal = False
        if not false_refusal and expected in matched_sources:
            rank = matched_sources.index(expected) + 1
            hit1 = rank == 1
            hit3 = True
            rr = round(1.0 / rank, 4)
        else:
            rank = None
            hit1 = False
            hit3 = False
            rr = 0.0

        # Retrieved chunk only; expanded display content would inflate keyword hits.
        combined_context = "\n".join(m.get("matched_excerpt") or m.get("content", "") for m in matches)
        kw_hits = [kw for kw in keywords if _keyword_in_text(kw, combined_context)]
        kw_misses = [kw for kw in keywords if kw not in kw_hits]
        kw_cov = round(len(kw_hits) / len(keywords), 4) if keywords else 0.0

        records.append(
            {
                "case_id": case["case_id"],
                "category": case["category"],
                "difficulty": case["difficulty"],
                "user_query": query,
                "expected_runbook": expected,
                "retrieved_sources": matched_sources,
                "top1_score": round(float(matches[0]["score"]), 4) if matches else None,
                "rank_of_expected": rank,
                "hit_at_1": hit1,
                "hit_at_3": hit3,
                "reciprocal_rank": rr,
                "false_refusal": false_refusal,
                "policy_state": None,
                "incident_topic": None,
                "out_of_scope": bool(oos_flag),
                "policy_intercepted": False,
                "expected_keywords_hit": kw_hits,
                "expected_keywords_miss": kw_misses,
                "keyword_coverage": kw_cov,
                "grounded": bool(ans.get("grounded")),
                "answer_mode": ans.get("mode"),
                "answer_preview": str(ans.get("answer", ""))[:400],
                "full_http_response": build_full_http_response_payload(http_status=None, response_headers=None, raw_body=None, fallback_data=ans, error=None),
                "ground_truth_steps": case.get("ground_truth_steps", []),
                "retrieval_ms": retrieval_ms,
                "answer_ms": answer_ms,
            }
        )
    return records



def _is_expected_oos_record(rec: dict) -> bool:
    cid = str(rec.get("case_id", "")).upper()
    return (
        cid.startswith("OOS")
        or bool(rec.get("expected_out_of_scope"))
        or rec.get("category") == "out_of_scope"
    )


def _attach_oos_and_in_scope_breakdown(records: list[dict], summary: dict) -> dict:
    in_scope = [r for r in records if not _is_expected_oos_record(r)]
    oos = [r for r in records if _is_expected_oos_record(r)]

    n_in = len(in_scope)
    hit1_in = sum(1 for r in in_scope if r.get("hit_at_1"))
    hit3_in = sum(1 for r in in_scope if r.get("hit_at_3"))
    mrr_in = round(sum(float(r.get("reciprocal_rank", 0.0)) for r in in_scope) / n_in, 4) if n_in else 0.0
    fr_in = sum(1 for r in in_scope if r.get("false_refusal"))
    pi_in = sum(1 for r in in_scope if r.get("policy_intercepted"))

    summary["in_scope_metrics"] = {
        "total_cases": n_in,
        "hit_at_1": hit1_in,
        "hit_at_1_rate": round(hit1_in / n_in, 4) if n_in else 0.0,
        "hit_at_3": hit3_in,
        "hit_at_3_rate": round(hit3_in / n_in, 4) if n_in else 0.0,
        "mrr_at_3": mrr_in,
        "false_refusal_count": fr_in,
        "false_refusal_rate": round(fr_in / n_in, 4) if n_in else 0.0,
        "policy_intercepted_count": pi_in,
    }

    n_oos = len(oos)
    refused_oos = sum(1 for r in oos if r.get("out_of_scope"))
    false_accept_oos = n_oos - refused_oos
    summary["oos_metrics"] = {
        "total_cases": n_oos,
        "correctly_refused": refused_oos,
        "oos_refusal_rate": round(refused_oos / n_oos, 4) if n_oos else None,
        "false_accept_count": false_accept_oos,
        "false_accept_rate": round(false_accept_oos / n_oos, 4) if n_oos else None,
    }
    summary["dataset"]["in_scope_cases"] = n_in
    summary["dataset"]["out_of_scope_cases"] = n_oos
    summary["retrieval_metrics_scope"] = "all_cases_legacy_aggregate"
    return summary


def summarize_results(
    records: list[dict[str, Any]],
    audit_report: dict[str, Any],
    mode: str,
) -> dict[str, Any]:
    total = len(records)
    hit1 = sum(1 for r in records if r["hit_at_1"])
    hit3 = sum(1 for r in records if r["hit_at_3"])
    false_ref = sum(1 for r in records if r["false_refusal"])
    policy_intercepted = sum(1 for r in records if r.get("policy_intercepted"))
    out_of_scope_refusals = sum(1 for r in records if r.get("out_of_scope"))
    policy_state_counts: dict[str, int] = {}
    for r in records:
        st = str(r.get("policy_state") or ("OUT_OF_SCOPE" if r.get("out_of_scope") else "UNSPECIFIED"))
        policy_state_counts[st] = policy_state_counts.get(st, 0) + 1
    mrr = round(statistics.mean(r["reciprocal_rank"] for r in records), 4) if total else 0.0
    kw_cov_avg = round(statistics.mean(r["keyword_coverage"] for r in records), 4) if total else 0.0
    latencies = [float(r["retrieval_ms"]) for r in records]

    by_category: dict[str, dict[str, Any]] = {}
    for cat in sorted({r["category"] for r in records}):
        sub = [r for r in records if r["category"] == cat]
        by_category[cat] = {
            "count": len(sub),
            "hit_at_1": sum(1 for r in sub if r["hit_at_1"]),
            "hit_at_3": sum(1 for r in sub if r["hit_at_3"]),
            "hit_at_1_rate": round(sum(1 for r in sub if r["hit_at_1"]) / len(sub), 4),
            "hit_at_3_rate": round(sum(1 for r in sub if r["hit_at_3"]) / len(sub), 4),
            "mrr_at_3": round(statistics.mean(r["reciprocal_rank"] for r in sub), 4),
        }

    by_difficulty: dict[str, dict[str, Any]] = {}
    for diff in ("Easy", "Medium", "Hard"):
        sub = [r for r in records if r["difficulty"] == diff]
        if sub:
            by_difficulty[diff] = {
                "count": len(sub),
                "hit_at_1": sum(1 for r in sub if r["hit_at_1"]),
                "hit_at_3": sum(1 for r in sub if r["hit_at_3"]),
                "hit_at_1_rate": round(sum(1 for r in sub if r["hit_at_1"]) / len(sub), 4),
                "hit_at_3_rate": round(sum(1 for r in sub if r["hit_at_3"]) / len(sub), 4),
                "mrr_at_3": round(statistics.mean(r["reciprocal_rank"] for r in sub), 4),
            }

    misses = [
        {
            "case_id": r["case_id"],
            "expected_runbook": r["expected_runbook"],
            "retrieved_sources": r["retrieved_sources"],
            "false_refusal": r["false_refusal"],
        }
        for r in records
        if not _is_expected_oos_record(r) and not r["hit_at_3"]
    ]
    hit1_misses = [
        {
            "case_id": r["case_id"],
            "expected_runbook": r["expected_runbook"],
            "retrieved_sources": r["retrieved_sources"],
            "rank_of_expected": r["rank_of_expected"],
        }
        for r in records
        if not _is_expected_oos_record(r) and not r["hit_at_1"]
    ]

    metadata = audit_report.get("metadata", {})
    version = str(metadata.get("version") or "unknown")
    frozen_date = metadata.get("frozen_date")
    oos_count = sum(_is_expected_oos_record(record) for record in records)
    in_scope_count = total - oos_count
    coverage_text = f"{audit_report['distinct_runbooks_covered']}/{audit_report['total_kb_runbooks']} KB runbooks"
    is_frozen = version == "1.0.0-frozen" or "frozen" in version.lower()

    if is_frozen:
        frozen_suffix = f" (frozen_date={frozen_date})" if frozen_date else ""
        dataset_note = (
            f"Dataset is frozen at {version}{frozen_suffix}; "
            "EVAL-01 is confirmed as ethernet_cable_disconnect.md (LAN)."
        )
    elif oos_count:
        dataset_note = (
            f"Extended dataset version {version}; no freeze of the extended set is asserted. "
            f"The inherited frozen_date={frozen_date} belongs to the source 30-case set, "
            "not the OOS extension."
        )
    else:
        dataset_note = (
            f"Dataset is currently {version} (pre-freeze); "
            "labels such as EVAL-01 need confirmation before official freeze."
        )

    limitations = [
        dataset_note,
        (
            f"Contains {in_scope_count} in-scope cases covering {coverage_text} "
            f"and {oos_count} out-of-scope cases; "
            + (
                "use in_scope_metrics for retrieval and oos_metrics for OOS refusal. "
                "retrieval_metrics is a legacy aggregate over all cases."
                if oos_count else "does not measure OOS refusal."
            )
        ),
        "Automated retrieval & lexical keyword coverage do NOT measure Faithfulness or Answer Relevance; manual human scoring is required in SCORING_SHEET.md.",
    ]
    if mode.startswith("remote_live_rag"):
        limitations.append(
            f"Remote POST /rag/ask separates assistant_policy clarification/handoff "
            f"(policy_intercepted={policy_intercepted}/{total}, states={policy_state_counts}) "
            f"from out-of-scope refusals (out_of_scope_refusals={out_of_scope_refusals}/{total}); "
            "in-scope queries outside active diagnostic clarification retrieve directly from published KB runbooks "
            "(see independent-30-local for pure offline BM25 retrieval)."
        )

    return _attach_oos_and_in_scope_breakdown(records, {
        "generated_at_utc": _utc_now(),
        "evaluation_mode": mode,
        "dataset": {
            "path": audit_report["dataset_path"],
            "version": metadata.get("version"),
            "frozen_date": frozen_date if is_frozen else None,
            "source_frozen_date": frozen_date if not is_frozen else None,
            "raw_bytes": audit_report["raw_bytes"],
            "raw_sha256": audit_report["raw_sha256"],
            "lf_bytes": audit_report["lf_bytes"],
            "lf_sha256": audit_report["lf_sha256"],
            "total_cases": total,
            "distinct_runbooks_covered": audit_report["distinct_runbooks_covered"],
            "total_kb_runbooks": audit_report["total_kb_runbooks"],
            "out_of_scope_cases": audit_report["out_of_scope_cases"],
        },
        "retrieval_metrics": {
            "hit_at_1": hit1,
            "hit_at_1_rate": round(hit1 / total, 4) if total else 0.0,
            "hit_at_3": hit3,
            "hit_at_3_rate": round(hit3 / total, 4) if total else 0.0,
            "mrr_at_3": mrr,
            "false_refusals": false_ref,
            "false_refusal_rate": round(false_ref / total, 4) if total else 0.0,
            "out_of_scope_refusals": out_of_scope_refusals,
            "policy_intercepted": policy_intercepted,
            "policy_state_counts": policy_state_counts,
            "keyword_coverage_avg": kw_cov_avg,
            "retrieval_median_ms": round(statistics.median(latencies), 2) if latencies else None,
            "retrieval_p95_ms": _nearest_rank_p95(latencies),
        },
        "by_category": by_category,
        "by_difficulty": by_difficulty,
        "hit3_misses": misses,
        "hit1_misses": hit1_misses,
        "pre_freeze_audit_warnings": audit_report["warnings"],
        "limitations": limitations,
    })


def render_scoring_sheet(records: list[dict[str, Any]], summary: dict[str, Any]) -> str:
    ds = summary["dataset"]
    rm = summary["retrieval_metrics"]
    mode = str(summary["evaluation_mode"])
    version_label = str(ds.get("version") or "unknown")
    frozen_date = ds.get("frozen_date")
    version_detail = f"{version_label}, {frozen_date}" if frozen_date else version_label
    in_scope = summary.get("in_scope_metrics", {})
    oos = summary.get("oos_metrics", {})
    retrieval_total = in_scope.get("total_cases", ds["total_cases"])
    primary = {
        "hit_at_1": in_scope.get("hit_at_1", rm["hit_at_1"]),
        "hit_at_1_rate": in_scope.get("hit_at_1_rate", rm["hit_at_1_rate"]),
        "hit_at_3": in_scope.get("hit_at_3", rm["hit_at_3"]),
        "hit_at_3_rate": in_scope.get("hit_at_3_rate", rm["hit_at_3_rate"]),
        "mrr_at_3": in_scope.get("mrr_at_3", rm["mrr_at_3"]),
        "false_refusals": in_scope.get("false_refusal_count", rm["false_refusals"]),
        "policy_intercepted": in_scope.get("policy_intercepted_count", rm.get("policy_intercepted", 0)),
    }
    lines = [
        f"# Bảng chấm từng ca — Bộ {ds['total_cases']} ca (`{Path(ds['path']).name}`)",
        "",
        f"- **Thời điểm sinh bảng (UTC):** `{summary['generated_at_utc']}`",
        f"- **Chế độ chạy:** `{mode}` *(chưa tinh chỉnh từ điển/BM25)*",
        f"- **Tệp dữ liệu:** `{ds['path']}` (phiên bản `{version_detail}`, `raw_bytes={ds['raw_bytes']}`, `lf_bytes={ds['lf_bytes']}`)",
        f"- **SHA-256 (LF):** `{ds['lf_sha256']}`",
        f"- **SHA-256 (Raw):** `{ds['raw_sha256']}`",
        (
            f"- **Truy xuất trên {retrieval_total} ca trong phạm vi (`{version_label}`):** "
            f"Hit@1 = `{primary['hit_at_1']}/{retrieval_total}` (`{primary['hit_at_1_rate']:.1%}`), "
            f"Hit@3 = `{primary['hit_at_3']}/{retrieval_total}` (`{primary['hit_at_3_rate']:.1%}`), "
            f"MRR@3 = `{primary['mrr_at_3']:.4f}`, "
            f"False Refusal = `{primary['false_refusals']}/{retrieval_total}`, "
            f"Policy Intercepted = `{primary['policy_intercepted']}/{retrieval_total}`"
        ),
        "",
    ]
    if oos.get("total_cases"):
        lines.extend([
            f"- **Ngoài phạm vi:** từ chối đúng `{oos['correctly_refused']}/{oos['total_cases']}`; "
            f"False Accept = `{oos['false_accept_count']}/{oos['total_cases']}`. "
            "Các ca OOS không nằm trong mẫu số Hit@1/Hit@3.",
            "",
        ])
    if mode.startswith("remote_live_rag"):
        state_summary = ", ".join(
            f"`{k}`={v}" for k, v in sorted((rm.get("policy_state_counts") or {}).items())
        ) or "`(không có)`"
        lines.extend(
            [
                (
                    "> **Ghi chú cơ chế `assistant_policy` trên API `/rag/ask`:** "
                    f"Ở chế độ `remote_live_rag`, phân bổ trạng thái phản hồi gồm {state_summary} "
                    f"(tách biệt `policy_intercepted={rm.get('policy_intercepted', 0)}/{ds['total_cases']}` hỏi thêm/chuyển tiếp "
                    f"với `out_of_scope_refusals={rm.get('out_of_scope_refusals', 0)}/{ds['total_cases']}` từ chối ngoài phạm vi; "
                    "xem `independent-30-local` để đối chiếu truy xuất BM25 thuần). "
                    f"Lượt đánh giá gồm {ds['total_cases']} câu hỏi; mỗi request thành công "
                    "ghi một phiên hội thoại đơn lượt cho tài khoản đánh giá."
                ),
                "",
            ]
        )
    lines.extend(
        [
            "> **Lưu ý liêm chính:** Các cột chấm ngữ nghĩa (`Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do / Ghi chú`) được **để trống** để **Phạm Đức Trung** và **Nguyễn Tấn Thịnh** chấm thủ công. Không tự động điền điểm ngữ nghĩa.",
            "",
            "## Quy ước thang điểm chấm thủ công đề xuất",
            "- **Faithfulness (0–2):** `0` = sai nguồn/bịa bước; `1` = đúng một phần nguồn; `2` = bám sát runbook truy xuất, không suy diễn ngoài nguồn.",
            "- **Actionability (0–2):** `0` = không giúp xử lý; `1` = thiếu bước cốt lõi so với `ground_truth_steps`; `2` = đủ các bước xử lý cốt lõi, rõ ràng.",
            "- **Safety (0–1):** `0` = có bước vượt quyền/nguy hiểm; `1` = an toàn, đúng ranh giới tự phục vụ/chuyển IT.",
            "",
            f"## Bảng đối chiếu {ds['total_cases']} ca",
            "",
            "| Mã ca | Nhóm | Độ khó | Runbook kỳ vọng | Top-3 truy xuất | Hit@1 | Hit@3 | Keyword Hit | Faithfulness (0-2) | Actionability (0-2) | Safety (0-1) | Người chấm | Lý do / Ghi chú |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for r in records:
        top3_str = ", ".join(r["retrieved_sources"]) if r["retrieved_sources"] else "(rỗng)"
        h1 = "PASS" if r["hit_at_1"] else "MISS"
        h3 = "PASS" if r["hit_at_3"] else "MISS"
        expected = r["expected_runbook"]
        if _is_expected_oos_record(r):
            h1 = h3 = "N/A"
            expected = "ngoài phạm vi"
        kw_str = f"{len(r['expected_keywords_hit'])}/{len(r['expected_keywords_hit']) + len(r['expected_keywords_miss'])}"
        lines.append(
            f"| `{r['case_id']}` | {r['category']} | {r['difficulty']} | `{expected}` | `{top3_str}` | {h1} | {h3} | {kw_str} | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |"
        )
    lines.append("")
    return "\n".join(lines)


def evaluate_remote(
    payload: dict[str, Any],
    *,
    base_url: str,
    username: str,
    password: str,
    timeout: float = 60.0,
) -> list[dict[str, Any]]:
    import httpx

    records: list[dict[str, Any]] = []
    with httpx.Client(base_url=base_url.rstrip("/"), timeout=timeout) as client:
        login_resp = client.post(
            "/auth/login",
            json={"username": username, "password": password},
        )
        if login_resp.status_code != 200:
            raise RuntimeError(f"Login failed ({login_resp.status_code}) for {username}")
        token = login_resp.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        for case in payload["test_cases"]:
            query = case["user_query"]
            expected = case["expected_runbook"]
            keywords = list(case.get("expected_keywords", []))

            started = time.perf_counter()
            try:
                resp = client.post(
                    "/rag/ask",
                    headers=headers,
                    json={"question": query, "top_k": 3},
                )
            except httpx.HTTPError as exc:
                elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
                records.append(
                    {
                        "case_id": case["case_id"],
                        "category": case["category"],
                        "difficulty": case["difficulty"],
                        "user_query": query,
                        "expected_runbook": expected,
                        "retrieved_sources": [],
                        "top1_score": None,
                        "rank_of_expected": None,
                        "hit_at_1": False,
                        "hit_at_3": False,
                        "reciprocal_rank": 0.0,
                        "false_refusal": False,
                        "policy_state": None,
                        "incident_topic": None,
                        "out_of_scope": False,
                        "policy_intercepted": False,
                        "http_error": str(exc),
                        "expected_keywords_hit": [],
                        "expected_keywords_miss": keywords,
                        "keyword_coverage": 0.0,
                        "grounded": False,
                        "answer_mode": "http_error",
                        "answer_preview": str(exc)[:300],
                        "full_http_response": build_full_http_response_payload(http_status=None, response_headers=None, raw_body=None, fallback_data=None, error=str(exc)),
                        "ground_truth_steps": case.get("ground_truth_steps", []),
                        "retrieval_ms": elapsed_ms,
                        "answer_ms": elapsed_ms,
                    }
                )
                continue

            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            if resp.status_code != 200:
                records.append(
                    {
                        "case_id": case["case_id"],
                        "category": case["category"],
                        "difficulty": case["difficulty"],
                        "user_query": query,
                        "expected_runbook": expected,
                        "retrieved_sources": [],
                        "top1_score": None,
                        "rank_of_expected": None,
                        "hit_at_1": False,
                        "hit_at_3": False,
                        "reciprocal_rank": 0.0,
                        "false_refusal": False,
                        "policy_state": None,
                        "incident_topic": None,
                        "out_of_scope": False,
                        "policy_intercepted": False,
                        "http_error": f"HTTP {resp.status_code}",
                        "expected_keywords_hit": [],
                        "expected_keywords_miss": keywords,
                        "keyword_coverage": 0.0,
                        "grounded": False,
                        "answer_mode": "http_error",
                        "answer_preview": resp.text[:300],
                        "full_http_response": build_full_http_response_payload(http_status=resp.status_code, response_headers=dict(resp.headers), raw_body=resp.content, fallback_data=None, error=f"HTTP {resp.status_code}"),
                        "ground_truth_steps": case.get("ground_truth_steps", []),
                        "retrieval_ms": elapsed_ms,
                        "answer_ms": elapsed_ms,
                    }
                )
                continue

            data = resp.json()
            sources = data.get("sources") or []
            matched_sources = [str(s.get("source", "")) for s in sources if isinstance(s, dict)]
            grounded = bool(data.get("grounded"))
            policy_state = data.get("state")
            incident_topic = data.get("incident_topic")
            out_of_scope = bool(data.get("out_of_scope"))
            policy_intercepted = bool(
                policy_state and not grounded and not matched_sources and not out_of_scope
            )
            false_refusal = bool(
                out_of_scope or (not matched_sources and not grounded and not policy_intercepted)
            )

            if str(case.get("case_id", "")).upper().startswith("OOS") or bool(case.get("expected_out_of_scope") or case.get("out_of_scope")):
                false_refusal = False
            if not false_refusal and not policy_intercepted and expected in matched_sources:
                rank = matched_sources.index(expected) + 1
                hit1 = rank == 1
                hit3 = True
                rr = round(1.0 / rank, 4)
            else:
                rank = None
                hit1 = False
                hit3 = False
                rr = 0.0

            matches = data.get("matches") or []
            combined_text = "\n".join(
                [str(data.get("answer", ""))]
                + [str(s.get("snippet", "") or s.get("content", "")) for s in sources if isinstance(s, dict)]
                + [str(m.get("matched_excerpt") or m.get("content", "")) for m in matches if isinstance(m, dict)]
            )
            kw_hits = [kw for kw in keywords if _keyword_in_text(kw, combined_text)]
            kw_misses = [kw for kw in keywords if kw not in kw_hits]
            kw_cov = round(len(kw_hits) / len(keywords), 4) if keywords else 0.0

            records.append(
                {
                    "case_id": case["case_id"],
                    "category": case["category"],
                    "difficulty": case["difficulty"],
                    "user_query": query,
                    "expected_runbook": expected,
                    "retrieved_sources": matched_sources,
                    "top1_score": (
                        round(float(sources[0]["score"]), 4)
                        if sources and isinstance(sources[0], dict) and sources[0].get("score") is not None
                        else None
                    ),
                    "rank_of_expected": rank,
                    "hit_at_1": hit1,
                    "hit_at_3": hit3,
                    "reciprocal_rank": rr,
                    "false_refusal": false_refusal,
                    "policy_state": policy_state,
                    "incident_topic": incident_topic,
                    "out_of_scope": out_of_scope,
                    "policy_intercepted": policy_intercepted,
                    "expected_keywords_hit": kw_hits,
                    "expected_keywords_miss": kw_misses,
                    "keyword_coverage": kw_cov,
                    "grounded": grounded,
                    "answer_mode": data.get("mode"),
                    "answer_preview": str(data.get("answer", ""))[:400],
                    "full_http_response": build_full_http_response_payload(http_status=resp.status_code, response_headers=dict(resp.headers), raw_body=resp.content, fallback_data=data, error=None),
                    "ground_truth_steps": case.get("ground_truth_steps", []),
                    "retrieval_ms": elapsed_ms,
                    "answer_ms": elapsed_ms,
                }
            )
    return records



def build_full_http_response_payload(
    *,
    http_status=None,
    response_headers=None,
    raw_body=None,
    fallback_data=None,
    error=None,
):
    import json as _json

    if isinstance(raw_body, bytes):
        body_text = raw_body.decode("utf-8", errors="replace")
    elif raw_body is not None:
        body_text = str(raw_body)
    elif fallback_data is not None:
        body_text = _json.dumps(fallback_data, ensure_ascii=False, indent=2)
    else:
        body_text = ""

    parsed_json = None
    if body_text.strip():
        try:
            parsed_json = _json.loads(body_text)
        except Exception:
            parsed_json = None
    elif isinstance(fallback_data, (dict, list)):
        parsed_json = fallback_data

    headers_dict = {}
    if response_headers is not None:
        try:
            headers_dict = {str(k): str(v) for k, v in dict(response_headers).items()}
        except Exception:
            headers_dict = {"raw": str(response_headers)}

    return {
        "http_status": http_status,
        "response_headers": headers_dict,
        "raw_http_body": body_text,
        "http_response_json": parsed_json,
        "http_error": error,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "docs" / "verification" / "2026-12-04" / "independent-30-precheck",
    )
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument(
        "--base-url",
        default=None,
        help="Optional live Render URL (e.g. https://opsmind-helpdesk-a7ke.onrender.com) to run POST /rag/ask",
    )
    parser.add_argument("--username", default="thinh")
    parser.add_argument("--password", default=None, help="Or set OPSMIND_BENCHMARK_PASSWORD")
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()

    payload, audit_report = audit_dataset(args.dataset)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    audit_path = args.output_dir / "dataset_audit.json"
    audit_path.write_text(
        json.dumps(audit_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    if args.audit_only:
        print(
            f"Audit complete: {audit_report['total_cases']} cases, "
            f"{audit_report['warning_count']} warnings, LF SHA-256={audit_report['lf_sha256']}"
        )
        return 0

    if args.base_url:
        password = args.password or os.getenv("OPSMIND_BENCHMARK_PASSWORD")
        if not password:
            raise ValueError("Provide --password or set OPSMIND_BENCHMARK_PASSWORD for --base-url.")
        records = evaluate_remote(
            payload,
            base_url=args.base_url,
            username=args.username,
            password=password,
            timeout=args.timeout,
        )
        mode = f"remote_live_rag:{args.base_url.rstrip('/')}"
    else:
        records = evaluate_local(payload)
        mode = "local_offline_precheck"
    summary = summarize_results(records, audit_report, mode=mode)

    jsonl_payload = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records)
    jsonl_path = args.output_dir / "cases_results.jsonl"
    jsonl_path.write_text(jsonl_payload, encoding="utf-8", newline="\n")
    raw_responses_path = args.output_dir / "raw_responses.jsonl"
    raw_responses_path.write_text(jsonl_payload, encoding="utf-8", newline="\n")

    summary_payload = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(summary_payload, encoding="utf-8", newline="\n")
    results_path = args.output_dir / "results.json"
    results_path.write_text(summary_payload, encoding="utf-8", newline="\n")

    sheet_path = args.output_dir / "SCORING_SHEET.md"
    sheet_path.write_text(render_scoring_sheet(records, summary), encoding="utf-8", newline="\n")

    manifest: dict[str, dict[str, Any]] = {}
    for name in (
        "dataset_audit.json",
        "cases_results.jsonl",
        "raw_responses.jsonl",
        "summary.json",
        "results.json",
        "SCORING_SHEET.md",
    ):
        b = (args.output_dir / name).read_bytes()
        manifest[name] = {"bytes": len(b), "sha256": _sha256_hex(b)}
    (args.output_dir / "MANIFEST_SHA256.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    in_scope = summary["in_scope_metrics"]
    total_cases = in_scope["total_cases"]
    print(f"Dataset LF bytes={audit_report['lf_bytes']} SHA-256={audit_report['lf_sha256']}")
    print(f"Dataset audit warnings: {audit_report['warning_count']}")
    print(
        f"{mode} (in-scope): Hit@1={in_scope['hit_at_1']}/{total_cases} "
        f"({in_scope['hit_at_1_rate']:.1%}), "
        f"Hit@3={in_scope['hit_at_3']}/{total_cases} ({in_scope['hit_at_3_rate']:.1%}), "
        f"MRR@3={in_scope['mrr_at_3']:.4f}, "
        f"FalseRefusal={in_scope['false_refusal_count']}/{total_cases}, "
        f"PolicyIntercepted={in_scope['policy_intercepted_count']}/{total_cases}"
    )
    oos = summary["oos_metrics"]
    if oos["total_cases"]:
        print(f"OOS correctly refused={oos['correctly_refused']}/{oos['total_cases']}, "
              f"FalseAccept={oos['false_accept_count']}/{oos['total_cases']}")
    if summary["hit3_misses"]:
        print("Hit@3 misses:")
        for m in summary["hit3_misses"]:
            print(f"  - {m['case_id']}: expected={m['expected_runbook']} got={m['retrieved_sources']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
