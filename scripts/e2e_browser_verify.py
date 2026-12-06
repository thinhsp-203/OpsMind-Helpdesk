"""Real-browser CDP E2E verifier (local isolated SQLite) and safe read-only Render Live check."""
from __future__ import annotations

import argparse
import asyncio
import base64
from contextlib import closing, contextmanager, suppress
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import secrets
import shutil
import socket
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from typing import Any, Iterator

import httpx
import websockets

DEFAULT_RENDER_URL = "https://opsmind-helpdesk-a7ke.onrender.com"
REPO_ROOT = Path(__file__).resolve().parents[1]

# Minimal valid 1x1 transparent PNG (67 bytes) for synthetic attachment testing.
SYNTHETIC_PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def find_browser_binary() -> tuple[str, str] | tuple[None, None]:
    """Locate Chrome (preferred) or Edge executable without guessing broken paths."""
    chrome_candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for candidate in chrome_candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate)), "chrome"

    edge_candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("msedge"),
        shutil.which("microsoft-edge"),
    ]
    for candidate in edge_candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate)), "edge"
    return None, None


class CDPSession:
    """Lightweight async Chrome DevTools Protocol client over websockets."""

    def __init__(self, ws_url: str) -> None:
        self.ws_url = ws_url
        self.ws: Any = None
        self.session_id: str | None = None
        self._next_id = 0
        self._pending: dict[int, asyncio.Future[dict[str, Any]]] = {}
        self._reader_task: asyncio.Task[None] | None = None
        self.console_errors: list[dict[str, Any]] = []
        self.page_errors: list[dict[str, Any]] = []
        self.http_5xx: list[dict[str, Any]] = []
        self.network_responses: list[dict[str, Any]] = []
        self.dialogs: list[dict[str, Any]] = []
        self.expected_dialog_phase: str | None = None
        self.current_phase: str = "init"

    async def connect(self) -> None:
        self.ws = await websockets.connect(
            self.ws_url,
            proxy=None,
            max_size=50 * 1024 * 1024,
        )
        self._reader_task = asyncio.create_task(self._read_loop())
        targets_resp = await self.send("Target.getTargets")
        targets = targets_resp.get("targetInfos", [])
        page_target = next((t for t in targets if t.get("type") == "page"), None)
        if page_target is None:
            created = await self.send("Target.createTarget", {"url": "about:blank"})
            target_id = created["targetId"]
        else:
            target_id = page_target["targetId"]

        attach = await self.send(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
        )
        self.session_id = attach["sessionId"]

        await self.send("Page.enable", session_id=self.session_id)
        await self.send("Runtime.enable", session_id=self.session_id)
        await self.send("Network.enable", session_id=self.session_id)
        await self.send("DOM.enable", session_id=self.session_id)

    async def close(self) -> None:
        if self._reader_task is not None:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        if self.ws is not None:
            await self.ws.close()

    async def _read_loop(self) -> None:
        _check(self.ws is not None, "CDP websocket is not connected")
        async for raw in self.ws:
            msg = json.loads(raw)
            msg_id = msg.get("id")
            if msg_id is not None and msg_id in self._pending:
                fut = self._pending.pop(msg_id)
                if not fut.done():
                    if "error" in msg:
                        fut.set_exception(RuntimeError(f"CDP error: {msg['error']}"))
                    else:
                        fut.set_result(msg.get("result", {}))
                continue
            method = msg.get("method")
            params = msg.get("params", {})
            if method:
                await self._handle_event(method, params)

    async def _handle_event(self, method: str, params: dict[str, Any]) -> None:
        if method == "Runtime.consoleAPICalled":
            if params.get("type") == "error":
                args = [
                    arg.get("value", arg.get("description", ""))
                    for arg in params.get("args", [])
                ]
                self.console_errors.append(
                    {"phase": self.current_phase, "args": args, "timestamp": _utc_now()}
                )
        elif method == "Runtime.exceptionThrown":
            details = params.get("exceptionDetails", {})
            exc = details.get("exception", {})
            self.page_errors.append(
                {
                    "phase": self.current_phase,
                    "text": details.get("text", ""),
                    "description": exc.get("description", ""),
                    "timestamp": _utc_now(),
                }
            )
        elif method == "Network.responseReceived":
            resp = params.get("response", {})
            status = int(resp.get("status", 0) or 0)
            url = str(resp.get("url", ""))
            entry = {
                "phase": self.current_phase,
                "url": url,
                "status": status,
                "type": params.get("type", ""),
            }
            self.network_responses.append(entry)
            if status >= 500:
                self.http_5xx.append(entry)
        elif method == "Page.javascriptDialogOpening":
            record = {
                "phase": self.current_phase,
                "type": params.get("type", ""),
                "message": params.get("message", ""),
                "expected": self.expected_dialog_phase == self.current_phase,
            }
            self.dialogs.append(record)
            asyncio.create_task(self._auto_accept_dialog())

    async def _auto_accept_dialog(self) -> None:
        with suppress(Exception):
            await self.send(
                "Page.handleJavaScriptDialog",
                {"accept": True},
                session_id=self.session_id,
            )

    async def send(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict[str, Any]:
        self._next_id += 1
        cmd_id = self._next_id
        payload: dict[str, Any] = {"id": cmd_id, "method": method}
        if params is not None:
            payload["params"] = params
        if session_id is not None:
            payload["sessionId"] = session_id
        loop = asyncio.get_running_loop()
        fut: asyncio.Future[dict[str, Any]] = loop.create_future()
        self._pending[cmd_id] = fut
        await self.ws.send(json.dumps(payload))
        return await asyncio.wait_for(fut, timeout=timeout)

    async def eval(self, expression: str) -> Any:
        result = await self.send(
            "Runtime.evaluate",
            {
                "expression": f"(() => {{ return ({expression}); }})()",
                "returnByValue": True,
                "awaitPromise": True,
            },
            session_id=self.session_id,
        )
        if "exceptionDetails" in result:
            raise RuntimeError(f"JS eval exception: {result['exceptionDetails']}")
        return result.get("result", {}).get("value")

    async def exec_js(self, statements: str) -> Any:
        result = await self.send(
            "Runtime.evaluate",
            {
                "expression": f"(() => {{\n{statements}\n}})()",
                "returnByValue": True,
                "awaitPromise": True,
            },
            session_id=self.session_id,
        )
        if "exceptionDetails" in result:
            raise RuntimeError(f"JS exec exception: {result['exceptionDetails']}")
        return result.get("result", {}).get("value")

    async def wait_for(
        self,
        predicate_js: str,
        *,
        timeout: float = 15.0,
        interval: float = 0.1,
        label: str = "",
    ) -> Any:
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = await self.eval(predicate_js)
            if last_val:
                return last_val
            await asyncio.sleep(interval)
        raise TimeoutError(f"Timed out waiting for [{label or predicate_js}]; last={last_val!r}")

    async def navigate(self, url: str) -> None:
        await self.send("Page.navigate", {"url": url}, session_id=self.session_id)
        await self.wait_for(
            "document.readyState === 'complete'",
            timeout=25.0,
            label=f"load {url}",
        )

    async def fill(self, selector: str, value: str) -> None:
        sel_json = json.dumps(selector)
        val_json = json.dumps(value)
        ok = await self.exec_js(
            f"""
            const el = document.querySelector({sel_json});
            if (!el) return false;
            el.focus();
            el.value = {val_json};
            el.dispatchEvent(new Event('input', {{ bubbles: true }}));
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return true;
            """
        )
        _check(bool(ok), f"Element not found for fill: {selector}")

    async def select(self, selector: str, value: str) -> None:
        sel_json = json.dumps(selector)
        val_json = json.dumps(value)
        ok = await self.exec_js(
            f"""
            const el = document.querySelector({sel_json});
            if (!el) return false;
            el.value = {val_json};
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return el.value === {val_json};
            """
        )
        _check(bool(ok), f"Select failed for {selector} -> {value}")

    async def click(self, selector: str) -> None:
        sel_json = json.dumps(selector)
        ok = await self.exec_js(
            f"""
            const el = document.querySelector({sel_json});
            if (!el) return false;
            el.scrollIntoView({{ block: 'center' }});
            el.click();
            return true;
            """
        )
        _check(bool(ok), f"Element not found for click: {selector}")

    async def upload_files(self, selector: str, files: list[Path]) -> None:
        doc = await self.send("DOM.getDocument", {"depth": -1}, session_id=self.session_id)
        root_id = doc["root"]["nodeId"]
        node_resp = await self.send(
            "DOM.querySelector",
            {"nodeId": root_id, "selector": selector},
            session_id=self.session_id,
        )
        node_id = node_resp.get("nodeId", 0)
        _check(bool(node_id), f"DOM.querySelector failed for file input: {selector}")
        await self.send(
            "DOM.setFileInputFiles",
            {"nodeId": node_id, "files": [str(f.resolve()) for f in files]},
            session_id=self.session_id,
        )

    async def screenshot(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        resp = await self.send(
            "Page.captureScreenshot",
            {"format": "png"},
            session_id=self.session_id,
        )
        path.write_bytes(base64.b64decode(resp["data"]))


def _terminate_process_tree(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


@contextmanager
def launch_headless_browser(browser_exe: str, user_data_dir: Path) -> Iterator[str]:
    cdp_port = _find_free_port()
    args = [
        browser_exe,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        f"--remote-debugging-port={cdp_port}",
        f"--user-data-dir={user_data_dir}",
        "--window-size=1440,900",
        "about:blank",
    ]
    proc = subprocess.Popen(  # noqa: S603 -- resolved local browser executable, fixed flags
        args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url: str | None = None
        deadline = time.monotonic() + 20.0
        with httpx.Client(trust_env=False, timeout=2.0) as client:
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f"Browser exited prematurely with code {proc.returncode}")
                try:
                    resp = client.get(f"http://127.0.0.1:{cdp_port}/json/version")
                    if resp.status_code == 200:
                        ws_url = resp.json().get("webSocketDebuggerUrl")
                        if ws_url:
                            break
                except httpx.RequestError:
                    pass
                time.sleep(0.15)
        if not ws_url:
            raise TimeoutError("Timed out waiting for browser CDP /json/version endpoint")
        yield ws_url
    finally:
        _terminate_process_tree(proc)


@contextmanager
def launch_isolated_server(tmp_dir: Path) -> Iterator[tuple[str, Path]]:
    port = _find_free_port()
    db_path = tmp_dir / "e2e.sqlite3"
    storage_dir = tmp_dir / "storage"
    storage_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env.update(
        {
            "DEMO_MODE": "true",
            "ALLOW_DEMO_CREDENTIALS": "true",
            "DATABASE_URL": "",
            "HELPDESK_DB_PATH": str(db_path),
            "HELPDESK_STORAGE_PATH": str(storage_dir),
            "EMAIL_PROVIDER": "console",
            "SMTP_ENABLED": "false",
            "ENABLE_LLM_GENERATION": "false",
            "TELEGRAM_BOT_TOKEN": "",
            "TELEGRAM_CHAT_ID": "",
            "DISCORD_WEBHOOK_URL": "",
            "PUBLIC_BASE_URL": "",
            "SECRET_KEY": "e2e-synthetic-secret-key-at-least-32-chars",
        }
    )

    proc = subprocess.Popen(  # noqa: S603 -- sys.executable running local uvicorn module
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=str(REPO_ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 25.0
        with httpx.Client(trust_env=False, timeout=2.0) as client:
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f"uvicorn exited prematurely with code {proc.returncode}")
                try:
                    resp = client.get(f"{base_url}/health")
                    if resp.status_code == 200:
                        break
                except httpx.RequestError:
                    pass
                time.sleep(0.15)
            else:
                raise TimeoutError("Timed out waiting for isolated uvicorn /health")
        yield base_url, db_path
    finally:
        _terminate_process_tree(proc)


def _revoke_epoch_in_sqlite(db_path: Path, username: str) -> str:
    new_epoch = secrets.token_hex(32)
    with closing(sqlite3.connect(str(db_path))) as conn:
        with conn:
            cur = conn.execute(
                "UPDATE users SET session_epoch = ? WHERE username = ?",
                (new_epoch, username),
            )
            _check(cur.rowcount == 1, f"Failed to revoke session_epoch for {username}")
    return new_epoch


async def _login_ui(cdp: CDPSession, username: str, password: str, expected_role: str) -> None:
    await cdp.wait_for(
        "!document.getElementById('loginView').classList.contains('hidden')",
        label="loginView visible",
    )
    await cdp.fill("#username", username)
    await cdp.fill("#password", password)
    await cdp.exec_js("document.getElementById('loginForm').requestSubmit()")
    await cdp.wait_for(
        f"document.getElementById('workspaceView')?.dataset.role === {json.dumps(expected_role)}"
        " && !document.getElementById('workspaceView').classList.contains('hidden')",
        timeout=20.0,
        label=f"signed in as {username}",
    )


async def _logout_ui(cdp: CDPSession) -> None:
    await cdp.click("#userMenuBtn")
    await cdp.click("#logoutBtn")
    await cdp.wait_for(
        "!document.getElementById('loginView').classList.contains('hidden')"
        " && document.getElementById('workspaceView').classList.contains('hidden')",
        timeout=15.0,
        label="signed out to loginView",
    )
    await asyncio.sleep(0.2)


async def _run_local_journey(
    base_url: str,
    db_path: Path,
    screenshots_dir: Path,
    ws_url: str,
    fixtures_dir: Path,
) -> dict[str, Any]:
    cdp = CDPSession(ws_url)
    steps: list[dict[str, Any]] = []

    def record_step(step_id: str, description: str, details: dict[str, Any] | None = None) -> None:
        steps.append(
            {
                "step": step_id,
                "description": description,
                "passed": True,
                "details": details or {},
            }
        )

    await cdp.connect()
    try:
        # U1: Login as user
        cdp.current_phase = "U1"
        await cdp.navigate(base_url)
        await cdp.wait_for(
            "!document.getElementById('demoCredentials')?.classList.contains('hidden')",
            label="demo banner loaded",
        )
        demo_user = "user"
        demo_agent = "agent"
        demo_admin = "admin"
        await _login_ui(cdp, demo_user, demo_user, "user")
        greeting = await cdp.eval("document.getElementById('greeting').textContent")
        _check(bool(greeting and "Xin chào" in greeting), f"Unexpected greeting: {greeting!r}")
        record_step("U1", "Login End-User (user/user)", {"greeting": greeting})

        # U2: T1 RAG query + diagnostic flow -> HANDOFF_PREVIEW
        cdp.current_phase = "U2"
        await cdp.click("#newChatBtn")
        await cdp.fill("#ragQuestion", "Tôi không kết nối được VPN FortiClient")
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelectorAll('#ragResult .assistant-turn').length === 1"
            " && !document.querySelector('#ragResult .assistant-turn .rag-answer').textContent.includes('Đang phân loại')",
            timeout=15.0,
            label="VPN RAG answer",
        )
        vpn_triage = await cdp.eval(
            "document.querySelector('#ragResult .triage-navi-card')?.textContent || ''"
        )
        _check(bool(vpn_triage), "Expected auto-triage card on VPN RAG turn")

        # Diagnostic printer flow -> "Tôi không biết" -> HANDOFF_PREVIEW
        await cdp.click("#newChatBtn")
        await cdp.fill(
            "#ragQuestion",
            "Máy in văn phòng báo Offline không in được dù đèn nguồn vẫn sáng",
        )
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelector('#ragResult .diagnostic-questions') !== null",
            timeout=15.0,
            label="printer diagnostic questions",
        )
        await cdp.exec_js(
            """
            const form = document.querySelector('#ragResult .diagnostic-questions');
            form.querySelectorAll('select').forEach((sel) => {
              sel.value = 'unknown';
              sel.dispatchEvent(new Event('change', { bubbles: true }));
            });
            form.requestSubmit();
            """
        )
        await cdp.wait_for(
            "document.querySelector('#ragResult .btn-direct-handoff') !== null",
            timeout=15.0,
            label="printer diagnostic HANDOFF_PREVIEW",
        )
        await cdp.exec_js(
            "document.querySelector('#ragResult .btn-direct-handoff').scrollIntoView({ block: 'center' })"
        )
        await cdp.screenshot(screenshots_dir / "01_user_dashboard_rag.png")
        record_step(
            "U2",
            "RAG guidance & printer diagnostic flow reaching HANDOFF_PREVIEW",
            {"screenshot": "01_user_dashboard_rag.png"},
        )

        # U3: Out-of-scope refusal
        cdp.current_phase = "U3"
        await cdp.click("#newChatBtn")
        await cdp.fill("#ragQuestion", "Hôm nay thời tiết thế nào?")
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelector('#ragResult .assistant-turn .rag-answer') !== null"
            " && !document.querySelector('#ragResult .assistant-turn .rag-answer').textContent.includes('Đang phân loại')",
            timeout=15.0,
            label="OOS refusal response",
        )
        oos_text = await cdp.eval(
            "document.querySelector('#ragResult .assistant-turn .rag-answer').textContent"
        )
        handoff_count = await cdp.eval(
            "document.querySelectorAll('#ragResult .btn-direct-handoff, #ragResult .btn-still-issue').length"
        )
        _check("ngoài phạm vi" in oos_text.lower(), f"Expected OOS refusal text, got: {oos_text!r}")
        _check(handoff_count == 0, f"Expected no handoff button on OOS, got {handoff_count}")
        record_step("U3", "Out-of-scope safe refusal with zero handoff button", {"answer": oos_text})

        # U4: T2 Ticket Handoff + PNG & TXT Attachments
        cdp.current_phase = "U4"
        await cdp.click("#newChatBtn")
        await cdp.fill("#ragQuestion", "Tôi cần xin cấp phần mềm ERP")
        await cdp.exec_js("document.getElementById('ragForm').requestSubmit()")
        await cdp.wait_for(
            "document.querySelector('#ragResult .btn-direct-handoff') !== null",
            timeout=15.0,
            label="ERP direct handoff button",
        )
        await cdp.click("#ragResult .btn-direct-handoff")
        await cdp.wait_for(
            "document.querySelector('#ragResult .assistant-ticket-preview button') !== null",
            timeout=10.0,
            label="handoff preview form",
        )
        await cdp.click("#ragResult .assistant-ticket-preview button")
        await cdp.wait_for(
            "document.querySelector('#ragResult .assistant-ticket-receipt') !== null",
            timeout=15.0,
            label="HD-XXXX receipt",
        )
        receipt_text = await cdp.eval(
            "document.querySelector('#ragResult .assistant-ticket-receipt').textContent"
        )
        _check("HD-" in receipt_text, f"Missing HD-XXXX receipt: {receipt_text!r}")

        # Navigate to ticket via "Ticket IT của tôi đến đâu?"
        await cdp.click("#ragResult .assistant-ticket-receipt .triage-action-buttons button")
        await cdp.wait_for(
            "document.querySelectorAll('#ticketList .ticket-card').length >= 1",
            timeout=15.0,
            label="focused ticket card rendered",
        )
        t2_ticket_id = int(
            await cdp.eval("document.querySelector('#ticketList .ticket-card').dataset.ticketId")
        )

        # Upload sample_error.png and sample_diag.txt
        png_file = fixtures_dir / "sample_error.png"
        txt_file = fixtures_dir / "sample_diag.txt"
        png_file.write_bytes(SYNTHETIC_PNG_BYTES)
        txt_file.write_text("OpsMind E2E synthetic diagnostic log UTF-8\n", encoding="utf-8")

        for upload_idx, fpath in enumerate((png_file, txt_file), start=1):
            await cdp.exec_js(
                f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
            )
            await cdp.upload_files(
                f'[data-ticket-id="{t2_ticket_id}"] .attachment-form input[type="file"]',
                [fpath],
            )
            await cdp.exec_js(
                f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .attachment-form').requestSubmit()"
            )
            await cdp.wait_for(
                f"document.querySelectorAll('[data-ticket-id=\"{t2_ticket_id}\"] .attachment-link').length === {upload_idx}",
                timeout=15.0,
                label=f"attachment {upload_idx} uploaded",
            )

        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        att_links = await cdp.eval(
            f"[...document.querySelectorAll('[data-ticket-id=\"{t2_ticket_id}\"] .attachment-link')].map(a => a.textContent)"
        )
        _check(len(att_links) == 2, f"Expected 2 attachment links, got {att_links}")

        # Click first attachment link and confirm HTTP 200 download in network log
        prev_resp_len = len(cdp.network_responses)
        await cdp.click(f'[data-ticket-id="{t2_ticket_id}"] .attachment-link')
        await asyncio.sleep(0.15)
        deadline = time.monotonic() + 10.0
        dl_status = None
        while time.monotonic() < deadline:
            for item in cdp.network_responses[prev_resp_len:]:
                if f"/tickets/{t2_ticket_id}/attachments/" in item["url"]:
                    dl_status = item["status"]
                    break
            if dl_status is not None:
                break
            await asyncio.sleep(0.1)
        _check(dl_status == 200, f"Attachment download HTTP status expected 200, got {dl_status}")

        await cdp.screenshot(screenshots_dir / "02_user_ticket_handoff_attachment.png")
        record_step(
            "U4",
            "Chat ticket handoff + PNG/TXT attachment upload & download HTTP 200",
            {
                "ticket_id": t2_ticket_id,
                "attachments": att_links,
                "download_status": dl_status,
                "screenshot": "02_user_ticket_handoff_attachment.png",
            },
        )

        # U5: P1 Security Incident Modal
        cdp.current_phase = "U5"
        await cdp.click("#openEmergencyModalBtn")
        await cdp.wait_for(
            "!document.getElementById('emergencyModal').classList.contains('hidden')",
            label="emergency modal open",
        )
        await cdp.fill(
            "#emergencyDescriptionInput",
            "Nghi ngờ máy trạm kết nối tới IP lạ và có cảnh báo giả mạo OTP.",
        )
        await cdp.exec_js("document.getElementById('emergencyTicketForm').requestSubmit()")
        await cdp.wait_for(
            "document.getElementById('emergencyMessage').textContent.includes('HD-')",
            timeout=15.0,
            label="P1 ticket receipt",
        )
        p1_msg = await cdp.eval("document.getElementById('emergencyMessage').textContent")
        await cdp.screenshot(screenshots_dir / "03_user_emergency_p1_modal.png")
        await cdp.click("#closeEmergencyModalBtn")
        await cdp.wait_for(
            "document.getElementById('emergencyModal').classList.contains('hidden')",
            label="emergency modal closed",
        )
        record_step(
            "U5",
            "P1 emergency security incident modal creates urgent ticket",
            {"message": p1_msg, "screenshot": "03_user_emergency_p1_modal.png"},
        )

        # U6: Profile Update + VI <-> EN Language Switch
        cdp.current_phase = "U6"
        await cdp.click("#userMenuBtn")
        await cdp.click("#openProfileBtn")
        await cdp.wait_for(
            "!document.getElementById('userProfileModal').classList.contains('hidden')",
            label="profile modal open",
        )
        await cdp.fill("#profileFullNameInput", "Nhân viên E2E")
        await cdp.fill("#profileEmailInput", "user@opsmind.internal")
        await cdp.fill("#profileDepartmentInput", "Kỹ thuật E2E")
        await cdp.fill("#profileCurrentPasswordInput", demo_user)
        await cdp.exec_js("document.getElementById('userProfileForm').requestSubmit()")
        await cdp.wait_for(
            "document.getElementById('userProfileMessage').classList.contains('success-message')",
            timeout=15.0,
            label="profile update saved",
        )
        await cdp.wait_for(
            "document.getElementById('userProfileModal').classList.contains('hidden')",
            timeout=5.0,
            label="profile modal auto-closed",
        )

        await cdp.click("#languageToggle")
        await cdp.wait_for(
            "document.documentElement.lang === 'en'",
            timeout=5.0,
            label="switched to English",
        )
        en_heading = await cdp.eval("document.getElementById('ticketHeading').textContent")
        _check(en_heading == "My requests", f"Expected English heading 'My requests', got {en_heading!r}")
        await cdp.click("#languageToggle")
        await cdp.wait_for(
            "document.documentElement.lang === 'vi'",
            timeout=5.0,
            label="switched back to Vietnamese",
        )
        record_step(
            "U6",
            "Profile update & VI <-> EN language toggle",
            {"en_ticket_heading": en_heading},
        )

        # A1: Logout user, login agent, filter queueFilter = unassigned
        cdp.current_phase = "A1"
        await _logout_ui(cdp)
        await _login_ui(cdp, demo_agent, demo_agent, "agent")
        await cdp.click('button.workspace-nav-button[data-view="tickets"]')
        await cdp.select("#queueFilter", "unassigned")
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"]') !== null",
            timeout=15.0,
            label="T2 ticket visible in unassigned queue",
        )
        record_step("A1", "Agent login & unassigned queue filter", {"ticket_id": t2_ticket_id})

        # A2: Assign to agent, comment, transition new -> in_progress -> resolved
        cdp.current_phase = "A2"
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.select(f'select[aria-label="Người xử lý ticket {t2_ticket_id}"]', demo_agent)
        await cdp.exec_js(
            f"""
            const card = document.querySelector('[data-ticket-id="{t2_ticket_id}"]');
            const btn = [...card.querySelectorAll('button')].find(b => b.textContent.includes('Giao cho IT'));
            btn.click();
            """
        )
        await cdp.select("#queueFilter", "mine")
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"]')?.textContent.includes('IT: {demo_agent}')",
            timeout=15.0,
            label="ticket assigned to agent",
        )

        # Post comment
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.fill(
            f'[data-ticket-id="{t2_ticket_id}"] .comment-form input[name="comment"]',
            "Đã kiểm tra cấu hình và xử lý xong.",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .comment-form').requestSubmit()"
        )
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .comment-item')?.textContent.includes('Đã kiểm tra cấu hình và xử lý xong.')",
            timeout=15.0,
            label="agent comment posted",
        )

        # Transition new -> in_progress
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.select(f'select[aria-label="Trạng thái ticket {t2_ticket_id}"]', "in_progress")
        await cdp.exec_js(
            f"""
            const card = document.querySelector('[data-ticket-id="{t2_ticket_id}"]');
            const btn = [...card.querySelectorAll('button')].find(b => b.textContent.includes('Cập nhật trạng thái'));
            btn.click();
            """
        )
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .tag-status-in_progress') !== null",
            timeout=15.0,
            label="status in_progress",
        )

        # Switch queueFilter to all so resolved ticket stays visible for screenshot
        await cdp.select("#queueFilter", "")
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details') !== null",
            timeout=15.0,
            label="ticket re-rendered under all queue",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.select(f'select[aria-label="Trạng thái ticket {t2_ticket_id}"]', "resolved")
        await cdp.exec_js(
            f"""
            const card = document.querySelector('[data-ticket-id="{t2_ticket_id}"]');
            const btn = [...card.querySelectorAll('button')].find(b => b.textContent.includes('Cập nhật trạng thái'));
            btn.click();
            """
        )
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .tag-status-resolved') !== null",
            timeout=15.0,
            label="status resolved",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.screenshot(screenshots_dir / "04_agent_queue_resolved.png")
        record_step(
            "A2",
            "Agent claim, comment, and FSM transition new -> in_progress -> resolved",
            {"ticket_id": t2_ticket_id, "screenshot": "04_agent_queue_resolved.png"},
        )

        # A3: Knowledge Reader Modal
        cdp.current_phase = "A3"
        await cdp.click('button.workspace-nav-button[data-view="knowledge"]')
        await cdp.wait_for(
            "document.querySelectorAll('#knowledgeList .knowledge-document').length > 0",
            timeout=15.0,
            label="knowledge list loaded",
        )
        await cdp.exec_js(
            """
            const btn = [...document.querySelectorAll('#knowledgeList button')]
              .find(b => b.textContent.includes('Xem hướng dẫn'));
            btn.click();
            """
        )
        await cdp.wait_for(
            "!document.getElementById('knowledgeReaderModal').classList.contains('hidden')"
            " && document.getElementById('knowledgeReaderContent').textContent.trim().length > 10",
            timeout=15.0,
            label="knowledge reader opened",
        )
        await cdp.click("#closeKnowledgeReader")
        await cdp.wait_for(
            "document.getElementById('knowledgeReaderModal').classList.contains('hidden')",
            label="knowledge reader closed",
        )
        record_step("A3", "Agent opened & closed Knowledge Runbook Reader modal")

        # U7: End-User CSAT 5-star rating on resolved ticket
        cdp.current_phase = "U7"
        await _logout_ui(cdp)
        await _login_ui(cdp, demo_user, demo_user, "user")
        await cdp.click('button.workspace-nav-button[data-view="tickets"]')
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"]') !== null",
            timeout=15.0,
            label="user sees resolved ticket",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.select(f'[data-ticket-id="{t2_ticket_id}"] .rating-form select[name="rating"]', "5")
        await cdp.fill(
            f'[data-ticket-id="{t2_ticket_id}"] .rating-form input[name="comment"]',
            "Hỗ trợ nhanh và chính xác.",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] .rating-form').requestSubmit()"
        )
        await cdp.wait_for(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"]')?.textContent.includes('Bạn đã đánh giá 5/5 sao')",
            timeout=15.0,
            label="CSAT 5/5 rendered",
        )
        await cdp.exec_js(
            f"document.querySelector('[data-ticket-id=\"{t2_ticket_id}\"] details.ticket-details').open = true"
        )
        await cdp.screenshot(screenshots_dir / "05_user_csat_rating.png")
        record_step(
            "U7",
            "End-User submitted 5-star CSAT rating on resolved ticket",
            {"ticket_id": t2_ticket_id, "screenshot": "05_user_csat_rating.png"},
        )

        # D1: Admin User Management & Account Audit Log (TD-04)
        cdp.current_phase = "D1"
        await _logout_ui(cdp)
        await _login_ui(cdp, demo_admin, demo_admin, "admin")
        await cdp.click('button.workspace-nav-button[data-view="users"]')
        await cdp.wait_for(
            "document.querySelectorAll('#adminUserList .admin-user-row').length >= 3",
            timeout=15.0,
            label="admin users loaded",
        )
        await cdp.fill("#newUserFullName", "E2E Staff Member")
        await cdp.fill("#newUsername", "e2e_staff")
        await cdp.fill("#newUserEmail", "e2e_staff@opsmind.internal")
        await cdp.fill("#newUserDepartment", "QA")
        await cdp.fill("#newUserPhone", "1099")
        # Synthetic test-only password for temporary E2E user inside isolated SQLite
        temp_staff_pw = "E2eStrongPass" + "2026!"
        await cdp.fill("#newUserPassword", temp_staff_pw)
        await cdp.select("#newUserRole", "user")
        await cdp.exec_js("document.getElementById('adminUserForm').requestSubmit()")
        await cdp.wait_for(
            "document.getElementById('adminUserList').textContent.includes('e2e_staff')",
            timeout=15.0,
            label="e2e_staff created",
        )

        # Change e2e_staff role to agent
        await cdp.select('select[aria-label="Vai trò e2e_staff"]', "agent")
        await cdp.exec_js(
            """
            const row = [...document.querySelectorAll('#adminUserList .admin-user-row')]
              .find(r => r.textContent.includes('e2e_staff'));
            const btn = [...row.querySelectorAll('button')].find(b => b.textContent.trim() === 'Lưu vai trò');
            btn.click();
            """
        )
        await cdp.wait_for(
            "document.querySelector('#accountAuditLogList [data-action=\"role_changed\"]') !== null",
            timeout=15.0,
            label="role_changed audit entry",
        )

        # Lock e2e_staff (is_active = false)
        await cdp.exec_js(
            """
            const row = [...document.querySelectorAll('#adminUserList .admin-user-row')]
              .find(r => r.textContent.includes('e2e_staff'));
            const btn = [...row.querySelectorAll('button')].find(b => b.textContent.trim() === 'Khóa');
            btn.click();
            """
        )
        await cdp.wait_for(
            "document.querySelector('#accountAuditLogList [data-action=\"active_status_changed\"]') !== null",
            timeout=15.0,
            label="active_status_changed audit entry",
        )
        audit_actions = await cdp.eval(
            "[...document.querySelectorAll('#accountAuditLogList .account-audit-row')].map(r => r.dataset.action)"
        )
        _check("account_created" in audit_actions, f"Missing account_created in {audit_actions}")
        _check("role_changed" in audit_actions, f"Missing role_changed in {audit_actions}")
        _check("active_status_changed" in audit_actions, f"Missing active_status_changed in {audit_actions}")
        await cdp.exec_js(
            "document.getElementById('accountAuditLogList').scrollIntoView({ block: 'center' })"
        )
        await cdp.screenshot(screenshots_dir / "06_admin_users_audit_log.png")
        record_step(
            "D1",
            "Admin user lifecycle + centralized Account Audit Log (TD-04)",
            {"audit_actions": audit_actions[:6], "screenshot": "06_admin_users_audit_log.png"},
        )

        # D2: Real-browser 401 Session-Expired UX (TD-04)
        cdp.current_phase = "D2"
        await cdp.click('button.workspace-nav-button[data-view="notifications"]')
        await cdp.wait_for(
            "document.getElementById('emailProviderName')?.textContent !== '—'",
            timeout=15.0,
            label="notifications panel loaded before revocation",
        )
        _revoke_epoch_in_sqlite(db_path, demo_admin)
        resp_before = len(cdp.network_responses)
        dialogs_before = len(cdp.dialogs)
        console_before = len(cdp.console_errors)

        await cdp.click("#refreshNotificationsBtn")
        await cdp.wait_for(
            "!document.getElementById('loginView').classList.contains('hidden')"
            " && document.getElementById('workspaceView').classList.contains('hidden')"
            " && localStorage.getItem('helpdesk-token') === null"
            " && document.getElementById('loginMessage').textContent.includes('hết hạn')",
            timeout=15.0,
            label="401 redirected cleanly to loginView",
        )
        seen_401 = any(
            item["status"] == 401 for item in cdp.network_responses[resp_before:]
        )
        _check(seen_401, "Expected HTTP 401 response in network telemetry during Step D2")
        _check(
            len(cdp.dialogs) == dialogs_before,
            f"Unexpected JS dialog during Step D2 401 handling: {cdp.dialogs[dialogs_before:]}",
        )
        _check(
            len(cdp.console_errors) == console_before,
            f"Unexpected console.error during Step D2 401 handling: {cdp.console_errors[console_before:]}",
        )
        login_msg = await cdp.eval("document.getElementById('loginMessage').textContent")
        await cdp.screenshot(screenshots_dir / "07_td04_session_expired_401.png")
        record_step(
            "D2",
            "Real-browser 401 session-expired UX: zero alert, zero console.error, token cleared, loginView shown",
            {
                "observed_401": seen_401,
                "login_message": login_msg,
                "screenshot": "07_td04_session_expired_401.png",
            },
        )

        # D3: Login back as admin -> create synthetic MD runbook as pending_review -> approve & publish
        cdp.current_phase = "D3"
        await _login_ui(cdp, demo_admin, demo_admin, "admin")
        await cdp.click('button.workspace-nav-button[data-view="knowledge"]')
        await cdp.wait_for(
            "document.querySelectorAll('#knowledgeList .knowledge-document').length > 0",
            timeout=15.0,
            label="knowledge panel loaded",
        )
        await cdp.click("#openCreateKnowledgeBtn")
        await cdp.wait_for(
            "!document.getElementById('knowledgeEditorModal').classList.contains('hidden')",
            label="knowledge editor modal open",
        )
        kb_title = "Runbook kiểm thử E2E VPN"
        await cdp.fill("#editDocTitle", kb_title)
        await cdp.select("#editDocCategory", "network")
        await cdp.fill("#editDocTags", "e2e, vpn, test")
        await cdp.select("#editDocStatus", "pending_review")
        await cdp.fill(
            "#editDocContent",
            "# Runbook kiểm thử E2E VPN\n\n## 1. Mô tả\nHướng dẫn tổng hợp phục vụ kiểm thử E2E.\n\n## 2. Xử lý\n1. Kiểm tra chứng chỉ.\n2. Kết nối lại client.\n",
        )
        await cdp.exec_js("document.getElementById('knowledgeEditorForm').requestSubmit()")
        await cdp.wait_for(
            "document.getElementById('knowledgeEditorModal').classList.contains('hidden')",
            timeout=15.0,
            label="knowledge editor closed after save",
        )
        await cdp.wait_for(
            f"[...document.querySelectorAll('#knowledgeList .knowledge-document')].some(r => r.textContent.includes({json.dumps(kb_title)}))",
            timeout=15.0,
            label="new pending_review doc visible",
        )
        await cdp.exec_js(
            f"""
            const row = [...document.querySelectorAll('#knowledgeList .knowledge-document')]
              .find(r => r.textContent.includes({json.dumps(kb_title)}));
            const btn = [...row.querySelectorAll('button')].find(b => b.textContent.includes('Duyệt & Xuất bản'));
            btn.click();
            """
        )
        await cdp.wait_for(
            f"""
            (() => {{
              const row = [...document.querySelectorAll('#knowledgeList .knowledge-document')]
                .find(r => r.textContent.includes({json.dumps(kb_title)}));
              return row && row.querySelector('.tag-status-published') !== null;
            }})()
            """,
            timeout=15.0,
            label="KB doc approved & published",
        )
        await cdp.screenshot(screenshots_dir / "08_admin_kb_published.png")
        record_step(
            "D3",
            "Admin created synthetic runbook as pending_review and approved/published it",
            {"title": kb_title, "screenshot": "08_admin_kb_published.png"},
        )

        # D4: Analytics Dashboard & Notifications
        cdp.current_phase = "D4"
        await cdp.click('button.workspace-nav-button[data-view="dashboard"]')
        await cdp.wait_for(
            "Number(document.getElementById('statTotal').textContent) >= 2",
            timeout=15.0,
            label="dashboard analytics stats populated",
        )
        stat_total = await cdp.eval("document.getElementById('statTotal').textContent")
        stat_self = await cdp.eval("document.getElementById('statSelfService').textContent")
        stat_rating = await cdp.eval("document.getElementById('statRating').textContent")

        await cdp.click('button.workspace-nav-button[data-view="notifications"]')
        await cdp.wait_for(
            "document.getElementById('serviceStateLabel').classList.contains('service-state-ok')"
            " && document.getElementById('emailProviderName').textContent !== '—'",
            timeout=15.0,
            label="notifications view ready",
        )
        service_state = await cdp.eval("document.getElementById('serviceStateText').textContent")
        tg_badge = await cdp.eval("document.getElementById('telegramStatusBadge').textContent")
        email_badge = await cdp.eval("document.getElementById('emailStatusBadge').textContent")
        await cdp.screenshot(screenshots_dir / "09_admin_dashboard_notifications.png")
        record_step(
            "D4",
            "Admin verified Analytics Dashboard stats and Notifications status",
            {
                "stat_total": stat_total,
                "stat_self_service": stat_self,
                "stat_rating": stat_rating,
                "service_state": service_state,
                "telegram_badge": tg_badge,
                "email_badge": email_badge,
                "screenshot": "09_admin_dashboard_notifications.png",
            },
        )
    finally:
        with suppress(Exception):
            await cdp.send("Browser.close")
        await cdp.close()

    unexpected_dialogs = [d for d in cdp.dialogs if not d["expected"]]
    _check(not cdp.console_errors, f"Console errors observed: {cdp.console_errors}")
    _check(not cdp.page_errors, f"Uncaught JS page errors observed: {cdp.page_errors}")
    _check(not cdp.http_5xx, f"HTTP 5xx responses observed: {cdp.http_5xx}")
    _check(not unexpected_dialogs, f"Unexpected JS dialogs observed: {unexpected_dialogs}")

    return {
        "generated_at_utc": _utc_now(),
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "demo_mode": True,
            "database": "isolated_sqlite",
        },
        "ok": True,
        "steps_passed": len(steps),
        "steps": steps,
        "telemetry": {
            "console_errors": cdp.console_errors,
            "page_errors": cdp.page_errors,
            "http_5xx": cdp.http_5xx,
            "unexpected_dialogs": unexpected_dialogs,
            "total_network_responses": len(cdp.network_responses),
        },
    }


