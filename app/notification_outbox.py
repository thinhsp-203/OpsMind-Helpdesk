"""Transactional ticket events and bounded, leased, at-least-once delivery.

Provider acceptance is not human acknowledgement. A crash after a remote send
but before its DB acknowledgement can cause a duplicate when a lease expires.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import logging
import os
import time
import uuid

MAX_ATTEMPTS = 3
LEASE_SECONDS = 120
logger = logging.getLogger(__name__)


ALLOWED_EVENT_TYPES_SQL = (
    "'created', 'escalated', 'sla_due_soon', 'sla_overdue', "
    "'assigned', 'p1_critical', 'p1_ack_reminder'"
)
ALLOWED_CHANNELS_SQL = "'telegram', 'discord', 'email'"
ALLOWED_STATUSES_SQL = (
    "'pending', 'processing', 'accepted', 'failed', "
    "'not_configured', 'config_changed', 'skipped'"
)


def initialize(connection) -> None:
    connection.execute(f"""CREATE TABLE IF NOT EXISTS notification_outbox (
        id TEXT PRIMARY KEY,
        event_id TEXT NOT NULL,
        ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
        event_type TEXT NOT NULL CHECK (event_type IN ({ALLOWED_EVENT_TYPES_SQL})),
        channel TEXT NOT NULL CHECK (channel IN ({ALLOWED_CHANNELS_SQL})),
        recipient TEXT NOT NULL DEFAULT '',
        payload TEXT NOT NULL,
        target_fingerprint TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ({ALLOWED_STATUSES_SQL})),
        attempts INTEGER NOT NULL DEFAULT 0,
        max_attempts INTEGER NOT NULL DEFAULT 3,
        next_attempt_at DOUBLE PRECISION NOT NULL,
        lease_until DOUBLE PRECISION NOT NULL DEFAULT 0,
        lease_token TEXT NOT NULL DEFAULT '',
        last_error TEXT NOT NULL DEFAULT '',
        created_at DOUBLE PRECISION NOT NULL,
        updated_at DOUBLE PRECISION NOT NULL,
        accepted_at DOUBLE PRECISION,
        UNIQUE (event_id, channel, recipient)
    )""")  # noqa: S608 -- fixed schema literals
    _migrate_schema(connection)
    connection.execute('CREATE INDEX IF NOT EXISTS idx_notification_due ON notification_outbox(status, next_attempt_at)')
    connection.execute('CREATE INDEX IF NOT EXISTS idx_notification_history ON notification_outbox(created_at, id)')


def _migrate_schema(connection) -> None:
    from app import store
    if store._database_url:
        connection.execute("ALTER TABLE notification_outbox ADD COLUMN IF NOT EXISTS recipient TEXT NOT NULL DEFAULT ''")
        connection.execute('ALTER TABLE notification_outbox DROP CONSTRAINT IF EXISTS notification_outbox_event_type_check')
        connection.execute(
            f'ALTER TABLE notification_outbox ADD CONSTRAINT notification_outbox_event_type_check '  # noqa: S608
            f'CHECK (event_type IN ({ALLOWED_EVENT_TYPES_SQL}))'
        )
        connection.execute('ALTER TABLE notification_outbox DROP CONSTRAINT IF EXISTS notification_outbox_channel_check')
        connection.execute(
            f'ALTER TABLE notification_outbox ADD CONSTRAINT notification_outbox_channel_check '  # noqa: S608
            f'CHECK (channel IN ({ALLOWED_CHANNELS_SQL}))'
        )
        connection.execute('ALTER TABLE notification_outbox DROP CONSTRAINT IF EXISTS notification_outbox_status_check')
        connection.execute(
            f'ALTER TABLE notification_outbox ADD CONSTRAINT notification_outbox_status_check '  # noqa: S608
            f'CHECK (status IN ({ALLOWED_STATUSES_SQL}))'
        )
        connection.execute('ALTER TABLE notification_outbox DROP CONSTRAINT IF EXISTS notification_outbox_event_id_channel_key')
        connection.execute('ALTER TABLE notification_outbox DROP CONSTRAINT IF EXISTS notification_outbox_event_id_channel_recipient_key')
        connection.execute(
            'ALTER TABLE notification_outbox ADD CONSTRAINT notification_outbox_event_id_channel_recipient_key '
            'UNIQUE (event_id, channel, recipient)'
        )
        return
    row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'notification_outbox'"
    ).fetchone()
    ddl = row['sql'] if row and row['sql'] else ''
    needs_rebuild = any(
        token not in ddl
        for token in ('p1_critical', 'p1_ack_reminder', 'recipient', "'email'", "'skipped'")
    )
    if ddl and needs_rebuild:
        existing_cols = {
            info['name']
            for info in connection.execute('PRAGMA table_info(notification_outbox)').fetchall()
        }
        recipient_expr = 'recipient' if 'recipient' in existing_cols else "''"
        connection.execute(f"""CREATE TABLE notification_outbox_new (
            id TEXT PRIMARY KEY,
            event_id TEXT NOT NULL,
            ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
            event_type TEXT NOT NULL CHECK (event_type IN ({ALLOWED_EVENT_TYPES_SQL})),
            channel TEXT NOT NULL CHECK (channel IN ({ALLOWED_CHANNELS_SQL})),
            recipient TEXT NOT NULL DEFAULT '',
            payload TEXT NOT NULL,
            target_fingerprint TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ({ALLOWED_STATUSES_SQL})),
            attempts INTEGER NOT NULL DEFAULT 0,
            max_attempts INTEGER NOT NULL DEFAULT 3,
            next_attempt_at DOUBLE PRECISION NOT NULL,
            lease_until DOUBLE PRECISION NOT NULL DEFAULT 0,
            lease_token TEXT NOT NULL DEFAULT '',
            last_error TEXT NOT NULL DEFAULT '',
            created_at DOUBLE PRECISION NOT NULL,
            updated_at DOUBLE PRECISION NOT NULL,
            accepted_at DOUBLE PRECISION,
            UNIQUE (event_id, channel, recipient)
        )""")  # noqa: S608 -- fixed schema literals
        connection.execute(
            f"""INSERT INTO notification_outbox_new
                (id, event_id, ticket_id, event_type, channel, recipient, payload, target_fingerprint,
                 status, attempts, max_attempts, next_attempt_at, lease_until, lease_token,
                 last_error, created_at, updated_at, accepted_at)
                SELECT id, event_id, ticket_id, event_type, channel, {recipient_expr}, payload, target_fingerprint,
                       status, attempts, max_attempts, next_attempt_at, lease_until, lease_token,
                       last_error, created_at, updated_at, accepted_at
                FROM notification_outbox"""  # noqa: S608 -- fixed column projection
        )
        connection.execute('DROP TABLE notification_outbox')
        connection.execute('ALTER TABLE notification_outbox_new RENAME TO notification_outbox')


def _email_config_fingerprint() -> str:
    from app import config, email_sender

    try:
        email_sender.validate_email_configuration()
    except ValueError:
        return ''
    fields = (
        'EMAIL_PROVIDER', 'EMAIL_FROM', 'RESEND_API_KEY', 'BREVO_API_KEY', 'EMAIL_WEBHOOK_URL',
        'SMTP_ENABLED', 'SMTP_HOST', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASSWORD',
        'SMTP_USE_TLS', 'SMTP_SSL_VERIFY', 'PUBLIC_BASE_URL', 'DEMO_MODE',
    )
    return hashlib.sha256(json.dumps([getattr(config, name) for name in fields]).encode()).hexdigest()


def target_fingerprint(channel: str, event_type: str = '') -> str:
    if channel == 'telegram':
        from app.notifications import resolve_telegram_chat_id

        token = os.getenv('TELEGRAM_BOT_TOKEN', '').strip().strip("'\"")
        chat = resolve_telegram_chat_id(event_type)
        target = token + '\0' + chat if token and chat else ''
        return hashlib.sha256(target.encode()).hexdigest() if target else ''
    if channel == 'email':
        return _email_config_fingerprint()
    return ''  # Retired/unknown channels must never resolve a target.


def _insert_outbox_row(
    connection,
    *,
    event_id: str,
    ticket_id: int,
    event_type: str,
    channel: str,
    recipient: str,
    payload: dict,
    fingerprint: str,
    status: str,
    now_ts: float,
    last_error: str,
) -> bool:
    from app import store

    serialized = json.dumps(payload, ensure_ascii=False)
    params = (
        uuid.uuid4().hex, event_id, ticket_id, event_type, channel, recipient,
        serialized, fingerprint, status, now_ts, now_ts, now_ts, last_error,
    )
    if store._database_url:
        cursor = connection.execute(
            """INSERT INTO notification_outbox
               (id, event_id, ticket_id, event_type, channel, recipient, payload, target_fingerprint,
                status, next_attempt_at, created_at, updated_at, last_error)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (event_id, channel, recipient) DO NOTHING""",
            params,
        )
    else:
        cursor = connection.execute(
            """INSERT OR IGNORE INTO notification_outbox
               (id, event_id, ticket_id, event_type, channel, recipient, payload, target_fingerprint,
                status, next_attempt_at, created_at, updated_at, last_error)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            params,
        )
    return cursor.rowcount == 1


