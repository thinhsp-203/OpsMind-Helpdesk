from __future__ import annotations

import contextlib
import hashlib
import hmac
import json
import logging
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import psycopg

from app import postgres

from app.config import (
    ALLOW_DEMO_CREDENTIALS,
    DATABASE_URL,
    DATABASE_PATH,
    DEMO_MODE,
    INITIAL_ADMIN_PASSWORD,
    INITIAL_ADMIN_USERNAME,
)

logger = logging.getLogger(__name__)

MIN_PASSWORD_LENGTH = 12
PRIORITY_HOURS = {"low": 48, "medium": 24, "high": 8, "urgent": 2}
TRANSITIONS = {
    "new": {"in_progress"},
    "in_progress": {"pending_waiting_user", "resolved", "escalated"},
    "pending_waiting_user": {"in_progress"},
    "resolved": {"in_progress", "closed"},
    "escalated": {"in_progress"},
    "closed": set(),
}
PASSWORD_ITERATIONS = 180_000
_database_path = Path(DATABASE_PATH)
_database_url = DATABASE_URL
DatabaseError = (sqlite3.Error, psycopg.Error)
DatabaseIntegrityError = (sqlite3.IntegrityError, psycopg.IntegrityError)


class _PostgresConnection:
    def __init__(self, lease: contextlib.AbstractContextManager[psycopg.Connection]) -> None:
        self._lease = lease
        self._connection = lease.__enter__()

    def __enter__(self) -> "_PostgresConnection":
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self._lease.__exit__(exc_type, exc, traceback)

    def execute(self, query: str, parameters: tuple[Any, ...] = ()) -> psycopg.Cursor:
        return self._connection.execute(query.replace("?", "%s"), parameters)

    def executemany(
        self, query: str, parameters: list[tuple[Any, ...]]
    ) -> psycopg.Cursor:
        return self._connection.cursor().executemany(query.replace("?", "%s"), parameters)

    def executescript(self, script: str) -> None:
        for statement in script.split(";"):
            if statement.strip():
                self.execute(statement)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect() -> sqlite3.Connection | _PostgresConnection:
    if _database_url:
        url = _database_url.replace("postgres://", "postgresql://", 1)
        if "@localhost:" in url:
            url = url.replace("@localhost:", "@127.0.0.1:")
        if "neon.tech" in url and "sslmode=" not in url:
            separator = "&" if "?" in url else "?"
            url = f"{url}{separator}sslmode=require"
        return _PostgresConnection(postgres.connection(url))
    _database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(_database_path, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def check_database() -> None:
    with _connect() as connection:
        connection.execute("SELECT 1").fetchone()


def close_database_pool() -> None:
    postgres.close_pool()


def _password_hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    if not isinstance(password, str) or not isinstance(encoded, str):
        return False
    try:
        parts = encoded.split("$", 2)
        if len(parts) != 3:
            return False
        algorithm, salt_hex, digest_hex = parts
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = _password_hash(password, bytes.fromhex(salt_hex)).split("$", 2)[2]
        return hmac.compare_digest(candidate, digest_hex)
    except (ValueError, TypeError):
        return False



def _slugify(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.lower())
    normalized = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
    normalized = normalized.replace("đ", "d")
    slug = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")[:64]
    return slug or "runbook"


def _escape_like(text: str) -> str:
    """Escape các ký tự đại diện wildcard (%) và (_) trong truy vấn SQL LIKE."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


_BUILTIN_REVIEWER_SECTION_RE = re.compile(
    r"(?im)^##\s+Phê duyệt chuyên môn\b(.*?)(?=^##\s+|\Z)",
    re.S | re.M,
)
_BUILTIN_REVIEWER_LINE_RE = re.compile(
    r"(?im)^[-*]?\s*(?:\*\*)?Người duyệt(?:\s+chuyên\s+môn)?(?:\s*\([^)]*\))?\s*:?(?:\*\*)?\s*:?\s*(.+?)\s*$"
)
_BUILTIN_REVIEWER_PLACEHOLDERS = {
    "null",
    "none",
    "chưa duyệt",
    "chua duyet",
    "-",
    "n/a",
    "tbd",
}


def _extract_builtin_reviewer(content: str) -> str | None:
    """Extract reviewer identity from a built-in Markdown runbook's approval section."""
    content = unicodedata.normalize("NFC", content)
    section_match = _BUILTIN_REVIEWER_SECTION_RE.search(content)
    if not section_match:
        return None
    line_match = _BUILTIN_REVIEWER_LINE_RE.search(section_match.group(1))
    if not line_match:
        return None
    cleaned = line_match.group(1).strip(" \t\r\n*")
    cleaned = re.sub(r"\s*\([^)]*\)\s*", " ", cleaned).strip(" \t\r\n*")
    if not cleaned or cleaned.startswith("[") or cleaned.lower() in _BUILTIN_REVIEWER_PLACEHOLDERS:
        return None
    normalized = unicodedata.normalize("NFKD", cleaned.lower())
    normalized = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
    normalized = " ".join(normalized.replace("đ", "d").split())
    if normalized == "pham duc trung":
        return "trung"
    return cleaned


def seed_builtin_knowledge(
    connection: sqlite3.Connection | _PostgresConnection,
    *,
    knowledge_dir: Path | None = None,
) -> None:
    """Insert missing defaults; the publication database owns existing content.

    Packaged updates must be reviewed and saved through the versioned KB workflow,
    never silently applied during startup (including to pending or archived rows).
    """
    target_dir = knowledge_dir if knowledge_dir is not None else Path(__file__).resolve().parent.parent / "data" / "knowledge"
    if not target_dir.is_dir():
        return

    from app.rag import CATEGORY_BY_SOURCE

    category_map = CATEGORY_BY_SOURCE
    now = _now()
    for path in sorted(target_dir.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        heading = re.search(r"(?m)^#\s+(.+?)\s*$", content)
        title = heading.group(1).strip() if heading else path.stem.replace("_", " ").title()
        category = category_map.get(path.name, "general")
        tags = f"{category}, runbook"
        existing = connection.execute(
            "SELECT id, content FROM knowledge_documents WHERE slug = ?",
            (path.name,),
        ).fetchone()
        if existing:
            continue
        reviewer = _extract_builtin_reviewer(content)
        approved_at = now if reviewer is not None else None
        connection.execute(
            """
            INSERT INTO knowledge_documents
                (slug, title, category, tags, content, status, author, reviewer, approved_at, created_at, updated_at, is_builtin)
            VALUES (?, ?, ?, ?, ?, 'published', 'admin', ?, ?, ?, ?, 1)
            """,
            (path.name, title, category, tags, content, reviewer, approved_at, now, now),
        )
        doc_row = connection.execute(
            "SELECT id FROM knowledge_documents WHERE slug = ?",
            (path.name,),
        ).fetchone()
        if doc_row:
            connection.execute(
                """
                INSERT INTO knowledge_versions
                    (document_id, version_number, title, category, tags, content, change_summary, author, created_at)
                VALUES (?, 1, ?, ?, ?, ?, 'Khởi tạo từ runbook mặc định', 'admin', ?)
                """,
                (doc_row["id"], title, category, tags, content, now),
            )

ANONYMIZED_USER = "Người dùng đã xóa"
SYSTEM_USER = "system"


def _ensure_anonymized_user(connection) -> str:
    row = connection.execute(
        "SELECT username FROM users WHERE username = ?",
        (ANONYMIZED_USER,),
    ).fetchone()
    if not row:
        connection.execute(
            "INSERT INTO users (username, password_hash, role, full_name, is_active, is_deleted, session_epoch) "
            "VALUES (?, '!', 'user', 'Người dùng đã xóa', 0, 1, ?)",
            (ANONYMIZED_USER, secrets.token_hex(32)),
        )
    return ANONYMIZED_USER


def _ensure_system_user(connection) -> str:
    row = connection.execute(
        "SELECT username FROM users WHERE username = ?",
        (SYSTEM_USER,),
    ).fetchone()
    if not row:
        connection.execute(
            "INSERT INTO users (username, password_hash, role, full_name, is_active, is_deleted, session_epoch) "
            "VALUES (?, '!', 'user', 'Hệ thống', 0, 1, ?)",
            (SYSTEM_USER, secrets.token_hex(32)),
        )
    return SYSTEM_USER


INSECURE_ADMIN_PASSWORDS: set[str] = {
    "adminsecurepassword123!",
    "admin12345678!",
    "password123456!",
    "changeme123456!",
    "opsmindadmin2026!",
}


def _ensure_session_epochs(connection) -> None:
    # Conditional initialization is safe across concurrent initializers and never
    # resets epochs already used by live sessions.
    rows = connection.execute("SELECT username FROM users WHERE session_epoch = ''").fetchall()
    for row in rows:
        connection.execute("UPDATE users SET session_epoch = ? WHERE username = ? AND session_epoch = ''",
                           (secrets.token_hex(32), row["username"]))


def initialize_store() -> None:
    with _connect() as connection:
        schema = """
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'agent', 'admin')),
                full_name TEXT NOT NULL DEFAULT '',
                email TEXT NOT NULL DEFAULT '',
                department TEXT NOT NULL DEFAULT '',
                phone TEXT NOT NULL DEFAULT '',
                is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
                password_changed_at TEXT,
                session_epoch TEXT NOT NULL DEFAULT '',
                force_password_change INTEGER NOT NULL DEFAULT 0 CHECK (force_password_change IN (0, 1))
            );
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
                requester TEXT NOT NULL REFERENCES users(username),
                assignee TEXT REFERENCES users(username),
                status TEXT NOT NULL CHECK (
                    status IN ('new', 'in_progress', 'pending_waiting_user', 'resolved', 'closed', 'escalated')
                ),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                sla_deadline TEXT NOT NULL,
                archived_at TEXT
            );
            CREATE TABLE IF NOT EXISTS ticket_requests (
                requester TEXT NOT NULL REFERENCES users(username) ON DELETE CASCADE,
                request_key TEXT NOT NULL,
                ticket_id INTEGER REFERENCES tickets(id) ON DELETE CASCADE,
                PRIMARY KEY (requester, request_key)
            );
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
                author TEXT NOT NULL REFERENCES users(username),
                comment TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
                actor TEXT NOT NULL REFERENCES users(username),
                event TEXT NOT NULL,
                from_status TEXT,
                to_status TEXT,
                details TEXT NOT NULL DEFAULT '',
                timestamp TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS ticket_attachments (
                id TEXT PRIMARY KEY,
                ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                content_type TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                uploaded_by TEXT NOT NULL REFERENCES users(username),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES users(username),
                created_at TEXT NOT NULL,
                last_message_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS assistant_incidents (
                session_id TEXT PRIMARY KEY REFERENCES chat_sessions(id) ON DELETE CASCADE,
                context TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS ticket_request_payloads (
                requester TEXT NOT NULL,
                request_key TEXT NOT NULL,
                payload TEXT NOT NULL,
                PRIMARY KEY (requester, request_key),
                FOREIGN KEY (requester, request_key) REFERENCES ticket_requests(requester, request_key) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                sources TEXT NOT NULL DEFAULT '[]',
                feedback TEXT CHECK (feedback IN ('up', 'down') OR feedback IS NULL),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS knowledge_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL CHECK (category IN ('network', 'hardware', 'software', 'security', 'general')),
                tags TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('draft', 'pending_review', 'approved', 'published', 'archived')),
                author TEXT NOT NULL DEFAULT 'admin',
                reviewer TEXT,
                approved_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                is_builtin INTEGER NOT NULL DEFAULT 0 CHECK (is_builtin IN (0, 1)),
                pending_revision TEXT
            );
            CREATE TABLE IF NOT EXISTS knowledge_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL REFERENCES knowledge_documents(id) ON DELETE CASCADE,
                version_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL,
                change_summary TEXT NOT NULL DEFAULT '',
                author TEXT NOT NULL DEFAULT 'admin',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL REFERENCES users(username) ON DELETE CASCADE,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TEXT NOT NULL,
                used INTEGER NOT NULL DEFAULT 0 CHECK (used IN (0, 1)),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS rate_limit_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT NOT NULL,
                attempt_time REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS account_audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                target_user TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '{}',
                timestamp TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_tickets_requester ON tickets(requester);
            CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
            CREATE INDEX IF NOT EXISTS idx_comments_ticket ON comments(ticket_id);
            CREATE INDEX IF NOT EXISTS idx_audit_ticket ON audit_logs(ticket_id);
            CREATE INDEX IF NOT EXISTS idx_attachments_ticket ON ticket_attachments(ticket_id);
            CREATE INDEX IF NOT EXISTS idx_chat_sessions_user ON chat_sessions(user_id, last_message_at);
            CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id, id);
            CREATE INDEX IF NOT EXISTS idx_knowledge_documents_slug ON knowledge_documents(slug);
            CREATE INDEX IF NOT EXISTS idx_knowledge_documents_status ON knowledge_documents(status);
            CREATE INDEX IF NOT EXISTS idx_knowledge_documents_category ON knowledge_documents(category);
            CREATE INDEX IF NOT EXISTS idx_knowledge_versions_doc ON knowledge_versions(document_id, version_number);
            CREATE INDEX IF NOT EXISTS idx_reset_token_hash ON password_reset_tokens(token_hash);
            CREATE INDEX IF NOT EXISTS idx_reset_user ON password_reset_tokens(username);
            CREATE INDEX IF NOT EXISTS idx_rate_limit_attempts_key_time ON rate_limit_attempts(key, attempt_time);
            CREATE INDEX IF NOT EXISTS idx_account_audit_target ON account_audit_logs(target_user, id);
            CREATE INDEX IF NOT EXISTS idx_account_audit_timestamp ON account_audit_logs(timestamp);
            """
        if _database_url:
            schema = schema.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
        connection.executescript(schema)
        try:
            connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS uq_knowledge_document_version "
                               "ON knowledge_versions(document_id, version_number)")
        except DatabaseIntegrityError as exc:
            raise RuntimeError("AUD-23: duplicate KB version numbers; stop and reconcile history before migration") from exc
        if _database_url:
            for table, column, definition in (
                ("tickets", "archived_at", "TEXT"),
                ("tickets", "resolved_at", "TEXT"),
                ("tickets", "closed_at", "TEXT"),
                ("tickets", "rating", "INTEGER"),
                ("tickets", "rating_comment", "TEXT"),
                ("tickets", "p1_acknowledged_by", "TEXT REFERENCES users(username)"),
                ("tickets", "p1_acknowledged_at", "TEXT"),
                ("users", "full_name", "TEXT NOT NULL DEFAULT ''"),
                ("users", "email", "TEXT NOT NULL DEFAULT ''"),
                ("users", "department", "TEXT NOT NULL DEFAULT ''"),
                ("users", "phone", "TEXT NOT NULL DEFAULT ''"),
                ("users", "is_active", "INTEGER NOT NULL DEFAULT 1"),
                ("users", "is_deleted", "INTEGER NOT NULL DEFAULT 0"),
                ("users", "password_changed_at", "TEXT"),
                ("users", "session_epoch", "TEXT NOT NULL DEFAULT ''"),
                ("users", "force_password_change", "INTEGER NOT NULL DEFAULT 0"),
                ("knowledge_documents", "is_builtin", "INTEGER NOT NULL DEFAULT 0"),
                ("knowledge_documents", "pending_revision", "TEXT"),
            ):
                connection.execute(
                    f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {column} {definition}"
                )
        else:
            ticket_columns = {
                row["name"] for row in connection.execute("PRAGMA table_info(tickets)").fetchall()
            }
            if "archived_at" not in ticket_columns:
                connection.execute("ALTER TABLE tickets ADD COLUMN archived_at TEXT")
            user_columns = {
                row["name"] for row in connection.execute("PRAGMA table_info(users)").fetchall()
            }
            for column, definition in (
                ("full_name", "TEXT NOT NULL DEFAULT ''"),
                ("email", "TEXT NOT NULL DEFAULT ''"),
                ("department", "TEXT NOT NULL DEFAULT ''"),
                ("phone", "TEXT NOT NULL DEFAULT ''"),
                ("is_active", "INTEGER NOT NULL DEFAULT 1"),
                ("is_deleted", "INTEGER NOT NULL DEFAULT 0"),
                ("password_changed_at", "TEXT"),
                ("session_epoch", "TEXT NOT NULL DEFAULT ''"),
                ("force_password_change", "INTEGER NOT NULL DEFAULT 0"),
            ):
                if column not in user_columns:
                    connection.execute(
                        f"ALTER TABLE users ADD COLUMN {column} {definition}"  # noqa: S608
                    )
            for column, definition in (
                ("resolved_at", "TEXT"),
                ("closed_at", "TEXT"),
                ("rating", "INTEGER"),
                ("rating_comment", "TEXT"),
                ("p1_acknowledged_by", "TEXT REFERENCES users(username)"),
                ("p1_acknowledged_at", "TEXT"),
            ):
                if column not in ticket_columns:
                    connection.execute(
                        f"ALTER TABLE tickets ADD COLUMN {column} {definition}"  # noqa: S608
                    )
            kb_columns = {
                row["name"] for row in connection.execute("PRAGMA table_info(knowledge_documents)").fetchall()
            }
            if "pending_revision" not in kb_columns:
                connection.execute("ALTER TABLE knowledge_documents ADD COLUMN pending_revision TEXT")
            ticket_schema = connection.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'tickets'"
            ).fetchone()[0]
            if "pending_waiting_user" not in ticket_schema:
                connection.execute("PRAGMA foreign_keys = OFF")
                connection.executescript(
                    """
                CREATE TABLE tickets_replacement (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
                    requester TEXT NOT NULL REFERENCES users(username),
                    assignee TEXT REFERENCES users(username),
                    status TEXT NOT NULL CHECK (
                        status IN ('new', 'in_progress', 'pending_waiting_user', 'resolved', 'closed', 'escalated')
                    ),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    sla_deadline TEXT NOT NULL,
                    archived_at TEXT,
                    resolved_at TEXT,
                    closed_at TEXT,
                    rating INTEGER,
                    rating_comment TEXT
                );
                INSERT INTO tickets_replacement
                    (id, title, description, category, priority, requester, assignee, status,
                     created_at, updated_at, sla_deadline, archived_at, resolved_at, closed_at,
                     rating, rating_comment)
                SELECT id, title, description, category, priority, requester, assignee, status,
                       created_at, updated_at, sla_deadline, archived_at, resolved_at, closed_at,
                       rating, rating_comment
                FROM tickets;
                DROP TABLE tickets;
                ALTER TABLE tickets_replacement RENAME TO tickets;
                CREATE INDEX IF NOT EXISTS idx_tickets_requester ON tickets(requester);
                CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
                    """
                )
                connection.execute("PRAGMA foreign_keys = ON")
        if (
            INITIAL_ADMIN_USERNAME
            and len(INITIAL_ADMIN_PASSWORD) >= MIN_PASSWORD_LENGTH
            and INITIAL_ADMIN_PASSWORD.lower() not in INSECURE_ADMIN_PASSWORDS
            and INITIAL_ADMIN_USERNAME.lower() != INITIAL_ADMIN_PASSWORD.lower()
        ):
            existing_admin = connection.execute(
                "SELECT password_hash FROM users WHERE username = ?",
                (INITIAL_ADMIN_USERNAME,),
            ).fetchone()
            if not existing_admin:
                connection.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
                    (INITIAL_ADMIN_USERNAME, _password_hash(INITIAL_ADMIN_PASSWORD)),
                )
                logger.info("Created initial admin account '%s'.", INITIAL_ADMIN_USERNAME)
            else:
                logger.debug("Admin user '%s' already exists; preserving existing credentials.", INITIAL_ADMIN_USERNAME)

        if not DEMO_MODE:
            demo_credentials = {"user": "user", "agent": "agent", "admin": "admin"}
            existing_demo_users = connection.execute(
                "SELECT username, password_hash FROM users WHERE username IN (?, ?, ?)",
                tuple(demo_credentials),
            ).fetchall()
            if any(
                verify_password(demo_credentials[row["username"]], row["password_hash"])
                for row in existing_demo_users
            ):
                if ALLOW_DEMO_CREDENTIALS:
                    logger.warning(
                        "CẢNH BÁO BẢO MẬT: ALLOW_DEMO_CREDENTIALS=true đang được bật ở chế độ non-demo! "
                        "Cờ này CHỈ ĐƯỢC DÙNG cho môi trường thử nghiệm/staging tạm thời, tuyệt đối không dùng trên production."
                    )
                else:
                    raise RuntimeError(
                        "Demo credentials are present in this database. Use a fresh non-demo "
                        "database or change the demo passwords before startup, or set ALLOW_DEMO_CREDENTIALS=true."
                    )

        if connection.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"] == 0:
            if DEMO_MODE:
                admin_pw = (
                    INITIAL_ADMIN_PASSWORD
                    if (
                        INITIAL_ADMIN_USERNAME == "admin"
                        and len(INITIAL_ADMIN_PASSWORD) >= MIN_PASSWORD_LENGTH
                        and INITIAL_ADMIN_PASSWORD.lower() not in INSECURE_ADMIN_PASSWORDS
                    )
                    else "admin"
                )
                demo_users = (
                    ("user", "user", "user"),
                    ("agent", "agent", "agent"),
                    ("admin", admin_pw, "admin"),
                )
                connection.executemany(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    [(name, _password_hash(password), role) for name, password, role in demo_users],
                )
            elif (
                INITIAL_ADMIN_USERNAME
                and len(INITIAL_ADMIN_PASSWORD) >= MIN_PASSWORD_LENGTH
                and INITIAL_ADMIN_PASSWORD.lower() not in INSECURE_ADMIN_PASSWORDS
                and INITIAL_ADMIN_USERNAME.lower() != INITIAL_ADMIN_PASSWORD.lower()
            ):
                connection.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
                    (INITIAL_ADMIN_USERNAME, _password_hash(INITIAL_ADMIN_PASSWORD)),
                )
            elif ALLOW_DEMO_CREDENTIALS:
                demo_users = (
                    ("user", "user", "user"),
                    ("agent", "agent", "agent"),
                    ("admin", "admin", "admin"),
                )
                connection.executemany(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    [(name, _password_hash(password), role) for name, password, role in demo_users],
                )
            else:
                raise RuntimeError(
                    "INITIAL_ADMIN_PASSWORD (at least 12 characters, not using known placeholder passwords) "
                    "and INITIAL_ADMIN_USERNAME must be configured in environment variables for fresh non-demo setup."
                )
        _ensure_session_epochs(connection)
        _ensure_anonymized_user(connection)
        _ensure_system_user(connection)
        seed_builtin_knowledge(connection)
        from app.notification_outbox import initialize
        initialize(connection)
        from app.email_outbox import initialize as initialize_email
        initialize_email(connection)


