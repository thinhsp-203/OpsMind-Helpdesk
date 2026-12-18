"""Run one authenticated follow-up; password and tokens stay in process memory."""

import getpass
import hashlib
import json
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
import httpx

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
from scripts.evaluate_independent_30 import (  # noqa: E402
    audit_dataset,
    evaluate_remote,
    summarize_results,
    render_scoring_sheet,
)

BASE = "https://opsmind-helpdesk-a7ke.onrender.com"
OUT = ROOT / "docs/verification/2026-12-16/week10-render-followup"
RUN = OUT / "independent-36-post-kb-sync"


def now():
    return datetime.now(timezone.utc).isoformat()


def save(name, value):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def main():
    if (RUN / "raw_responses.jsonl").exists():
        raise RuntimeError("Refusing to overwrite an existing run.")
    print("OpsMind: cap nhat DUY NHAT dong tu khoa runbook mang cham, sau do do 36 ca.")
    print("Mat khau khong hien thi va khong duoc ghi vao tep.")
    username = "huy"
    print("Tai khoan da chon: huy. Chi nhap mat khau o dong tiep theo.", flush=True)
    password = getpass.getpass("Nhap mat khau Helpdesk: ")
    with httpx.Client(base_url=BASE, timeout=90) as c:
        login = c.post("/auth/login", json={"username": username, "password": password})
        login.raise_for_status()
        auth = login.json()
        if auth.get("role") != "admin":
            raise RuntimeError("Need admin account for this workflow.")
        c.headers["Authorization"] = "Bearer " + auth["token"]
        before = c.get("/knowledge/slow_network_latency.md")
        before.raise_for_status()
        doc = before.json()
        save(
            "kb-before.json",
            {"captured_at_utc": now(), "http_status": before.status_code, "document": doc},
        )
        content = doc["content"]
        lines = content.splitlines(keepends=True)
        idx = [i for i, line in enumerate(lines) if line.startswith("**Từ khóa:**")]
        if len(idx) != 1:
            raise RuntimeError("Unexpected keyword structure: no changes made.")
        packaged = (ROOT / "data/knowledge/slow_network_latency.md").read_text()
        keywords = next(line for line in packaged.splitlines() if line.startswith("**Từ khóa:**"))
        old = lines[idx[0]]
        lines[idx[0]] = keywords + ("\n" if old.endswith("\n") else "")
        updated = "".join(lines)
        change = {
            "actor_account": username,
            "performed_by": "Codex-assisted operation authorized by Huy",
            "started_at_utc": now(),
            "source_main_sha": "f432f46cf788af8f7bd66f2b3a167353690fdd0a",
            "scope": "Replace keyword line only; all troubleshooting steps, safety boundaries and reviewer metadata unchanged. No new human technical sign-off asserted.",
            "before_sha256": hashlib.sha256(content.encode()).hexdigest(),
            "old_keyword_line": old.strip(),
            "new_keyword_line": keywords,
            "changed": content != updated,
            "before_version": doc.get("current_version", doc.get("version")),
        }
        if content != updated:
            response = c.put(
                "/knowledge/slow_network_latency.md",
                json={
                    "content": updated,
                    "change_summary": "Huy yeu cau Codex dong bo dong tu khoa tu Git f432f46; giu nguyen cac buoc xu ly, khong ghi nhan duyet chuyen mon moi.",
                },
            )
            response.raise_for_status()
            change["update_http_status"] = response.status_code
        ri = c.post("/knowledge/slow_network_latency.md/reindex")
        ri.raise_for_status()
        change["reindex_http_status"] = ri.status_code
        after = c.get("/knowledge/slow_network_latency.md")
        after.raise_for_status()
        after_doc = after.json()
        if after_doc["content"].strip() != updated.strip():
            raise RuntimeError("Post-update verification failed.")
        save(
            "kb-after.json",
            {"captured_at_utc": now(), "http_status": after.status_code, "document": after_doc},
        )
        change["after_sha256"] = hashlib.sha256(after_doc["content"].encode()).hexdigest()
        change["completed_at_utc"] = now()
        change["reviewer_metadata_note"] = (
            "Published-document update retains historical reviewer/approved_at in current implementation; these are not evidence of a new human review."
        )
        save("kb-change-record.json", change)
        versions = c.get("/knowledge/slow_network_latency.md/versions")
        versions.raise_for_status()
        save("kb-versions-after.json", versions.json())
    print(
        "Da luu va doi chieu KB truoc/sau. Bat dau MOT luot 36 ca, khong ghi de luot cu.",
        flush=True,
    )
    payload, audit = audit_dataset(ROOT / "data/evaluation/independent_30_plus_oos_cases.json")
    RUN.mkdir(parents=True, exist_ok=False)
    save(
        "measurement-status.json",
        {
            "status": "running",
            "started_at_utc": now(),
            "cases": 36,
            "account": username,
            "role": "admin",
            "mode": "remote_live_rag",
            "kb_change_record": "kb-change-record.json",
        },
    )
    records = evaluate_remote(
        payload, base_url=BASE, username=username, password=password, timeout=90
    )
    password = None
    summary = summarize_results(records, audit, mode="remote_live_rag:" + BASE)
    summary["followup_context"] = {
        "kb_sync": "Keyword-only sync of previously inspected KB; no retrieval-code or BM25 parameter change.",
        "independence_limit": "The dataset was already inspected during remediation; this is regression evidence, not an unseen holdout.",
        "human_scoring_status": "pending_human_confirmation",
        "measurement_completed_at_utc": now(),
        "deployment_evidence": "../render-deploy-before.png; post-run Dashboard confirmation required",
    }
    for n in ["raw_responses.jsonl", "cases_results.jsonl"]:
        (RUN / n).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
    for n in ["summary.json", "results.json"]:
        (RUN / n).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (RUN / "dataset_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n")
    (RUN / "SCORING_SHEET.md").write_text(render_scoring_sheet(records, summary))
    manifest = {}
    for p in sorted(RUN.iterdir()):
        if p.is_file():
            b = p.read_bytes()
            manifest[p.name] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    (RUN / "MANIFEST_SHA256.json").write_text(json.dumps(manifest, indent=2) + "\n")
    save(
        "measurement-status.json",
        {
            "status": "completed",
            "completed_at_utc": now(),
            "cases": len(records),
            "http_200": sum(r["full_http_response"]["http_status"] == 200 for r in records),
            "in_scope_metrics": summary["in_scope_metrics"],
            "oos_metrics": summary["oos_metrics"],
            "post_run_dashboard_confirmation": "pending",
        },
    )
    print(
        "HOAN TAT:",
        json.dumps(summary["in_scope_metrics"]),
        json.dumps(summary["oos_metrics"]),
        flush=True,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        save(
            "operation-error.json",
            {
                "occurred_at_utc": now(),
                "type": type(e).__name__,
                "message": "Operation interrupted; inspect locally. No password/token/request authorization persisted.",
            },
        )
        print("Dung do loi:", type(e).__name__, "(khong in thong tin dang nhap).", flush=True)