def _build_payload(ticket: dict, event_type: str, event_id: str, channel: str, extra_payload: dict | None = None) -> dict:
    if channel == 'email':
        # Data minimization: never store ticket description, requester, or raw email address in email outbox payloads.
        payload = {
            'id': ticket.get('id'),
            'title': ' '.join(str(ticket.get('title') or '').split())[:120],
            'category': ticket.get('category'),
            'priority': ticket.get('priority'),
            'created_at': ticket.get('created_at'),
            'sla_deadline': ticket.get('sla_deadline'),
            'status': ticket.get('status'),
        }
    else:
        payload = {
            key: ticket.get(key)
            for key in (
                'id', 'title', 'category', 'priority', 'requester', 'assignee',
                'created_at', 'sla_deadline', 'status',
            )
        }
    if extra_payload:
        payload.update(extra_payload)
    payload.update(notification_event=event_type, notification_event_id=event_id)
    return payload


def _resolve_email_recipient_status(connection, username: str, fingerprint: str) -> tuple[str, str, str]:
    row = connection.execute(
        'SELECT email, is_active, is_deleted FROM users WHERE username = ?',
        (username,),
    ).fetchone()
    if row is None or row['is_deleted']:
        return 'skipped', 'recipient_deleted', ''
    if not row['is_active']:
        return 'skipped', 'recipient_inactive', ''
    email_addr = (row['email'] or '').strip()
    if not email_addr or '@' not in email_addr:
        return 'skipped', 'recipient_missing_email', ''
    if not fingerprint:
        return 'not_configured', 'not_configured', ''
    return 'pending', '', fingerprint


