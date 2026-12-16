"""Zero-DB offline red-first regression witnesses for Batch 54H (#3296 & #3297).

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3296 [P0] (``packages/spine/roles.py``: ``is_shield_seat``,
     ``require_active_non_shield_operator``, ``_known``, ``holds``, ``holders``):
       - Materializes ``tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")``
         first across all 4 DB functions, rejecting ``CrossTenantStr`` (``str``
         subclasses), ``uuid.UUID`` subclasses, ``urn:uuid:``, and malformed
         values BEFORE opening any transaction/cursor or running any SQL.
       - Runs ``assert_session_tenant(cur, tenant_id)`` strictly BEFORE handle,
         role, or zone validation across all 4 DB functions.
       - Enforces exact ``type(role) is str and role in _ROLES`` in ``_known``
         (rejecting ``str`` subclasses such as ``_EvilRoleStr``) and exact
         canonical operator handle checks (``is_canonical_operator_handle``)
         plus exact ``str``/``None`` zone checks.
       - Wraps ``holds()`` and ``holders()`` in ``_read_snapshot(conn)``:
         * fails closed with ``RuntimeError`` on ``INERROR``, ``ACTIVE``,
           ``UNKNOWN``, and closed connections;
         * on ``autocommit=False, IDLE``, runs inside ``conn.transaction()``
           with ``SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY``
           and returns cleanly to ``IDLE`` on both success and exception;
         * preserves caller-owned ``INTRANS`` and ``autocommit=True`` without
           nesting ``BEGIN`` or ``SET TRANSACTION``;
         * remains compatible with minimal offline test doubles and
           ``MagicMock`` connections.
  2. #3297 [P0] (``packages/spine/triage/release.py``: ``confirm_handoff``,
     ``record_contact_attempt``, ``sms_only``, ``bare_appeal``,
     ``web_unrendered``):
       - Materializes ``tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")``
         first across all 5 DB entry points BEFORE any transaction or SQL.
       - Fails closed with ``RuntimeError`` on ``INERROR``/``ACTIVE``/``UNKNOWN``/
         closed connections before opening ``conn.transaction()``.
       - Calls ``assert_session_tenant(cur, tenant_id)`` strictly BEFORE
         validating ``card_id``, ``actor_ref``, or ``reason`` (curing
         pre-tenancy validation inversions).
       - Canonicalizes ``card_id`` via ``require_canonical_uuid`` AFTER tenancy
         so ``urn:uuid:``, subclasses, and malformed values raise clean
         ``ValueError`` instead of PG ``22P02``.
       - Binds ONLY exact canonical primitive ``str`` values into every SQL
         statement.

Fictional data only (``example.edu``, ``555-01xx``).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.triage import release as triage_release  # noqa: E402

# Hex-bearing synthetic UUIDs so .upper() actually differs from .lower().
T1 = "0000abcd-0000-4000-8000-000000003296"
T2 = "0000dcba-0000-4000-8000-000000003296"
CARD_ID = "1111abcd-2222-4333-8444-555555553297"
VALID_ACTOR = "dean-rivera"
VALID_REASON = "Fictional: confirmed handoff with campus safety dispatch."


class CrossTenantStr(str):
    """Adversarial ``str`` subclass carrying T2 while spoofing ``__str__`` as T1."""

    def __new__(cls, raw: str = T2, spoofed: str = T1):
        obj = super().__new__(cls, raw)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _PlainStrSub(str):
    """Plain ``str`` subclass wrapping an otherwise valid value."""


class _EvilRoleStr(str):
    """Adversarial ``str`` subclass pretending to be a known role."""


class _SpoofEqRoleStr(str):
    """Adversarial ``str`` subclass overriding ``__eq__`` to match ``'approver'``."""

    def __eq__(self, other: object) -> bool:
        if other == "approver":
            return True
        return super().__eq__(other)


class _EvilHandleStr(str):
    """Adversarial ``str`` subclass wrapping a valid operator handle."""


class _EvilZoneStr(str):
    """Adversarial ``str`` subclass wrapping a zone name."""


class _EvilUUID(uuid.UUID):
    """Adversarial ``uuid.UUID`` subclass spoofing ``__str__``."""

    def __str__(self) -> str:
        return T1


def _assert_exact_str_params(params) -> None:
    """Assert every bound UUID/text SQL param is an exact primitive ``str``
    (or ``None`` / ``int`` where lawful), never a subclass or ``urn:uuid:``."""
    if params is None:
        return
    values = params.values() if isinstance(params, dict) else params
    for v in values:
        if v is None or type(v) is int:
            continue
        if type(v) is not str:
            raise AssertionError(
                f"SQL param must be exact primitive str, got {type(v).__name__}: {v!r}"
            )
        if v.lower().startswith("urn:uuid:"):
            raise AssertionError(f"SQL param leaked urn:uuid: prefix: {v!r}")


class _RecordingCursor:
    """Offline cursor verifying strict canonical primitive-str SQL bindings."""

    def __init__(self, conn: "_RecordingConn"):
        self._conn = conn
        self._one = None
        self._all: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(str(sql).split())
        _assert_exact_str_params(params)
        self._conn.queries.append((norm, params, self._conn.tx_depth))
        if (
            self._conn.info.transaction_status == TransactionStatus.IDLE
            and not self._conn.autocommit
            and self._conn.tx_depth == 0
        ):
            # Emulate psycopg3 autocommit=False implicit BEGIN on first SQL.
            self._conn.info.transaction_status = TransactionStatus.INTRANS
        upper = norm.upper()
        if upper.startswith("SET TRANSACTION "):
            self._one = None
            self._all = []
            self.rowcount = 0
            return
        if norm == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            self._all = [self._one]
            self.rowcount = 1
            return
        if upper == "SHOW TRANSACTION_ISOLATION":
            self._one = (self._conn.isolation,)
            self._all = [self._one]
            self.rowcount = 1
            return
        if upper.startswith("LOCK TABLE "):
            self._one = None
            self._all = []
            self.rowcount = 0
            return
        # Domain queries
        self._conn.domain_queries.append((norm, params))
        if self._conn.handler is not None:
            res = self._conn.handler(norm, params, self)
            if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
                self._all = list(res[1])
                self._one = self._all[0] if self._all else None
                self.rowcount = len(self._all)
            else:
                self._one = res
                self._all = [res] if res is not None else []
            return
        self._one = (False,)
        self._all = []
        self.rowcount = 0

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _RecordingConn:
    """Offline psycopg3-shaped connection tracking transaction transitions and SQL."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool = False,
        isolation: str = "read committed",
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed = closed
        self.isolation = isolation
        self.handler = handler
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.tx_depth = 0
        self.tx_events: list[str] = []
        self.queries: list[tuple[str, object, int]] = []
        self.domain_queries: list[tuple[str, object]] = []

    def cursor(self):
        return _RecordingCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        if self.info.transaction_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            raise AssertionError(
                f"conn.transaction() opened on unhealthy status {self.info.transaction_status!r}"
            )
        outer = self.tx_depth == 0 and self.info.transaction_status == TransactionStatus.IDLE
        self.tx_depth += 1
        self.tx_events.append("enter")
        if outer:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_events.append("rollback")
            self.tx_depth -= 1
            if outer:
                self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.tx_events.append("commit")
            self.tx_depth -= 1
            if outer:
                self.info.transaction_status = TransactionStatus.IDLE


