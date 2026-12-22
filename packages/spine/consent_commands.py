"""STOP ALL, a member's texted consent command (ruling 211; issue 532).

Ruling 211: STOP stays per channel (ruling 116), and STOP ALL by text
withholds a member's routine notices on every channel; emergency alerts may
still be sent. Two pieces live here, and the webhook (`api/app.py`,
`sms_inbound`) decides when they run: only when the tripwire and the
reserved-word reading do not engage the text, and only on a fictional campus,
because the reply is a DRAFT sentence the founder has not seated (ruling 201).

`is_stop_all` is a bounded list of forms, never a search inside a message: a
text that reports harm and merely contains the words stays a report.

`stop_all` writes the act. The send side is unchanged: `notify/send.py`'s
`_consent_why` already withholds routine and elevated notices from a contact
row that is `opted_out`, and sends the Q-38 band anyway.
"""
import re

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None

from packages.spine.notify.send import record_endpoint_suppression
from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.tenancy import assert_session_tenant


def _assert_cursor_ready(cur, *, action: str) -> None:
    """Fail closed with `RuntimeError` when `cur` or its connection is closed
    or in `INERROR`/`ACTIVE`/`UNKNOWN` (#3319). `MagicMock`-compatible: uses
    `is True` for `closed` and `isinstance(..., _PgTransactionStatus)` for
    transaction status."""
    if getattr(cur, "closed", False) is True:
        raise RuntimeError(f"{action} refused: database cursor is closed")
    conn = getattr(cur, "connection", None)
    if conn is None:
        return
    if getattr(conn, "closed", False) is True:
        raise RuntimeError(f"{action} refused: database connection is closed")
    if getattr(conn, "broken", False) is True:
        raise RuntimeError(f"{action} refused: database connection is broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    if _PgTransactionStatus is not None and isinstance(tx_status, _PgTransactionStatus):
        if tx_status not in (_PG_TX_IDLE, _PG_TX_INTRANS):
            raise RuntimeError(
                f"{action} refused: connection transaction_status is "
                f"{tx_status!r} (expected IDLE or INTRANS)"
            )

#: Space, tab, CR, LF and no-break space, and nothing else: `str.split()` and
#: `str.strip()` with no argument also take some 25 other characters.
SEP = " \t\r\n "
_SEP_RUN = re.compile("[" + SEP + "]+")


def is_stop_all(body: str) -> bool:
    """Whether the whole body is the two words STOP and ALL: ASCII letters in
    any letter case, separated and surrounded only by `SEP`, optionally
    ending in one run of `.` and `!`. Returns `False` for any non-exact
    `str`."""
    if type(body) is not str:
        return False
    text = body.strip(SEP).rstrip(".!").strip(SEP)
    words = _SEP_RUN.split(text)
    return (len(words) == 2
            and all(w.isascii() and w.isalpha() for w in words)
            and [w.upper() for w in words] == ["STOP", "ALL"])


def stop_all(cur, tenant_id: str, endpoint: str) -> None:
    """Record STOP ALL from `endpoint`, inside the caller's transaction.

    WHO IS STOPPED: every member with a live `sms` row on this endpoint,
    WHATEVER that row's `opted_out` reads. Found that way, and not by
    `_sms_consent`'s `opted_out IS DISTINCT FROM` update, because that finds
    nobody once her SMS row is already opted out by a STOP, and her email
    would then never be stopped.

    WHAT IS WRITTEN: each of her live `sms` and `email` rows that is not yet
    opted out is superseded, then re-inserted opted out with the same channel
    and endpoint (the one-live index refuses the reverse order). A row
    already opted out is left alone, so a repeat writes nothing. The
    endpoint's own SMS suppression is recorded whether or not a member
    matched (Q-37, as STOP does); an email endpoint gets none."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_cursor_ready(cur, action="consent_commands.stop_all")
    assert_session_tenant(cur, tenant_id)
    endpoint = require_visible_single_line(endpoint, field="endpoint")
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.member_contacts WHERE "
        "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
        "superseded_at IS NULL ORDER BY member_ref", (tenant_id, endpoint))
    for (member_ref,) in cur.fetchall():
        cur.execute(
            "UPDATE spine.member_contacts SET superseded_at = now() WHERE "
            "tenant_id = %s AND member_ref = %s AND channel IN "
            "('sms','email') AND superseded_at IS NULL AND opted_out IS NOT "
            "TRUE RETURNING channel, endpoint", (tenant_id, member_ref))
        for channel, ep in cur.fetchall():
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,%s,%s,'member_sms_stop_all',now(),now(),true)",
                (tenant_id, member_ref, channel, ep))
    record_endpoint_suppression(
        cur, tenant_id=tenant_id, channel="sms", endpoint=endpoint,
        suppressed=True, source="sms_stop_all")