def enqueue(
    connection,
    ticket: dict,
    event_type: str,
    *,
    channels: tuple[str, ...] = ('telegram',),
    recipients: list[str] | tuple[str, ...] | None = None,
    event_id: str | None = None,
    extra_payload: dict | None = None,
) -> int:
    """Caller owns the ticket transaction. No network or independent commit."""
    now = time.time()
    resolved_event_id = event_id or uuid.uuid4().hex
    inserted = 0

    for channel in channels:
        fingerprint = target_fingerprint(channel, event_type)
        payload = _build_payload(ticket, event_type, resolved_event_id, channel, extra_payload)
        if channel == 'email':
            for username in recipients or ():
                clean_user = (username or '').strip()
                if not clean_user:
                    continue
                row_status, last_error, row_fp = _resolve_email_recipient_status(connection, clean_user, fingerprint)
                if _insert_outbox_row(
                    connection,
                    event_id=resolved_event_id,
                    ticket_id=ticket['id'],
                    event_type=event_type,
                    channel='email',
                    recipient=clean_user,
                    payload=payload,
                    fingerprint=row_fp,
                    status=row_status,
                    now_ts=now,
                    last_error=last_error,
                ):
                    inserted += 1
        else:
            if _insert_outbox_row(
                connection,
                event_id=resolved_event_id,
                ticket_id=ticket['id'],
                event_type=event_type,
                channel=channel,
                recipient='',
                payload=payload,
                fingerprint=fingerprint,
                status='pending' if fingerprint else 'not_configured',
                now_ts=now,
                last_error='' if fingerprint else 'not_configured',
            ):
                inserted += 1
    return inserted


