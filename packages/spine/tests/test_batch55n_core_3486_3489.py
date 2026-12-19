"""Batch 55N-Core ([P0] #3489, [P1] #3486, [P1] #3487) — zero-DB offline witnesses.

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3489 [P0] (``packages/spine/pii.py``):
     - Metaclass ``__eq__`` ``SpoofList`` / ``SpoofTuple`` / ``SpoofDict`` bypass
       rejected via strict pointer identity (``is``) before ``__iter__`` or
       ``.items()`` runs.
     - Prompt keys (``step``) scanned by ``non_fictional_pii(step)`` and raw
       untrusted/dirty/non-printable/hostile ``step`` values scrubbed inside
       ``PersonalDataInPrompt`` so no real PII or control characters ever enter
       exceptions or tracebacks.
  2. #3486 [P1] (``packages/spine/roles.py``):
     - ``_known(role)`` never invokes untrusted ``__repr__`` (survives
       ``HostileRepr()`` and ``10**5000``) and never echoes raw caller values.
     - ``_read_snapshot(conn)`` fails closed on ``conn.broken=True``,
       ``conn.broken=1``, ``conn.closed=1``, and ``conn.closed=True`` (while
       staying compatible with minimal fakes and ``MagicMock``), and wraps
       ``IDLE`` reads in a single ``REPEATABLE READ, READ ONLY`` transaction
       even when ``autocommit=True`` without leaking ``IDLE -> INTRANS``.
     - ``require_active_non_shield_operator()`` enforces exact
       ``type(lock_row) is bool`` and ``type(lock_roles) is bool`` after
       session tenancy and before isolation/domain SQL.
  3. #3487 [P1] (``packages/spine/reply_thread.py`` & ``packages/spine/protect.py``):
     - ``reply_thread._assert_usable_tx_status(conn)`` refuses closed/broken
       connections pre-query (``True`` and truthy ``1``).
     - ``reply_thread.thread()`` re-raises fatal broken/closed-connection
       ``OperationalError`` and ``InterfaceError`` instead of swallowing them
       as ``[]``, while preserving graceful ``[]`` fallback on non-fatal SQL
       errors over live healthy connections.
     - ``reply_thread.provenance()`` uses strict pointer identity for
       ``list``/``tuple`` (defeating metaclass ``__eq__`` ``SpoofList``) and
       exact ``type(entry) is dict`` (refusing mutating ``Mapping`` / ``dict``
       subclasses before their hooks execute).
     - ``protect.discharge_audience()`` rejects NUL bytes (``\\x00``) and lone
       UTF-16 surrogates (``\\ud800``/``\\udfff``) on ``actor_ref`` and
       ``reason`` with ``ValueError`` after session tenancy and before domain
       SQL.

Fictional data only (``example.edu``, ``+12015550151``). Non-fictional test
values are assembled at run time so no literal violates ``test_fictional_register``
or ``test_dialable_fictional_numbers``.
"""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager, nullcontext
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import pii, protect, reply_thread, roles  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000055a1"
T2 = "0000dcba-0000-4000-8000-0000000055a2"
CARD_ID = "1111abcd-2222-4333-8444-5555555555a1"
DELIVERY_ID = "2222abcd-2222-4333-8444-5555555555a1"
NOTICE_ID = "3333abcd-2222-4333-8444-5555555555a1"
PHONE_FICTIONAL = "+12015550151"
EMAIL_FICTIONAL = "fictional-user@example.edu"
VALID_ACTOR = "dean-rivera"


def _asm(*parts: str) -> str:
    return "".join(parts)


_REAL_EMAIL = _asm("alice.real", "@", "realcampus", ".org")
_REAL_PHONE = _asm("+1", "415", "867", "5309")


# ── Adversarial types ────────────────────────────────────────────────────────


class _HostileRepr:
    """Raises uncaught RuntimeError if anything calls repr() or str() on it."""

    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise RuntimeError("HostileRepr.__str__ must never be invoked")


class _SpoofListMeta(type):
    """Metaclass spoofing ``type(x) == list`` to bypass ``type(x) in (list, tuple)``."""

    def __eq__(cls, other: object) -> bool:
        if other is list:
            return True
        return super().__eq__(other)

    def __hash__(cls) -> int:
        return hash(list)