def reset_store() -> None:
    _failed_login_attempts.clear()
    with _connect() as connection:
        if _database_url:
            connection.execute(
                "TRUNCATE TABLE email_deliveries, notification_outbox, account_audit_logs, audit_logs, comments, tickets, chat_messages, chat_sessions, "
                "ticket_attachments, users, knowledge_versions, knowledge_documents, "
                "password_reset_tokens, rate_limit_attempts RESTART IDENTITY CASCADE"
            )
            if DEMO_MODE:
                demo_users = (
                    ("user", "user", "user"),
                    ("agent", "agent", "agent"),
                    ("admin", "admin", "admin"),
                )
                connection.executemany(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    [(name, _password_hash(password), role) for name, password, role in demo_users],
                )
            else:
                admin_name = INITIAL_ADMIN_USERNAME or "admin"
                admin_pwd = INITIAL_ADMIN_PASSWORD if len(INITIAL_ADMIN_PASSWORD) >= 12 else "Admin12345678!"
                connection.execute(
                    "INSERT INTO users (username, password_hash, role, force_password_change) VALUES (?, ?, 'admin', 1)",
                    (admin_name, _password_hash(admin_pwd)),
                )
            _ensure_session_epochs(connection)
            _ensure_anonymized_user(connection)
            _ensure_system_user(connection)
            seed_builtin_knowledge(connection)
            return
        connection.execute("DELETE FROM email_deliveries")
        connection.execute("DELETE FROM notification_outbox")
        connection.execute("DELETE FROM account_audit_logs")
        connection.execute("DELETE FROM audit_logs")
        connection.execute("DELETE FROM comments")
        connection.execute("DELETE FROM tickets")
        connection.execute("DELETE FROM chat_sessions")
        connection.execute("DELETE FROM ticket_attachments")
        connection.execute("DELETE FROM knowledge_versions")
        connection.execute("DELETE FROM knowledge_documents")
        connection.execute("DELETE FROM users")
        connection.execute("DELETE FROM password_reset_tokens")
        connection.execute("DELETE FROM rate_limit_attempts")
        connection.execute(
            "DELETE FROM sqlite_sequence WHERE name IN ('tickets', 'comments', 'audit_logs', 'account_audit_logs', 'knowledge_documents', 'knowledge_versions', 'password_reset_tokens', 'rate_limit_attempts')"
        )
    initialize_store()