def enqueue_assignment_email(
    connection,
    ticket: dict,
    *,
    assignee: str,
    actor: str,
    assigned_at: str,
) -> int:
    """Enqueue an assignment email for the new assignee (deduplicated per assignment timestamp)."""
    event_id = f"assigned:{ticket['id']}:{assignee}:{assigned_at}"
    return enqueue(
        connection,
        ticket,
        'assigned',
        channels=('email',),
        recipients=[assignee],
        event_id=event_id,
        extra_payload={'assigned_by': actor},
    )


def enqueue_p1_critical(connection, ticket: dict, *, actor: str = '') -> int:
    """Enqueue a single P1 critical Telegram alert + email to every active admin (excluding actor)."""
    admin_rows = connection.execute(
        "SELECT username FROM users WHERE role = 'admin' AND is_active = 1 AND is_deleted = 0 "
        "AND username != ? ORDER BY username",
        (actor,),
    ).fetchall()
    admin_usernames = [row['username'] for row in admin_rows]
    event_id = f"p1:{ticket['id']}"
    return enqueue(
        connection,
        ticket,
        'p1_critical',
        channels=('telegram', 'email'),
        recipients=admin_usernames,
        event_id=event_id,
    )


def claim(now: float | None = None) -> dict | None:
    from app import store
    now = time.time() if now is None else now
    with store._connect() as connection:
        # Serialize SQLite writers; PG skips a row already claimed by another worker.
        if not store._database_url:
            connection.execute('BEGIN IMMEDIATE')
        connection.execute("""UPDATE notification_outbox SET status = 'failed',
            last_error = 'lease_expired_delivery_unknown', updated_at = ?, lease_token = '', lease_until = 0
            WHERE status = 'processing' AND lease_until <= ? AND attempts >= max_attempts""", (now, now))
        # Keep legacy Discord history, but never claim it for delivery.
        query = """SELECT * FROM notification_outbox WHERE channel IN ('telegram', 'email') AND attempts < max_attempts AND
            ((status = 'pending' AND next_attempt_at <= ?) OR (status = 'processing' AND lease_until <= ?))
            ORDER BY next_attempt_at, id LIMIT 1"""
        if store._database_url:
            query += ' FOR UPDATE SKIP LOCKED'
        row = connection.execute(query, (now, now)).fetchone()
        if row is None:
            return None
        token = uuid.uuid4().hex
        connection.execute("""UPDATE notification_outbox SET status = 'processing',
            attempts = attempts + 1, lease_token = ?, lease_until = ?, updated_at = ? WHERE id = ?""",
            (token, now + LEASE_SECONDS, now, row['id']))
        claimed = dict(row)
        claimed.update(lease_token=token, attempts=row['attempts'] + 1)
        return claimed


def finish(item: dict, outcome: str, now: float | None = None, *, error_detail: str | None = None) -> bool:
    from app import store
    now = time.time() if now is None else now
    accepted = outcome == 'accepted'
    if accepted:
        status = 'accepted'
        last_error = ''
    elif outcome == 'skipped':
        status = 'skipped'
        last_error = error_detail or 'recipient_skipped'
    elif outcome in {'not_configured', 'config_changed'}:
        status = outcome
        last_error = outcome
    else:
        status = 'failed' if item['attempts'] >= item['max_attempts'] else 'pending'
        last_error = outcome
    attempt_in_cycle = MAX_ATTEMPTS - item['max_attempts'] + item['attempts']
    with store._connect() as connection:
        result = connection.execute("""UPDATE notification_outbox SET status = ?, last_error = ?,
            next_attempt_at = ?, lease_until = 0, lease_token = '', updated_at = ?, accepted_at = ?
            WHERE id = ? AND status = 'processing' AND lease_token = ? AND lease_until > ?""",
            (status, last_error, now + min(300, 5 * 2 ** max(0, min(6, attempt_in_cycle - 1))),
             now, now if accepted else None, item['id'], item['lease_token'], now))
        return result.rowcount == 1


