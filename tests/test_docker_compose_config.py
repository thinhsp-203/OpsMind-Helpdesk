"""Verify docker-compose.yml defaults and production override invariants."""

from __future__ import annotations

from collections.abc import Mapping
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
COMPOSE_FILE = REPO_ROOT / "docker-compose.yml"
_MINIMAL_OS_ENV_KEYS = (
    "COMSPEC",
    "PATH",
    "PATHEXT",
    "SYSTEMDRIVE",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "WINDIR",
)


def _resolve_compose_string(value: str, env: Mapping[str, str]) -> str:
    result: list[str] = []
    idx = 0
    length = len(value)
    while idx < length:
        if value[idx] == "$":
            if idx + 1 < length and value[idx + 1] == "$":
                result.append("$")
                idx += 2
                continue
            if idx + 1 < length and value[idx + 1] == "{":
                depth = 1
                cursor = idx + 2
                while cursor < length and depth > 0:
                    if value[cursor] == "{":
                        depth += 1
                    elif value[cursor] == "}":
                        depth -= 1
                    cursor += 1
                if depth == 0:
                    expr = value[idx + 2 : cursor - 1]
                    result.append(_eval_compose_expr(expr, env))
                    idx = cursor
                    continue
        result.append(value[idx])
        idx += 1
    return "".join(result)


def _eval_compose_expr(expr: str, env: Mapping[str, str]) -> str:
    if ":-" in expr:
        var_name, default_expr = expr.split(":-", 1)
        if var_name.isidentifier():
            current = env.get(var_name, "")
            return current if current != "" else _resolve_compose_string(default_expr, env)
    if "-" in expr:
        var_name, default_expr = expr.split("-", 1)
        if var_name.isidentifier():
            if var_name in env:
                return env[var_name]
            return _resolve_compose_string(default_expr, env)
    return env.get(expr, "")


def _load_helpdesk_compose_env(overrides: Mapping[str, str] | None = None) -> dict[str, str]:
    compose_data = yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))
    raw_env = compose_data["services"]["helpdesk"]["environment"]
    host_env = dict(overrides or {})
    if isinstance(raw_env, list):
        parsed: dict[str, str] = {}
        for item in raw_env:
            key, _, val = str(item).partition("=")
            parsed[key] = val
    else:
        parsed = {str(k): "" if v is None else str(v) for k, v in raw_env.items()}
    return {key: _resolve_compose_string(val, host_env) for key, val in parsed.items()}


def _run_clean_python(compose_env: Mapping[str, str], code: str) -> subprocess.CompletedProcess[str]:
    clean_env = {k: os.environ[k] for k in _MINIMAL_OS_ENV_KEYS if k in os.environ}
    clean_env.update(compose_env)
    return subprocess.run(  # noqa: S603 -- fixed sys.executable and inline test probe, clean env
        [sys.executable, "-c", code],
        cwd=str(REPO_ROOT),
        env=clean_env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_compose_defaults_start_cleanly_without_dotenv() -> None:
    resolved = _load_helpdesk_compose_env({})

    assert resolved["DEMO_MODE"] == "true"
    assert resolved["PUBLIC_BASE_URL"] == ""
    assert resolved["SMTP_ENABLED"] == "true"
    assert resolved["SMTP_HOST"] == "mailpit"
    assert resolved["SMTP_PORT"] == "1025"
    assert resolved["SMTP_USE_TLS"] == "false"

    probe = """
import json
from app import config, email_sender

status = email_sender.validate_email_configuration()
print(json.dumps({
    "demo_mode": config.DEMO_MODE,
    "public_base_url": config.PUBLIC_BASE_URL,
    "secret_key_len": len(config.SECRET_KEY),
    "email_status": status,
}))
"""
    proc = _run_clean_python(resolved, probe)
    assert proc.returncode == 0, f"stderr={proc.stderr}\nstdout={proc.stdout}"
    payload = json.loads(proc.stdout)
    assert payload["demo_mode"] is True
    assert payload["public_base_url"] == ""
    assert payload["secret_key_len"] >= 32
    assert payload["email_status"]["provider"] == "smtp"
    assert payload["email_status"]["enabled"] is True
    assert payload["email_status"]["is_mock"] is False


def test_compose_non_demo_override_requires_secret_key() -> None:
    resolved = _load_helpdesk_compose_env({"DEMO_MODE": "false"})
    assert resolved["DEMO_MODE"] == "false"

    proc = _run_clean_python(resolved, "import app.config")
    assert proc.returncode != 0
    assert "SECRET_KEY is required in production/non-demo environment" in proc.stderr


def test_compose_non_demo_override_rejects_missing_or_http_public_base_url() -> None:
    signing_key = secrets.token_urlsafe(32)
    probe = """
from app import email_sender
try:
    email_sender.validate_email_configuration()
except email_sender.EmailConfigurationError as exc:
    print(str(exc))
    raise SystemExit(0)
raise SystemExit(2)
"""

    for base_url in ("", "http://helpdesk.example.com"):
        resolved = _load_helpdesk_compose_env(
            {
                "DEMO_MODE": "false",
                "SECRET_KEY": signing_key,
                "PUBLIC_BASE_URL": base_url,
            }
        )
        proc = _run_clean_python(resolved, probe)
        assert proc.returncode == 0, f"base_url={base_url!r} stderr={proc.stderr}"
        assert "PUBLIC_BASE_URL requires a trusted HTTPS base URL" in proc.stdout


def test_compose_non_demo_override_rejects_non_tls_smtp_and_accepts_tls() -> None:
    signing_key = secrets.token_urlsafe(32)
    insecure_probe = """
from app import email_sender
try:
    email_sender.validate_email_configuration()
except email_sender.EmailConfigurationError as exc:
    print(str(exc))
    raise SystemExit(0)
raise SystemExit(2)
"""
    insecure_env = _load_helpdesk_compose_env(
        {
            "DEMO_MODE": "false",
            "SECRET_KEY": signing_key,
            "PUBLIC_BASE_URL": "https://helpdesk.example.com",
        }
    )
    proc_insecure = _run_clean_python(insecure_env, insecure_probe)
    assert proc_insecure.returncode == 0, f"stderr={proc_insecure.stderr}"
    assert "Production SMTP requires verified TLS" in proc_insecure.stdout

    tls_env = _load_helpdesk_compose_env(
        {
            "DEMO_MODE": "false",
            "SECRET_KEY": signing_key,
            "PUBLIC_BASE_URL": "https://helpdesk.example.com",
            "SMTP_HOST": "smtp.example.com",
            "SMTP_PORT": "587",
            "SMTP_USE_TLS": "true",
        }
    )
    tls_probe = """
import json
from app import email_sender
print(json.dumps(email_sender.validate_email_configuration()))
"""
    proc_tls = _run_clean_python(tls_env, tls_probe)
    assert proc_tls.returncode == 0, f"stderr={proc_tls.stderr}"
    status = json.loads(proc_tls.stdout)
    assert status["provider"] == "smtp"
    assert status["enabled"] is True
