"""Read-only live Render ticket-read benchmark for OpsMind-Helpdesk (R2 verification)."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import time
from typing import Any

import httpx


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _lf_bytes(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def _git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data, usedforsecurity=False).hexdigest()


def _nearest_rank_p95(ordered: list[float]) -> float | None:
    if not ordered:
        return None
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return round(ordered[index], 2)


def _summarize_latencies(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {
            "min_ms": None,
            "median_ms": None,
            "mean_ms": None,
            "p95_ms": None,
            "max_ms": None,
        }
    ordered = sorted(values)
    return {
        "min_ms": round(ordered[0], 2),
        "median_ms": round(statistics.median(ordered), 2),
        "mean_ms": round(statistics.mean(ordered), 2),
        "p95_ms": _nearest_rank_p95(ordered),
        "max_ms": round(ordered[-1], 2),
    }


def _summarize_payload_bytes(values: list[int]) -> dict[str, int | float | None]:
    if not values:
        return {"min": None, "median": None, "max": None}
    ordered = sorted(values)
    return {
        "min": ordered[0],
        "median": round(statistics.median(ordered), 2),
        "max": ordered[-1],
    }


def _run_git(repo_root: Path, *args: str) -> str | None:
    git_exe = shutil.which("git")
    if not git_exe:
        return None
    proc = subprocess.run(  # noqa: S603 -- resolved git executable, fixed args
        [git_exe, "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def _collect_git_state(repo_root: Path) -> dict[str, Any]:
    head_sha = _run_git(repo_root, "rev-parse", "HEAD")
    origin_main_sha = _run_git(repo_root, "rev-parse", "origin/main")
    branch = _run_git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    head_subject = _run_git(repo_root, "log", "-1", "--format=%s", "HEAD")
    head_date = _run_git(repo_root, "log", "-1", "--format=%cI", "HEAD")
    status_porcelain = _run_git(repo_root, "status", "--porcelain")
    return {
        "branch": branch,
        "head_sha": head_sha,
        "head_short": head_sha[:7] if head_sha else None,
        "head_subject": head_subject,
        "head_committed_at": head_date,
        "origin_main_sha": origin_main_sha,
        "matches_origin_main": bool(head_sha and origin_main_sha and head_sha == origin_main_sha),
        "working_tree_status_lines": (
            [line for line in status_porcelain.splitlines() if line.strip()]
            if status_porcelain is not None
            else None
        ),
    }


def _local_static_hashes(repo_root: Path, relative_path: str) -> dict[str, Any]:
    target = repo_root / relative_path
    raw = target.read_bytes()
    lf = _lf_bytes(raw)
    return {
        "path": relative_path,
        "raw_bytes": len(raw),
        "raw_sha256": _sha256_hex(raw),
        "lf_bytes": len(lf),
        "lf_sha256": _sha256_hex(lf),
        "git_blob_lf": _git_blob_sha1(lf),
    }


def _timed_request(
    client: httpx.Client,
    phase: str,
    method: str,
    path: str,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], httpx.Response | None]:
    started = time.perf_counter()
    timestamp = _utc_now()
    response: httpx.Response | None = None
    error: str | None = None
    status_code: int | None = None
    payload_bytes = 0
    try:
        response = client.request(method, path, headers=headers, json=json_body)
        status_code = response.status_code
        payload_bytes = len(response.content)
        if status_code >= 400:
            error = f"HTTP {status_code}"
    except httpx.RequestError as exc:
        error = f"{type(exc).__name__}: {exc}"
    latency_ms = round((time.perf_counter() - started) * 1000, 2)
    record = {
        "timestamp_utc": timestamp,
        "phase": phase,
        "method": method,
        "path": path,
        "status_code": status_code,
        "latency_ms": latency_ms,
        "payload_bytes": payload_bytes,
        "error": error,
    }
    return record, response


def _sanitize_headers(headers: httpx.Headers) -> dict[str, str]:
    keep = (
        "date",
        "content-type",
        "content-encoding",
        "etag",
        "last-modified",
        "server",
        "x-render-origin-server",
        "cf-cache-status",
        "vary",
    )
    return {key: headers[key] for key in keep if key in headers}


def _sanitized_command(argv: list[str]) -> str:
    parts: list[str] = []
    redact_next = False
    for index, token in enumerate(argv):
        if redact_next:
            parts.append("***")
            redact_next = False
            continue
        if token in {"--password", "-p"}:
            parts.append(token)
            redact_next = True
            continue
        if token.startswith("--password="):
            parts.append("--password=***")
            continue
        if index == 0:
            p = Path(token)
            try:
                rel = p.resolve().relative_to(Path(__file__).resolve().parents[1])
                parts.append(rel.as_posix())
            except ValueError:
                parts.append(p.name)
            continue
        parts.append(token)
    return " ".join(parts)


def compute_stats_from_records(
    records: list[dict[str, Any]],
    *,
    phase: str,
    paths: list[str],
    config_median_ms: float | None = None,
) -> dict[str, dict[str, Any]]:
    stats_by_path: dict[str, dict[str, Any]] = {}
    for path in paths:
        rows = [row for row in records if row["phase"] == phase and row["path"] == path]
        statuses: Counter[str] = Counter()
        ok_latencies: list[float] = []
        all_latencies: list[float] = []
        payload_sizes: list[int] = []
        for row in rows:
            code = row["status_code"]
            status_key = str(code) if code is not None else "transport_error"
            statuses[status_key] += 1
            all_latencies.append(float(row["latency_ms"]))
            payload_sizes.append(int(row["payload_bytes"]))
            if code is not None and 200 <= code < 300:
                ok_latencies.append(float(row["latency_ms"]))
        latency_summary = _summarize_latencies(ok_latencies if ok_latencies else all_latencies)
        median_ms = latency_summary["median_ms"]
        excess_ms: float | None = None
        if median_ms is not None and config_median_ms is not None:
            excess_ms = round(median_ms - config_median_ms, 2)
        stats_by_path[path] = {
            "count": len(rows),
            "ok_count": len(ok_latencies),
            "error_count": len(rows) - len(ok_latencies),
            "status_breakdown": dict(sorted(statuses.items())),
            **latency_summary,
            "payload_bytes": _summarize_payload_bytes(payload_sizes),
            "server_db_excess_ms": excess_ms,
        }
    return stats_by_path


def run_benchmark(args: argparse.Namespace) -> int:
    repo_root = Path(__file__).resolve().parents[1]
    password = args.password or os.getenv("OPSMIND_BENCHMARK_PASSWORD")
    if not password:
        raise ValueError("Provide --password or set OPSMIND_BENCHMARK_PASSWORD.")

    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    limits = httpx.Limits(
        max_connections=max(args.concurrency, 4),
        max_keepalive_connections=max(args.concurrency, 4),
    )
    base_url = args.base_url.rstrip("/")

    with httpx.Client(base_url=base_url, timeout=args.timeout, limits=limits) as client:
        # 1. Cold-start / initial root probe (kept strictly separate from warm measurements).
        root_rec, root_resp = _timed_request(client, "cold_start_probe", "GET", "/")
        records.append(root_rec)
        if root_resp is None or root_resp.status_code != 200:
            raise RuntimeError(f"Initial GET / probe failed: {root_rec['error']}")
        root_bytes = root_resp.content
        root_lf = _lf_bytes(root_bytes)

        # 2. Fingerprint probes (static assets, OpenAPI schema, /version check).
        appjs_rec, appjs_resp = _timed_request(client, "fingerprint", "GET", "/static/app.js")
        records.append(appjs_rec)
        if appjs_resp is None or appjs_resp.status_code != 200:
            raise RuntimeError(f"GET /static/app.js failed: {appjs_rec['error']}")
        appjs_bytes = appjs_resp.content
        appjs_lf = _lf_bytes(appjs_bytes)

        openapi_rec, openapi_resp = _timed_request(client, "fingerprint", "GET", "/openapi.json")
        records.append(openapi_rec)
        if openapi_resp is None or openapi_resp.status_code != 200:
            raise RuntimeError(f"GET /openapi.json failed: {openapi_rec['error']}")
        openapi_data = openapi_resp.json()
        rag_ask_desc = (
            openapi_data.get("paths", {})
            .get("/rag/ask", {})
            .get("post", {})
            .get("description", "")
        )
        openapi_paths = sorted(openapi_data.get("paths", {}).keys())

        version_rec, _ = _timed_request(client, "fingerprint", "GET", "/version")
        records.append(version_rec)

        # 3. Authenticate read-only session (JWT held in memory only, never persisted).
        login_rec, login_resp = _timed_request(
            client,
            "auth",
            "POST",
            "/auth/login",
            json_body={"username": args.username, "password": password},
        )
        records.append(login_rec)
        if login_resp is None or login_resp.status_code != 200:
            raise RuntimeError(f"Login failed for {args.username}: {login_rec['error']}")
        token = login_resp.json()["token"]
        auth_headers = {"Authorization": f"Bearer {token}"}

        me_rec, me_resp = _timed_request(client, "fingerprint", "GET", "/auth/me", auth_headers)
        records.append(me_rec)
        if me_resp is None or me_resp.status_code != 200:
            raise RuntimeError(f"GET /auth/me failed: {me_rec['error']}")
        me_json = me_resp.json()

        knowledge_rec, knowledge_resp = _timed_request(
            client, "fingerprint", "GET", "/knowledge", auth_headers
        )
        records.append(knowledge_rec)
        if knowledge_resp is None or knowledge_resp.status_code != 200:
            raise RuntimeError(f"GET /knowledge failed: {knowledge_rec['error']}")
        knowledge_docs = knowledge_resp.json()
        builtin_reviewers = sorted(
            {str(doc.get("reviewer")) for doc in knowledge_docs if doc.get("is_builtin")}
        )
        all_reviewers = sorted({str(doc.get("reviewer")) for doc in knowledge_docs})

        # 4. Preflight & warmup pass (excluded from warm statistics).
        preflight_rec, preflight_resp = _timed_request(
            client, "warmup", "GET", "/tickets", auth_headers
        )
        records.append(preflight_rec)
        if preflight_resp is None or preflight_resp.status_code != 200:
            raise RuntimeError(f"Preflight GET /tickets failed: {preflight_rec['error']}")
        tickets_list = preflight_resp.json()
        available_ids = [int(item["id"]) for item in tickets_list if "id" in item]
        if not available_ids:
            raise RuntimeError("GET /tickets returned no tickets; cannot select ticket ID.")
        if args.ticket_id is None:
            selected_ticket_id = 10 if 10 in available_ids else available_ids[0]
        elif args.ticket_id in available_ids:
            selected_ticket_id = args.ticket_id
        else:
            raise RuntimeError(
                f"Requested --ticket-id={args.ticket_id} not found in GET /tickets "
                f"(available IDs: {available_ids})."
            )
        ticket_path = f"/tickets/{selected_ticket_id}"
        seq_endpoints: list[tuple[str, dict[str, str] | None]] = [
            ("/config", None),
            ("/health", None),
            (ticket_path, auth_headers),
            ("/tickets", auth_headers),
        ]
        for _ in range(args.warmup):
            for path, hdrs in seq_endpoints:
                rec, resp = _timed_request(client, "warmup", "GET", path, hdrs)
                records.append(rec)
                if resp is None or resp.status_code != 200:
                    raise RuntimeError(f"Warmup {path} failed: {rec['error']}")

        # 5. Sequential warm measurement pass (concurrency=1, interleaved across endpoints).
        for _ in range(args.iterations):
            for path, hdrs in seq_endpoints:
                rec, _ = _timed_request(client, "sequential", "GET", path, hdrs)
                records.append(rec)

        # 6. Concurrent warm pass (concurrency=4 on /tickets/{id}).
        def _run_concurrent_probe() -> dict[str, Any]:
            rec, _ = _timed_request(client, "concurrent4", "GET", ticket_path, auth_headers)
            return rec

        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            futures = [executor.submit(_run_concurrent_probe) for _ in range(args.concurrent_requests)]
            for future in as_completed(futures):
                records.append(future.result())

        # 7. Post-measurement deployment stability recheck (verify no redeploy mid-run).
        post_root_rec, post_root_resp = _timed_request(client, "post_check", "GET", "/")
        records.append(post_root_rec)
        post_appjs_rec, post_appjs_resp = _timed_request(
            client, "post_check", "GET", "/static/app.js"
        )
        records.append(post_appjs_rec)

    # Assemble deployment fingerprint dynamically (never hardcode a prior run's SHA or timestamp).
    git_state = _collect_git_state(repo_root)
    local_index = _local_static_hashes(repo_root, "app/static/index.html")
    local_appjs = _local_static_hashes(repo_root, "app/static/app.js")
    remote_root_sha256 = _sha256_hex(root_bytes)
    remote_root_blob = _git_blob_sha1(root_lf)
    remote_appjs_sha256 = _sha256_hex(appjs_bytes)
    remote_appjs_blob = _git_blob_sha1(appjs_lf)

    root_last_modified = root_resp.headers.get("last-modified")
    appjs_last_modified = appjs_resp.headers.get("last-modified")
    post_root_headers = _sanitize_headers(post_root_resp.headers) if post_root_resp else {}
    post_appjs_headers = _sanitize_headers(post_appjs_resp.headers) if post_appjs_resp else {}
    stable_during_run = (
        post_root_resp is not None
        and post_root_resp.status_code == 200
        and post_appjs_resp is not None
        and post_appjs_resp.status_code == 200
        and post_root_resp.headers.get("last-modified") == root_last_modified
        and post_appjs_resp.headers.get("last-modified") == appjs_last_modified
        and _sha256_hex(post_root_resp.content) == remote_root_sha256
        and _sha256_hex(post_appjs_resp.content) == remote_appjs_sha256
    )

    observable_evidence = [
        f"GET /knowledge returns builtin_reviewers={builtin_reviewers} (e7869e3+ built-in reviewer='trung').",
        f"GET / Last-Modified={root_last_modified}; GET /static/app.js Last-Modified={appjs_last_modified}.",
        f"GET /openapi.json /rag/ask post-PR #13 docstring markers present: {'answer_verification=not_verified' in rag_ask_desc and 'has_sources' in rag_ask_desc}.",
        f"GET / and GET /static/app.js Git blob LF hashes match local HEAD ({git_state['head_short']}): index={remote_root_blob == local_index['git_blob_lf']}, app.js={remote_appjs_blob == local_appjs['git_blob_lf']}.",
        f"Post-measurement recheck confirmed identical Last-Modified and payload hashes: {stable_during_run}.",
    ]

    deployment_doc = {
        "captured_at_utc": _utc_now(),
        "base_url": base_url,
        "cold_start_probe": {
            "path": "/",
            "status_code": root_rec["status_code"],
            "latency_ms": root_rec["latency_ms"],
            "threshold_ms": args.cold_start_threshold_ms,
            "cold_start_detected": root_rec["latency_ms"] >= args.cold_start_threshold_ms,
        },
        "http_headers_root": _sanitize_headers(root_resp.headers),
        "http_headers_appjs": _sanitize_headers(appjs_resp.headers),
        "post_measurement_recheck": {
            "deployment_rechecked_after_measurement": True,
            "stable_during_run": stable_during_run,
            "http_headers_root": post_root_headers,
            "http_headers_appjs": post_appjs_headers,
        },
        "version_endpoint_probe": {
            "path": "/version",
            "status_code": version_rec["status_code"],
            "has_version_in_openapi": "/version" in openapi_paths,
        },
        "openapi_fingerprint": {
            "title": openapi_data.get("info", {}).get("title"),
            "version": openapi_data.get("info", {}).get("version"),
            "path_count": len(openapi_paths),
            "rag_ask_has_post_pr13_docstring": (
                "answer_verification=not_verified" in rag_ask_desc
                and "has_sources" in rag_ask_desc
            ),
            "rag_ask_description": rag_ask_desc,
        },
        "static_assets": {
            "index_html": {
                "remote_bytes": len(root_bytes),
                "remote_sha256": remote_root_sha256,
                "remote_git_blob_lf": remote_root_blob,
                "local": local_index,
                "matches_local_raw_sha256": remote_root_sha256 == local_index["raw_sha256"],
                "matches_local_lf_sha256": _sha256_hex(root_lf) == local_index["lf_sha256"],
                "matches_local_git_blob": remote_root_blob == local_index["git_blob_lf"],
            },
            "app_js": {
                "remote_bytes": len(appjs_bytes),
                "remote_sha256": remote_appjs_sha256,
                "remote_git_blob_lf": remote_appjs_blob,
                "local": local_appjs,
                "matches_local_raw_sha256": remote_appjs_sha256 == local_appjs["raw_sha256"],
                "matches_local_lf_sha256": _sha256_hex(appjs_lf) == local_appjs["lf_sha256"],
                "matches_local_git_blob": remote_appjs_blob == local_appjs["git_blob_lf"],
            },
        },
        "knowledge_fingerprint": {
            "total_documents": len(knowledge_docs),
            "builtin_count": sum(1 for doc in knowledge_docs if doc.get("is_builtin")),
            "builtin_reviewers": builtin_reviewers,
            "all_reviewers": all_reviewers,
            "proves_e7869e3_or_newer_builtin_reviewer_trung": builtin_reviewers == ["trung"],
        },
        "account_context": {
            "username": me_json.get("username"),
            "role": me_json.get("role"),
            "force_password_change": me_json.get("force_password_change"),
            "visible_ticket_count": len(tickets_list),
            "selected_ticket_id": selected_ticket_id,
        },
        "local_git_state": git_state,
        "commit_identification": {
            "dashboard_confirmed_commit": args.live_commit,
            "dashboard_deploy_id": args.deploy_id,
            "provenance_mode": (
                "render_dashboard_supplied_and_http_fingerprinted"
                if args.live_commit
                else "http_observable_fingerprint_only"
            ),
            "runtime_code_equivalent_floor_commit": (
                "e7869e334101bfc94006771b07bfdb51491f8263"
                if builtin_reviewers == ["trung"]
                else None
            ),
            "evidence": observable_evidence,
            "caveats": [
                "Render does not expose /version or commit SHA HTTP headers; exact commit SHA distinguishing docs-only commits after e7869e3 requires Render Dashboard or Render API inspection.",
                "When --live-commit is omitted, dashboard_confirmed_commit stays null rather than guessing.",
            ],
        },
    }

    # Write requests.jsonl first, then compute results.json strictly from those written records.
    requests_path = output_dir / "requests.jsonl"
    with requests_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in records:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    parsed_records = [
        json.loads(line)
        for line in requests_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    seq_paths = ["/config", "/health", ticket_path, "/tickets"]
    seq_stats = compute_stats_from_records(parsed_records, phase="sequential", paths=seq_paths)
    seq_config_median = seq_stats["/config"]["median_ms"]
    seq_stats = compute_stats_from_records(
        parsed_records,
        phase="sequential",
        paths=seq_paths,
        config_median_ms=seq_config_median,
    )
    conc_stats = compute_stats_from_records(
        parsed_records,
        phase="concurrent4",
        paths=[ticket_path],
        config_median_ms=seq_config_median,
    )

    warmup_rows = [row for row in parsed_records if row["phase"] == "warmup"]

    results_doc = {
        "generated_at_utc": _utc_now(),
        "base_url": base_url,
        "command": _sanitized_command(sys.argv),
        "environment": {
            "python_version": platform.python_version(),
            "httpx_version": httpx.__version__,
            "platform": platform.platform(),
        },
        "git_state": git_state,
        "deployment_rechecked_after_measurement": True,
        "deployment_stable_during_run": stable_during_run,
        "protocol": {
            "read_only": True,
            "ticket_id": selected_ticket_id,
            "visible_ticket_count": len(tickets_list),
            "warmup_rounds": args.warmup,
            "sequential_iterations": args.iterations,
            "concurrency": args.concurrency,
            "concurrent_requests": args.concurrent_requests,
            "timeout_sec": args.timeout,
            "total_logged_requests": len(parsed_records),
            "transport": "httpx.Client with HTTP keep-alive connection pooling; no automatic retries",
            "scope": "Client end-to-end HTTP latency including TLS/RTT and response body; not server-only DB latency",
        },
        "cold_start_probe": deployment_doc["cold_start_probe"],
        "warmup_summary": {
            "count": len(warmup_rows),
            "ok_count": sum(
                1 for row in warmup_rows if row["status_code"] and 200 <= row["status_code"] < 300
            ),
            "excluded_from_warm_stats": True,
        },
        "sequential": seq_stats,
        "concurrent4": conc_stats,
        "references": {
            "local_synthetic_profile_api": {
                "source": "docs/DIAGNOSE_DB_LATENCY_2026-11-14.md",
                "endpoint": "GET /tickets/1",
                "before_pool_ms": 623.13,
                "after_pool_ms": 15.58,
                "conditions": "In-process TestClient + local PG 16.9 + simulated 120 ms connect delay",
            },
            "render_pre_pool_2026_11_12": {
                "source": "docs/DIAGNOSE_DB_LATENCY_2026-11-14.md & docs/verification/2026-11-12/",
                "commit": "a128aa71883531930b403fef92edf171908e7caa",
                "config_median_ms": [277, 319],
                "health_median_ms": [2235, 2260],
            },
        },
    }

    (output_dir / "deployment.json").write_text(
        json.dumps(deployment_doc, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_dir / "results.json").write_text(
        json.dumps(results_doc, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    manifest_entries: dict[str, dict[str, Any]] = {}
    for artifact_name in ("deployment.json", "requests.jsonl", "results.json"):
        artifact_path = output_dir / artifact_name
        raw_bytes = artifact_path.read_bytes()
        manifest_entries[artifact_name] = {
            "bytes": len(raw_bytes),
            "sha256": _sha256_hex(raw_bytes),
        }
    (output_dir / "MANIFEST_SHA256.json").write_text(
        json.dumps(manifest_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote {len(parsed_records)} request records to {requests_path}")
    print(f"Root Last-Modified: {root_last_modified} (stable={stable_during_run})")
    print(
        f"Runtime floor commit: "
        f"{deployment_doc['commit_identification']['runtime_code_equivalent_floor_commit']}"
    )
    for path in seq_paths:
        item = seq_stats[path]
        print(
            f"[seq] {path}: ok={item['ok_count']}/{item['count']} "
            f"median={item['median_ms']}ms mean={item['mean_ms']}ms "
            f"p95={item['p95_ms']}ms excess={item['server_db_excess_ms']}ms"
        )
    c_item = conc_stats[ticket_path]
    print(
        f"[conc={args.concurrency}] {ticket_path}: ok={c_item['ok_count']}/{c_item['count']} "
        f"median={c_item['median_ms']}ms mean={c_item['mean_ms']}ms "
        f"p95={c_item['p95_ms']}ms excess={c_item['server_db_excess_ms']}ms"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://opsmind-helpdesk-a7ke.onrender.com")
    parser.add_argument("--username", default="thinh")
    parser.add_argument("--password", default=None, help="Or set OPSMIND_BENCHMARK_PASSWORD")
    parser.add_argument(
        "--ticket-id",
        type=int,
        default=None,
        help="Ticket ID to probe (defaults to 10 if present in GET /tickets)",
    )
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=2)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--concurrent-requests", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=Path("docs/verification/2026-12-04"))
    parser.add_argument("--live-commit", default=None, help="Optional Render Dashboard confirmed SHA")
    parser.add_argument("--deploy-id", default=None, help="Optional Render Dashboard deploy ID")
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--cold-start-threshold-ms", type=float, default=3000.0)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.iterations < 1 or args.warmup < 0 or args.concurrency < 1 or args.concurrent_requests < 1:
        parser.error("iterations, concurrency, and concurrent-requests must be positive.")
    try:
        return run_benchmark(args)
    except (ValueError, RuntimeError, httpx.RequestError) as exc:
        print(f"Benchmark error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