def _lookup_email_recipient(username: str) -> tuple[str | None, str]:
    """Fetch fresh recipient email at send time without holding a DB connection during network I/O."""
    from app import store

    if not username:
        return None, 'recipient_missing_email'
    with store._connect() as connection:
        row = connection.execute(
            'SELECT email, is_active, is_deleted FROM users WHERE username = ?',
            (username,),
        ).fetchone()
    if row is None or row['is_deleted']:
        return None, 'recipient_deleted'
    if not row['is_active']:
        return None, 'recipient_inactive'
    email_addr = (row['email'] or '').strip()
    if not email_addr or '@' not in email_addr:
        return None, 'recipient_missing_email'
    return email_addr, ''


def process_notification_outbox(limit: int = 10) -> int:
    """Short bounded batches; never hold a DB connection while calling a provider."""
    from app import email_sender
    from app.notifications import format_notification_email, notify_telegram

    processed = 0
    for _ in range(limit):
        item = claim()
        if item is None:
            break
        fingerprint = target_fingerprint(item['channel'], item['event_type'])
        error_detail: str | None = None
        if not fingerprint:
            outcome = 'not_configured'
        elif fingerprint != item['target_fingerprint']:
            outcome = 'config_changed'
        elif item['channel'] == 'email':
            to_email, skip_reason = _lookup_email_recipient(item.get('recipient', ''))
            if not to_email:
                outcome = 'skipped'
                error_detail = skip_reason
            else:
                try:
                    payload = json.loads(item['payload'])
                    subject, body = format_notification_email(item['event_type'], payload)
                    ok = email_sender.dispatch_email(
                        to_email,
                        subject,
                        body,
                        extra_record={
                            'type': item['event_type'],
                            'ticket_id': item['ticket_id'],
                            'recipient': item.get('recipient', ''),
                        },
                    )
                    outcome = 'accepted' if ok else 'provider_rejected'
                except Exception:
                    # Persist only an enum, never exception messages containing URLs/tokens.
                    outcome = 'provider_exception'
        else:
            try:
                payload = json.loads(item['payload'])
                outcome = 'accepted' if notify_telegram(payload) else 'provider_rejected'
            except Exception:
                # Persist only an enum, never exception messages containing URLs/tokens.
                outcome = 'provider_exception'
        finish(item, outcome, error_detail=error_detail)
        processed += 1
    return processed


def wake_notification_worker() -> None:
    """A failed post-commit wake-up must not change the ticket's successful response."""
    try:
        process_notification_outbox()
    except Exception as exc:
        logger.warning('Notification wake-up failed: %s', type(exc).__name__)


PUBLIC_COLUMNS = ('id, event_id, ticket_id, event_type, channel, recipient, status, attempts, max_attempts, '
                  'next_attempt_at, last_error, created_at, updated_at, accepted_at')


def list_deliveries(status: str | None = None, limit: int = 50, before_id: str | None = None) -> list[dict]:
    from app import store
    if not 1 <= limit <= 100:
        raise ValueError('Invalid delivery limit')
    with store._connect() as connection:
        conditions, parameters = [], []
        if status:
            conditions.append('status = ?')
            parameters.append(status)
        if before_id:
            cursor = connection.execute('SELECT created_at, id FROM notification_outbox WHERE id = ?', (before_id,)).fetchone()
            if cursor is None:
                raise ValueError('Unknown delivery cursor')
            conditions.append('(created_at < ? OR (created_at = ? AND id < ?))')
            parameters.extend((cursor['created_at'], cursor['created_at'], cursor['id']))
        where = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
        rows = connection.execute(
            f'SELECT {PUBLIC_COLUMNS} FROM notification_outbox{where} ORDER BY created_at DESC, id DESC LIMIT ?',  # noqa: S608 -- fixed columns/clause; values are bound
            (*parameters, limit)).fetchall()
        return [dict(row) for row in rows]