class _TouchForbiddingConn:
    """Fails immediately if any transaction or cursor opens before tenant validation."""

    def __init__(self):
        self.autocommit = False
        self.closed = False
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def transaction(self):
        raise AssertionError("conn.transaction() must not open for invalid tenant_id")

    def cursor(self):
        raise AssertionError("conn.cursor() must not open for invalid tenant_id")


class _TouchForbiddingCursor:
    """Fails immediately if any SQL executes before tenant_id materialization."""

    def execute(self, sql, params=None):
        raise AssertionError(f"SQL must not execute for invalid tenant_id: {sql}")


# ═══════════════════════════════════════════════════════════════════════════
# #3296 [P0] — packages/spine/roles.py
# ═══════════════════════════════════════════════════════════════════════════


class Roles3296TenantMaterializationTest(unittest.TestCase):
    """#3296: tenant_id canonicalized BEFORE any SQL across all 4 DB functions."""

    BAD_TENANTS = {
        "cross_tenant_str": CrossTenantStr(T2, T1),
        "plain_str_subclass": _PlainStrSub(T1),
        "urn_prefix": f"urn:uuid:{T1}",
        "evil_uuid_subclass": _EvilUUID(T2),
        "trailing_newline": f"{T1}\n",
        "leading_space": f" {T1}",
        "not_a_uuid": "not-a-uuid",
        "empty": "",
        "none": None,
        "int": 42,
    }

    def test_all_four_functions_reject_bad_tenant_id_before_any_sql(self):
        for label, bad_tid in self.BAD_TENANTS.items():
            with self.subTest(fn="is_shield_seat", tenant=label):
                with self.assertRaises(ValueError):
                    roles.is_shield_seat(_TouchForbiddingCursor(), bad_tid, VALID_ACTOR)
            with self.subTest(fn="require_active_non_shield_operator", tenant=label):
                with self.assertRaises(ValueError):
                    roles.require_active_non_shield_operator(
                        _TouchForbiddingCursor(), bad_tid, VALID_ACTOR
                    )
            with self.subTest(fn="holds", tenant=label):
                with self.assertRaises(ValueError):
                    roles.holds(
                        _TouchForbiddingConn(),
                        tenant_id=bad_tid,
                        handle=VALID_ACTOR,
                        role="approver",
                    )
            with self.subTest(fn="holders", tenant=label):
                with self.assertRaises(ValueError):
                    roles.holders(
                        _TouchForbiddingConn(),
                        tenant_id=bad_tid,
                        role="approver",
                    )

    def test_all_four_functions_canonicalize_pg_uuid_variants_to_exact_str(self):
        variants = {
            "canonical": T1,
            "upper": T1.upper(),
            "hex32": T1.replace("-", ""),
            "hex32_upper": T1.replace("-", "").upper(),
            "braced": "{" + T1 + "}",
            "braced_upper": "{" + T1.upper() + "}",
            "uuid_obj": uuid.UUID(T1),
        }

        def handler(sql, params, cur):
            upper = sql.upper()
            if "FROM SPINE.OPERATORS O" in upper:
                return (True,)
            if "SELECT EXISTS" in upper:
                return (False,)
            if "SELECT DISTINCT R.HANDLE" in upper:
                return ("__rows__", [(VALID_ACTOR,)])
            raise AssertionError(f"Unexpected SQL: {sql}")

        for label, variant in variants.items():
            with self.subTest(variant=label):
                conn = _RecordingConn(session_tenant=T1, autocommit=True, handler=handler)
                with conn.cursor() as cur:
                    self.assertFalse(roles.is_shield_seat(cur, variant, VALID_ACTOR))
                    roles.require_active_non_shield_operator(cur, variant, VALID_ACTOR)
                self.assertFalse(
                    roles.holds(conn, tenant_id=variant, handle=VALID_ACTOR, role="approver")
                )
                self.assertEqual(
                    roles.holders(conn, tenant_id=variant, role="approver"),
                    [VALID_ACTOR],
                )
                self.assertGreaterEqual(len(conn.domain_queries), 5)
                for sql, params in conn.domain_queries:
                    self.assertIs(type(params["t"]), str, sql)
                    self.assertEqual(params["t"], T1, sql)


