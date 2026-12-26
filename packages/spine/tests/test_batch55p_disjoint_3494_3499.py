"""Batch 55P-Disjoint offline zero-DB fail-first regression witnesses.

Covers:
  - #3494 (`packages/spine/triage/release.py`):
      * `_write_transaction(conn)` fail-closed checks on `None`, `conn.broken`
        (`True`/`1`), truthy `conn.closed` (`1`, subclasses, non-bools),
        `conn.info = None`, missing/non-enum/raw-int `transaction_status`
        (`0`, `1`, `2`, `3`, `4`, `False`, `0.0`, `Decimal`, `__eq__` spoof,
        `HostileRepr`), with zero `{...!r}` invocation on untrusted values.
      * `confirm_handoff()` locked retry on the `READ COMMITTED` race where
        the initial `UPDATE` sees `rowcount == 0` while a concurrent writer
        commits `overlay = 'contact_attempted'`, preventing the contradictory
        `ValueError("the overlay is 'contact_attempted', not 'contact_attempted'")`.
  - #3496 (`packages/spine/triage/ratify.py`):
      * `ratify()` `staged_count` subquery excludes `spine.staging_quarantine`
        rows (both canonical and non-canonical UUID forms in `staging_row`),
        so quarantined ratifications never force `claim.reratified` with
        `supersedes_seq = None` on first or subsequent ratifications.
      * Exact-type validation (`urgency`, `actor_ref`, `reason`, `entity_ref`,
        `issue_class`, `safety_adjacent`), `HostileRepr` safety, and fail-closed
        connection health checks in `ratify()` and `dispose_not_campus()`.
  - #3498 (`packages/spine/proof/tsa.py`):
      * Strict 64-char ASCII hex validation on `digest_hex` in `verify()` and
        `make_query()` before any OpenSSL subprocess runs (blocking CLI flags
        such as `'-help'`, `'-engine'`, empty strings, non-ASCII digits, and
        `str` subclasses).
      * Sanitization of newlines/control chars (`\r`, `\n`, ANSI, `\u2028`,
        NUL) in `_anchor()` override log warnings and `CalledProcessError.stderr`.
      * Single-open CA loading in `verify()` without redundant `os.path.isfile`
        / `os.access` pre-check TOCTOU.
  - #3499 (`packages/spine/notify/audience_delta.py`):
      * Strict pointer-identity (`is`) checks in `_copy()`, `_freeze()`, and
        `_reasons_in()` blocking metaclass `__eq__` bypasses before `__iter__`
        or `__repr__` can run.
      * Rejection of `set`/`frozenset` and preservation of `tuple` (no silent
        coercion to `list` bypassing downstream `type(...) is not list` guards).
      * Single-epoch consistency across `views` and `history` even when root
        `approval_epoch` is `unknown`.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import contextlib
import copy
from decimal import Decimal
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import audience_delta  # noqa: E402
from packages.spine.notify.audience_delta import DiagnosticError, evaluate  # noqa: E402
from packages.spine.proof import tsa  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer, make_query as anchor_make_query  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests import test_audience_delta as ad_fixtures  # noqa: E402
from packages.spine.triage import ratify as triage_ratify  # noqa: E402
from packages.spine.triage import release as triage_release  # noqa: E402

T_DISJOINT = "00000000-0000-4000-8000-00000055a001"
CARD_A = "11111111-2222-4333-8444-55555555a001"
STAGING_Q1 = "22222222-3333-4444-8555-66666666a001"
STAGING_LIVE = "33333333-4444-4555-8666-77777777a002"
ACTOR = "dean-rivera"
REASON = "Fictional verification note for Batch 55P-Disjoint."


class _HostileRepr:
    """Raises immediately if `__repr__` or `__str__` is invoked."""

    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _StrSub(str):
    """Plain str subclass to test exact-type enforcement."""


class _EvilInt(int):
    """int subclass with hostile __eq__ and __bool__."""

    def __eq__(self, other: object) -> bool:
        return True

    def __bool__(self) -> bool:
        return False


class _EvilBoolFlag:
    """Truthy non-bool object."""

    def __bool__(self) -> bool:
        return True

    def __repr__(self) -> str:
        raise AssertionError("EvilBoolFlag.__repr__ must never be invoked")


class _EvilEqIdle:
    """Object whose __eq__ matches TransactionStatus.IDLE and __ne__ returns False."""

    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    def __repr__(self) -> str:
        raise AssertionError("EvilEqIdle.__repr__ must never be invoked")


class _EvilEqUrgent:
    """Object whose __eq__ matches 'urgent'."""

    def __eq__(self, other: object) -> bool:
        return other == "urgent"

    def __repr__(self) -> str:
        raise AssertionError("EvilEqUrgent.__repr__ must never be invoked")


class _SpoofMockModuleObj:
    """Non-mock class claiming __module__ = 'unittest.mock' (#3641)."""

    __module__ = "unittest.mock"


class _SpoofMockInfo:
    __module__ = "unittest.mock"

    def __init__(self, tx_status):
        self.transaction_status = tx_status


def _make_uninitialized_uuid() -> uuid.UUID:
    return object.__new__(uuid.UUID)


def _make_out_of_range_uuid(val: int) -> uuid.UUID:
    u = object.__new__(uuid.UUID)
    object.__setattr__(u, "int", val)
    return u


class _UntouchedTxConn:
    """Records whether transaction() or cursor() was touched."""

    def __init__(self, *, closed=False, broken=False, info=None, has_info=True):
        self.closed = closed
        self.broken = broken
        if has_info:
            self.info = info
        self.tx_entered = False
        self.cursor_opened = False

    @contextlib.contextmanager
    def transaction(self):
        self.tx_entered = True
        yield

    def cursor(self):
        self.cursor_opened = True
        raise AssertionError("cursor() must not be opened on unhealthy connection")


# ═══════════════════════════════════════════════════════════════════════════
# #3494 — packages/spine/triage/release.py
# ═══════════════════════════════════════════════════════════════════════════


class TriageRelease3494Test(unittest.TestCase):
    """#3494: _write_transaction fail-closed guards & confirm_handoff race cure."""

    def test_write_transaction_refuses_none_broken_closed_int_info_none_and_bad_status(self):
        bad_conns = [
            ("conn_is_none", None),
            ("broken_true", _UntouchedTxConn(broken=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_int_1", _UntouchedTxConn(broken=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_int_1", _UntouchedTxConn(closed=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_int_2", _UntouchedTxConn(closed=2, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_evil_int", _UntouchedTxConn(closed=_EvilInt(0), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_evil_flag", _UntouchedTxConn(closed=_EvilBoolFlag(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_explicit_none", _UntouchedTxConn(closed=None, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_explicit_none", _UntouchedTxConn(broken=None, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_spoof_mock_module", _UntouchedTxConn(closed=_SpoofMockModuleObj(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_spoof_mock_module", _UntouchedTxConn(broken=_SpoofMockModuleObj(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("info_spoof_mock_module", _UntouchedTxConn(info=_SpoofMockInfo(_SpoofMockModuleObj()))),
            ("info_none", _UntouchedTxConn(info=None, has_info=True)),
            ("info_missing_tx_status", _UntouchedTxConn(info=SimpleNamespace())),
            ("raw_int_active_1", _UntouchedTxConn(info=SimpleNamespace(transaction_status=1))),
            ("raw_int_inerror_3", _UntouchedTxConn(info=SimpleNamespace(transaction_status=3))),
            ("raw_int_unknown_4", _UntouchedTxConn(info=SimpleNamespace(transaction_status=4))),
            ("raw_int_idle_0", _UntouchedTxConn(info=SimpleNamespace(transaction_status=0))),
            ("raw_int_intrans_2", _UntouchedTxConn(info=SimpleNamespace(transaction_status=2))),
            ("bool_false_status", _UntouchedTxConn(info=SimpleNamespace(transaction_status=False))),
            ("float_zero_status", _UntouchedTxConn(info=SimpleNamespace(transaction_status=0.0))),
            ("decimal_zero_status", _UntouchedTxConn(info=SimpleNamespace(transaction_status=Decimal(0)))),
            ("evil_eq_idle", _UntouchedTxConn(info=SimpleNamespace(transaction_status=_EvilEqIdle()))),
            ("hostile_repr_status", _UntouchedTxConn(info=SimpleNamespace(transaction_status=_HostileRepr()))),
        ]
        for label, conn in bad_conns:
            for fn_name, fn in (
                ("confirm_handoff", triage_release.confirm_handoff),
                ("record_contact_attempt", triage_release.record_contact_attempt),
            ):
                with self.subTest(fn=fn_name, case=label):
                    with self.assertRaises(RuntimeError):
                        fn(
                            conn,
                            tenant_id=T_DISJOINT,
                            card_id=CARD_A,
                            actor_ref=ACTOR,
                            reason=REASON,
                        )
                    if conn is not None:
                        self.assertFalse(conn.tx_entered)
                        self.assertFalse(conn.cursor_opened)

    def test_write_transaction_accepts_exact_int_zero_flags_and_enum_idle_or_intrans(self):
        for status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            with self.subTest(status=status.name):
                executed = []

                class _OkCur:
                    rowcount = 1

                    def __enter__(self):
                        return self

                    def __exit__(self, *_a):
                        return False

                    def execute(self, sql, params=None):
                        executed.append(" ".join(sql.split()))

                    def fetchone(self):
                        return (T_DISJOINT,)

                class _OkConn:
                    closed = 0
                    broken = 0
                    info = SimpleNamespace(transaction_status=status)

                    @contextlib.contextmanager
                    def transaction(self):
                        yield

                    def cursor(self):
                        return _OkCur()

                triage_release.confirm_handoff(
                    _OkConn(),
                    tenant_id=T_DISJOINT,
                    card_id=CARD_A,
                    actor_ref=ACTOR,
                    reason=REASON,
                )
                self.assertTrue(any("redirect.handoff_confirmed" in s for s in executed))

    def test_confirm_handoff_locks_and_succeeds_when_concurrent_writer_commits_contact_attempted(self):
        """Reproduces #3494 race: initial unlocked UPDATE sees 'engaged' (rowcount=0),
        concurrent writer commits 'contact_attempted' before follow-up SELECT;
        confirm_handoff() locks via FOR UPDATE, sees 'contact_attempted', retries
        the UPDATE under the lock, and seals redirect.handoff_confirmed cleanly."""
        queries = []
        state = {"overlay": "engaged", "concurrent_fired": False}

        class _RaceCur:
            def __init__(self):
                self.rowcount = 0
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(sql.split())
                queries.append((norm, params))
                if norm == "SELECT spine.current_tenant()":
                    self._one = (T_DISJOINT,)
                    self.rowcount = 1
                elif norm.startswith("UPDATE spine.cards SET overlay = 'handoff_confirmed'"):
                    if state["overlay"] == "contact_attempted":
                        state["overlay"] = "handoff_confirmed"
                        self.rowcount = 1
                    else:
                        self.rowcount = 0
                        # Concurrent deflection_rendered / record_contact_attempt commits now!
                        if not state["concurrent_fired"]:
                            state["concurrent_fired"] = True
                            state["overlay"] = "contact_attempted"
                elif norm.startswith("SELECT overlay FROM spine.cards"):
                    self._one = (state["overlay"],)
                    self.rowcount = 1
                elif norm.startswith("INSERT INTO spine.event_staging"):
                    self.rowcount = 1
                else:
                    raise AssertionError(f"Unexpected SQL: {norm}")

            def fetchone(self):
                return self._one

        class _RaceConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return _RaceCur()

        triage_release.confirm_handoff(
            _RaceConn(),
            tenant_id=T_DISJOINT,
            card_id=CARD_A,
            actor_ref=ACTOR,
            reason=REASON,
        )
        self.assertEqual(state["overlay"], "handoff_confirmed")
        select_sqls = [q for q, _ in queries if q.startswith("SELECT overlay FROM spine.cards")]
        self.assertEqual(len(select_sqls), 1)
        self.assertIn("FOR UPDATE", select_sqls[0])
        self.assertTrue(any("redirect.handoff_confirmed" in q for q, _ in queries))

    def test_confirm_handoff_never_emits_self_contradictory_contact_attempted_error(self):
        """Even if a stub refuses UPDATE twice while SELECT returns 'contact_attempted',
        confirm_handoff must never emit \"'contact_attempted', not 'contact_attempted'\"."""

        class _StubCur:
            def __init__(self):
                self.rowcount = 0
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(sql.split())
                if norm == "SELECT spine.current_tenant()":
                    self._one = (T_DISJOINT,)
                    self.rowcount = 1
                elif norm.startswith("UPDATE spine.cards"):
                    self.rowcount = 0
                elif norm.startswith("SELECT overlay FROM spine.cards"):
                    self._one = ("contact_attempted",)
                    self.rowcount = 1

            def fetchone(self):
                return self._one

        class _StubConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return _StubCur()

        with self.assertRaises(RuntimeError) as ctx:
            triage_release.confirm_handoff(
                _StubConn(),
                tenant_id=T_DISJOINT,
                card_id=CARD_A,
                actor_ref=ACTOR,
                reason=REASON,
            )
        self.assertNotIn("not 'contact_attempted'", str(ctx.exception))

    def test_release_hostile_repr_never_invoked(self):
        # HostileRepr as tenant_id
        with self.assertRaises(ValueError):
            triage_release.confirm_handoff(
                _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
                tenant_id=_HostileRepr(),
                card_id=CARD_A,
                actor_ref=ACTOR,
                reason=REASON,
            )

        # HostileRepr as card_id and as DB overlay state
        class _HostileStateCur:
            def __init__(self):
                self.rowcount = 0
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(sql.split())
                if norm == "SELECT spine.current_tenant()":
                    self._one = (T_DISJOINT,)
                    self.rowcount = 1
                elif norm.startswith("UPDATE spine.cards"):
                    self.rowcount = 0
                elif norm.startswith("SELECT overlay FROM spine.cards"):
                    self._one = (_HostileRepr(),)
                    self.rowcount = 1

            def fetchone(self):
                return self._one

        class _HostileStateConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return _HostileStateCur()

        with self.assertRaises(ValueError):
            triage_release.confirm_handoff(
                _HostileStateConn(),
                tenant_id=T_DISJOINT,
                card_id=_HostileRepr(),
                actor_ref=ACTOR,
                reason=REASON,
            )
        with self.assertRaises(ValueError):
            triage_release.confirm_handoff(
                _HostileStateConn(),
                tenant_id=T_DISJOINT,
                card_id=CARD_A,
                actor_ref=ACTOR,
                reason=REASON,
            )

    def test_release_rejects_malformed_uninitialized_and_out_of_range_uuid_objects(self):
        bad_uuids = (
            ("uninitialized_uuid", _make_uninitialized_uuid()),
            ("negative_int_uuid", _make_out_of_range_uuid(-1)),
            ("overflow_int_uuid", _make_out_of_range_uuid(1 << 128)),
        )
        for label, bad_uid in bad_uuids:
            with self.subTest(field="tenant_id", case=label):
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
                        tenant_id=bad_uid,
                        card_id=CARD_A,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )
            with self.subTest(field="card_id", case=label):
                class _TenantCur:
                    def __enter__(self):
                        return self
                    def __exit__(self, *_a):
                        return False
                    def execute(self, sql, params=None):
                        pass
                    def fetchone(self):
                        return (T_DISJOINT,)
                class _TenantConn:
                    closed = False
                    broken = False
                    info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                    @contextlib.contextmanager
                    def transaction(self):
                        yield
                    def cursor(self):
                        return _TenantCur()
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        _TenantConn(),
                        tenant_id=T_DISJOINT,
                        card_id=bad_uid,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )


# ═══════════════════════════════════════════════════════════════════════════
# #3496 — packages/spine/triage/ratify.py
# ═══════════════════════════════════════════════════════════════════════════


class TriageRatify3496Test(unittest.TestCase):
    """#3496: ratify() staged_count excludes spine.staging_quarantine + hardening."""

    def _run_ratify_with_tables(self, *, sealed_seq, staging_rows, quarantine_ids):
        """Drive ratify() with an offline store that actually honors SQL
        staging_quarantine exclusion only when the query asks for it."""
        captured_sqls = []
        committed = {}

        class _Cur:
            def __init__(self):
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(sql.split())
                captured_sqls.append((norm, params))
                if norm == "SELECT spine.current_tenant()":
                    self._one = (T_DISJOINT,)
                elif norm.startswith("SELECT base FROM spine.cards"):
                    self._one = ("triaged" if sealed_seq is not None else "triage_review",)
                elif "FROM spine.event_staging" in norm:
                    excludes_quarantine = (
                        "NOT EXISTS" in norm.upper()
                        and "spine.staging_quarantine" in norm
                    )
                    if excludes_quarantine:
                        q_norm = {
                            qid.strip().strip("{}").lower()
                            for qid in quarantine_ids
                        }
                        staged = sum(
                            1
                            for sid in staging_rows
                            if sid.lower() not in q_norm
                        )
                    else:
                        staged = len(staging_rows)
                    self._one = (sealed_seq, staged)
                else:
                    raise AssertionError(f"Unexpected SQL: {norm}")

            def fetchone(self):
                return self._one

        class _Conn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return _Cur()

        def _fake_commit(conn, tenant_id, card_id, action, payload, *, expect_base, literal):
            committed["action"] = action
            committed["expect_base"] = expect_base
            committed["literal"] = literal
            committed["payload"] = copy.deepcopy(payload)

        with mock.patch.object(triage_ratify, "commit_action", side_effect=_fake_commit):
            triage_ratify.ratify(
                _Conn(),
                tenant_id=T_DISJOINT,
                card_id=CARD_A,
                issue_class="access.egress_blocked",
                entity_ref="space-halvorsen-1",
                urgency="urgent",
                safety_adjacent=True,
                actor_ref=ACTOR,
                reason=REASON,
            )
        return captured_sqls, committed

    def test_quarantined_staging_row_does_not_force_reratified_when_zero_sealed(self):
        """With zero folded ratifications and one quarantined staging row,
        ratify() must seal claim.ratified (no supersedes_seq), not claim.reratified."""
        sqls, committed = self._run_ratify_with_tables(
            sealed_seq=None,
            staging_rows=[STAGING_Q1],
            quarantine_ids=[STAGING_Q1],
        )
        count_sql = next(s for s, _ in sqls if "FROM spine.event_staging" in s)
        self.assertIn("spine.staging_quarantine", count_sql)
        self.assertIn("NOT EXISTS", count_sql.upper())
        self.assertIn("q.tenant_id = s.tenant_id", count_sql)
        self.assertIn("staging_row->>'staging_id'", count_sql)
        # PG18 22P02 safety: regex-guarded ::uuid cast MUST live inside CASE WHEN
        # (never `regex AND cast` where PG may reorder the cast ahead of regex).
        self.assertRegex(
            count_sql,
            re.compile(
                r"CASE\s+WHEN\s+q\.staging_row->>'staging_id'\s+~\*\s+'\\A\(.+\\Z'\s+"
                r"THEN\s+\(q\.staging_row->>'staging_id'\)::uuid\s+END\s*\)\s*=\s*s\.staging_id"
            ),
            f"ratify staged_count must guard ::uuid cast with CASE WHEN + \\A...\\Z: {count_sql}",
        )
        self.assertEqual(committed["literal"], "claim.ratified")
        self.assertNotIn("supersedes_seq", committed["payload"])

    def test_quarantined_staging_row_preserves_sealed_supersedes_seq(self):
        """With a folded ratification at seq=7 and one quarantined staging row,
        ratify() must seal claim.reratified with supersedes_seq=7 (never None)."""
        _, committed = self._run_ratify_with_tables(
            sealed_seq=7,
            staging_rows=[STAGING_Q1],
            quarantine_ids=[STAGING_Q1.upper()],
        )
        self.assertEqual(committed["literal"], "claim.reratified")
        self.assertEqual(committed["payload"]["supersedes_seq"], 7)

    def test_unquarantined_staging_row_still_sets_supersedes_seq_none(self):
        """Control: a live unfolded staging row NOT in staging_quarantine still
        yields claim.reratified with supersedes_seq=None."""
        _, committed = self._run_ratify_with_tables(
            sealed_seq=7,
            staging_rows=[STAGING_Q1, STAGING_LIVE],
            quarantine_ids=[STAGING_Q1],
        )
        self.assertEqual(committed["literal"], "claim.reratified")
        self.assertIsNone(committed["payload"]["supersedes_seq"])

    def test_ratify_refuses_subclasses_hostile_repr_and_non_bool_before_card_reads(self):
        # HostileRepr / str subclass tenant_id fails before opening any tx or cursor.
        for label, bad_tid in (
            ("tenant_hostile_repr", _HostileRepr()),
            ("tenant_str_sub", _StrSub(T_DISJOINT)),
        ):
            with self.subTest(case=label):
                untouched = _UntouchedTxConn(
                    info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                )
                with self.assertRaises(ValueError):
                    triage_ratify.ratify(
                        untouched,
                        tenant_id=bad_tid,
                        card_id=CARD_A,
                        issue_class="access.egress_blocked",
                        entity_ref="space-halvorsen-1",
                        urgency="urgent",
                        safety_adjacent=False,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )
                self.assertFalse(untouched.tx_entered)
                self.assertFalse(untouched.cursor_opened)

        # Secondary fields fail after #3319's tenancy check and before any card/staging SQL.
        valid = dict(
            tenant_id=T_DISJOINT,
            card_id=CARD_A,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-1",
            urgency="urgent",
            safety_adjacent=False,
            actor_ref=ACTOR,
            reason=REASON,
        )
        bad_cases = [
            ("urgency_str_sub", {"urgency": _StrSub("urgent")}),
            ("urgency_evil_eq", {"urgency": _EvilEqUrgent()}),
            ("urgency_hostile_repr", {"urgency": _HostileRepr()}),
            ("actor_str_sub", {"actor_ref": _StrSub(ACTOR)}),
            ("actor_hostile_repr", {"actor_ref": _HostileRepr()}),
            ("reason_str_sub", {"reason": _StrSub(REASON)}),
            ("reason_int", {"reason": 123}),
            ("entity_str_sub", {"entity_ref": _StrSub("space-halvorsen-1")}),
            ("issue_class_str_sub", {"issue_class": _StrSub("access.egress_blocked")}),
            ("safety_adjacent_str", {"safety_adjacent": "false"}),
            ("safety_adjacent_int", {"safety_adjacent": 1}),
            ("safety_adjacent_none", {"safety_adjacent": None}),
        ]
        for label, override in bad_cases:
            with self.subTest(case=label):
                seen = []

                class _TenantOnlyCur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *_a):
                        return False

                    def execute(self, sql, params=None):
                        norm = " ".join(sql.split())
                        seen.append(norm)
                        if norm != "SELECT spine.current_tenant()":
                            raise AssertionError(f"card/staging SQL must not run: {norm}")

                    def fetchone(self):
                        return (T_DISJOINT,)

                class _TenantOnlyConn:
                    closed = False
                    broken = False
                    info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

                    @contextlib.contextmanager
                    def transaction(self):
                        yield

                    def cursor(self):
                        return _TenantOnlyCur()

                with self.assertRaises(ValueError):
                    triage_ratify.ratify(_TenantOnlyConn(), **{**valid, **override})
                self.assertEqual(seen, ["SELECT spine.current_tenant()"])

    def test_ratify_and_dispose_not_campus_fail_closed_on_unhealthy_connections(self):
        bad_conns = [
            ("none", None),
            ("closed_1", _UntouchedTxConn(closed=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_true", _UntouchedTxConn(broken=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_1", _UntouchedTxConn(broken=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_explicit_none", _UntouchedTxConn(closed=None, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_explicit_none", _UntouchedTxConn(broken=None, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed_spoof_mock_module", _UntouchedTxConn(closed=_SpoofMockModuleObj(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_spoof_mock_module", _UntouchedTxConn(broken=_SpoofMockModuleObj(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("info_spoof_mock_module", _UntouchedTxConn(info=_SpoofMockInfo(_SpoofMockModuleObj()))),
            ("info_none", _UntouchedTxConn(info=None, has_info=True)),
            ("raw_int_3", _UntouchedTxConn(info=SimpleNamespace(transaction_status=3))),
            ("inerror_enum", _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("hostile_status", _UntouchedTxConn(info=SimpleNamespace(transaction_status=_HostileRepr()))),
        ]
        for label, conn in bad_conns:
            with self.subTest(fn="ratify", case=label):
                with self.assertRaises(RuntimeError):
                    triage_ratify.ratify(
                        conn,
                        tenant_id=T_DISJOINT,
                        card_id=CARD_A,
                        issue_class="access.egress_blocked",
                        entity_ref="space-halvorsen-1",
                        urgency="urgent",
                        safety_adjacent=False,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )
            with self.subTest(fn="dispose_not_campus", case=label):
                with self.assertRaises(RuntimeError):
                    triage_ratify.dispose_not_campus(
                        conn,
                        tenant_id=T_DISJOINT,
                        card_id=CARD_A,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )

        # Non-bool autocommit fails closed and _read_snapshot snapshots attributes ONCE.
        for bad_ac in (None, 0, 1, "false", _SpoofMockModuleObj()):
            with self.subTest(bad_autocommit=repr(bad_ac)):
                c = _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))
                c.autocommit = bad_ac
                with self.assertRaises(RuntimeError):
                    triage_ratify.dispose_not_campus(
                        c,
                        tenant_id=T_DISJOINT,
                        card_id=CARD_A,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )

        # Single-read snapshot proof on _read_snapshot: conn.info & conn.autocommit read ONCE.
        reads = {"info": 0, "autocommit": 0}

        class _SingleReadConn:
            closed = False
            broken = False

            @property
            def info(self):
                reads["info"] += 1
                if reads["info"] > 1:
                    raise AssertionError("conn.info read more than once in _read_snapshot")
                return SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            @property
            def autocommit(self):
                reads["autocommit"] += 1
                if reads["autocommit"] > 1:
                    raise AssertionError("conn.autocommit read more than once in _read_snapshot")
                return False

            @contextlib.contextmanager
            def transaction(self):
                yield

        with triage_ratify._read_snapshot(_SingleReadConn(), action="test"):
            pass
        self.assertEqual(reads, {"info": 1, "autocommit": 1})

        # Malformed uninitialized / out-of-range uuid.UUID objects refused cleanly.
        for label, bad_uid in (
            ("uninitialized_uuid", _make_uninitialized_uuid()),
            ("negative_int_uuid", _make_out_of_range_uuid(-1)),
            ("overflow_int_uuid", _make_out_of_range_uuid(1 << 128)),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    triage_ratify.ratify(
                        _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
                        tenant_id=bad_uid,
                        card_id=CARD_A,
                        issue_class="access.egress_blocked",
                        entity_ref="space-halvorsen-1",
                        urgency="urgent",
                        safety_adjacent=False,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )
                with self.assertRaises(ValueError):
                    triage_ratify.dispose_not_campus(
                        _UntouchedTxConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
                        tenant_id=bad_uid,
                        card_id=CARD_A,
                        actor_ref=ACTOR,
                        reason=REASON,
                    )

    def test_ratify_and_dispose_never_invoke_hostile_repr_on_missing_card_or_bad_base(self):
        class _Cur:
            def __init__(self, base_row):
                self._base_row = base_row
                self._sql = ""

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, params=None):
                self._sql = " ".join(sql.split())

            def fetchone(self):
                if self._sql == "SELECT spine.current_tenant()":
                    return (T_DISJOINT,)
                if "FROM spine.cards" in self._sql:
                    return self._base_row
                return (None, 0)

        class _Conn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            def __init__(self, base_row):
                self._base_row = base_row

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return _Cur(self._base_row)

        for card_id_val in (_HostileRepr(), CARD_A):
            for base_row in (None, (_HostileRepr(),)):
                with self.subTest(fn="ratify", card_id=type(card_id_val).__name__, base_row=type(base_row).__name__):
                    with self.assertRaises(ValueError):
                        triage_ratify.ratify(
                            _Conn(base_row),
                            tenant_id=T_DISJOINT,
                            card_id=card_id_val,
                            issue_class="access.egress_blocked",
                            entity_ref="space-halvorsen-1",
                            urgency="urgent",
                            safety_adjacent=False,
                            actor_ref=ACTOR,
                            reason=REASON,
                        )
                with self.subTest(fn="dispose_not_campus", card_id=type(card_id_val).__name__, base_row=type(base_row).__name__):
                    with self.assertRaises(ValueError):
                        triage_ratify.dispose_not_campus(
                            _Conn(base_row),
                            tenant_id=T_DISJOINT,
                            card_id=card_id_val,
                            actor_ref=ACTOR,
                            reason=REASON,
                        )


# ═══════════════════════════════════════════════════════════════════════════
# #3498 — packages/spine/proof/tsa.py
# ═══════════════════════════════════════════════════════════════════════════


class ProofTsa3498Test(unittest.TestCase):
    """#3498: digest_hex 64-hex enforcement, CRLF log/stderr sanitization, single-open CA."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix="libration-55p-tsa-")
        self.addCleanup(self._td.cleanup)
        _generate_local_tsa(self._td.name)
        self.ca_path = os.path.join(self._td.name, "ca.crt")
        self.digest_bytes = hashlib.sha256(b"fictional-batch55p-digest").digest()
        self.digest_hex = self.digest_bytes.hex()
        tsr_bytes = local_tsa_signer(self._td.name)(anchor_make_query(self.digest_bytes))
        self.tsr_path = pathlib.Path(self._td.name) / "valid.tsr"
        self.tsr_path.write_bytes(tsr_bytes)

    def test_verify_and_make_query_refuse_cli_options_and_non_hex_before_openssl(self):
        bad_digests = [
            ("cli_help", "-help"),
            ("cli_engine", "-engine"),
            ("cli_config", "-config"),
            ("empty", ""),
            ("short_62", "ab" * 31),
            ("long_66", "ab" * 33),
            ("non_hex_letters", "zz" * 32),
            ("trailing_newline", self.digest_hex + "\n"),
            ("leading_space", " " + self.digest_hex),
            ("arabic_indic_digits", "\u0660" * 64),
            ("str_subclass", _StrSub(self.digest_hex)),
            ("bytes_val", self.digest_hex.encode("ascii")),
            ("none_val", None),
            ("int_val", 42),
            ("hostile_repr", _HostileRepr()),
        ]
        out_tsq = pathlib.Path(self._td.name) / "out.tsq"
        with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path), \
             mock.patch.object(
                 subprocess,
                 "run",
                 side_effect=AssertionError("openssl must never run for invalid digest_hex"),
             ):
            for label, bad in bad_digests:
                with self.subTest(fn="verify", digest=label):
                    with self.assertRaises(subprocess.CalledProcessError) as ctx:
                        tsa.verify(self.tsr_path, bad)
                    self.assertEqual(ctx.exception.cmd, "ts-verify")
                with self.subTest(fn="make_query", digest=label):
                    with self.assertRaises(subprocess.CalledProcessError) as ctx:
                        tsa.make_query(bad, out_tsq)
                    self.assertEqual(ctx.exception.cmd, "ts-query")

    def test_verify_accepts_valid_lowercase_and_uppercase_64_hex_without_redundant_precheck(self):
        """Positive control AND single-open CA proof: verify() succeeds for valid
        64-hex digests without calling os.path.isfile or os.access."""
        with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path), \
             mock.patch.object(
                 os.path,
                 "isfile",
                 side_effect=AssertionError("redundant os.path.isfile pre-check"),
             ), \
             mock.patch.object(
                 os,
                 "access",
                 side_effect=AssertionError("redundant os.access pre-check"),
             ):
            out_lower = tsa.verify(self.tsr_path, self.digest_hex.lower())
            self.assertIn("path: ", out_lower)
            out_upper = tsa.verify(self.tsr_path, self.digest_hex.upper())
            self.assertIn("path: ", out_upper)

    def test_anchor_and_verify_sanitize_crlf_and_control_chars_in_log_and_stderr(self):
        payloads = [
            ("crlf", "/tmp/no-such-ca.crt\r\nFAKE WARNING: verified ok"),
            ("lf_only", "/tmp/no-such-ca.crt\nFORGED LINE"),
            ("ansi_esc", "/tmp/no-such-ca.crt\x1b[31mRED"),
            ("unicode_ls", "/tmp/no-such-ca.crt\u2028NEXT LINE"),
            ("nul_byte", "/tmp/no-such-ca.crt\x00suffix"),
        ]
        for label, bad_ca in payloads:
            with self.subTest(case=label):
                with mock.patch.object(tsa, "CA_BUNDLE", bad_ca):
                    with self.assertLogs(tsa.log, level="WARNING") as cm:
                        with self.assertRaises(subprocess.CalledProcessError) as ctx:
                            tsa._anchor()
                    for record_msg in cm.output:
                        self.assertNotIn("\n", record_msg)
                        self.assertNotIn("\r", record_msg)
                        self.assertNotIn("\x1b", record_msg)
                        self.assertNotIn("\u2028", record_msg)
                        self.assertNotIn("\x00", record_msg)
                    err = ctx.exception.stderr or ""
                    self.assertNotIn("\n", err)
                    self.assertNotIn("\r", err)
                    self.assertNotIn("\x1b", err)
                    self.assertNotIn("\u2028", err)
                    self.assertNotIn("\x00", err)


# ═══════════════════════════════════════════════════════════════════════════
# #3499 — packages/spine/notify/audience_delta.py
# ═══════════════════════════════════════════════════════════════════════════


class AudienceDelta3499Test(unittest.TestCase):
    """#3499: metaclass __eq__ spoof, set/frozenset/tuple coercion, unknown root_epoch."""

    def test_copy_freeze_and_reasons_in_block_metaclass_eq_spoofs(self):
        hooks = []

        class _SpoofDictMeta(type):
            def __eq__(cls, other: object) -> bool:
                return other is dict or other is list or other is tuple

        class _SpoofIter(metaclass=_SpoofDictMeta):
            def __iter__(self):
                hooks.append("iter")
                raise ZeroDivisionError("LEAKED_SECRET_VALUE_999")

            def __repr__(self):
                hooks.append("repr")
                return "LEAKED_SECRET_VALUE_999"

        class _SpoofStrMeta(type):
            def __eq__(cls, other: object) -> bool:
                return other is str

        class _SpoofStr(metaclass=_SpoofStrMeta):
            def __repr__(self):
                hooks.append("str_repr")
                return "LEAKED_STR_SECRET"

        with self.assertRaises(DiagnosticError) as ctx:
            evaluate({"spec_version": _SpoofIter()})
        self.assertEqual(ctx.exception.code, "unsupported-object")
        self.assertNotIn("LEAKED_SECRET_VALUE_999", str(ctx.exception))
        self.assertEqual(hooks, [])

        with self.assertRaises(DiagnosticError) as ctx2:
            audience_delta._copy(_SpoofStr())
        self.assertEqual(ctx2.exception.code, "unsupported-object")
        self.assertEqual(hooks, [])

        # _freeze and _reasons_in must also use strict `is`, never invoking __iter__
        spoof_val = _SpoofIter()
        self.assertIs(audience_delta._freeze(spoof_val), spoof_val)
        self.assertEqual(audience_delta._reasons_in(spoof_val), set())
        self.assertEqual(hooks, [])

    def test_copy_and_evaluate_reject_set_frozenset_and_preserve_tuple(self):
        for bad_coll in ({"a", "b"}, frozenset({"a", "b"})):
            with self.subTest(kind=type(bad_coll).__name__):
                with self.assertRaises(DiagnosticError) as ctx:
                    audience_delta._copy({"m": bad_coll})
                self.assertEqual(ctx.exception.code, "unsupported-object")

                req = ad_fixtures.fixture(2)
                req["sets"]["C"]["members"] = bad_coll
                with self.assertRaises(DiagnosticError) as ctx2:
                    evaluate(req)
                self.assertEqual(ctx2.exception.code, "unsupported-object")

        # tuple must NOT be coerced to list
        copied_tuple = audience_delta._copy(("f0001", "f0002"))
        self.assertIs(type(copied_tuple), tuple)
        self.assertEqual(copied_tuple, ("f0001", "f0002"))

        req = ad_fixtures.fixture(2)
        req["sets"]["C"]["members"] = ("f0001", "f0002")
        with self.assertRaises(DiagnosticError) as ctx:
            evaluate(req)
        self.assertEqual(ctx.exception.code, "expected-collection")

        req = ad_fixtures.fixture(2)
        req["reason_links"] = tuple(req["reason_links"])
        with self.assertRaises(DiagnosticError) as ctx:
            evaluate(req)
        self.assertEqual(ctx.exception.code, "expected-collection")

        req = ad_fixtures.fixture(2)
        req["calendar"]["value"]["windows"] = ()
        with self.assertRaises(DiagnosticError) as ctx:
            evaluate(req)
        self.assertEqual(ctx.exception.code, "expected-collection")

    def test_unknown_root_epoch_rejects_distinct_approval_ids_across_views_and_history(self):
        # Three distinct approval_ids across views while root approval_epoch is unknown
        req = ad_fixtures.fixture(2)
        req["approval_epoch"] = ad_fixtures.unknown()
        req["views"]["approval"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        req["views"]["prior"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-B", "epoch_id": "ep-2"}
        )
        req["views"]["candidate"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-C", "epoch_id": "ep-3"}
        )
        with self.assertRaises(DiagnosticError) as ctx:
            evaluate(req)
        self.assertEqual(ctx.exception.code, "epoch-mismatch")

        # Partial unknowns in views + distinct approval_id in candidate
        req2 = ad_fixtures.fixture(2)
        req2["approval_epoch"] = ad_fixtures.unknown()
        req2["views"]["approval"]["approval_epoch"] = ad_fixtures.unknown()
        req2["views"]["prior"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        req2["views"]["candidate"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-B", "epoch_id": "ep-1"}
        )
        with self.assertRaises(DiagnosticError) as ctx2:
            evaluate(req2)
        self.assertEqual(ctx2.exception.code, "epoch-mismatch")

        # Views agree on appr-A/ep-1, but history carries distinct approval_id appr-B
        req3 = ad_fixtures.fixture(2)
        req3["approval_epoch"] = ad_fixtures.unknown()
        for role in ("approval", "prior", "candidate"):
            req3["views"][role]["approval_epoch"] = ad_fixtures.known(
                {"approval_id": "appr-A", "epoch_id": "ep-1"}
            )
        req3["history"]["value"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-B", "epoch_id": "ep-1"}
        )
        with self.assertRaises(DiagnosticError) as ctx3:
            evaluate(req3)
        self.assertEqual(ctx3.exception.code, "epoch-mismatch")

        # Same approval_id with conflicting epoch_id while root is unknown -> conflicting-epoch
        req4 = ad_fixtures.fixture(2)
        req4["approval_epoch"] = ad_fixtures.unknown()
        req4["views"]["approval"]["approval_epoch"] = ad_fixtures.unknown()
        req4["views"]["prior"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        req4["views"]["candidate"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-2"}
        )
        with self.assertRaises(DiagnosticError) as ctx4:
            evaluate(req4)
        self.assertEqual(ctx4.exception.code, "conflicting-epoch")

        # Positive control: root unknown, all known views & history share one epoch -> accepted
        req_ok = ad_fixtures.fixture(2)
        req_ok["approval_epoch"] = ad_fixtures.unknown()
        req_ok["views"]["approval"]["approval_epoch"] = ad_fixtures.unknown()
        req_ok["views"]["prior"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        req_ok["views"]["candidate"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        req_ok["history"]["value"]["approval_epoch"] = ad_fixtures.known(
            {"approval_id": "appr-A", "epoch_id": "ep-1"}
        )
        result = evaluate(req_ok)
        self.assertEqual(result["history_binding"]["status"], "not_evaluated")
        self.assertIn("unknown-history-epoch-binding", result["history_binding"]["reasons"])


if __name__ == "__main__":
    unittest.main()