def get_user_credentials(username: str) -> dict[str, Any] | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT username, password_hash, role, full_name, email, department, phone, is_active, "
            "password_changed_at, force_password_change, session_epoch "
            "FROM users WHERE username = ? AND is_deleted = 0",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def revoke_user_sessions(username: str, expected_epoch: str) -> bool:
    """Revoke the authenticated epoch without invalidating a newer epoch on retry."""
    with _connect() as connection:
        result = connection.execute(
            "UPDATE users SET session_epoch = ? WHERE username = ? AND session_epoch = ?",
            (secrets.token_hex(32), username, expected_epoch))
        return result.rowcount == 1


def get_user_activity(username: str) -> dict[str, int]:
    with _connect() as connection:
        row = connection.execute(
            "SELECT "
            "COALESCE(SUM(CASE WHEN requester = ? THEN 1 ELSE 0 END), 0) AS tickets_created, "
            "COALESCE(SUM(CASE WHEN assignee = ? THEN 1 ELSE 0 END), 0) AS tickets_assigned, "
            "COALESCE(SUM(CASE WHEN assignee = ? AND status IN ('resolved', 'closed') THEN 1 ELSE 0 END), 0) AS tickets_resolved "
            "FROM tickets "
            "WHERE archived_at IS NULL AND (requester = ? OR assignee = ?)",
            (username, username, username, username, username),
        ).fetchone()
    return {
        "tickets_created": int(row["tickets_created"]),
        "tickets_assigned": int(row["tickets_assigned"]),
        "tickets_resolved": int(row["tickets_resolved"]),
    }



def count_active_admins() -> int:
    with _connect() as connection:
        return int(
            connection.execute(
                "SELECT COUNT(*) AS count FROM users WHERE role = 'admin' AND is_active = 1"
            ).fetchone()["count"]
        )


def list_users() -> list[dict[str, Any]]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT username, role, full_name, email, department, phone, is_active "
            "FROM users WHERE is_deleted = 0 ORDER BY role, username"
        ).fetchall()
    return [dict(row) for row in rows]


def list_staff() -> list[dict[str, str]]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT username, role FROM users WHERE role IN ('agent', 'admin') "
            "AND is_active = 1 ORDER BY username"
        ).fetchall()
    return [dict(row) for row in rows]


def _record_account_audit(
    connection: sqlite3.Connection | _PostgresConnection,
    actor: str,
    target_user: str,
    action: str,
    details: dict[str, Any] | None = None,
) -> None:
    serialized = json.dumps(details or {}, ensure_ascii=False)
    connection.execute(
        "INSERT INTO account_audit_logs (actor, target_user, action, details, timestamp) "
        "VALUES (?, ?, ?, ?, ?)",
        (actor, target_user, action, serialized, _now()),
    )


def list_account_audit_logs(
    target_user: str | None = None,
    action: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1 or limit > 200:
        raise ValueError("limit must be between 1 and 200")
    conditions: list[str] = []
    params: list[Any] = []
    if target_user:
        conditions.append("target_user = ?")
        params.append(target_user)
    if action:
        conditions.append("action = ?")
        params.append(action)
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)
    with _connect() as connection:
        rows = connection.execute(
            f"SELECT id, actor, target_user, action, details, timestamp "  # noqa: S608
            f"FROM account_audit_logs {where_clause} ORDER BY id DESC LIMIT ?",
            tuple(params),
        ).fetchall()
    results: list[dict[str, Any]] = []
    for row in rows:
        raw_details = row["details"]
        try:
            parsed_details = json.loads(raw_details) if raw_details else {}
            if not isinstance(parsed_details, dict):
                parsed_details = {"raw": raw_details}
        except (TypeError, ValueError):
            parsed_details = {"raw": raw_details}
        results.append(
            {
                "id": int(row["id"]),
                "actor": row["actor"],
                "target_user": row["target_user"],
                "action": row["action"],
                "details": parsed_details,
                "timestamp": row["timestamp"],
            }
        )
    return results


def create_user(
    username: str,
    password: str,
    role: str,
    full_name: str = "",
    email: str = "",
    department: str = "",
    phone: str = "",
    force_password_change: int = 0,
    invitation_base_url: str | None = None,
    actor: str = "system",
) -> dict[str, str]:
    now_str = _now()
    with _connect() as connection:
        try:
            connection.execute(
                "INSERT INTO users "
                "(username, password_hash, role, full_name, email, department, phone, password_changed_at, force_password_change, session_epoch) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (username, _password_hash(password), role, full_name, email, department, phone, now_str, force_password_change, secrets.token_hex(32)),
            )
        except DatabaseIntegrityError as exc:
            raise ValueError("Username already exists.") from exc
        if invitation_base_url is not None and email:
            from app.email_outbox import enqueue
            enqueue(connection, username, 'invitation', invitation_base_url)
        _record_account_audit(
            connection,
            actor or "system",
            username,
            "account_created",
            {
                "role": role,
                "email_configured": bool(email),
                "force_password_change": bool(force_password_change),
            },
        )
    return {"username": username, "role": role}


def _begin_credential_write(connection: sqlite3.Connection | _PostgresConnection) -> None:
    if isinstance(connection, sqlite3.Connection):
        # Acquire the writer before reading state; avoid deferred read-to-write races.
        connection.execute("BEGIN IMMEDIATE")


def _lock_credential_user(
    connection: sqlite3.Connection | _PostgresConnection,
    username: str,
) -> sqlite3.Row | dict[str, Any] | None:
    query = "SELECT is_active, password_changed_at FROM users WHERE username = ?"
    if isinstance(connection, _PostgresConnection):
        query += " FOR UPDATE"
    return connection.execute(query, (username,)).fetchone()


def _revoke_password_reset_tokens(
    connection: sqlite3.Connection | _PostgresConnection,
    username: str,
) -> None:
    connection.execute(
        "UPDATE password_reset_tokens SET used = 1 WHERE username = ? AND used = 0",
        (username,),
    )


def _set_user_password(
    connection: sqlite3.Connection | _PostgresConnection,
    username: str,
    new_password: str,
    force_password_change: int = 0,
    *,
    actor: str | None = None,
    audit_action: str = "password_changed",
) -> None:
    encoded = _password_hash(new_password)
    now_str = _now()
    result = connection.execute(
        "UPDATE users SET password_hash = ?, password_changed_at = ?, force_password_change = ?, session_epoch = ? "
        "WHERE username = ?",
        (encoded, now_str, force_password_change, secrets.token_hex(32), username),
    )
    _revoke_password_reset_tokens(connection, username)
    if result.rowcount == 1:
        _record_account_audit(
            connection,
            actor or username,
            username,
            audit_action,
            {"force_password_change": bool(force_password_change)},
        )


def update_user_password(
    username: str,
    new_password: str,
    force_password_change: int = 0,
    actor: str | None = None,
) -> None:
    with _connect() as connection:
        _begin_credential_write(connection)
        _lock_credential_user(connection, username)
        _set_user_password(
            connection,
            username,
            new_password,
            force_password_change,
            actor=actor,
            audit_action="password_changed",
        )


def admin_reset_password(
    username: str,
    new_password: str,
    force_password_change: int = 1,
    actor: str = "system",
) -> None:
    with _connect() as connection:
        _begin_credential_write(connection)
        _lock_credential_user(connection, username)
        _set_user_password(
            connection,
            username,
            new_password,
            force_password_change=force_password_change,
            actor=actor or "system",
            audit_action="admin_password_reset",
        )


def find_user_for_password_reset(identifier: str) -> dict[str, Any] | None:
    clean = identifier.strip()
    if not clean:
        return None
    with _connect() as connection:
        row = connection.execute(
            "SELECT username, role, full_name, email, is_active FROM users "
            "WHERE LOWER(username) = LOWER(?) OR (email != '' AND LOWER(email) = LOWER(?)) LIMIT 1",
            (clean, clean),
        ).fetchone()
    return dict(row) if row else None


def create_password_reset_token(username: str, expires_minutes: int = 15) -> str:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    with _connect() as connection:
        _begin_credential_write(connection)
        # All credential flows lock the user before touching token rows.
        _lock_credential_user(connection, username)
        now_dt = datetime.now(timezone.utc)
        expires_dt = now_dt + timedelta(minutes=expires_minutes)
        _revoke_password_reset_tokens(connection, username)
        connection.execute(
            "INSERT INTO password_reset_tokens (username, token_hash, expires_at, used, created_at) "
            "VALUES (?, ?, ?, 0, ?)",
            (username, token_hash, expires_dt.isoformat(), now_dt.isoformat()),
        )
    return raw_token


def _consume_reset_token(
    connection: sqlite3.Connection | _PostgresConnection,
    raw_token: str,
) -> str | None:
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    identity = connection.execute(
        "SELECT username FROM password_reset_tokens WHERE token_hash = ?", (token_hash,),
    ).fetchone()
    if not identity:
        return None
    user = _lock_credential_user(connection, identity["username"])
    if not user or not user["is_active"]:
        return None
    # Re-read after acquiring the user lock: issuance or revocation may have won first.
    row = connection.execute(
        "SELECT username, expires_at, used, created_at FROM password_reset_tokens WHERE token_hash = ?",
        (token_hash,),
    ).fetchone()
    if not row or row["used"] == 1:
        return None
    now_dt = datetime.now(timezone.utc)
    try:
        if datetime.fromisoformat(row["expires_at"]) < now_dt:
            return None
    except (TypeError, ValueError):
        return None

    if user["password_changed_at"]:
        try:
            if datetime.fromisoformat(row["created_at"]) < datetime.fromisoformat(
                user["password_changed_at"]
            ):
                return None
        except (TypeError, ValueError):
            return None

    claimed = connection.execute(
        "UPDATE password_reset_tokens SET used = 1 WHERE token_hash = ? AND used = 0",
        (token_hash,),
    )
    return str(row["username"]) if claimed.rowcount == 1 else None


def verify_and_consume_reset_token(raw_token: str) -> str | None:
    if not raw_token or len(raw_token) < 16:
        return None
    with _connect() as connection:
        _begin_credential_write(connection)
        return _consume_reset_token(connection, raw_token)


def reset_password_with_token(raw_token: str, new_password: str) -> str | None:
    if not raw_token or len(raw_token) < 16:
        return None
    with _connect() as connection:
        _begin_credential_write(connection)
        username = _consume_reset_token(connection, raw_token)
        if username is None:
            return None
        _set_user_password(
            connection,
            username,
            new_password,
            force_password_change=0,
            actor=username,
            audit_action="password_reset_by_token",
        )
        return username


