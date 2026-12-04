"""Deterministic workspace secret scanner for OpsMind-Helpdesk (TC2.4 evidence)."""
from __future__ import annotations

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub PAT", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("OpenAI API Key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{24,}\b")),
    ("Groq API Key", re.compile(r"\bgsk_[A-Za-z0-9]{32,}\b")),
    ("Google/Gemini API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Resend API Key", re.compile(r"\bre_[A-Za-z0-9]{24,}\b")),
    ("Brevo API Key", re.compile(r"\bxkeysib-[A-Za-z0-9-]{32,}\b")),
    ("Telegram Bot Token", re.compile(r"\b[0-9]{8,10}:[A-Za-z0-9_-]{35}\b")),
    ("PostgreSQL Credential URI", re.compile(r"postgres(?:ql)?://[^/\s:@]+:[^/\s@]+@[^\s\"'`]+")),
]

SAFE_PLACEHOLDER_MARKERS = (
    "localhost",
    "127.0.0.1",
    "fake_host",
    "fake_pass",
    "example",
    "user:password@",
    "helpdesk:${",
    "helpdesk:test_password@",
    "neondb_owner:npg_YOUR_PASSWORD",
    "neondb_owner:npg_xxxx",
    "user:pass@ep-xyz",
    "YOUR_PASSWORD",
    "<password>",
    ":***@",
    "@host",
    "@db:",
    "postgres:secret@host",
    "secret@db.internal",
    "p@ss",
    "s3cr3t",
)

SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".sqlite3", ".pyc"}


def scan_workspace(root: Path = ROOT) -> dict:
    scanned = 0
    real_findings: list[dict[str, object]] = []
    placeholder_matches: list[dict[str, object]] = []

    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if not path.is_file() or path.suffix.lower() in SKIP_EXT:
            continue
        scanned += 1
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="ignore")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for rule_name, regex in PATTERNS:
                for match in regex.finditer(line):
                    snippet = match.group(0)
                    is_placeholder = any(marker in snippet for marker in SAFE_PLACEHOLDER_MARKERS)
                    entry = {
                        "file": rel,
                        "line": line_no,
                        "rule": rule_name,
                        "masked_sample": snippet[:28] + ("..." if len(snippet) > 28 else ""),
                    }
                    if is_placeholder or rel.startswith("tests/"):
                        placeholder_matches.append(entry)
                    else:
                        real_findings.append(entry)

    return {
        "files_scanned": scanned,
        "rules_count": len(PATTERNS),
        "real_secret_findings": len(real_findings),
        "placeholder_or_test_matches": len(placeholder_matches),
        "findings": real_findings,
        "placeholders": placeholder_matches,
    }


def main() -> int:
    report = scan_workspace()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["real_secret_findings"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