class Roles3296TenancyBeforeValidationTest(unittest.TestCase):
    """#3296: assert_session_tenant(cur, tenant_id) runs STRICTLY BEFORE
    handle/role/zone validation across all 4 DB functions."""

    def test_unset_and_mismatched_tenant_refused_before_bad_handle_or_role(self):
        tenant_cases = (
            ("unset", None, "app.tenant_id"),
            ("mismatched", T2, "different campus"),
        )
        for label, session_tenant, expected_msg in tenant_cases:
            with self.subTest(fn="require_active_non_shield_operator", session=label):
                conn = _RecordingConn(session_tenant=session_tenant, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        roles.require_active_non_shield_operator(
                            cur, T1, " bad handle \n"
                        )
                self.assertEqual(conn.domain_queries, [])

            with self.subTest(fn="is_shield_seat", session=label):
                conn = _RecordingConn(session_tenant=session_tenant, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        roles.is_shield_seat(cur, T1, _EvilHandleStr(VALID_ACTOR))
                self.assertEqual(conn.domain_queries, [])

            with self.subTest(fn="holds_bad_role", session=label):
                conn = _RecordingConn(session_tenant=session_tenant, autocommit=False)
                with self.assertRaisesRegex(ValueError, expected_msg):
                    roles.holds(
                        conn,
                        tenant_id=T1,
                        handle=" bad handle ",
                        role="not_a_known_role",
                    )
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            with self.subTest(fn="holders_bad_role", session=label):
                conn = _RecordingConn(session_tenant=session_tenant, autocommit=False)
                with self.assertRaisesRegex(ValueError, expected_msg):
                    roles.holders(conn, tenant_id=T1, role=_EvilRoleStr("approver"))
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class Roles3296ExactTypeValidationTest(unittest.TestCase):
    """#3296: _known rejects role str-subclasses; handles and zones reject subclasses."""

    def test_known_rejects_evil_role_subclasses_and_unknown_values(self):
        for ok in ("approver", "shield_officer", "shield_backup", "on_call"):
            self.assertEqual(roles._known(ok), ok)
            self.assertIs(type(roles._known(ok)), str)

        bad_roles = (
            _EvilRoleStr("approver"),
            _EvilRoleStr("shield_officer"),
            _SpoofEqRoleStr("janitor"),
            "janitor",
            "Approver",
            "approvers",
            "",
            None,
            123,
            b"approver",
        )
        for bad in bad_roles:
            with self.subTest(role=repr(bad)):
                with self.assertRaises(ValueError):
                    roles._known(bad)

    def test_holds_and_holders_reject_evil_role_and_zone_subclasses_after_tenancy(self):
        for bad_role in (_EvilRoleStr("approver"), _SpoofEqRoleStr("janitor"), "janitor"):
            with self.subTest(fn="holds", role=repr(bad_role)):
                conn = _RecordingConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    roles.holds(conn, tenant_id=T1, handle=VALID_ACTOR, role=bad_role)
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            with self.subTest(fn="holders", role=repr(bad_role)):
                conn = _RecordingConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    roles.holders(conn, tenant_id=T1, role=bad_role)
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        for bad_zone in (
            _EvilZoneStr("zone-north"),
            42,
            b"zone-north",
            "zone\x00north",
            "zone\ud800north",
            "zone\udfffnorth",
        ):
            with self.subTest(fn="holds", zone=repr(bad_zone)):
                conn = _RecordingConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    roles.holds(
                        conn,
                        tenant_id=T1,
                        handle=VALID_ACTOR,
                        role="approver",
                        zone=bad_zone,
                    )
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            with self.subTest(fn="holders", zone=repr(bad_zone)):
                conn = _RecordingConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    roles.holders(conn, tenant_id=T1, role="approver", zone=bad_zone)
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_is_shield_seat_and_holds_reject_evil_and_non_canonical_handles(self):
        bad_handles = (
            _EvilHandleStr(VALID_ACTOR),
            "",
            "   ",
            " dean-rivera",
            "dean-rivera ",
            "dean rivera",
            "dean\x00rivera",
            "dean\u200brivera",
            "a" * 65,
            None,
            42,
        )
        for bad in bad_handles:
            with self.subTest(fn="is_shield_seat", handle=repr(bad)):
                conn = _RecordingConn(session_tenant=T1, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        roles.is_shield_seat(cur, T1, bad)
                self.assertEqual(conn.domain_queries, [])

            with self.subTest(fn="holds", handle=repr(bad)):
                conn = _RecordingConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    roles.holds(conn, tenant_id=T1, handle=bad, role="approver")
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class Roles3296ReadSnapshotTest(unittest.TestCase):
    """#3296: _read_snapshot(conn) transaction hygiene across IDLE/INTRANS/INERROR/mocks."""

    def test_autocommit_false_idle_uses_repeatable_read_only_and_returns_idle(self):
        def handler(sql, params, cur):
            if "SELECT EXISTS" in sql.upper():
                return (True,)
            return ("__rows__", [(VALID_ACTOR,)])

        conn = _RecordingConn(session_tenant=T1, autocommit=False, handler=handler)
        self.assertTrue(
            roles.holds(conn, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn.tx_events, ["enter", "commit"])
        self.assertIn(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
            [q for q, _, _ in conn.queries],
        )

        conn2 = _RecordingConn(session_tenant=T1, autocommit=False, handler=handler)
        self.assertEqual(
            roles.holders(conn2, tenant_id=T1, role="approver"), [VALID_ACTOR]
        )
        self.assertEqual(conn2.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn2.tx_events, ["enter", "commit"])
        self.assertIn(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
            [q for q, _, _ in conn2.queries],
        )

    def test_caller_owned_intrans_and_autocommit_true_do_not_nest_transaction(self):
        def handler(sql, params, cur):
            if "SELECT EXISTS" in sql.upper():
                return (True,)
            return ("__rows__", [(VALID_ACTOR,)])

        # Caller-owned INTRANS
        conn_tx = _RecordingConn(
            session_tenant=T1,
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
            handler=handler,
        )
        self.assertTrue(
            roles.holds(conn_tx, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )
        self.assertEqual(
            roles.holders(conn_tx, tenant_id=T1, role="approver"), [VALID_ACTOR]
        )
        self.assertEqual(conn_tx.tx_events, [])
        self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
        self.assertFalse(
            any(q.upper().startswith("SET TRANSACTION") for q, _, _ in conn_tx.queries)
        )

        # autocommit=True, IDLE (#3486: wraps each read in a single atomic
        # REPEATABLE READ, READ ONLY snapshot and returns cleanly to IDLE)
        conn_ac = _RecordingConn(
            session_tenant=T1,
            autocommit=True,
            tx_status=TransactionStatus.IDLE,
            handler=handler,
        )
        self.assertTrue(
            roles.holds(conn_ac, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )
        self.assertEqual(
            roles.holders(conn_ac, tenant_id=T1, role="approver"), [VALID_ACTOR]
        )
        self.assertEqual(conn_ac.tx_events, ["enter", "commit", "enter", "commit"])
        self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)

    def test_unhealthy_and_closed_connections_fail_closed_with_runtime_error(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            for fn_name, call in (
                (
                    "holds",
                    lambda c: roles.holds(
                        c, tenant_id=T1, handle=VALID_ACTOR, role="approver"
                    ),
                ),
                (
                    "holders",
                    lambda c: roles.holders(c, tenant_id=T1, role="approver"),
                ),
            ):
                with self.subTest(fn=fn_name, status=bad_status.name):
                    conn = _RecordingConn(
                        session_tenant=T1, autocommit=False, tx_status=bad_status
                    )
                    with self.assertRaises(RuntimeError):
                        call(conn)
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.tx_events, [])

        # Closed connection fails closed too
        for fn_name, call in (
            (
                "holds",
                lambda c: roles.holds(
                    c, tenant_id=T1, handle=VALID_ACTOR, role="approver"
                ),
            ),
            ("holders", lambda c: roles.holders(c, tenant_id=T1, role="approver")),
        ):
            with self.subTest(fn=fn_name, closed=True):
                conn = _RecordingConn(
                    session_tenant=T1, autocommit=False, closed=True
                )
                with self.assertRaises(RuntimeError):
                    call(conn)
                self.assertEqual(conn.queries, [])

    def test_minimal_fake_and_magicmock_connections_supported(self):
        class _MinimalCur:
            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                self._sql = sql

            def fetchone(self):
                if "current_tenant" in self._sql:
                    return (T1,)
                return (True,)

            def fetchall(self):
                return [(VALID_ACTOR,)]

        class _MinimalConn:
            def cursor(self):
                return _MinimalCur()

        self.assertTrue(
            roles.holds(
                _MinimalConn(), tenant_id=T1, handle=VALID_ACTOR, role="approver"
            )
        )
        self.assertEqual(
            roles.holders(_MinimalConn(), tenant_id=T1, role="approver"),
            [VALID_ACTOR],
        )

        # MagicMock conn (like existing serious_event tests) does not crash _read_snapshot
        mm_cur = mock.MagicMock()
        mm_cur.__enter__.return_value = mm_cur
        mm_cur.fetchone.side_effect = [(T1,), (True,)]
        mm_conn = mock.MagicMock()
        mm_conn.closed = False
        mm_conn.cursor.return_value = mm_cur
        self.assertTrue(
            roles.holds(mm_conn, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )


# ═══════════════════════════════════════════════════════════════════════════
# #3297 [P0] — packages/spine/triage/release.py
# ═══════════════════════════════════════════════════════════════════════════


class TriageRelease3297TenantAndTxTest(unittest.TestCase):
    """#3297: tenant_id materialized first across all 5 entry points; unhealthy tx fails closed."""

    BAD_TENANTS = {
        "cross_tenant_str": CrossTenantStr(T2, T1),
        "plain_str_subclass": _PlainStrSub(T1),
        "urn_prefix": f"urn:uuid:{T1}",
        "evil_uuid_subclass": _EvilUUID(T2),
        "not_a_uuid": "not-a-uuid",
        "empty": "",
        "none": None,
        "int": 7,
    }

    def test_all_five_entry_points_reject_bad_tenant_id_before_any_tx_or_sql(self):
        for label, bad_tid in self.BAD_TENANTS.items():
            with self.subTest(fn="confirm_handoff", tenant=label):
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        _TouchForbiddingConn(),
                        tenant_id=bad_tid,
                        card_id=CARD_ID,
                        actor_ref=VALID_ACTOR,
                        reason=VALID_REASON,
                    )
            with self.subTest(fn="record_contact_attempt", tenant=label):
                with self.assertRaises(ValueError):
                    triage_release.record_contact_attempt(
                        _TouchForbiddingConn(),
                        tenant_id=bad_tid,
                        card_id=CARD_ID,
                        actor_ref=VALID_ACTOR,
                        reason=VALID_REASON,
                    )
            for helper_name, helper in (
                ("sms_only", triage_release.sms_only),
                ("bare_appeal", triage_release.bare_appeal),
                ("web_unrendered", triage_release.web_unrendered),
            ):
                with self.subTest(fn=helper_name, tenant=label):
                    with self.assertRaises(ValueError):
                        helper(_TouchForbiddingCursor(), bad_tid, CARD_ID)

    def test_writers_fail_closed_on_inerror_active_unknown_and_closed(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            for fn_name, fn in (
                ("confirm_handoff", triage_release.confirm_handoff),
                ("record_contact_attempt", triage_release.record_contact_attempt),
            ):
                with self.subTest(fn=fn_name, status=bad_status.name):
                    conn = _RecordingConn(
                        session_tenant=T1, autocommit=False, tx_status=bad_status
                    )
                    with self.assertRaises(RuntimeError):
                        fn(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_ID,
                            actor_ref=VALID_ACTOR,
                            reason=VALID_REASON,
                        )
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.tx_events, [])

        for fn_name, fn in (
            ("confirm_handoff", triage_release.confirm_handoff),
            ("record_contact_attempt", triage_release.record_contact_attempt),
        ):
            with self.subTest(fn=fn_name, closed=True):
                conn = _RecordingConn(session_tenant=T1, autocommit=False, closed=True)
                with self.assertRaises(RuntimeError):
                    fn(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        actor_ref=VALID_ACTOR,
                        reason=VALID_REASON,
                    )
                self.assertEqual(conn.queries, [])


class TriageRelease3297TenancyBeforeSecondaryValidationTest(unittest.TestCase):
    """#3297: assert_session_tenant(cur, tenant_id) runs STRICTLY BEFORE
    card_id, actor_ref, and reason validation across all 5 entry points."""

    def test_unset_and_mismatched_tenant_refused_before_card_actor_or_reason(self):
        tenant_cases = (
            ("unset", None, "app.tenant_id"),
            ("mismatched", T2, "different campus"),
        )
        for label, session_tenant, expected_msg in tenant_cases:
            for fn_name, fn in (
                ("confirm_handoff", triage_release.confirm_handoff),
                ("record_contact_attempt", triage_release.record_contact_attempt),
            ):
                with self.subTest(fn=fn_name, session=label):
                    conn = _RecordingConn(
                        session_tenant=session_tenant, autocommit=False
                    )
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        fn(
                            conn,
                            tenant_id=T1,
                            card_id=f"urn:uuid:{CARD_ID}",
                            actor_ref="",
                            reason="\u200b",
                        )
                    self.assertEqual(conn.domain_queries, [])
                    self.assertEqual(conn.tx_events, ["enter", "rollback"])
                    self.assertEqual(
                        conn.info.transaction_status, TransactionStatus.IDLE
                    )

            for helper_name, helper in (
                ("sms_only", triage_release.sms_only),
                ("bare_appeal", triage_release.bare_appeal),
                ("web_unrendered", triage_release.web_unrendered),
            ):
                with self.subTest(fn=helper_name, session=label):
                    conn = _RecordingConn(
                        session_tenant=session_tenant, autocommit=True
                    )
                    with conn.cursor() as cur:
                        with self.assertRaisesRegex(ValueError, expected_msg):
                            helper(cur, T1, f"urn:uuid:{CARD_ID}")
                    self.assertEqual(conn.domain_queries, [])


class TriageRelease3297CardIdAndExactBindingsTest(unittest.TestCase):
    """#3297: card_id canonicalized via require_canonical_uuid AFTER tenancy;
    only exact canonical primitive str values bound to every SQL statement."""

    BAD_CARDS = {
        "urn_prefix": f"urn:uuid:{CARD_ID}",
        "str_subclass": _PlainStrSub(CARD_ID),
        "evil_uuid_subclass": _EvilUUID(CARD_ID),
        "trailing_newline": f"{CARD_ID}\n",
        "leading_space": f" {CARD_ID}",
        "not_a_uuid": "not-a-uuid",
        "empty": "",
        "none": None,
        "int": 99,
    }

    def test_all_five_entry_points_reject_bad_card_id_with_value_error_before_domain_sql(self):
        for label, bad_card in self.BAD_CARDS.items():
            for fn_name, fn in (
                ("confirm_handoff", triage_release.confirm_handoff),
                ("record_contact_attempt", triage_release.record_contact_attempt),
            ):
                with self.subTest(fn=fn_name, card_id=label):
                    conn = _RecordingConn(session_tenant=T1, autocommit=False)
                    with self.assertRaises(ValueError):
                        fn(
                            conn,
                            tenant_id=T1,
                            card_id=bad_card,
                            actor_ref=VALID_ACTOR,
                            reason=VALID_REASON,
                        )
                    self.assertEqual(conn.domain_queries, [])
                    self.assertEqual(conn.tx_events, ["enter", "rollback"])
                    self.assertEqual(
                        conn.info.transaction_status, TransactionStatus.IDLE
                    )

            for helper_name, helper in (
                ("sms_only", triage_release.sms_only),
                ("bare_appeal", triage_release.bare_appeal),
                ("web_unrendered", triage_release.web_unrendered),
            ):
                with self.subTest(fn=helper_name, card_id=label):
                    conn = _RecordingConn(session_tenant=T1, autocommit=True)
                    with conn.cursor() as cur:
                        with self.assertRaises(ValueError):
                            helper(cur, T1, bad_card)
                    self.assertEqual(conn.domain_queries, [])

    def test_non_canonical_uuids_canonicalize_across_all_five_entry_points(self):
        tenant_variants = (T1.upper(), "{" + T1.upper() + "}", T1.replace("-", ""), uuid.UUID(T1))
        card_variants = (
            CARD_ID.upper(),
            "{" + CARD_ID.upper() + "}",
            CARD_ID.replace("-", ""),
            uuid.UUID(CARD_ID),
        )

        def confirm_handler(sql, params, cur):
            cur.rowcount = 1
            return None

        def attempt_handler(sql, params, cur):
            upper = sql.upper()
            if "SELECT OVERLAY FROM SPINE.CARDS" in upper:
                cur.rowcount = 1
                return ("engaged",)
            if "SELECT EXISTS(SELECT 1 FROM SPINE.REPORTS" in upper:
                cur.rowcount = 1
                return (True,)
            cur.rowcount = 1
            return None

        def helper_handler(sql, params, cur):
            cur.rowcount = 1
            if "FROM SPINE.CARDS C" in sql.upper():
                return ("2026-12-16 00:00:00", True)
            return (True,)

        for t_var, c_var in zip(tenant_variants, card_variants):
            with self.subTest(t=repr(t_var), c=repr(c_var)):
                conn_c = _RecordingConn(
                    session_tenant=T1, autocommit=False, handler=confirm_handler
                )
                triage_release.confirm_handoff(
                    conn_c,
                    tenant_id=t_var,
                    card_id=c_var,
                    actor_ref=VALID_ACTOR,
                    reason=VALID_REASON,
                )
                self.assertEqual(conn_c.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(len(conn_c.domain_queries), 2)
                for sql, params in conn_c.domain_queries:
                    self.assertIs(type(params[0]), str)
                    self.assertIs(type(params[1]), str)
                    self.assertEqual((params[0], params[1]), (T1, CARD_ID))
                payload = json.loads(conn_c.domain_queries[1][1][2])
                self.assertEqual(payload["by"], VALID_ACTOR)
                self.assertEqual(payload["reason"], VALID_REASON)

                conn_a = _RecordingConn(
                    session_tenant=T1, autocommit=False, handler=attempt_handler
                )
                triage_release.record_contact_attempt(
                    conn_a,
                    tenant_id=t_var,
                    card_id=c_var,
                    actor_ref=VALID_ACTOR,
                    reason=VALID_REASON,
                )
                self.assertEqual(conn_a.info.transaction_status, TransactionStatus.IDLE)
                self.assertGreaterEqual(len(conn_a.domain_queries), 4)
                for sql, params in conn_a.domain_queries:
                    if isinstance(params, dict):
                        self.assertIs(type(params["t"]), str)
                        self.assertIs(type(params["c"]), str)
                        self.assertEqual((params["t"], params["c"]), (T1, CARD_ID))
                    else:
                        self.assertIs(type(params[0]), str)
                        self.assertIs(type(params[1]), str)
                        self.assertEqual((params[0], params[1]), (T1, CARD_ID))

                conn_h = _RecordingConn(
                    session_tenant=T1, autocommit=True, handler=helper_handler
                )
                with conn_h.cursor() as cur:
                    self.assertTrue(triage_release.sms_only(cur, t_var, c_var))
                    self.assertTrue(triage_release.bare_appeal(cur, t_var, c_var))
                    self.assertEqual(
                        triage_release.web_unrendered(cur, t_var, c_var),
                        ("2026-12-16 00:00:00", True),
                    )
                for sql, params in conn_h.domain_queries:
                    self.assertIs(type(params["t"]), str)
                    self.assertIs(type(params["c"]), str)
                    self.assertEqual((params["t"], params["c"]), (T1, CARD_ID))

    def test_record_contact_attempt_missing_card_raises_canonical_lookup_error(self):
        def miss_handler(sql, params, cur):
            cur.rowcount = 0
            return None

        conn = _RecordingConn(session_tenant=T1, autocommit=False, handler=miss_handler)
        with self.assertRaises(LookupError) as ctx:
            triage_release.record_contact_attempt(
                conn,
                tenant_id=T1,
                card_id="{" + CARD_ID.upper() + "}",
                actor_ref=VALID_ACTOR,
                reason=VALID_REASON,
            )
        self.assertEqual(ctx.exception.args[0], CARD_ID)
        self.assertIs(type(ctx.exception.args[0]), str)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