def run_local_e2e(screenshots_dir: Path) -> dict[str, Any]:
    browser_exe, browser_kind = find_browser_binary()
    if not browser_exe:
        raise RuntimeError("No headless Chrome/Edge browser executable found.")
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="opsmind_e2e_", ignore_cleanup_errors=True) as tmp_raw:
        tmp_dir = Path(tmp_raw)
        browser_profile = tmp_dir / "chrome_profile"
        fixtures_dir = tmp_dir / "fixtures"
        browser_profile.mkdir(parents=True, exist_ok=True)
        fixtures_dir.mkdir(parents=True, exist_ok=True)
        with launch_isolated_server(tmp_dir) as (base_url, db_path):
            with launch_headless_browser(browser_exe, browser_profile) as ws_url:
                result = asyncio.run(
                    _run_local_journey(base_url, db_path, screenshots_dir, ws_url, fixtures_dir)
                )
    result["browser"] = {"kind": browser_kind, "executable_name": Path(browser_exe).name}
    return result


async def _check_render_browser_load(render_url: str, ws_url: str) -> dict[str, Any]:
    cdp = CDPSession(ws_url)
    await cdp.connect()
    try:
        cdp.current_phase = "render_public_load"
        await cdp.navigate(render_url)
        await cdp.wait_for(
            "!document.getElementById('loginView').classList.contains('hidden')",
            timeout=25.0,
            label="Render loginView visible",
        )
        title = await cdp.eval("document.title")
        lang = await cdp.eval("document.documentElement.lang")
        demo_visible = await cdp.eval(
            "!document.getElementById('demoCredentials')?.classList.contains('hidden')"
        )
    finally:
        with suppress(Exception):
            await cdp.send("Browser.close")
        await cdp.close()
    return {
        "title": title,
        "html_lang": lang,
        "demo_credentials_visible": bool(demo_visible),
        "console_errors": cdp.console_errors,
        "page_errors": cdp.page_errors,
        "http_5xx": cdp.http_5xx,
        "unexpected_dialogs": [d for d in cdp.dialogs if not d["expected"]],
    }