class _SpoofList(list, metaclass=_SpoofListMeta):
    """``list`` subclass whose underlying buffer carries real data while
    ``__iter__`` lies and returns empty."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.iter_calls = 0

    def __iter__(self):
        self.iter_calls += 1
        return iter(())


class _SpoofTupleMeta(type):
    """Metaclass spoofing ``type(x) == tuple``."""

    def __eq__(cls, other: object) -> bool:
        if other is tuple:
            return True
        return super().__eq__(other)

    def __hash__(cls) -> int:
        return hash(tuple)


class _SpoofTuple(tuple, metaclass=_SpoofTupleMeta):
    iter_calls = 0

    def __iter__(self):
        type(self).iter_calls += 1
        return iter(())


class _SpoofDictMeta(type):
    """Metaclass spoofing ``type(x) == dict``."""

    def __eq__(cls, other: object) -> bool:
        if other is dict:
            return True
        return super().__eq__(other)

    def __hash__(cls) -> int:
        return hash(dict)


class _SpoofDict(dict, metaclass=_SpoofDictMeta):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.hook_calls = 0

    def __contains__(self, key: object) -> bool:
        self.hook_calls += 1
        return super().__contains__(key)

    def __getitem__(self, key: object):
        self.hook_calls += 1
        return super().__getitem__(key)

    def items(self):
        self.hook_calls += 1
        return []


class _MutatingMapping(Mapping):
    """Custom ``Mapping`` whose ``__getitem__`` mutates/runs hooks."""

    def __init__(self, delivery_id: str):
        self._delivery_id = delivery_id
        self.hook_calls = 0

    def __getitem__(self, key: str):
        self.hook_calls += 1
        if key == "delivery_id":
            return self._delivery_id
        if key == "match":
            return "exact"
        raise KeyError(key)

    def __iter__(self):
        self.hook_calls += 1
        return iter(("delivery_id", "match"))

    def __len__(self) -> int:
        return 2


class _MutatingDictSub(dict):
    """``dict`` subclass overriding ``__getitem__`` / ``__contains__``."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.hook_calls = 0

    def __contains__(self, key: object) -> bool:
        self.hook_calls += 1
        return True

    def __getitem__(self, key: object):
        self.hook_calls += 1
        return super().__getitem__(key)


class _SubStr(str):
    """Plain ``str`` subclass."""


# ── Offline psycopg3-faithful test doubles ───────────────────────────────────