_failed_login_attempts: dict[str, list[float]] = {}
FAILED_LOGIN_LIMIT: int = 5
FAILED_LOGIN_WINDOW_SECONDS: float = 900.0


_rate_limit_lock = threading.RLock()


def consume_rate_limit_slot(key: str, limit: int, window_seconds: float) -> int | None:
    """Atomically check rate limit and reserve one slot before slow password verification.

    Returns the inserted attempt row id when allowed, or None when limit is reached.
    Uses a process lock plus SQLite BEGIN IMMEDIATE / PostgreSQL advisory transaction lock
    so concurrent requests cannot slip past the limit.
    """
    now = time.time()
    cutoff = now - window_seconds
    with _rate_limit_lock:
        try:
            with _connect() as connection:
                if _database_url:
                    connection.execute("SELECT pg_advisory_xact_lock(hashtext(?))", (key,))
                else:
                    connection.execute("BEGIN IMMEDIATE")
                row = connection.execute(
                    "SELECT COUNT(*) AS n FROM rate_limit_attempts WHERE key = ? AND attempt_time >= ?",
                    (key, cutoff),
                ).fetchone()
                if int(row["n"]) >= limit:
                    return None
                if _database_url:
                    slot_id = int(
                        connection.execute(
                            "INSERT INTO rate_limit_attempts (key, attempt_time) VALUES (?, ?) RETURNING id",
                            (key, now),
                        ).fetchone()["id"]
                    )
                else:
                    cursor = connection.execute(
                        "INSERT INTO rate_limit_attempts (key, attempt_time) VALUES (?, ?)",
                        (key, now),
                    )
                    slot_id = int(cursor.lastrowid)
            attempts = [t for t in _failed_login_attempts.get(key, []) if now - t < window_seconds]
            attempts.append(now)
            _failed_login_attempts[key] = attempts
            return slot_id
        except Exception:
            attempts = [t for t in _failed_login_attempts.get(key, []) if now - t < window_seconds]
            if len(attempts) >= limit:
                return None
            attempts.append(now)
            _failed_login_attempts[key] = attempts
            return -1


def release_rate_limit_slot(key: str, slot_id: int) -> None:
    """Release a single pre-reserved rate-limit slot after authentication succeeds."""
    with _rate_limit_lock:
        if slot_id > 0:
            with contextlib.suppress(Exception):
                with _connect() as connection:
                    connection.execute(
                        "DELETE FROM rate_limit_attempts WHERE id = ? AND key = ?",
                        (slot_id, key),
                    )
        attempts = _failed_login_attempts.get(key)
        if attempts:
            attempts.pop()


def record_rate_limit_attempt(key: str) -> None:
    now = time.time()
    with contextlib.suppress(Exception):
        with _connect() as connection:
            connection.execute(
                "INSERT INTO rate_limit_attempts (key, attempt_time) VALUES (?, ?)",
                (key, now),
            )
    attempts = [t for t in _failed_login_attempts.get(key, []) if now - t < FAILED_LOGIN_WINDOW_SECONDS]
    attempts.append(now)
    _failed_login_attempts[key] = attempts


def get_rate_limit_attempts(key: str, window_seconds: float) -> list[float]:
    cutoff = time.time() - window_seconds
    try:
        with _connect() as connection:
            rows = connection.execute(
                "SELECT attempt_time FROM rate_limit_attempts WHERE key = ? AND attempt_time >= ? ORDER BY attempt_time ASC",
                (key, cutoff),
            ).fetchall()
            return [float(r["attempt_time"]) for r in rows]
    except Exception:
        now = time.time()
        return [t for t in _failed_login_attempts.get(key, []) if now - t < window_seconds]


def get_lockout_remaining_seconds(
    key: str,
    limit: int = FAILED_LOGIN_LIMIT,
    window_seconds: float = FAILED_LOGIN_WINDOW_SECONDS,
) -> int:
    attempts = get_rate_limit_attempts(key, window_seconds)
    if len(attempts) < limit:
        return 0
    now = time.time()
    earliest_in_window = attempts[0]
    remaining = int(window_seconds - (now - earliest_in_window))
    return max(0, remaining)


def reset_rate_limit(key: str) -> None:
    with contextlib.suppress(Exception):
        with _connect() as connection:
            connection.execute("DELETE FROM rate_limit_attempts WHERE key = ?", (key,))
    _failed_login_attempts.pop(key, None)


def reset_failed_logins(key: str) -> None:
    reset_rate_limit(key)


def record_failed_login(key: str) -> None:
    record_rate_limit_attempt(key)


def clear_all_rate_limits(key_prefix: str | None = None) -> None:
    with contextlib.suppress(Exception):
        with _connect() as connection:
            if key_prefix:
                connection.execute(
                    "DELETE FROM rate_limit_attempts WHERE key LIKE ?",
                    (f"{key_prefix}%",),
                )
            else:
                connection.execute("DELETE FROM rate_limit_attempts")
    if not key_prefix:
        _failed_login_attempts.clear()
    else:
        for k in list(_failed_login_attempts.keys()):
            if k.startswith(key_prefix):
                _failed_login_attempts.pop(k, None)


def cleanup_expired_rate_limits(max_window_seconds: float = 3600.0) -> None:
    cutoff = time.time() - max_window_seconds
    with contextlib.suppress(Exception):
        with _connect() as connection:
            connection.execute("DELETE FROM rate_limit_attempts WHERE attempt_time < ?", (cutoff,))


def _lock_admin_membership(connection) -> None:
    # Serialize delete/demotion before counting administrators, including PG.
    if isinstance(connection, _PostgresConnection):
        connection.execute('LOCK TABLE users IN SHARE ROW EXCLUSIVE MODE')


def delete_user_and_anonymize(username: str, actor: str | None = None) -> bool:
    """Permanently delete a user account and anonymize their tickets, comments, and history."""
    if username in {ANONYMIZED_USER, SYSTEM_USER} or username.startswith("nguoi_dung_da_xoa_"):
        raise ValueError("Không thể xóa tài khoản hệ thống.")

    with _connect() as connection:
        _begin_credential_write(connection)
        _lock_admin_membership(connection)
        user = connection.execute(
            "SELECT role, is_active FROM users WHERE username = ? AND is_deleted = 0",
            (username,),
        ).fetchone()
        if not user:
            raise LookupError("Người dùng không tồn tại.")

        if user["role"] == "admin" and user["is_active"]:
            count_row = connection.execute(
                "SELECT COUNT(*) AS n FROM users WHERE role = 'admin' AND is_active = 1 AND is_deleted = 0"
            ).fetchone()
            count = count_row["n"] if hasattr(count_row, "__getitem__") else count_row[0]
            if count <= 1:
                raise ValueError("Không thể xóa tài khoản Admin duy nhất của hệ thống.")

        anonymous = _ensure_anonymized_user(connection)

        for table, column in (
            ("tickets", "requester"),
            ("tickets", "p1_acknowledged_by"),
            ("comments", "author"),
            ("audit_logs", "actor"),
            ("ticket_attachments", "uploaded_by"),
            ("knowledge_documents", "author"),
            ("knowledge_documents", "reviewer"),
            ("knowledge_versions", "author"),
        ):
            connection.execute(
                f"UPDATE {table} SET {column} = ? WHERE {column} = ?",  # noqa: S608 -- fixed identifier list
                (anonymous, username),
            )

        # Open tickets need a new responsible staff member after deletion.
        connection.execute("UPDATE tickets SET assignee = NULL WHERE assignee = ?", (username,))
        connection.execute("DELETE FROM chat_sessions WHERE user_id = ?", (username,))

        # Anonymize author inside any staged KB pending revisions.
        pending_kb_rows = connection.execute(
            "SELECT id, pending_revision FROM knowledge_documents WHERE pending_revision IS NOT NULL"
        ).fetchall()
        for kb_row in pending_kb_rows:
            try:
                pending_data = json.loads(kb_row["pending_revision"])
            except (TypeError, ValueError):
                continue
            if isinstance(pending_data, dict) and pending_data.get("author") == username:
                pending_data["author"] = anonymous
                connection.execute(
                    "UPDATE knowledge_documents SET pending_revision = ? WHERE id = ?",
                    (json.dumps(pending_data, ensure_ascii=False), kb_row["id"]),
                )

        # Snapshots must not keep the deleted requester's, assignee's, or recipient's identifier.
        rows = connection.execute("SELECT id, recipient, status, payload FROM notification_outbox").fetchall()
        now_ts = datetime.now(timezone.utc).timestamp()
        for row in rows:
            payload = json.loads(row["payload"])
            payload_changed = False
            if payload.get("requester") == username:
                payload["requester"] = anonymous
                payload_changed = True
            if payload.get("assignee") == username:
                payload["assignee"] = None
                payload_changed = True
            if payload.get("assigned_by") == username:
                payload["assigned_by"] = anonymous
                payload_changed = True
            recipient_match = row["recipient"] == username
            if payload_changed or recipient_match:
                new_payload = json.dumps(payload, ensure_ascii=False) if payload_changed else row["payload"]
                if recipient_match:
                    anon_recipient = f"{anonymous}:{row['id'][:8]}"
                    if row["status"] in {"pending", "processing"}:
                        connection.execute(
                            "UPDATE notification_outbox SET payload = ?, recipient = ?, status = 'skipped', "
                            "last_error = 'recipient_deleted', lease_until = 0, lease_token = '', updated_at = ? "
                            "WHERE id = ?",
                            (new_payload, anon_recipient, now_ts, row["id"]),
                        )
                    else:
                        connection.execute(
                            "UPDATE notification_outbox SET payload = ?, recipient = ?, updated_at = ? WHERE id = ?",
                            (new_payload, anon_recipient, now_ts, row["id"]),
                        )
                else:
                    connection.execute(
                        "UPDATE notification_outbox SET payload = ? WHERE id = ?",
                        (new_payload, row["id"]),
                    )

        # Revoke tokens and jobs
        connection.execute("DELETE FROM password_reset_tokens WHERE username = ?", (username,))
        connection.execute("DELETE FROM email_deliveries WHERE username = ?", (username,))

        # Clear rate limiting
        connection.execute("DELETE FROM rate_limit_attempts WHERE key LIKE ?", (f"%:{username}",))

        # Delete user record from users table
        connection.execute("DELETE FROM users WHERE username = ?", (username,))

        _record_account_audit(
            connection,
            actor or username,
            username,
            "account_deleted",
            {
                "mode": "admin" if (actor and actor != username) else "self",
                "anonymized_as": anonymous,
            },
        )

    return True


def delete_user(username: str, actor: str) -> bool:
    """Admin-initiated identity removal."""
    with _connect() as connection:
        _begin_credential_write(connection)
        _lock_admin_membership(connection)
        acting = connection.execute(
            "SELECT role, is_active FROM users WHERE username = ? AND is_deleted = 0", (actor,)
        ).fetchone()
        if not acting or acting["role"] != "admin" or not acting["is_active"]:
            raise PermissionError("Chỉ Admin đang hoạt động được xóa tài khoản.")
        if username == actor:
            raise ValueError("Không thể xóa tài khoản đang đăng nhập.")
    return delete_user_and_anonymize(username, actor=actor)


