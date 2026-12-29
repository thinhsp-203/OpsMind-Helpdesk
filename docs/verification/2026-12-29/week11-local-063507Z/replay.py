from pathlib import Path
import os
import tempfile
import json
import hashlib
import subprocess
import datetime
from statistics import mean


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(
            DATABASE_URL="",
            DEMO_MODE="true",
            ENABLE_LLM_GENERATION="false",
            HELPDESK_DB_PATH=tmp + "/local.db",
            SMTP_ENABLED="false",
            SECRET_KEY=os.urandom(32).hex(),
        )
        from fastapi.testclient import TestClient
        from app.main import app
        from app import store

        if store._database_url or Path(store._database_path) != Path(tmp) / "local.db":
            raise RuntimeError("Isolated SQLite database required")
        store.initialize_store()
        c = TestClient(app)
        demo_user = "user"
        token = c.post("/auth/login", json=dict(username=demo_user, password=demo_user)).json()["token"]
        dataset = Path("data/evaluation/independent_30_plus_oos_cases.json")
        cases = json.loads(dataset.read_text())["test_cases"]
        records = []
        stamp = datetime.datetime.now(datetime.timezone.utc)
        for case in cases:
            q = case["user_query"]
            response = c.post(
                "/rag/ask", headers={"Authorization": "Bearer " + token}, json={"question": q}
            )
            response.raise_for_status()
            body = response.json()
            sources = [s["source"] for s in body.get("sources", [])]
            wanted = case["expected_runbook"]
            rank = sources.index(wanted) + 1 if wanted in sources else None
            records.append(
                dict(
                    case_id=case["case_id"],
                    expected=wanted,
                    rank=rank,
                    status=response.status_code,
                    sources=sources,
                    state=body.get("state"),
                    reference_only=body.get("reference_only", False),
                    raw_body=response.text,
                    response_headers=dict(response.headers),
                )
            )
        output = (
            Path("docs/verification") / str(stamp.date()) / stamp.strftime("week11-local-%H%M%SZ")
        )
        output.mkdir(parents=True, exist_ok=False)
        app_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()  # noqa: S603, S607 - constant git revision query
        raw = output / "local_responses.jsonl"
        payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
        if token in payload or "set-cookie" in payload.lower():
            raise RuntimeError("Refusing to save session data")
        raw.write_text(payload)
        core = [r for r in records if r["expected"]]
        oos = [r for r in records if not r["expected"]]
        if (len(core), len(oos)) != (30, 6):
            raise ValueError("Unexpected case counts")
        summary = dict(
            mode="FastAPI TestClient, isolated SQLite, LLM off. Local regression only. No Render deployment.",
            app_sha=app_sha,
            started_at=stamp.isoformat(),
            dataset_sha256=sha(dataset),
            raw_sha256=sha(raw),
            http_200=sum(r["status"] == 200 for r in records),
            hit1=sum(r["rank"] == 1 for r in core),
            hit3=sum(0 < (r["rank"] or 0) <= 3 for r in core),
            mrr3=round(mean(1 / r["rank"] if r["rank"] and r["rank"] <= 3 else 0 for r in core), 4),
            clarify=[r["case_id"] for r in core if r["state"] == "CLARIFY"],
            reference_only=[r["case_id"] for r in core if r["reference_only"]],
            correct_oos=sum(r["state"] == "OUT_OF_SCOPE" for r in oos),
            false_refusals=sum(r["state"] == "OUT_OF_SCOPE" for r in core),
            human_review="not_scored",
        )
        print(output, summary)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
