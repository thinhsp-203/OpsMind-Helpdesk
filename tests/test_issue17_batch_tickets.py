from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app import store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    database = tmp_path / "issue17.sqlite3"
    monkeypatch.setattr(store, "_database_path", database)
    monkeypatch.setattr(store, "_database_url", "")
    store.initialize_store()
    store.reset_store()
    yield database


def _auth(username: str = "admin") -> dict[str, str]:
    response = client.post(
        "/auth/login",
        json={"username": username, "password": username},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def _count_queries(
    monkeypatch: pytest.MonkeyPatch,
    fn: Callable[[], Any],
) -> tuple[Any, list[str]]:
    original_connect = store._connect
    executed_sql: list[str] = []

    class CountingConnection:
        def __init__(self, real: sqlite3.Connection) -> None:
            self._real = real

        def __enter__(self) -> CountingConnection:
            self._real.__enter__()
            return self

        def __exit__(self, *args: object) -> bool | None:
            return self._real.__exit__(*args)

        def execute(self, sql: str, parameters: Any = ()) -> sqlite3.Cursor:
            executed_sql.append(sql.strip())
            return self._real.execute(sql, parameters)

        def executemany(self, sql: str, parameters: Any) -> sqlite3.Cursor:
            executed_sql.append(sql.strip())
            return self._real.executemany(sql, parameters)

        def __getattr__(self, name: str) -> Any:
            return getattr(self._real, name)

    monkeypatch.setattr(store, "_connect", lambda: CountingConnection(original_connect()))
    try:
        result = fn()
    finally:
        monkeypatch.setattr(store, "_connect", original_connect)
    return result, executed_sql


def _seed_tickets_with_relations(count: int) -> list[int]:
    ticket_ids: list[int] = []
    for idx in range(count):
        requester = "user" if idx % 2 == 0 else "agent"
        category = ("network", "hardware", "software", "security")[idx % 4]
        priority = ("low", "medium", "high", "urgent")[idx % 4]
        ticket = store.create_ticket(
            f"Issue17 Ticket {idx:02d}",
            f"Detailed synthetic description for ticket {idx:02d}.",
            category,
            priority,
            requester,
        )
        tid = ticket["id"]
        ticket_ids.append(tid)

        if idx > 0:
            store.add_comment(tid, requester, f"Comment 1 on {tid}")
            store.add_comment(tid, "agent", f"Comment 2 on {tid}")
            store.add_comment(tid, "admin", f"Comment 3 on {tid}")
            store.add_attachment(
                tid,
                f"att-{tid}-a",
                f"diag_{tid}_a.txt",
                f"stored_{tid}_a.txt",
                "text/plain",
                128,
                requester,
            )
            store.add_attachment(
                tid,
                f"att-{tid}-b",
                f"screen_{tid}_b.png",
                f"stored_{tid}_b.png",
                "image/png",
                2048,
                "agent",
            )
    return ticket_ids


def test_list_tickets_empty_executes_single_query(monkeypatch: pytest.MonkeyPatch) -> None:
    tickets, queries = _count_queries(monkeypatch, lambda: store.list_tickets("admin", "admin"))
    assert tickets == []
    assert len(queries) == 1


@pytest.mark.parametrize("ticket_count", [1, 5, 25])
def test_list_tickets_executes_constant_queries_regardless_of_n(
    monkeypatch: pytest.MonkeyPatch,
    ticket_count: int,
) -> None:
    _seed_tickets_with_relations(ticket_count)
    archived = store.create_ticket(
        "Archived ticket excluded",
        "This archived ticket must not appear in list_tickets.",
        "general",
        "low",
        "user",
    )
    store.archive_ticket(archived["id"], "admin")

    tickets, queries = _count_queries(monkeypatch, lambda: store.list_tickets("admin", "admin"))
    assert len(tickets) == ticket_count
    assert len(queries) <= 3, f"Expected <= 3 SQL queries for N={ticket_count}, got {len(queries)}: {queries}"


def test_list_tickets_and_api_have_full_parity_ordering_and_filters(
    isolated_database: Path,
) -> None:
    seeded_ids = _seed_tickets_with_relations(6)
    # Ticket 0 intentionally has 0 comments and 0 attachments
    assert seeded_ids[0] > 0

    # Assign and update statuses/timestamps to exercise ordering & filters
    store.assign_ticket(seeded_ids[1], "agent", "admin")
    store.update_ticket_status(seeded_ids[1], "in_progress", "agent")
    store.update_ticket_status(seeded_ids[1], "resolved", "agent")

    archived = store.create_ticket(
        "Archived Parity Ticket",
        "Must stay hidden from both list and get.",
        "software",
        "low",
        "user",
    )
    store.archive_ticket(archived["id"], "admin")

    # Verify exact parity between list_tickets and get_ticket
    listed = store.list_tickets("admin", "admin")
    assert len(listed) == 6
    assert [(t["updated_at"], t["id"]) for t in listed] == sorted(
        [(t["updated_at"], t["id"]) for t in listed],
        reverse=True,
    )
    for item in listed:
        single = store.get_ticket(item["id"])
        assert single == item

    # Empty relations ticket has [] lists
    zero_rel = next(t for t in listed if t["id"] == seeded_ids[0])
    assert zero_rel["comments"] == []
    assert zero_rel["attachments"] == []

    # Multiple comments ordered by id and attachments ordered by created_at
    rich_item = next(t for t in listed if t["id"] == seeded_ids[2])
    assert [c["comment"] for c in rich_item["comments"]] == [
        f"Comment 1 on {seeded_ids[2]}",
        f"Comment 2 on {seeded_ids[2]}",
        f"Comment 3 on {seeded_ids[2]}",
    ]
    assert [a["original_name"] for a in rich_item["attachments"]] == [
        f"diag_{seeded_ids[2]}_a.txt",
        f"screen_{seeded_ids[2]}_b.png",
    ]

    # API parity: GET /tickets vs GET /tickets/{id}
    admin_headers = _auth("admin")
    list_res = client.get("/tickets", headers=admin_headers)
    assert list_res.status_code == 200
    api_tickets = list_res.json()
    assert len(api_tickets) == 6
    for item in api_tickets:
        detail_res = client.get(f"/tickets/{item['id']}", headers=admin_headers)
        assert detail_res.status_code == 200
        assert detail_res.json() == item

    # Role visibility: user sees only own tickets (even indices: 0, 2, 4)
    user_res = client.get("/tickets", headers=_auth("user"))
    assert user_res.status_code == 200
    user_tickets = user_res.json()
    assert {t["id"] for t in user_tickets} == {seeded_ids[0], seeded_ids[2], seeded_ids[4]}

    # Filters: status, category, query, date range
    resolved_only = store.list_tickets("admin", "admin", status="resolved")
    assert [t["id"] for t in resolved_only] == [seeded_ids[1]]
    net_only = store.list_tickets("admin", "admin", category="network")
    assert all(t["category"] == "network" for t in net_only)
    queried = store.list_tickets("admin", "admin", query="Ticket 03")
    assert [t["id"] for t in queried] == [seeded_ids[3]]

    # Analytics export continues to work cleanly via list_tickets
    export_res = client.get("/analytics/export", headers=admin_headers)
    assert export_res.status_code == 200
    assert "Issue17 Ticket 02" in export_res.text


def test_get_user_activity_executes_single_sql_query(monkeypatch: pytest.MonkeyPatch) -> None:
    t1 = store.create_ticket("Activity T1", "Created by user and resolved by agent.", "network", "medium", "user")
    t2 = store.create_ticket("Activity T2", "Created by user and closed by agent.", "software", "low", "user")
    t3 = store.create_ticket("Activity T3", "Created by admin and assigned to agent.", "hardware", "high", "admin")
    t_arch = store.create_ticket("Activity T4", "Archived ticket excluded from counts.", "general", "low", "user")

    store.assign_ticket(t1["id"], "agent", "admin")
    store.update_ticket_status(t1["id"], "in_progress", "agent")
    store.update_ticket_status(t1["id"], "resolved", "agent")

    store.assign_ticket(t2["id"], "agent", "admin")
    store.update_ticket_status(t2["id"], "in_progress", "agent")
    store.update_ticket_status(t2["id"], "resolved", "agent")
    store.update_ticket_status(t2["id"], "closed", "admin")

    store.assign_ticket(t3["id"], "agent", "admin")
    store.assign_ticket(t_arch["id"], "agent", "admin")
    store.archive_ticket(t_arch["id"], "admin")

    user_activity, user_queries = _count_queries(monkeypatch, lambda: store.get_user_activity("user"))
    assert user_activity == {"tickets_created": 2, "tickets_assigned": 0, "tickets_resolved": 0}
    assert len(user_queries) == 1

    agent_activity, agent_queries = _count_queries(monkeypatch, lambda: store.get_user_activity("agent"))
    assert agent_activity == {"tickets_created": 0, "tickets_assigned": 3, "tickets_resolved": 2}
    assert len(agent_queries) == 1