def update_user(
    username: str,
    updates: dict[str, Any],
    actor: str | None = None,
) -> dict[str, Any] | None:
    allowed = {"role", "full_name", "email", "department", "phone", "is_active"}
    if not updates or not set(updates).issubset(allowed):
        raise ValueError("Invalid user update fields")
    normalized = dict(updates)
    if "is_active" in normalized:
        normalized["is_active"] = int(normalized["is_active"])
    with _connect() as connection:
        _begin_credential_write(connection)
        _lock_admin_membership(connection)
        _lock_credential_user(connection, username)
        existing = connection.execute(
            "SELECT username, role, is_active, email FROM users WHERE username = ? AND is_deleted = 0", (username,)
        ).fetchone()
        if existing is None:
            return None
        leaving_active_admin = (
            existing["role"] == "admin"
            and existing["is_active"]
            and (normalized.get("role", "admin") != "admin" or normalized.get("is_active") == 0)
        )
        if leaving_active_admin:
            active_admins = connection.execute(
                "SELECT COUNT(*) AS count FROM users WHERE role = 'admin' AND is_active = 1"
            ).fetchone()["count"]
            if active_admins <= 1:
                raise ValueError("Cannot disable the last active administrator")
        fields = ", ".join(f"{field} = ?" for field in normalized)
        connection.execute(
            f"UPDATE users SET {fields} WHERE username = ?",  # noqa: S608
            (*normalized.values(), username),
        )
        email_changed = (
            "email" in normalized
            and normalized["email"].strip().lower() != (existing["email"] or "").strip().lower()
        )
        active_state_changed = (
            "is_active" in normalized and normalized["is_active"] != existing["is_active"]
        )
        role_changed = "role" in normalized and normalized["role"] != existing["role"]
        if role_changed or active_state_changed:
            connection.execute("UPDATE users SET session_epoch = ? WHERE username = ?",
                               (secrets.token_hex(32), username))
        if email_changed or active_state_changed:
            _revoke_password_reset_tokens(connection, username)
        audit_actor = actor or username
        if role_changed:
            _record_account_audit(
                connection,
                audit_actor,
                username,
                "role_changed",
                {"from_role": existing["role"], "to_role": normalized["role"]},
            )
        if active_state_changed:
            _record_account_audit(
                connection,
                audit_actor,
                username,
                "active_status_changed",
                {
                    "from_active": bool(existing["is_active"]),
                    "to_active": bool(normalized["is_active"]),
                },
            )
        if email_changed:
            _record_account_audit(
                connection,
                audit_actor,
                username,
                "email_changed",
                {
                    "from_email": existing["email"] or "",
                    "to_email": normalized["email"].strip(),
                },
            )
        row = connection.execute(
            "SELECT username, role, full_name, email, department, phone, is_active "
            "FROM users WHERE username = ? AND is_deleted = 0",
            (username,),
        ).fetchone()
    return dict(row)


def _tickets_with_relations(
    connection: sqlite3.Connection | _PostgresConnection,
    rows: list[Any],
) -> list[dict[str, Any]]:
    if not rows:
        return []
    tickets = [dict(row) for row in rows]
    ticket_ids = [int(ticket["id"]) for ticket in tickets]
    comments_by_ticket: dict[int, list[dict[str, Any]]] = {tid: [] for tid in ticket_ids}
    attachments_by_ticket: dict[int, list[dict[str, Any]]] = {tid: [] for tid in ticket_ids}

    is_postgres = isinstance(connection, _PostgresConnection)
    if is_postgres:
        comment_rows = connection.execute(
            "SELECT ticket_id, author, comment, created_at AS timestamp "
            "FROM comments WHERE ticket_id = ANY(?::int[]) ORDER BY ticket_id, id",
            (ticket_ids,),
        ).fetchall()
        for r in comment_rows:
            comments_by_ticket[int(r["ticket_id"])].append(
                {"author": r["author"], "comment": r["comment"], "timestamp": r["timestamp"]}
            )

        attachment_rows = connection.execute(
            "SELECT id, ticket_id, original_name, content_type, size_bytes, uploaded_by, created_at "
            "FROM ticket_attachments WHERE ticket_id = ANY(?::int[]) ORDER BY ticket_id, created_at",
            (ticket_ids,),
        ).fetchall()
        for r in attachment_rows:
            attachments_by_ticket[int(r["ticket_id"])].append(
                {
                    "id": r["id"],
                    "original_name": r["original_name"],
                    "content_type": r["content_type"],
                    "size_bytes": r["size_bytes"],
                    "uploaded_by": r["uploaded_by"],
                    "created_at": r["created_at"],
                }
            )
    else:
        for idx in range(0, len(ticket_ids), 900):
            chunk = ticket_ids[idx : idx + 900]
            placeholders = ", ".join("?" for _ in chunk)
            comment_rows = connection.execute(
                f"SELECT ticket_id, author, comment, created_at AS timestamp "  # noqa: S608
                f"FROM comments WHERE ticket_id IN ({placeholders}) ORDER BY ticket_id, id",
                tuple(chunk),
            ).fetchall()
            for r in comment_rows:
                comments_by_ticket[int(r["ticket_id"])].append(
                    {"author": r["author"], "comment": r["comment"], "timestamp": r["timestamp"]}
                )

            attachment_rows = connection.execute(
                f"SELECT id, ticket_id, original_name, content_type, size_bytes, uploaded_by, created_at "  # noqa: S608
                f"FROM ticket_attachments WHERE ticket_id IN ({placeholders}) ORDER BY ticket_id, created_at",
                tuple(chunk),
            ).fetchall()
            for r in attachment_rows:
                attachments_by_ticket[int(r["ticket_id"])].append(
                    {
                        "id": r["id"],
                        "original_name": r["original_name"],
                        "content_type": r["content_type"],
                        "size_bytes": r["size_bytes"],
                        "uploaded_by": r["uploaded_by"],
                        "created_at": r["created_at"],
                    }
                )

    for ticket in tickets:
        tid = int(ticket["id"])
        ticket["comments"] = comments_by_ticket[tid]
        ticket["attachments"] = attachments_by_ticket[tid]
    return tickets


def _ticket_dict(connection: sqlite3.Connection | _PostgresConnection, row: Any) -> dict[str, Any]:
    return _tickets_with_relations(connection, [row])[0]


