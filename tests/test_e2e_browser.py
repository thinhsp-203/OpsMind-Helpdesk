"""Automated TD-03 real-browser E2E regression test via headless CDP."""
from __future__ import annotations

from pathlib import Path

import pytest

from scripts.e2e_browser_verify import find_browser_binary, run_local_e2e

EXPECTED_STEPS = [
    "U1",
    "U2",
    "U3",
    "U4",
    "U5",
    "U6",
    "A1",
    "A2",
    "A3",
    "U7",
    "D1",
    "D2",
    "D3",
    "D4",
]

EXPECTED_SCREENSHOTS = [
    "01_user_dashboard_rag.png",
    "02_user_ticket_handoff_attachment.png",
    "03_user_emergency_p1_modal.png",
    "04_agent_queue_resolved.png",
    "05_user_csat_rating.png",
    "06_admin_users_audit_log.png",
    "07_td04_session_expired_401.png",
    "08_admin_kb_published.png",
    "09_admin_dashboard_notifications.png",
]


def test_real_browser_e2e_full_journey(tmp_path: Path) -> None:
    browser_exe, _ = find_browser_binary()
    if not browser_exe:
        pytest.skip("Headless Chrome/Edge binary unavailable; real-browser E2E requires Chrome/Edge.")

    screenshots_dir = tmp_path / "screenshots"
    result = run_local_e2e(screenshots_dir=screenshots_dir)

    assert result["ok"] is True
    assert result["telemetry"]["console_errors"] == []
    assert result["telemetry"]["page_errors"] == []
    assert result["telemetry"]["http_5xx"] == []
    assert result["telemetry"]["unexpected_dialogs"] == []

    recorded_steps = [step["step"] for step in result["steps"] if step["passed"]]
    assert recorded_steps == EXPECTED_STEPS

    for filename in EXPECTED_SCREENSHOTS:
        shot = screenshots_dir / filename
        assert shot.is_file(), f"Missing screenshot {filename}"
        assert shot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), f"Invalid PNG {filename}"