def retry_delivery(delivery_id: str, actor: str) -> None:
    from app import store
    with store._connect() as connection:
        if not store._database_url:
            connection.execute('BEGIN IMMEDIATE')
        query = 'SELECT * FROM notification_outbox WHERE id = ?'
        if store._database_url:
            query += ' FOR UPDATE'
        row = connection.execute(query, (delivery_id,)).fetchone()
        if row is None:
            raise LookupError('Delivery not found')
        if row['status'] not in {'failed', 'not_configured', 'config_changed', 'skipped'}:
            raise ValueError('Only terminal failed, skipped, or unconfigured deliveries can be retried')
        fingerprint = target_fingerprint(row['channel'], row['event_type'])
        if not fingerprint:
            raise ValueError('Channel is not configured')
        if row['channel'] == 'email':
            recipient_status, skip_reason, _ = _resolve_email_recipient_status(
                connection, row['recipient'], fingerprint
            )
            if recipient_status == 'skipped':
                raise ValueError(f'Recipient cannot receive email ({skip_reason})')
        now = time.time()
        connection.execute("""UPDATE notification_outbox SET status = 'pending',
            target_fingerprint = ?, max_attempts = attempts + ?, next_attempt_at = ?,
            updated_at = ?, lease_until = 0, lease_token = '', last_error = '' WHERE id = ?""",
            (fingerprint, MAX_ATTEMPTS, now, now, delivery_id))
        store._record_audit(connection, row['ticket_id'], actor, 'notification_retry', None, None, delivery_id)


SLA_SOON_WINDOW_SECONDS = 30 * 60