def _record_audit(
    connection: sqlite3.Connection,
    ticket_id: int,
    actor: str,
    event: str,
    from_status: str | None,
    to_status: str | None,
    details: str = "",
) -> None:
    connection.execute(
        """
        INSERT INTO audit_logs
            (ticket_id, actor, event, from_status, to_status, details, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (ticket_id, actor, event, from_status, to_status, details, _now()),
    )


def create_ticket(
    title: str, description: str, category: str, priority: str, requester: str, request_key: str | None = None
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    deadline = now + timedelta(hours=PRIORITY_HOURS[priority])
    with _connect() as connection:
        if request_key:
            claim = connection.execute(
                "INSERT INTO ticket_requests (requester, request_key) VALUES (?, ?) ON CONFLICT (requester, request_key) DO NOTHING",
                (requester, request_key),
            )
            serialized_payload = json.dumps([title, description, category, priority], ensure_ascii=False)
            if claim.rowcount == 1:
                connection.execute("INSERT INTO ticket_request_payloads (requester, request_key, payload) VALUES (?, ?, ?)",
                                   (requester, request_key, serialized_payload))
            stored_payload = connection.execute("SELECT payload FROM ticket_request_payloads WHERE requester = ? AND request_key = ?",
                                                (requester, request_key)).fetchone()
            if not stored_payload or stored_payload["payload"] != serialized_payload:
                raise ValueError("Request key đã được dùng cho nội dung khác hoặc không có bản ghi payload.")
            lookup_sql = ("SELECT ticket_id FROM ticket_requests WHERE requester = ? AND request_key = ? FOR UPDATE"
                          if _database_url else "SELECT ticket_id FROM ticket_requests WHERE requester = ? AND request_key = ?")
            existing = connection.execute(
                lookup_sql,
                (requester, request_key),
            ).fetchone()
            if existing and existing["ticket_id"]:
                row = connection.execute("SELECT * FROM tickets WHERE id = ?", (existing["ticket_id"],)).fetchone()
                return _ticket_dict(connection, row)
        insert_sql = """
            INSERT INTO tickets
                (title, description, category, priority, requester, status, created_at, updated_at, sla_deadline)
            VALUES (?, ?, ?, ?, ?, 'new', ?, ?, ?)
        """
        parameters = (
            title, description, category, priority, requester,
            now.isoformat(), now.isoformat(), deadline.isoformat(),
        )
        if _database_url:
            ticket_id = int(
                connection.execute(insert_sql + " RETURNING id", parameters).fetchone()["id"]
            )
        else:
            cursor = connection.execute(
                insert_sql, parameters
            )
            ticket_id = int(cursor.lastrowid)
        if request_key:
            connection.execute("UPDATE ticket_requests SET ticket_id = ? WHERE requester = ? AND request_key = ?",
                               (ticket_id, requester, request_key))
        _record_audit(connection, ticket_id, requester, "created", None, "new")
        row = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        from app.notification_outbox import enqueue, enqueue_p1_critical
        if priority == "urgent":
            enqueue_p1_critical(connection, dict(row), actor=requester)
        else:
            enqueue(connection, dict(row), 'created')
        return _ticket_dict(connection, row)


def list_tickets(
    username: str,
    role: str,
    status: str | None = None,
    category: str | None = None,
    query: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> list[dict[str, Any]]:
    conditions: list[str] = []
    parameters: list[Any] = []
    if role == "user":
        conditions.append("requester = ?")
        parameters.append(username)
    if status:
        conditions.append("status = ?")
        parameters.append(status)
    if category:
        conditions.append("category = ?")
        parameters.append(category)
    if query:
        escaped_query = _escape_like(query.strip())
        conditions.append("(title LIKE ? ESCAPE '\\' OR description LIKE ? ESCAPE '\\')")
        parameters.extend([f"%{escaped_query}%", f"%{escaped_query}%"])
    if from_date:
        conditions.append("substr(created_at, 1, 10) >= ?")
        parameters.append(from_date)
    if to_date:
        conditions.append("substr(created_at, 1, 10) <= ?")
        parameters.append(to_date)
    conditions.insert(0, "archived_at IS NULL")
    where_clause = f"WHERE {' AND '.join(conditions)}"
    with _connect() as connection:
        rows = connection.execute(
            f"SELECT * FROM tickets {where_clause} ORDER BY updated_at DESC, id DESC",  # noqa: S608
            parameters,
        ).fetchall()
        return _tickets_with_relations(connection, rows)


def get_ticket(ticket_id: int) -> dict[str, Any] | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL", (ticket_id,)
        ).fetchone()
        return _ticket_dict(connection, row) if row else None


def update_ticket_fields(
    ticket_id: int,
    actor: str,
    updates: dict[str, str],
) -> dict[str, Any]:
    allowed = {"title", "description", "category", "priority"}
    if not updates or not set(updates).issubset(allowed):
        raise ValueError("Invalid ticket update fields")
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""),  # noqa: S608 -- fixed dialect suffix
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["status"] in {"resolved", "closed"} and "priority" in updates and updates["priority"] != row["priority"]:
            raise ValueError("Không thể thay đổi mức độ ưu tiên trên ticket đã giải quyết hoặc đã đóng.")
        if row["status"] == "closed":
            raise ValueError("Closed tickets cannot be edited")
        timestamp = _now()
        values = dict(updates)
        values["updated_at"] = timestamp
        if "priority" in updates and updates["priority"] != row["priority"]:
            created_at = datetime.fromisoformat(row["created_at"])
            values["sla_deadline"] = (
                created_at + timedelta(hours=PRIORITY_HOURS[updates["priority"]])
            ).isoformat()
        elif "priority" in updates:
            values.pop("sla_deadline", None)
        set_clause = ", ".join(f"{field} = ?" for field in values)
        connection.execute(
            f"UPDATE tickets SET {set_clause} WHERE id = ?",  # noqa: S608
            (*values.values(), ticket_id),
        )
        _record_audit(
            connection,
            ticket_id,
            actor,
            "ticket_updated",
            row["status"],
            row["status"],
            ", ".join(sorted(updates)),
        )
        updated = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        if updates.get("priority") == "urgent" and row["priority"] != "urgent":
            from app.notification_outbox import enqueue_p1_critical
            enqueue_p1_critical(connection, dict(updated), actor=actor)
        return _ticket_dict(connection, updated)


def archive_ticket(ticket_id: int, actor: str) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""),  # noqa: S608 -- fixed dialect suffix
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        timestamp = _now()
        connection.execute(
            "UPDATE tickets SET archived_at = ?, updated_at = ? WHERE id = ?",
            (timestamp, timestamp, ticket_id),
        )
        _record_audit(
            connection,
            ticket_id,
            actor,
            "archived",
            row["status"],
            row["status"],
        )
        archived = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        return _ticket_dict(connection, archived)


def update_ticket_status(ticket_id: int, new_status: str, actor: str, expected_status: str | None = None) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""), (ticket_id,)  # noqa: S608 -- fixed dialect suffix, bound ticket ID
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        previous_status = row["status"]
        if expected_status is not None and previous_status != expected_status:
            raise ValueError("Ticket changed since it was read; refresh before changing status")
        if new_status not in TRANSITIONS[previous_status]:
            raise ValueError(f"Cannot move ticket from {previous_status} to {new_status}")
        timestamp = _now()
        connection.execute(
            "UPDATE tickets SET status = ?, updated_at = ?, "
            "resolved_at = CASE WHEN ? = 'resolved' THEN ? WHEN ? = 'in_progress' THEN NULL ELSE resolved_at END, "
            "closed_at = CASE WHEN ? = 'closed' THEN ? ELSE closed_at END WHERE id = ?",
            (new_status, timestamp, new_status, timestamp, new_status, new_status, timestamp, ticket_id),
        )
        _record_audit(connection, ticket_id, actor, "status_changed", previous_status, new_status)
        updated = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if new_status == "escalated":
            from app.notification_outbox import enqueue
            enqueue(connection, dict(updated), 'escalated')
        return _ticket_dict(connection, updated)


def assign_ticket(ticket_id: int, assignee: str, actor: str) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""), (ticket_id,)  # noqa: S608 -- fixed dialect suffix; bound ticket ID
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["status"] in {"resolved", "closed"}:
            raise ValueError("Không thể đổi phân công khi ticket đã giải quyết hoặc đóng.")
        timestamp = _now()
        connection.execute(
            "UPDATE tickets SET assignee = ?, updated_at = ? WHERE id = ?",
            (assignee, timestamp, ticket_id),
        )
        _record_audit(connection, ticket_id, actor, "assigned", row["status"], row["status"], assignee)
        updated = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if assignee != row["assignee"] and assignee != actor:
            from app.notification_outbox import enqueue_assignment_email
            enqueue_assignment_email(
                connection,
                dict(updated),
                assignee=assignee,
                actor=actor,
                assigned_at=timestamp,
            )
        return _ticket_dict(connection, updated)


def acknowledge_p1_ticket(ticket_id: int, actor: str) -> dict[str, Any]:
    """Record first staff acknowledgement for an open P1 (urgent) incident."""
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""),  # noqa: S608 -- fixed dialect suffix; bound ticket ID
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["priority"] != "urgent":
            raise ValueError("Chỉ ticket mức ưu tiên P1 (Khẩn cấp) mới cần xác nhận tiếp nhận.")
        if row["status"] in {"resolved", "closed"}:
            raise ValueError("Không thể xác nhận tiếp nhận trên ticket đã giải quyết hoặc đã đóng.")
        if row["p1_acknowledged_at"] is not None:
            raise ValueError("Sự cố P1 này đã được xác nhận tiếp nhận trước đó.")
        timestamp = _now()
        changed = connection.execute(
            "UPDATE tickets SET p1_acknowledged_by = ?, p1_acknowledged_at = ?, updated_at = ? "
            "WHERE id = ? AND p1_acknowledged_at IS NULL AND priority = 'urgent' "
            "AND status NOT IN ('resolved', 'closed') AND archived_at IS NULL",
            (actor, timestamp, timestamp, ticket_id),
        )
        if changed.rowcount != 1:
            raise ValueError("Sự cố P1 này đã được xác nhận tiếp nhận trước đó.")
        _record_audit(
            connection,
            ticket_id,
            actor,
            "p1_acknowledged",
            row["status"],
            row["status"],
            f"Đã xác nhận tiếp nhận bởi {actor}",
        )
        updated = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        return _ticket_dict(connection, updated)


def add_comment(ticket_id: int, author: str, comment: str) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""),  # noqa: S608 -- fixed dialect suffix
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["status"] == "closed":
            raise ValueError("Closed tickets cannot receive comments")
        timestamp = _now()
        connection.execute(
            "INSERT INTO comments (ticket_id, author, comment, created_at) VALUES (?, ?, ?, ?)",
            (ticket_id, author, comment, timestamp),
        )
        next_status = row["status"]
        if author == row["requester"] and row["status"] == "pending_waiting_user":
            next_status = "in_progress"
        connection.execute(
            "UPDATE tickets SET updated_at = ?, status = ?, "
            "resolved_at = CASE WHEN ? = 'in_progress' THEN NULL ELSE resolved_at END WHERE id = ?",
            (timestamp, next_status, next_status, ticket_id),
        )
        if next_status != row["status"]:
            _record_audit(
                connection,
                ticket_id,
                author,
                "status_changed",
                row["status"],
                next_status,
                "Người gửi đã bổ sung thông tin",
            )
        _record_audit(connection, ticket_id, author, "comment_added", row["status"], row["status"])
        updated = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        return _ticket_dict(connection, updated)


def add_attachment(
    ticket_id: int,
    attachment_id: str,
    original_name: str,
    stored_name: str,
    content_type: str,
    size_bytes: int,
    uploaded_by: str,
) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT status FROM tickets WHERE id = ? AND archived_at IS NULL"  # noqa: S608 -- fixed dialect suffix
            + (" FOR UPDATE" if _database_url else ""),
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["status"] == "closed":
            raise ValueError("Ticket đã đóng, không thể thêm tệp.")
        timestamp = _now()
        connection.execute(
            "INSERT INTO ticket_attachments "
            "(id, ticket_id, original_name, stored_name, content_type, size_bytes, uploaded_by, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (attachment_id, ticket_id, original_name, stored_name, content_type, size_bytes, uploaded_by, timestamp),
        )
        _record_audit(connection, ticket_id, uploaded_by, "attachment_added", row["status"], row["status"], original_name)
        return {
            "id": attachment_id,
            "ticket_id": ticket_id,
            "original_name": original_name,
            "content_type": content_type,
            "size_bytes": size_bytes,
            "uploaded_by": uploaded_by,
            "created_at": timestamp,
        }


def get_attachment(attachment_id: str) -> dict[str, Any] | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT id, ticket_id, original_name, stored_name, content_type, size_bytes "
            "FROM ticket_attachments WHERE id = ?",
            (attachment_id,),
        ).fetchone()
    return dict(row) if row else None


def rate_ticket(ticket_id: int, rating: int, comment: str | None, actor: str) -> dict[str, Any]:
    with _connect() as connection:
        if not _database_url:
            connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT status, requester, rating FROM tickets WHERE id = ? AND archived_at IS NULL" + (" FOR UPDATE" if _database_url else ""),  # noqa: S608 -- fixed dialect suffix
            (ticket_id,),
        ).fetchone()
        if row is None:
            raise LookupError("Ticket not found")
        if row["status"] not in {"resolved", "closed"}:
            raise ValueError("Only resolved tickets can be rated")
        if row["requester"] != actor:
            raise PermissionError("Only the requester can rate this ticket")
        if row["rating"] is not None:
            raise ValueError("Ticket has already been rated")
        changed = connection.execute(
            "UPDATE tickets SET rating = ?, rating_comment = ?, updated_at = ? "
            "WHERE id = ? AND rating IS NULL AND status IN ('resolved', 'closed') AND archived_at IS NULL",
            (rating, comment, _now(), ticket_id),
        )
        if changed.rowcount != 1:
            raise ValueError("Ticket can no longer be rated")
        _record_audit(connection, ticket_id, actor, "rated", row["status"], row["status"], str(rating))
        updated = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        return _ticket_dict(connection, updated)


def save_chat_exchange(
    username: str,
    session_id: str | None,
    question: str,
    answer: str,
    sources: list[dict[str, str]],
    incident_context: dict | None = None,
    expected_revision: int | None = None,
    clear_incident_context: bool = False,
) -> str:
    import json
    import uuid

    chat_id = session_id or str(uuid.uuid4())
    timestamp = _now()
    with _connect() as connection:
        if session_id:
            existing = connection.execute(
                "SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?",
                (session_id, username),
            ).fetchone()
            if existing is None:
                raise LookupError("Chat session not found")
        else:
            connection.execute(
                "INSERT INTO chat_sessions (id, user_id, created_at, last_message_at) VALUES (?, ?, ?, ?)",
                (chat_id, username, timestamp, timestamp),
            )
        if incident_context is not None:
            previous = connection.execute("SELECT context FROM assistant_incidents WHERE session_id = ?", (chat_id,)).fetchone()
            serialized = json.dumps(incident_context, ensure_ascii=False)
            if previous:
                if expected_revision is not None and json.loads(previous["context"]).get("revision", 0) != expected_revision:
                    raise ValueError("Incident revision conflict")
                updated = connection.execute("UPDATE assistant_incidents SET context = ? WHERE session_id = ? AND context = ?",
                                             (serialized, chat_id, previous["context"]))
                if updated.rowcount != 1:
                    raise ValueError("Incident revision conflict")
            else:
                connection.execute("INSERT INTO assistant_incidents (session_id, context) VALUES (?, ?)", (chat_id, serialized))
        elif clear_incident_context:
            connection.execute("DELETE FROM assistant_incidents WHERE session_id = ?", (chat_id,))
        connection.executemany(
            "INSERT INTO chat_messages (session_id, role, content, sources, created_at) VALUES (?, ?, ?, ?, ?)",
            [
                (chat_id, "user", question, "[]", timestamp),
                (chat_id, "assistant", answer, json.dumps(sources, ensure_ascii=False), timestamp),
            ],
        )
        connection.execute(
            "UPDATE chat_sessions SET last_message_at = ? WHERE id = ?", (timestamp, chat_id)
        )
    return chat_id


def list_chat_sessions(username: str) -> list[dict[str, Any]]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT s.id, s.created_at, s.last_message_at, "
            "(SELECT content FROM chat_messages m WHERE m.session_id = s.id "
            "AND m.role = 'user' ORDER BY m.id LIMIT 1) AS first_question "
            "FROM chat_sessions s WHERE s.user_id = ? ORDER BY s.last_message_at DESC",
            (username,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_chat_session(username: str, session_id: str) -> dict[str, Any] | None:
    import json

    with _connect() as connection:
        session = connection.execute(
            "SELECT id, created_at, last_message_at FROM chat_sessions WHERE id = ? AND user_id = ?",
            (session_id, username),
        ).fetchone()
        if session is None:
            return None
        messages = connection.execute(
            "SELECT id, role, content, sources, feedback, created_at FROM chat_messages "
            "WHERE session_id = ? ORDER BY id",
            (session_id,),
        ).fetchall()
    result = dict(session)
    result["messages"] = []
    for row in messages:
        message = dict(row)
        message["sources"] = json.loads(message["sources"])
        result["messages"].append(message)
    return result


def set_chat_feedback(username: str, message_id: int, feedback: str) -> bool:
    with _connect() as connection:
        cursor = connection.execute(
            "UPDATE chat_messages SET feedback = ? WHERE id = ? AND role = 'assistant' "
            "AND session_id IN (SELECT id FROM chat_sessions WHERE user_id = ?)",
            (feedback, message_id, username),
        )
    return cursor.rowcount == 1


def get_ticket_audit(ticket_id: int) -> list[dict[str, Any]]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT actor, event, from_status, to_status, details, timestamp "
            "FROM audit_logs WHERE ticket_id = ? ORDER BY id DESC",
            (ticket_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def get_analytics() -> dict[str, Any]:
    now = _now()
    with _connect() as connection:
        total = connection.execute(
            "SELECT COUNT(*) AS count FROM tickets WHERE archived_at IS NULL"
        ).fetchone()["count"]
        statuses = {
            row["status"]: row["count"]
            for row in connection.execute(
                "SELECT status, COUNT(*) AS count FROM tickets "
                "WHERE archived_at IS NULL GROUP BY status"
            )
        }
        categories = {
            row["category"]: row["count"]
            for row in connection.execute(
                "SELECT category, COUNT(*) AS count FROM tickets "
                "WHERE archived_at IS NULL GROUP BY category"
            )
        }
        overdue = connection.execute(
            "SELECT COUNT(*) AS count FROM tickets WHERE archived_at IS NULL "
            "AND status NOT IN ('resolved', 'closed') AND sla_deadline < ?",
            (now,),
        ).fetchone()["count"]
        recent = [
            dict(row)
            for row in connection.execute(
                "SELECT ticket_id, actor, event, from_status, to_status, timestamp "
                "FROM audit_logs JOIN tickets ON tickets.id = audit_logs.ticket_id "
                "WHERE tickets.archived_at IS NULL ORDER BY audit_logs.id DESC LIMIT 8"
            )
        ]
        resolved_rows = connection.execute(
            "SELECT assignee, created_at, resolved_at, sla_deadline FROM tickets "
            "WHERE archived_at IS NULL AND resolved_at IS NOT NULL AND assignee IS NOT NULL"
        ).fetchall()
        rating_row = connection.execute(
            "SELECT AVG(rating) AS average_rating, COUNT(rating) AS rating_count "
            "FROM tickets WHERE archived_at IS NULL"
        ).fetchone()
        cutoff = (datetime.now(timezone.utc).date() - timedelta(days=29)).isoformat()
        created_daily = {
            row["day"]: row["count"]
            for row in connection.execute(
                "SELECT substr(created_at, 1, 10) AS day, COUNT(*) AS count FROM tickets "
                "WHERE archived_at IS NULL AND substr(created_at, 1, 10) >= ? "
                "GROUP BY substr(created_at, 1, 10) ORDER BY day DESC LIMIT 30",
                (cutoff,),
            )
        }
        rag_stats = connection.execute(
            "SELECT "
            "COUNT(*) AS total_queries, "
            "SUM(CASE WHEN feedback = 'up' THEN 1 ELSE 0 END) AS helpful_count, "
            "SUM(CASE WHEN feedback = 'down' THEN 1 ELSE 0 END) AS unhelpful_count "
            "FROM chat_messages WHERE role = 'assistant'"
        ).fetchone()
        total_rag_queries = rag_stats["total_queries"] or 0
        helpful_feedback_count = rag_stats["helpful_count"] or 0
        unhelpful_feedback_count = rag_stats["unhelpful_count"] or 0
        total_feedback = helpful_feedback_count + unhelpful_feedback_count
        unrated_queries = max(0, total_rag_queries - total_feedback)
        if total_feedback > 0:
            helpful_feedback_rate = round(helpful_feedback_count / total_feedback * 100, 1)
        else:
            helpful_feedback_rate = None
        feedback_response_rate = (
            round(total_feedback / total_rag_queries * 100, 1) if total_rag_queries > 0 else None
        )
        # AUD-20: helpful_feedback_rate accurately measures thumbs-up proportion among rated answers.
        # self_service_rate is maintained as a legacy backward-compatible alias.
        self_service_rate = helpful_feedback_rate

    agent_stats: dict[str, dict[str, Any]] = {}
    resolution_hours: list[float] = []
    for row in resolved_rows:
        created_at = datetime.fromisoformat(row["created_at"])
        resolved_at = datetime.fromisoformat(row["resolved_at"])
        deadline = datetime.fromisoformat(row["sla_deadline"])
        duration = max(0.0, (resolved_at - created_at).total_seconds() / 3600)
        resolution_hours.append(duration)
        stat = agent_stats.setdefault(
            row["assignee"], {"resolved_tickets": 0, "within_sla": 0, "resolution_hours": []}
        )
        stat["resolved_tickets"] += 1
        stat["within_sla"] += int(resolved_at <= deadline)
        stat["resolution_hours"].append(duration)
    agent_performance = [
        {
            "assignee": username,
            "resolved_tickets": values["resolved_tickets"],
            "sla_compliance_percent": round(values["within_sla"] / values["resolved_tickets"] * 100, 1),
            "average_resolution_hours": round(sum(values["resolution_hours"]) / values["resolved_tickets"], 2),
        }
        for username, values in sorted(agent_stats.items())
    ]
    return {
        "total_tickets": total,
        "status_breakdown": statuses,
        "category_breakdown": categories,
        "overdue_tickets": overdue,
        "recent_activity": recent,
        "average_resolution_hours": round(sum(resolution_hours) / len(resolution_hours), 2)
        if resolution_hours
        else None,
        "average_rating": round(rating_row["average_rating"], 2)
        if rating_row["average_rating"] is not None
        else None,
        "rating_count": rating_row["rating_count"],
        "daily_created": created_daily,
        "agent_performance": agent_performance,
        "helpful_feedback_rate": helpful_feedback_rate,
        "self_service_rate": self_service_rate,
        "total_rag_queries": total_rag_queries,
        "helpful_feedback_count": helpful_feedback_count,
        "unhelpful_feedback_count": unhelpful_feedback_count,
        "total_feedback": total_feedback,
        "feedback_sample_size": total_feedback,
        "unrated_queries": unrated_queries,
        "feedback_response_rate": feedback_response_rate,
        "self_resolution_verified_rate": None,
    }


def get_agent_analytics(username: str) -> dict[str, Any]:
    now = _now()
    with _connect() as connection:
        rows = connection.execute(
            "SELECT status, created_at, resolved_at, sla_deadline, category "
            "FROM tickets WHERE archived_at IS NULL AND assignee = ?",
            (username,),
        ).fetchall()
    resolved = [row for row in rows if row["resolved_at"]]
    durations = [
        max(
            0.0,
            (
                datetime.fromisoformat(row["resolved_at"])
                - datetime.fromisoformat(row["created_at"])
            ).total_seconds()
            / 3600,
        )
        for row in resolved
    ]
    within_sla = sum(
        datetime.fromisoformat(row["resolved_at"])
        <= datetime.fromisoformat(row["sla_deadline"])
        for row in resolved
    )
    return {
        "assigned_tickets": len(rows),
        "resolved_tickets": len(resolved),
        "average_resolution_hours": round(sum(durations) / len(durations), 2)
        if durations
        else None,
        "sla_compliance_percent": round(within_sla / len(resolved) * 100, 1)
        if resolved
        else None,
        "category_breakdown": dict(Counter(row["category"] for row in rows)),
        "overdue_tickets": sum(
            row["status"] not in {"resolved", "closed"}
            and row["sla_deadline"] < now
            for row in rows
        ),
    }


def _parse_pending_revision(raw_value: Any) -> dict[str, Any] | None:
    if not raw_value:
        return None
    if isinstance(raw_value, dict):
        return raw_value
    try:
        parsed = json.loads(raw_value)
        return parsed if isinstance(parsed, dict) else None
    except (TypeError, ValueError):
        return None


def _serialize_knowledge_row(row: Any) -> dict[str, Any]:
    pending = _parse_pending_revision(row["pending_revision"])
    return {
        "id": row["id"],
        "slug": row["slug"],
        "title": row["title"],
        "category": row["category"],
        "tags": row["tags"],
        "content": row["content"],
        "status": row["status"],
        "author": row["author"],
        "reviewer": row["reviewer"],
        "approved_at": row["approved_at"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "is_builtin": bool(row["is_builtin"]),
        "version_count": row["version_count"],
        "has_pending_revision": pending is not None,
        "pending_revision": pending,
    }


def list_knowledge_documents(
    status: str | None = None,
    category: str | None = None,
    query: str | None = None,
) -> list[dict[str, Any]]:
    with _connect() as connection:
        sql = """
            SELECT d.id, d.slug, d.title, d.category, d.tags, d.content, d.status,
                   d.author, d.reviewer, d.approved_at, d.created_at, d.updated_at, d.is_builtin,
                   d.pending_revision,
                   (SELECT COUNT(*) FROM knowledge_versions v WHERE v.document_id = d.id) AS version_count
            FROM knowledge_documents d
            WHERE 1=1
        """
        params: list[Any] = []
        if status and status != "all":
            if status == "pending_review":
                sql += " AND (d.status = 'pending_review' OR d.pending_revision IS NOT NULL)"
            else:
                sql += " AND d.status = ?"
                params.append(status)
        if category and category != "all":
            sql += " AND d.category = ?"
            params.append(category)
        if query:
            search_pattern = f"%{_escape_like(query.strip())}%"
            sql += " AND (d.title LIKE ? ESCAPE '\\' OR d.content LIKE ? ESCAPE '\\' OR d.tags LIKE ? ESCAPE '\\')"
            params.extend([search_pattern, search_pattern, search_pattern])
        sql += " ORDER BY d.updated_at DESC"
        rows = connection.execute(sql, tuple(params)).fetchall()
        return [_serialize_knowledge_row(row) for row in rows]


def get_knowledge_document(identifier: int | str) -> dict[str, Any] | None:
    with _connect() as connection:
        if isinstance(identifier, int) or (isinstance(identifier, str) and identifier.isdigit()):
            row = connection.execute(
                """
                SELECT d.id, d.slug, d.title, d.category, d.tags, d.content, d.status,
                       d.author, d.reviewer, d.approved_at, d.created_at, d.updated_at, d.is_builtin,
                       d.pending_revision,
                       (SELECT COUNT(*) FROM knowledge_versions v WHERE v.document_id = d.id) AS version_count
                FROM knowledge_documents d
                WHERE d.id = ?
                """,
                (int(identifier),),
            ).fetchone()
        else:
            slug = identifier if identifier.endswith(".md") else f"{identifier}.md"
            row = connection.execute(
                """
                SELECT d.id, d.slug, d.title, d.category, d.tags, d.content, d.status,
                       d.author, d.reviewer, d.approved_at, d.created_at, d.updated_at, d.is_builtin,
                       d.pending_revision,
                       (SELECT COUNT(*) FROM knowledge_versions v WHERE v.document_id = d.id) AS version_count
                FROM knowledge_documents d
                WHERE d.slug = ? OR d.slug = ?
                """,
                (identifier, slug),
            ).fetchone()
        if not row:
            return None
        return _serialize_knowledge_row(row)


def create_knowledge_document(
    title: str,
    category: str,
    content: str,
    tags: str = "",
    status: str = "draft",
    author: str = "agent",
    is_builtin: int = 0,
    custom_slug: str | None = None,
) -> dict[str, Any]:
    with _connect() as connection:
        now = _now()
        if custom_slug:
            slug = custom_slug if custom_slug.endswith(".md") else f"{custom_slug}.md"
        else:
            base_slug = _slugify(title)
            slug = f"{base_slug}.md"
            counter = 1
            while connection.execute("SELECT 1 FROM knowledge_documents WHERE slug = ?", (slug,)).fetchone():
                suffix = f"_{counter}"
                slug = f"{base_slug[:64 - len(suffix)]}{suffix}.md"
                counter += 1

        reviewer = author if status == "published" else None
        approved_at = now if status == "published" else None

        connection.execute(
            """
            INSERT INTO knowledge_documents
                (slug, title, category, tags, content, status, author, reviewer, approved_at, created_at, updated_at, is_builtin)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (slug, title.strip(), category, tags.strip(), content.strip(), status, author, reviewer, approved_at, now, now, is_builtin),
        )
        doc_id = connection.execute("SELECT id FROM knowledge_documents WHERE slug = ?", (slug,)).fetchone()["id"]
        connection.execute(
            """
            INSERT INTO knowledge_versions
                (document_id, version_number, title, category, tags, content, change_summary, author, created_at)
            VALUES (?, 1, ?, ?, ?, ?, 'Tạo mới tài liệu', ?, ?)
            """,
            (doc_id, title.strip(), category, tags.strip(), content.strip(), author, now),
        )
    return get_knowledge_document(doc_id)  # type: ignore[return-value]