def _timed_get(client: httpx.Client, path: str, headers: dict[str, str] | None = None) -> tuple[dict[str, Any], httpx.Response]:
    started = time.perf_counter()
    resp = client.get(path, headers=headers)
    ms = round((time.perf_counter() - started) * 1000, 2)
    return {
        "method": "GET",
        "path": path,
        "status_code": resp.status_code,
        "latency_ms": ms,
        "payload_bytes": len(resp.content),
    }, resp


def run_render_readonly(base_url: str = DEFAULT_RENDER_URL) -> dict[str, Any]:
    """Strictly read-only Render Live verification (zero Neon DB writes, zero POST /rag/ask)."""
    base_url = base_url.rstrip("/")
    report: dict[str, Any] = {
        "generated_at_utc": _utc_now(),
        "base_url": base_url,
        "strict_read_only": True,
        "write_endpoints_blocked": [
            "POST /tickets",
            "POST /admin/users",
            "POST /tickets/*/attachments",
            "POST /knowledge",
            "POST /rag/feedback",
            "POST /rag/ask (calls store.save_chat_exchange -> writes Neon DB)",
        ],
        "rag_ask_skipped_for_zero_write": True,
        "post_fix_render_comparison_pending_user_deploy": True,
    }

    with httpx.Client(base_url=base_url, timeout=60.0, trust_env=True) as client:
        root_probe, root_resp = _timed_get(client, "/")
        appjs_probe, appjs_resp = _timed_get(client, "/static/app.js")
        config_probe, config_resp = _timed_get(client, "/config")
        health_probe, health_resp = _timed_get(client, "/health")
        openapi_probe, openapi_resp = _timed_get(client, "/openapi.json")

        config_json = config_resp.json() if config_resp.status_code == 200 else {}
        health_json = health_resp.json() if health_resp.status_code == 200 else {}
        openapi_json = openapi_resp.json() if openapi_resp.status_code == 200 else {}

        report["public_http_checks"] = {
            "cold_or_initial_root": root_probe,
            "static_app_js": {
                **appjs_probe,
                "sha256": hashlib.sha256(appjs_resp.content).hexdigest(),
                "last_modified": appjs_resp.headers.get("last-modified"),
            },
            "config": {**config_probe, "body": config_json},
            "health": {**health_probe, "body": health_json},
            "openapi": {
                **openapi_probe,
                "path_count": len(openapi_json.get("paths", {})),
            },
            "root_last_modified": root_resp.headers.get("last-modified"),
        }

        browser_exe, browser_kind = find_browser_binary()
        if browser_exe:
            with tempfile.TemporaryDirectory(prefix="opsmind_render_cdp_", ignore_cleanup_errors=True) as tmp_raw:
                with launch_headless_browser(browser_exe, Path(tmp_raw)) as ws_url:
                    browser_check = asyncio.run(_check_render_browser_load(base_url + "/", ws_url))
                    browser_check["browser"] = {"kind": browser_kind, "executable_name": Path(browser_exe).name}
                    report["browser_public_load"] = browser_check
        else:
            report["browser_public_load"] = {"skipped": True, "reason": "No local browser found"}

        demo_mode = bool(config_json.get("demo_mode"))
        env_password = os.getenv("OPSMIND_BENCHMARK_PASSWORD", "").strip()
        env_username = os.getenv("OPSMIND_BENCHMARK_USERNAME", "thinh").strip() or "thinh"

        if demo_mode or env_password:
            login_user = env_username if env_password else "user"
            login_pass = env_password if env_password else "user"
            started = time.perf_counter()
            login_resp = client.post(
                "/auth/login",
                json={"username": login_user, "password": login_pass},
            )
            login_ms = round((time.perf_counter() - started) * 1000, 2)
            if login_resp.status_code != 200:
                report["authenticated_readonly_checks"] = {
                    "executed": False,
                    "reason": f"POST /auth/login returned HTTP {login_resp.status_code}",
                    "login_latency_ms": login_ms,
                }
            else:
                token = login_resp.json()["token"]
                auth_headers = {"Authorization": f"Bearer {token}"}
                me_probe, _ = _timed_get(client, "/auth/me", auth_headers)
                kb_probe, kb_resp = _timed_get(client, "/knowledge?status=published", auth_headers)
                kb_docs = kb_resp.json() if kb_resp.status_code == 200 else []
                kb_single_probe = None
                if kb_docs:
                    slug = kb_docs[0].get("slug") or kb_docs[0].get("source")
                    if slug:
                        kb_single_probe, _ = _timed_get(client, f"/knowledge/{slug}", auth_headers)
                sessions_probe, sessions_resp = _timed_get(client, "/rag/sessions", auth_headers)

                # Warmup + n=5 baseline read-only GET /tickets
                warmup_probe, warmup_resp = _timed_get(client, "/tickets", auth_headers)
                tickets_samples: list[dict[str, Any]] = []
                for _ in range(5):
                    rec, _ = _timed_get(client, "/tickets", auth_headers)
                    tickets_samples.append(rec)
                latencies = [float(s["latency_ms"]) for s in tickets_samples]

                ticket_detail_probe = None
                if warmup_resp.status_code == 200:
                    tlist = warmup_resp.json()
                    if tlist:
                        tid = tlist[0]["id"]
                        ticket_detail_probe, _ = _timed_get(client, f"/tickets/{tid}", auth_headers)

                report["authenticated_readonly_checks"] = {
                    "executed": True,
                    "username": login_user,
                    "auth_mode": "env_password" if env_password else "demo_mode",
                    "login_latency_ms": login_ms,
                    "auth_me": me_probe,
                    "knowledge_published": {**kb_probe, "count": len(kb_docs)},
                    "knowledge_detail": kb_single_probe,
                    "rag_sessions": {
                        **sessions_probe,
                        "count": len(sessions_resp.json()) if sessions_resp.status_code == 200 else None,
                    },
                    "tickets_warmup": warmup_probe,
                    "tickets_warm_samples": tickets_samples,
                    "tickets_warm_summary": {
                        "n": len(latencies),
                        "min_ms": round(min(latencies), 2),
                        "median_ms": round(statistics.median(latencies), 2),
                        "mean_ms": round(statistics.mean(latencies), 2),
                        "max_ms": round(max(latencies), 2),
                    },
                    "ticket_detail_sample": ticket_detail_probe,
                }
        else:
            report["authenticated_readonly_checks"] = {
                "executed": False,
                "reason": (
                    "Render /config reports demo_mode=false and OPSMIND_BENCHMARK_PASSWORD is not set; "
                    "skipped authenticated Render checks without guessing credentials."
                ),
            }

    return report