def _format_sla_delta(seconds: float) -> str:
    total_minutes = max(1, int(abs(seconds) // 60))
    hours, minutes = divmod(total_minutes, 60)
    if hours > 0:
        return f"{hours} giờ {minutes} phút" if minutes else f"{hours} giờ"
    return f"{minutes} phút"


def scan_sla_alerts(
    now_dt: datetime | None = None,
    soon_window_seconds: int = SLA_SOON_WINDOW_SECONDS,
    actor: str = "system",
    p1_ack_timeout_minutes: int | None = None,
) -> int:
    """Quét các ticket đang mở sắp hết hạn/quá hạn SLA và P1 quá hạn chưa xác nhận tiếp nhận."""
    from app import config, store

    current_dt = datetime.now(timezone.utc) if now_dt is None else now_dt
    if current_dt.tzinfo is None:
        current_dt = current_dt.replace(tzinfo=timezone.utc)
    now_ts = current_dt.timestamp()
    if p1_ack_timeout_minutes is None:
        env_timeout = os.getenv("P1_ACK_TIMEOUT_MINUTES", "").strip()
        try:
            ack_timeout_minutes = max(1, int(env_timeout)) if env_timeout else config.P1_ACK_TIMEOUT_MINUTES
        except ValueError:
            ack_timeout_minutes = config.P1_ACK_TIMEOUT_MINUTES
    else:
        ack_timeout_minutes = max(1, int(p1_ack_timeout_minutes))
    ack_timeout_seconds = ack_timeout_minutes * 60
    enqueued = 0

    with store._connect() as connection:
        if not store._database_url:
            connection.execute('BEGIN IMMEDIATE')
        audit_actor = store._ensure_system_user(connection) if actor == store.SYSTEM_USER else actor
        rows = connection.execute(
            """SELECT id, title, description, category, priority, requester, assignee,
                      created_at, sla_deadline, status, p1_acknowledged_at
               FROM tickets
               WHERE archived_at IS NULL
                 AND status NOT IN ('resolved', 'closed')"""
        ).fetchall()

        p1_trigger_times: dict[int, float] = {}
        p1_outbox_rows = connection.execute(
            "SELECT ticket_id, MIN(created_at) AS triggered_at FROM notification_outbox "
            "WHERE event_type = 'p1_critical' GROUP BY ticket_id"
        ).fetchall()
        for p1_row in p1_outbox_rows:
            if p1_row['triggered_at'] is not None:
                p1_trigger_times[int(p1_row['ticket_id'])] = float(p1_row['triggered_at'])

        for row in rows:
            ticket = dict(row)
            try:
                deadline_dt = datetime.fromisoformat(ticket['sla_deadline'])
                if deadline_dt.tzinfo is None:
                    deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                deadline_dt = None

            if deadline_dt is not None:
                remaining_seconds = (deadline_dt - current_dt).total_seconds()
                if remaining_seconds < 0:
                    event_type = 'sla_overdue'
                    sla_status_text = f"Đã quá hạn {_format_sla_delta(remaining_seconds)}"
                elif remaining_seconds <= soon_window_seconds:
                    event_type = 'sla_due_soon'
                    sla_status_text = f"Sắp hết hạn (còn {_format_sla_delta(remaining_seconds)})"
                else:
                    event_type = ''
                    sla_status_text = ''

                if event_type:
                    event_key_raw = f"sla:{event_type}:{ticket['id']}:{ticket['sla_deadline']}"
                    event_id = hashlib.sha256(event_key_raw.encode('utf-8')).hexdigest()[:32]
                    payload = {
                        key: ticket.get(key)
                        for key in (
                            'id', 'title', 'category', 'priority',
                            'requester', 'assignee', 'created_at', 'sla_deadline', 'status',
                        )
                    }
                    payload.update(
                        notification_event=event_type,
                        notification_event_id=event_id,
                        sla_status_text=sla_status_text,
                    )

                    for channel in ('telegram',):
                        fingerprint = target_fingerprint(channel, event_type)
                        inserted_row = _insert_outbox_row(
                            connection,
                            event_id=event_id,
                            ticket_id=ticket['id'],
                            event_type=event_type,
                            channel=channel,
                            recipient='',
                            payload=payload,
                            fingerprint=fingerprint,
                            status='pending' if fingerprint else 'not_configured',
                            now_ts=now_ts,
                            last_error='' if fingerprint else 'not_configured',
                        )
                        if inserted_row:
                            enqueued += 1
                            store._record_audit(
                                connection,
                                ticket['id'],
                                audit_actor,
                                event_type,
                                None,
                                None,
                                sla_status_text,
                            )

            # C: Unacknowledged P1 reminder (fires at most once after P1_ACK_TIMEOUT_MINUTES)
            if ticket['priority'] == 'urgent' and not ticket.get('p1_acknowledged_at'):
                try:
                    created_dt = datetime.fromisoformat(ticket['created_at'])
                    if created_dt.tzinfo is None:
                        created_dt = created_dt.replace(tzinfo=timezone.utc)
                    created_ts = created_dt.timestamp()
                except (TypeError, ValueError):
                    continue
                p1_start_ts = max(created_ts, p1_trigger_times.get(int(ticket['id']), created_ts))
                elapsed_seconds = now_ts - p1_start_ts
                if elapsed_seconds >= ack_timeout_seconds:
                    reminder_event_id = f"p1_ack_reminder:{ticket['id']}"
                    unack_note = f"Quá {_format_sla_delta(elapsed_seconds)} chưa có nhân viên xác nhận tiếp nhận"
                    reminder_payload = {
                        key: ticket.get(key)
                        for key in (
                            'id', 'title', 'category', 'priority',
                            'requester', 'assignee', 'created_at', 'sla_deadline', 'status',
                        )
                    }
                    reminder_payload.update(
                        notification_event='p1_ack_reminder',
                        notification_event_id=reminder_event_id,
                        unacknowledged_note=unack_note,
                    )
                    fingerprint = target_fingerprint('telegram', 'p1_ack_reminder')
                    if _insert_outbox_row(
                        connection,
                        event_id=reminder_event_id,
                        ticket_id=ticket['id'],
                        event_type='p1_ack_reminder',
                        channel='telegram',
                        recipient='',
                        payload=reminder_payload,
                        fingerprint=fingerprint,
                        status='pending' if fingerprint else 'not_configured',
                        now_ts=now_ts,
                        last_error='' if fingerprint else 'not_configured',
                    ):
                        enqueued += 1
                        store._record_audit(
                            connection,
                            ticket['id'],
                            audit_actor,
                            'p1_ack_reminder',
                            None,
                            None,
                            unack_note,
                        )

    return enqueued
