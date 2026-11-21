"""Transactional known-ID outcomes for the six fictional operator commands."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from typing import Callable, Literal
from uuid import UUID

import psycopg

from packages.spine.tenancy import assert_session_tenant


class Unavailable(Exception):
    """The ID has no currently visible, usable outcome."""


class BindingConflict(Exception):
    """A currently visible ID is already bound to a different request."""


@dataclass(frozen=True)
class Outcome:
    command_id: UUID
    operation: str
    state: Literal["committed", "refused"]


def command_issued_at(command_id: UUID) -> datetime:
    """Read the immutable millisecond timestamp in a standard UUIDv7."""
    if command_id.version != 7:
        raise ValueError("command_id must be a UUIDv7")
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    try:
        return epoch + timedelta(milliseconds=command_id.int >> 80)
    except OverflowError as exc:
        raise ValueError("command_id timestamp is unrepresentable") from exc


def _prepare(cur, tenant_id: str, operator_id: str, command_id: UUID) -> str:
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT 1 FROM spine.tenants WHERE tenant_id = %s AND synthetic FOR SHARE",
        (tenant_id,),
    )
    if cur.fetchone() is None:
        raise Unavailable
    cur.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (f"operator_command:{tenant_id}:{command_id}",),
    )
    cur.execute(
        "SELECT handle FROM spine.operators "
        "WHERE tenant_id = %s AND operator_id = %s AND active FOR SHARE",
        (tenant_id, operator_id),
    )
    operator = cur.fetchone()
    if operator is None:
        raise Unavailable
    return operator[0]


def _window(cur, tenant_id: str, command_id: UUID) -> tuple[bool, datetime]:
    issued_at = command_issued_at(command_id)
    cur.execute(
        "SELECT clock_timestamp() < issue_until, replay_until "
        "FROM spine.operator_command_windows "
        "WHERE tenant_id = %s AND issue_from <= %s AND %s < issue_until "
        "AND %s <= clock_timestamp() AND clock_timestamp() < replay_until",
        (tenant_id, issued_at, issued_at, issued_at),
    )
    row = cur.fetchone()
    if row is None:
        raise Unavailable
    return row


def _visible_card(cur, tenant_id: str, card_id: str) -> None:
    # Same card access as the witnessed direct console card reads, including
    # completed cards. The card must still exist in this tenant.
    cur.execute(
        "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR KEY SHARE",
        (tenant_id, card_id),
    )
    if cur.fetchone() is None:
        raise Unavailable


def _recorded(cur, tenant_id: str, operator_id: str, command_id: UUID, deadline: datetime):
    cur.execute(
        "SELECT operator_id, card_id, operation, request_digest, state "
        "FROM spine.operator_commands WHERE tenant_id = %s AND command_id = %s",
        (tenant_id, command_id),
    )
    row = cur.fetchone()
    if row is None:
        return None
    owner, card_id, operation, digest, state = row
    if str(owner) != operator_id:
        raise Unavailable
    _visible_card(cur, tenant_id, str(card_id))
    cur.execute("SELECT clock_timestamp() < %s", (deadline,))
    if not cur.fetchone()[0]:
        raise Unavailable
    return Outcome(command_id, operation, state), digest


def submit(
    conn, *, tenant_id: str, operator_id: str, command_id: UUID, operation: str,
    fields: dict, write: Callable[[str], None],
    check_target: Callable[[object], None],
) -> Outcome:
    """Use one outer transaction for the writer and its durable outcome."""
    fingerprint = sha256(json.dumps(
        [operation, fields], sort_keys=True, separators=(",", ":"),
    ).encode()).digest()
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
        handle = _prepare(cur, tenant_id, operator_id, command_id)
        accepting, deadline = _window(cur, tenant_id, command_id)
        recorded = _recorded(cur, tenant_id, operator_id, command_id, deadline)
        if recorded is not None:
            outcome, previous = recorded
            if previous != fingerprint:
                raise BindingConflict
            return outcome
        if not accepting:
            raise Unavailable
        _visible_card(cur, tenant_id, fields["card_id"])
        check_target(cur)
        try:
            # A domain refusal may have done preliminary writes. Roll those
            # back before recording the refusal in the outer transaction.
            with conn.transaction():
                write(handle)
        except (ValueError, psycopg.IntegrityError):
            state = "refused"
        except LookupError as exc:
            raise Unavailable from exc
        else:
            state = "committed"
        cur.execute(
            "INSERT INTO spine.operator_commands "
            "(tenant_id, command_id, operator_id, card_id, operation, "
            "request_digest, state, expires_at) "
            "SELECT %s, %s, %s, %s, %s, %s, %s, %s "
            "WHERE clock_timestamp() < %s",
            (tenant_id, command_id, operator_id, fields["card_id"], operation,
             fingerprint, state, deadline, deadline),
        )
        if cur.rowcount != 1:
            raise Unavailable
        return Outcome(command_id, operation, state)


def outcome(conn, *, tenant_id: str, operator_id: str, command_id: UUID) -> Outcome:
    """Read a visible outcome for one exact ID, with no discovery surface."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
        _prepare(cur, tenant_id, operator_id, command_id)
        _, deadline = _window(cur, tenant_id, command_id)
        recorded = _recorded(cur, tenant_id, operator_id, command_id, deadline)
        if recorded is None:
            raise Unavailable
        return recorded[0]


def expire(conn) -> int:
    """Erase due associations using the worker's existing tenant session."""
    with conn.cursor() as cur:
        cur.execute("SELECT spine.expire_operator_commands()")
        return cur.fetchone()[0]