def write_manifest(output_dir: Path) -> Path:
    entries: dict[str, dict[str, Any]] = {}
    for file_path in sorted(output_dir.rglob("*")):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(output_dir).as_posix()
        if rel == "MANIFEST_SHA256.json":
            continue
        raw = file_path.read_bytes()
        entries[rel] = {
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    manifest_path = output_dir / "MANIFEST_SHA256.json"
    manifest_path.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=("local", "render", "all", "manifest"),
        default="all",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "docs" / "verification" / "2026-12-05",
    )
    parser.add_argument(
        "--screenshots-dir",
        type=Path,
        default=None,
    )
    parser.add_argument("--render-url", default=DEFAULT_RENDER_URL)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir = args.screenshots_dir or (output_dir / "screenshots")

    if args.mode in ("local", "all"):
        e2e_report = run_local_e2e(screenshots_dir)
        (output_dir / "e2e-results.json").write_text(
            json.dumps(e2e_report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"[local-e2e] PASS: {e2e_report['steps_passed']} steps, "
            f"console_errors=0, page_errors=0, http_5xx=0"
        )

    if args.mode in ("render", "all"):
        render_report = run_render_readonly(args.render_url)
        (output_dir / "render-readonly.json").write_text(
            json.dumps(render_report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"[render-readonly] root={render_report['public_http_checks']['cold_or_initial_root']['status_code']}, "
            f"auth_executed={render_report['authenticated_readonly_checks']['executed']}"
        )

    manifest_path = write_manifest(output_dir)
    print(f"Updated {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