def _lock_knowledge_document(connection, identifier: int | str):
    if not _database_url:
        connection.execute("BEGIN IMMEDIATE")
    suffix = " FOR UPDATE" if _database_url else ""
    if isinstance(identifier, int) or str(identifier).isdigit():
        return connection.execute("SELECT * FROM knowledge_documents WHERE id = ?" + suffix,  # noqa: S608 -- fixed dialect suffix
                                  (int(identifier),)).fetchone()
    slug = str(identifier)
    if not slug.endswith(".md"):
        slug += ".md"
    return connection.execute("SELECT * FROM knowledge_documents WHERE slug = ?" + suffix,  # noqa: S608 -- fixed dialect suffix
                              (slug,)).fetchone()


def update_knowledge_document(
    identifier: int | str,
    updates: dict[str, Any],
    actor: str,
    change_summary: str = "Cập nhật nội dung",
) -> dict[str, Any] | None:
    with _connect() as connection:
        doc = _lock_knowledge_document(connection, identifier)
        if not doc:
            return None

        new_title = updates.get("title", doc["title"]).strip() if updates.get("title") is not None else doc["title"]
        new_category = updates.get("category", doc["category"]) if updates.get("category") is not None else doc["category"]
        new_tags = updates.get("tags", doc["tags"]).strip() if updates.get("tags") is not None else doc["tags"]
        new_content = updates.get("content", doc["content"]).strip() if updates.get("content") is not None else doc["content"]
        new_status = updates.get("status", doc["status"]) if updates.get("status") is not None else doc["status"]

        content_changed = (
            new_title != doc["title"]
            or new_category != doc["category"]
            or new_tags != doc["tags"]
            or new_content != doc["content"]
        )

        now = _now()
        reviewer = doc["reviewer"]
        approved_at = doc["approved_at"]

        if new_status == "published" and doc["status"] != "published":
            reviewer = actor
            approved_at = now
        elif new_status in ("draft", "pending_review") and doc["status"] == "published":
            approved_at = None

        existing_pending = _parse_pending_revision(doc["pending_revision"])
        if new_status == "archived":
            next_pending_json = None
        elif new_status == "published":
            content_explicitly_changed = (
                updates.get("content") is not None and new_content != doc["content"]
            )
            if content_explicitly_changed:
                next_pending_json = None
            elif existing_pending is not None:
                synced = dict(existing_pending)
                if synced.get("title") == doc["title"]:
                    synced["title"] = new_title
                if synced.get("category") == doc["category"]:
                    synced["category"] = new_category
                if synced.get("tags") == doc["tags"]:
                    synced["tags"] = new_tags
                next_pending_json = json.dumps(synced, ensure_ascii=False)
            else:
                next_pending_json = None
        else:
            next_pending_json = doc["pending_revision"]

        connection.execute(
            """
            UPDATE knowledge_documents
            SET title = ?, category = ?, tags = ?, content = ?, status = ?,
                reviewer = ?, approved_at = ?, updated_at = ?,
                pending_revision = ?
            WHERE id = ?
            """,
            (new_title, new_category, new_tags, new_content, new_status, reviewer, approved_at, now, next_pending_json, doc["id"]),
        )

        if content_changed:
            max_ver_row = connection.execute(
                "SELECT COALESCE(MAX(version_number), 0) AS max_v FROM knowledge_versions WHERE document_id = ?",
                (doc["id"],),
            ).fetchone()
            next_ver = (max_ver_row["max_v"] or 0) + 1
            connection.execute(
                """
                INSERT INTO knowledge_versions
                    (document_id, version_number, title, category, tags, content, change_summary, author, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (doc["id"], next_ver, new_title, new_category, new_tags, new_content, change_summary, actor, now),
            )

    return get_knowledge_document(doc["id"])


def stage_knowledge_pending_revision(
    identifier: int | str,
    updates: dict[str, Any],
    actor: str,
    change_summary: str = "Đề xuất chỉnh sửa tài liệu",
) -> dict[str, Any] | None:
    """Keep a published document live while staging an agent's revision for admin review."""
    with _connect() as connection:
        doc = _lock_knowledge_document(connection, identifier)
        if not doc:
            return None
        base = _parse_pending_revision(doc["pending_revision"]) or {
            "title": doc["title"],
            "category": doc["category"],
            "tags": doc["tags"],
            "content": doc["content"],
        }
        now = _now()
        staged = {
            "title": updates["title"].strip() if updates.get("title") is not None else base["title"],
            "category": updates["category"] if updates.get("category") is not None else base["category"],
            "tags": updates["tags"].strip() if updates.get("tags") is not None else base["tags"],
            "content": updates["content"].strip() if updates.get("content") is not None else base["content"],
            "change_summary": change_summary,
            "author": actor,
            "submitted_at": now,
        }
        connection.execute(
            "UPDATE knowledge_documents SET pending_revision = ?, updated_at = ? WHERE id = ?",
            (json.dumps(staged, ensure_ascii=False), now, doc["id"]),
        )
    return get_knowledge_document(doc["id"])


def review_knowledge_document(
    identifier: int | str,
    action: str,
    reviewer: str,
    feedback: str = "",
) -> dict[str, Any] | None:

    with _connect() as connection:
        doc = _lock_knowledge_document(connection, identifier)
        if not doc:
            return None
        now = _now()
        pending = _parse_pending_revision(doc["pending_revision"])
        if doc["status"] == "published" and pending is None:
            raise ValueError("Tài liệu đang xuất bản không có bản chỉnh sửa chờ duyệt.")
        if doc["status"] == "archived":
            raise ValueError("Không thể duyệt tài liệu đã lưu trữ (archived).")
        if doc["status"] == "published" and pending is not None:
            if action == "approve":
                new_title = str(pending.get("title") or doc["title"]).strip()
                new_category = str(pending.get("category") or doc["category"])
                new_tags = str(pending.get("tags") if pending.get("tags") is not None else doc["tags"]).strip()
                new_content = str(pending.get("content") or doc["content"]).strip()
                change_note = str(pending.get("change_summary") or "").strip()
                summary = (
                    f"Duyệt bản chỉnh sửa bởi {reviewer}: {change_note}"
                    if change_note
                    else f"Duyệt và áp dụng bản chỉnh sửa bởi {reviewer}"
                )
                connection.execute(
                    """
                    UPDATE knowledge_documents
                    SET title = ?, category = ?, tags = ?, content = ?,
                        pending_revision = NULL, reviewer = ?, approved_at = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (new_title, new_category, new_tags, new_content, reviewer, now, now, doc["id"]),
                )
                ver_title, ver_cat, ver_tags, ver_content = new_title, new_category, new_tags, new_content
            else:
                summary = (
                    f"Từ chối bản chỉnh sửa bởi {reviewer}: {feedback}"
                    if feedback
                    else f"Từ chối bản chỉnh sửa bởi {reviewer} (giữ nguyên bản đã xuất bản)"
                )
                connection.execute(
                    "UPDATE knowledge_documents SET pending_revision = NULL, updated_at = ? WHERE id = ?",
                    (now, doc["id"]),
                )
                ver_title, ver_cat, ver_tags, ver_content = doc["title"], doc["category"], doc["tags"], doc["content"]
        else:
            if action == "approve":
                summary = f"Duyệt và xuất bản bởi {reviewer}"
                connection.execute(
                    """
                    UPDATE knowledge_documents
                    SET status = 'published', pending_revision = NULL, reviewer = ?, approved_at = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (reviewer, now, now, doc["id"]),
                )
            else:
                summary = f"Từ chối duyệt bởi {reviewer}: {feedback}" if feedback else f"Trả về bản nháp bởi {reviewer}"
                connection.execute(
                    """
                    UPDATE knowledge_documents
                    SET status = 'draft', pending_revision = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (now, doc["id"]),
                )
            ver_title, ver_cat, ver_tags, ver_content = doc["title"], doc["category"], doc["tags"], doc["content"]

        max_ver_row = connection.execute(
            "SELECT COALESCE(MAX(version_number), 0) AS max_v FROM knowledge_versions WHERE document_id = ?",
            (doc["id"],),
        ).fetchone()
        next_ver = (max_ver_row["max_v"] or 0) + 1
        connection.execute(
            """
            INSERT INTO knowledge_versions
                (document_id, version_number, title, category, tags, content, change_summary, author, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (doc["id"], next_ver, ver_title, ver_cat, ver_tags, ver_content, summary, reviewer, now),
        )

    return get_knowledge_document(doc["id"])


def list_knowledge_versions(identifier: int | str) -> list[dict[str, Any]]:
    doc = get_knowledge_document(identifier)
    if not doc:
        return []
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT id, document_id, version_number, title, category, tags, content, change_summary, author, created_at
            FROM knowledge_versions
            WHERE document_id = ?
            ORDER BY version_number DESC
            """,
            (doc["id"],),
        ).fetchall()
        return [
            {
                "id": row["id"],
                "document_id": row["document_id"],
                "version_number": row["version_number"],
                "title": row["title"],
                "category": row["category"],
                "tags": row["tags"],
                "content": row["content"],
                "change_summary": row["change_summary"],
                "author": row["author"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]


def restore_knowledge_version(
    identifier: int | str,
    version_number: int,
    actor: str,
) -> dict[str, Any] | None:
    with _connect() as connection:
        doc = _lock_knowledge_document(connection, identifier)
        if not doc:
            return None
        v_row = connection.execute(
            """
            SELECT title, category, tags, content
            FROM knowledge_versions
            WHERE document_id = ? AND version_number = ?
            """,
            (doc["id"], version_number),
        ).fetchone()
        if not v_row:
            return None

        now = _now()
        connection.execute(
            """
            UPDATE knowledge_documents
            SET title = ?, category = ?, tags = ?, content = ?, updated_at = ?
            WHERE id = ?
            """,
            (v_row["title"], v_row["category"], v_row["tags"], v_row["content"], now, doc["id"]),
        )
        max_ver_row = connection.execute(
            "SELECT COALESCE(MAX(version_number), 0) AS max_v FROM knowledge_versions WHERE document_id = ?",
            (doc["id"],),
        ).fetchone()
        next_ver = (max_ver_row["max_v"] or 0) + 1
        connection.execute(
            """
            INSERT INTO knowledge_versions
                (document_id, version_number, title, category, tags, content, change_summary, author, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (doc["id"], next_ver, v_row["title"], v_row["category"], v_row["tags"], v_row["content"],
             f"Khôi phục về phiên bản #{version_number}", actor, now),
        )

    return get_knowledge_document(doc["id"])


def delete_knowledge_document(identifier: int | str) -> bool:
    doc = get_knowledge_document(identifier)
    if not doc:
        return False
    if doc["is_builtin"]:
        raise ValueError("Không thể xóa tài liệu mặc định của hệ thống.")
    with _connect() as connection:
        connection.execute("DELETE FROM knowledge_documents WHERE id = ?", (doc["id"],))
        return True


def get_document_category_from_db(slug_or_source: str) -> str | None:
    doc = get_knowledge_document(slug_or_source)
    return doc["category"] if doc else None


initialize_store()


def get_incident_context(username: str, session_id: str) -> dict | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT a.context FROM assistant_incidents a JOIN chat_sessions s ON s.id = a.session_id "
            "WHERE s.id = ? AND s.user_id = ?", (session_id, username),
        ).fetchone()
    return json.loads(row["context"]) if row else None


def get_ticket_request(username: str, request_key: str) -> dict | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT t.* FROM tickets t JOIN ticket_requests r ON r.ticket_id = t.id "
            "WHERE r.requester = ? AND r.request_key = ?", (username, request_key),
        ).fetchone()
        return _ticket_dict(connection, row) if row else None