class _SpyCursor:
    def __init__(self, conn: "_SpyConn"):
        self.connection = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(str(sql).split())
        self.connection.queries.append((norm, params, self.connection.tx_depth))
        if (
            self.connection.info.transaction_status == TransactionStatus.IDLE
            and not self.connection.autocommit
            and self.connection.tx_depth == 0
        ):
            self.connection.info.transaction_status = TransactionStatus.INTRANS
        self._rows = []
        self.rowcount = 0
        upper = norm.upper()
        if upper.startswith("SET TRANSACTION "):
            return
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self.connection.session_tenant,)]
            self.rowcount = 1
            return
        if upper == "SHOW TRANSACTION_ISOLATION":
            self._rows = [(self.connection.isolation,)]
            self.rowcount = 1
            return
        if upper.startswith("LOCK TABLE "):
            return
        self.connection.domain_queries.append((norm, params))
        if self.connection.handler is not None:
            rows, rc = self.connection.handler(norm, params, self.connection)
            self._rows = list(rows)
            self.rowcount = rc

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _SpyConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool | int = False,
        broken: bool | int = False,
        isolation: str = "read committed",
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.isolation = isolation
        self.handler = handler
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.tx_depth = 0
        self.tx_events: list[str] = []
        self.queries: list[tuple[str, object, int]] = []
        self.domain_queries: list[tuple[str, object]] = []

    def cursor(self):
        return _SpyCursor(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            raise RuntimeError(f"cannot open tx in {self.info.transaction_status!r}")
        outer = (
            self.tx_depth == 0
            and self.info.transaction_status == TransactionStatus.IDLE
        )
        self.tx_depth += 1
        self.tx_events.append("enter")
        if outer:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_events.append("rollback")
            self.tx_depth -= 1
            if outer and not self.broken and not self.closed:
                self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.tx_events.append("commit")
            self.tx_depth -= 1
            if outer and not self.broken and not self.closed:
                self.info.transaction_status = TransactionStatus.IDLE


# ═══════════════════════════════════════════════════════════════════════════
# #3489 [P0] — packages/spine/pii.py
# ═══════════════════════════════════════════════════════════════════════════


class Issue3489PiiFirewallTest(unittest.TestCase):
    """#3489: strict pointer-identity container checks + prompt key scanning & scrubbing."""

    def test_metaclass_eq_spoof_list_and_tuple_rejected_without_calling_iter(self):
        spoof_list = _SpoofList([f"contact {_REAL_EMAIL}", f"call {_REAL_PHONE}"])
        with self.assertRaises(TypeError) as caught:
            pii.assert_no_person_data({"u1": "clean"}, spoof_list)
        self.assertEqual(spoof_list.iter_calls, 0, "SpoofList.__iter__ must never run")
        self.assertNotIn(_REAL_EMAIL, str(caught.exception))
        self.assertNotIn(_REAL_PHONE, str(caught.exception))

        _SpoofTuple.iter_calls = 0
        spoof_tuple = _SpoofTuple((f"contact {_REAL_EMAIL}",))
        with self.assertRaises(TypeError) as caught_t:
            pii.assert_no_person_data({"u1": "clean"}, spoof_tuple)
        self.assertEqual(
            _SpoofTuple.iter_calls, 0, "SpoofTuple.__iter__ must never run"
        )
        self.assertNotIn(_REAL_EMAIL, str(caught_t.exception))

        spoof_dict = _SpoofDict({"u1": f"reach {_REAL_EMAIL}"})
        with self.assertRaises(TypeError) as caught_d:
            pii.assert_no_person_data(spoof_dict, [])
        self.assertEqual(spoof_dict.hook_calls, 0, "SpoofDict hooks must never run")
        self.assertNotIn(_REAL_EMAIL, str(caught_d.exception))

    def test_prompt_keys_scanned_for_non_fictional_pii_and_never_echoed(self):
        cases = (
            ("email_in_key_clean_val", {_REAL_EMAIL: "clean campus note"}, ["email"]),
            ("phone_in_key_clean_val", {f"step-{_REAL_PHONE}": "clean"}, ["phone"]),
            (
                "both_in_key_clean_val",
                {f"{_REAL_EMAIL} {_REAL_PHONE}": "clean"},
                ["email", "phone"],
            ),
            (
                "dirty_key_and_dirty_val",
                {f"u2-{_REAL_EMAIL}": f"call {_REAL_PHONE}"},
                ["email"],
            ),
        )
        for label, prompts, expected_kinds in cases:
            with self.subTest(case=label):
                with self.assertRaises(pii.PersonalDataInPrompt) as caught:
                    pii.assert_no_person_data(prompts, [])
                exc = caught.exception
                self.assertEqual(exc.kinds, expected_kinds)
                self.assertIsNone(exc.step)
                msg = str(exc)
                self.assertNotIn(_REAL_EMAIL, msg)
                self.assertNotIn(_REAL_PHONE, msg)
                self.assertNotIn("realcampus", msg)

    def test_personal_data_in_prompt_scrubs_dirty_nonprintable_and_hostile_step(self):
        unsafe_steps = (
            ("real_email", f"u2-{_REAL_EMAIL}"),
            ("real_phone", f"u2-{_REAL_PHONE}"),
            ("crlf_injection", "u2\r\nforged log line"),
            ("nul_byte", "u2\x00hidden"),
            ("bidi_override", "u2\u202espoof"),
            ("str_subclass", _SubStr("u2")),
            ("hostile_repr", _HostileRepr()),
            ("overlong", "u" * 200),
        )
        for label, bad_step in unsafe_steps:
            with self.subTest(step=label):
                exc = pii.PersonalDataInPrompt(
                    where="prompt",
                    kinds=["email"],
                    step=bad_step,  # type: ignore[arg-type]
                )
                self.assertIsNone(exc.step)
                msg = str(exc)
                self.assertIn("email", msg)
                self.assertNotIn(_REAL_EMAIL, msg)
                self.assertNotIn(_REAL_PHONE, msg)
                self.assertNotIn("forged log line", msg)
                self.assertNotIn("\x00", msg)
                self.assertNotIn("\u202e", msg)

        # Clean step labels still appear verbatim for diagnostics.
        for clean_step in ("u2", "u2.system", "u2.user"):
            with self.subTest(clean=clean_step):
                exc = pii.PersonalDataInPrompt(
                    where="prompt", kinds=["phone"], step=clean_step
                )
                self.assertEqual(exc.step, clean_step)
                self.assertIn(clean_step, str(exc))

    def test_clean_exact_containers_and_fictional_data_pass(self):
        pii.assert_no_person_data(
            {"u1": f"fictional {EMAIL_FICTIONAL} {PHONE_FICTIONAL}"},
            ["report:1", "member:2"],
        )
        pii.assert_no_person_data(
            {"u2.system": "standing instruction"},
            ("report:1",),
        )


# ═══════════════════════════════════════════════════════════════════════════
# #3486 [P1] — packages/spine/roles.py
# ═══════════════════════════════════════════════════════════════════════════


class Issue3486RolesHardeningTest(unittest.TestCase):
    """#3486: value-free _known(), broken/closed/autocommit _read_snapshot(), exact bool lock flags."""

    def test_known_rejects_hostile_repr_huge_int_and_pii_without_crash_or_echo(self):
        cases = (
            ("hostile_repr", _HostileRepr()),
            ("huge_int", 10**5000),
            ("real_email", f"secret-{_REAL_EMAIL}"),
            ("real_phone", _REAL_PHONE),
        )
        for label, bad_role in cases:
            with self.subTest(fn="_known", role=label):
                with self.assertRaises(ValueError) as caught:
                    roles._known(bad_role)  # type: ignore[arg-type]
                msg = str(caught.exception)
                self.assertIn("approver", msg)
                self.assertNotIn(_REAL_EMAIL, msg)
                self.assertNotIn(_REAL_PHONE, msg)
                self.assertNotIn("secret-", msg)
                self.assertNotIn("Exceeds the limit", msg)

            with self.subTest(fn="holds", role=label):
                conn = _SpyConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError) as caught:
                    roles.holds(
                        conn,
                        tenant_id=T1,
                        handle=VALID_ACTOR,
                        role=bad_role,  # type: ignore[arg-type]
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(_REAL_PHONE, str(caught.exception))
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_read_snapshot_rejects_broken_and_truthy_int_closed_flags(self):
        dead_configs = (
            ("broken_true", {"closed": False, "broken": True}),
            ("broken_int_1", {"closed": False, "broken": 1}),
            ("closed_true", {"closed": True, "broken": False}),
            ("closed_int_1", {"closed": 1, "broken": False}),
        )
        for label, flags in dead_configs:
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
                with self.subTest(config=label, fn=fn_name):
                    conn = _SpyConn(session_tenant=T1, autocommit=False, **flags)
                    with self.assertRaises(RuntimeError):
                        call(conn)
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.tx_events, [])

        # Compatibility control: MagicMock with closed=False (unset broken) still works.
        mm_cur = mock.MagicMock()
        mm_cur.__enter__.return_value = mm_cur
        mm_cur.fetchone.side_effect = [(T1,), (True,)]
        mm_conn = mock.MagicMock()
        mm_conn.closed = False
        mm_conn.cursor.return_value = mm_cur
        self.assertTrue(
            roles.holds(mm_conn, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )

    def test_read_snapshot_autocommit_true_idle_wraps_in_single_repeatable_read_tx(self):
        def handler(sql, params, _conn):
            if "SELECT EXISTS" in sql.upper():
                return [(True,)], 1
            return [(VALID_ACTOR,)], 1

        conn_holds = _SpyConn(
            session_tenant=T1,
            autocommit=True,
            tx_status=TransactionStatus.IDLE,
            handler=handler,
        )
        self.assertTrue(
            roles.holds(conn_holds, tenant_id=T1, handle=VALID_ACTOR, role="approver")
        )
        self.assertEqual(conn_holds.tx_events, ["enter", "commit"])
        self.assertEqual(conn_holds.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            [q for q, _, _ in conn_holds.queries[:2]],
            [
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
                "SELECT spine.current_tenant()",
            ],
        )
        # Every statement ran inside the SAME single transaction (depth 1).
        self.assertTrue(all(depth == 1 for _, _, depth in conn_holds.queries))

        conn_holders = _SpyConn(
            session_tenant=T1,
            autocommit=True,
            tx_status=TransactionStatus.IDLE,
            handler=handler,
        )
        self.assertEqual(
            roles.holders(conn_holders, tenant_id=T1, role="approver"),
            [VALID_ACTOR],
        )
        self.assertEqual(conn_holders.tx_events, ["enter", "commit"])
        self.assertEqual(conn_holders.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            conn_holders.queries[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )
        self.assertTrue(all(depth == 1 for _, _, depth in conn_holders.queries))

        # On error under autocommit=True, rolls back cleanly to IDLE.
        conn_err = _SpyConn(
            session_tenant=T1,
            autocommit=True,
            tx_status=TransactionStatus.IDLE,
            handler=handler,
        )
        with self.assertRaises(ValueError):
            roles.holders(conn_err, tenant_id=T1, role="janitor")
        self.assertEqual(conn_err.tx_events, ["enter", "rollback"])
        self.assertEqual(conn_err.info.transaction_status, TransactionStatus.IDLE)

    def test_require_active_non_shield_operator_enforces_exact_bool_lock_flags(self):
        bad_flags = (
            ("int_1", 1),
            ("int_0", 0),
            ("str_true", "true"),
            ("str_empty", ""),
            ("none", None),
            ("list", [True]),
            ("hostile_repr", _HostileRepr()),
        )
        for label, bad in bad_flags:
            for kwargs in (
                {"lock_row": bad, "lock_roles": True},
                {"lock_row": True, "lock_roles": bad},
            ):
                with self.subTest(flag=label, kwargs=list(kwargs.keys())):
                    conn = _SpyConn(session_tenant=T1, autocommit=True)
                    with conn.cursor() as cur:
                        with self.assertRaises(ValueError):
                            roles.require_active_non_shield_operator(
                                cur, T1, VALID_ACTOR, **kwargs  # type: ignore[arg-type]
                            )
                    # Ran only tenancy check; zero isolation/domain/lock SQL.
                    self.assertEqual(
                        [q for q, _, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                    )
                    self.assertEqual(conn.domain_queries, [])

        # Tenancy still precedes lock_row/lock_roles validation (no inversion).
        for session_tid, expected in (
            (None, "app.tenant_id"),
            (T2, "different campus"),
        ):
            conn = _SpyConn(session_tenant=session_tid, autocommit=True)
            with conn.cursor() as cur:
                with self.assertRaisesRegex(ValueError, expected):
                    roles.require_active_non_shield_operator(
                        cur, T1, VALID_ACTOR, lock_row=1, lock_roles="no"  # type: ignore[arg-type]
                    )

        # Positive control: exact bool combinations succeed.
        def ok_handler(sql, _params, _conn):
            if "FROM SPINE.OPERATORS O" in sql.upper():
                return [(True,)], 1
            if "SELECT EXISTS" in sql.upper():
                return [(False,)], 1
            raise AssertionError(f"unexpected SQL: {sql}")

        for lr in (True, False):
            for lroles in (True, False):
                conn = _SpyConn(session_tenant=T1, autocommit=True, handler=ok_handler)
                with conn.cursor() as cur:
                    roles.require_active_non_shield_operator(
                        cur, T1, VALID_ACTOR, lock_row=lr, lock_roles=lroles
                    )


# ═══════════════════════════════════════════════════════════════════════════
# #3487 [P1] — packages/spine/reply_thread.py & packages/spine/protect.py
# ═══════════════════════════════════════════════════════════════════════════


class Issue3487ReplyThreadAndProtectTest(unittest.TestCase):
    """#3487: reply_thread broken-conn/provenance hardening & protect NUL/surrogate checks."""

    def test_reply_thread_refuses_closed_and_broken_conn_pre_query(self):
        for label, flags in (
            ("closed_true", {"closed": True, "broken": False}),
            ("closed_int_1", {"closed": 1, "broken": False}),
            ("broken_true", {"closed": False, "broken": True}),
            ("broken_int_1", {"closed": False, "broken": 1}),
        ):
            with self.subTest(state=label):
                conn = _SpyConn(session_tenant=T1, autocommit=False, **flags)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        reply_thread.thread(
                            cur,
                            tenant_id=T1,
                            endpoint=PHONE_FICTIONAL,
                            channel="sms",
                        )
                self.assertEqual(conn.queries, [])
                self.assertEqual(conn.tx_events, [])

    def test_reply_thread_reraises_fatal_broken_conn_and_interface_errors(self):
        # 1. Mid-query OperationalError leaving conn.broken=True / closed=True / UNKNOWN MUST propagate.
        fatal_cases = (
            ("broken_true", lambda c: setattr(c, "broken", True)),
            ("broken_int_1", lambda c: setattr(c, "broken", 1)),
            ("closed_true", lambda c: setattr(c, "closed", True)),
            ("closed_int_1", lambda c: setattr(c, "closed", 1)),
            (
                "tx_unknown",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.UNKNOWN),
            ),
            (
                "tx_active",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.ACTIVE),
            ),
            (
                "tx_raw_1",
                lambda c: setattr(c.info, "transaction_status", 1),
            ),
            (
                "tx_raw_99",
                lambda c: setattr(c.info, "transaction_status", 99),
            ),
        )
        for label, corrupt in fatal_cases:
            with self.subTest(case=label):
                def _drop(sql, params, conn, fn=corrupt):
                    fn(conn)
                    raise psycopg.OperationalError("connection lost mid-query")

                conn = _SpyConn(
                    session_tenant=T1,
                    autocommit=False,
                    tx_status=TransactionStatus.INTRANS,
                    handler=_drop,
                )
                with conn.cursor() as cur:
                    with self.assertRaises(psycopg.OperationalError):
                        reply_thread.thread(
                            cur,
                            tenant_id=T1,
                            endpoint=PHONE_FICTIONAL,
                            channel="sms",
                        )

        # 2. InterfaceError MUST propagate.
        def _iface(_sql, _params, _conn):
            raise psycopg.InterfaceError("the connection is closed")

        conn_if = _SpyConn(
            session_tenant=T1,
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
            handler=_iface,
        )
        with conn_if.cursor() as cur:
            with self.assertRaises(psycopg.InterfaceError):
                reply_thread.thread(
                    cur, tenant_id=T1, endpoint=PHONE_FICTIONAL, channel="sms"
                )

        # 3. Non-fatal SQL error on a LIVE healthy connection still degrades to [].
        def _nonfatal(_sql, _params, _conn):
            raise psycopg.errors.QueryCanceled("statement timeout on live conn")

        conn_ok = _SpyConn(
            session_tenant=T1,
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
            handler=_nonfatal,
        )
        with conn_ok.cursor() as cur:
            with self.assertLogs("packages.spine.reply_thread", level="WARNING") as logs:
                self.assertEqual(
                    reply_thread.thread(
                        cur, tenant_id=T1, endpoint=PHONE_FICTIONAL, channel="sms"
                    ),
                    [],
                )
        self.assertIn("QueryCanceled", logs.output[0])
        self.assertNotIn(PHONE_FICTIONAL, logs.output[0])

    def test_reply_thread_provenance_rejects_spoof_containers_and_mapping_subclasses(self):
        # 1. Metaclass __eq__ SpoofList / SpoofTuple rejected before __iter__ runs.
        spoof_list = _SpoofList([{"delivery_id": DELIVERY_ID, "match": "exact"}])
        with self.assertRaises(ValueError):
            reply_thread.provenance(spoof_list, channel="sms")
        self.assertEqual(spoof_list.iter_calls, 0)

        _SpoofTuple.iter_calls = 0
        spoof_tuple = _SpoofTuple(({"delivery_id": DELIVERY_ID, "match": "exact"},))
        with self.assertRaises(ValueError):
            reply_thread.provenance(spoof_tuple, channel="sms")  # type: ignore[arg-type]
        self.assertEqual(_SpoofTuple.iter_calls, 0)

        # 2. Custom Mapping, dict subclass, and metaclass-spoofed dict rejected before hooks run.
        mut_map = _MutatingMapping(DELIVERY_ID)
        with self.assertRaises(ValueError):
            reply_thread.provenance([mut_map], channel="sms")  # type: ignore[list-item]
        self.assertEqual(mut_map.hook_calls, 0)

        mut_dict = _MutatingDictSub({"delivery_id": DELIVERY_ID, "match": "exact"})
        with self.assertRaises(ValueError):
            reply_thread.provenance([mut_dict], channel="sms")
        self.assertEqual(mut_dict.hook_calls, 0)

        spoof_dict = _SpoofDict({"delivery_id": DELIVERY_ID, "match": "exact"})
        with self.assertRaises(ValueError):
            reply_thread.provenance([spoof_dict], channel="sms")
        self.assertEqual(spoof_dict.hook_calls, 0)

        # 2b. Hash-colliding key mutating an exact dict during lookup must raise
        #     ValueError (never uncaught KeyError from double contains+getitem).
        class _DeletingColliderKey:
            def __init__(self, target_dict: dict, target_key: str):
                self._target_dict = target_dict
                self._target_key = target_key
                self.armed = False

            def __hash__(self) -> int:
                return hash(self._target_key)

            def __eq__(self, other: object) -> bool:
                if self.armed and other == self._target_key:
                    self.armed = False
                    self._target_dict.pop(self._target_key, None)
                    return True
                return False

        for target_key in ("delivery_id", "match"):
            with self.subTest(colliding_key=target_key):
                mutating_exact: dict = {}
                collider = _DeletingColliderKey(mutating_exact, target_key)
                mutating_exact[collider] = "decoy"
                mutating_exact["delivery_id"] = DELIVERY_ID
                mutating_exact["match"] = "exact"
                collider.armed = True
                with self.assertRaises(ValueError):
                    reply_thread.provenance([mutating_exact], channel="sms")

        # 3. Positive control: exact list/tuple of exact dicts succeeds.
        for container in (
            [{"delivery_id": DELIVERY_ID.upper(), "match": "exact"}],
            ({"delivery_id": DELIVERY_ID, "match": "exact"},),
        ):
            out = reply_thread.provenance(container, channel="sms")  # type: ignore[arg-type]
            self.assertEqual(
                out,
                {
                    "notice_thread": {
                        "channel": "sms",
                        "deliveries": [DELIVERY_ID],
                        "matches": ["exact"],
                        "sender_verified": False,
                    }
                },
            )

    def test_protect_discharge_audience_rejects_nul_and_lone_surrogates_before_sql(self):
        bad_texts = (
            ("nul_actor", f"{VALID_ACTOR}\x00", "clean fictional reason"),
            ("nul_leading_actor", f"\x00{VALID_ACTOR}", "clean fictional reason"),
            ("surrogate_high_actor", f"{VALID_ACTOR}\ud800", "clean fictional reason"),
            ("surrogate_low_actor", f"{VALID_ACTOR}\udfff", "clean fictional reason"),
            ("nul_reason", VALID_ACTOR, "fictional reason\x00with nul"),
            ("surrogate_high_reason", VALID_ACTOR, "fictional \ud800 reason"),
            ("surrogate_low_reason", VALID_ACTOR, "fictional \udc00 reason"),
        )
        for label, actor_ref, reason in bad_texts:
            with self.subTest(case=label):
                conn = _SpyConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError) as caught:
                    protect.discharge_audience(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        audience_idx=0,
                        actor_ref=actor_ref,
                        reason=reason,
                    )
                self.assertEqual(
                    [q for q, _, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                    "NUL/surrogate must fail before spine.cards lock or UPDATE",
                )
                self.assertEqual(conn.domain_queries, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertNotIn("\x00", str(caught.exception))
                self.assertNotIn("\ud800", str(caught.exception))

        # Tenancy still precedes NUL/surrogate validation (no pre-tenancy inversion).
        for session_tid, expected in (
            (None, "app.tenant_id"),
            (T2, "different campus"),
        ):
            conn = _SpyConn(session_tenant=session_tid, autocommit=False)
            with self.assertRaisesRegex(ValueError, expected):
                protect.discharge_audience(
                    conn,
                    tenant_id=T1,
                    card_id=CARD_ID,
                    audience_idx=0,
                    actor_ref="dean\x00rivera",
                    reason="bad \ud800 reason",
                )
            self.assertEqual(conn.domain_queries, [])
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Positive control: lawful UTF-8 non-ASCII actor_ref and reason succeed.
        def ok_handler(sql, _params, _conn):
            if sql.startswith("SELECT 1 FROM spine.cards"):
                return [(1,)], 1
            if sql.startswith("UPDATE spine.audiences"):
                return [], 1
            if sql.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL: {sql}")

        conn_ok = _SpyConn(session_tenant=T1, autocommit=False, handler=ok_handler)
        with mock.patch.object(protect, "complete_protect"):
            res = protect.discharge_audience(
                conn_ok,
                tenant_id=T1,
                card_id=CARD_ID,
                audience_idx=0,
                actor_ref=" M\u00e1rquez ",
                reason=" fictional \u2014 no notice owed ",
            )
        self.assertEqual(res["discharged_by"], "M\u00e1rquez")
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
