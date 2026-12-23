"""Red-first zero-DB TDD witnesses for Batch 56E (#3582, #3583, #3584, #3585, #3586, #3587).

Proves all 6 failure modes without a database:
  #3582 [P1]  `page_delivery.Judgment.judge()` handles huge exact `int` values
              (`10**400`, `-10**400`) and hostile metaclass `__eq__` without
              `OverflowError`/`TypeError`; `Judgment.__init__()` validates
              `clock`/`stop`; `beat()`, `deliver_due()`, `escalate_due()`, and
              `expire_backups()` validate `judgment`/`out` before any DB
              transaction; `_attempt()` never calls `str(exc)` on `SendRefused`.
  #3583 [P1]  `page_delivery._escalate_one()` and `_attempt_open()` acquire
              `spine.operators ORDER BY operator_id ASC FOR SHARE` followed by
              `LOCK TABLE spine.operator_roles IN SHARE MODE` strictly after
              `_lock_page()` and before re-evaluating seat eligibility / writing
              delivery rows.
  #3584 [P1]  `escalation.open_task()` validates `kind` strictly before any SQL,
              enforces live cursor/connection health + active `INTRANS` before
              Statement 1 (with C-level leaf-only `_MockBase` checks immune to
              `@property __class__` spoofing), and `_normalize_opened_at()`
              converts `BadTypeTz` `TypeError` into `ValueError` while defeating
              `FlipTz`.
  #3585 [P1]  `_read_snapshot()` in both `escalation.py` and `page_delivery.py`
              uses single-read `closed`/`broken` checks, fails closed on bad
              `info`/`transaction_status`/`autocommit`/forged enums/`__class__`
              mock spoofs without calling `repr()`, wraps `IDLE` reads in
              `REPEATABLE READ, READ ONLY` even on `autocommit=True`, and
              verifies `REPEATABLE READ`/`SERIALIZABLE` under `INTRANS` where
              applicable.
  #3586 [P1]  `page_delivery.record_manual_fallback()` enforces the roster
              seat-ref and `pii.addresses_a_person()` screen (`^[!-~]{1,64}\\Z`,
              <= 4 ASCII digits, no email/phone/dialling URI) on `reached_ref`
              strictly after tenancy and before any DB write without echoing
              rejected PII.
  #3587 [P2]  `escalation.sweep_appeal_clocks()` increments `cardless` strictly
              after `with conn.transaction():` commits, eliminating phantom
              `cardless=1` with `escalated=0` on `COMMIT` failure.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
import math
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation, page_delivery  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000056e1"
TENANT_B = "00000000-0000-4000-8000-0000000056e2"
CARD_ID = "11111111-1111-4111-8111-1111111156e1"
TASK_ID = "22222222-2222-4222-8222-2222222256e1"
PAGE_ID = "33333333-3333-4333-8333-3333333356e1"
APPEAL_ID = "44444444-4444-4444-8444-4444444456e1"
APPEAL_ID_2 = "44444444-4444-4444-8444-4444444456e2"
ACTION_ID = "55555555-5555-4555-8555-5555555556e1"
FIXED_NOW = datetime(2026, 12, 19, 12, 0, 0, tzinfo=timezone.utc)
EP_PRIMARY = "+12015550165"
EP_BACKUP = "+12015550166"


class _StrSub(str):
    pass


class _IntSub(int):
    pass


class _DictSub(dict):
    pass


class _JudgmentSub(page_delivery.Judgment):
    pass


class _HostileRepr:
    def __repr__(self):
        raise AssertionError("hostile __repr__ must never be invoked")

    def __str__(self):
        raise AssertionError("hostile __str__ must never be invoked")


class _RaisingBool:
    def __bool__(self):
        raise AssertionError("__bool__ must never be called")


class _EqualFloatMeta(type):
    def __eq__(cls, other):
        return other is float or other is int

    __hash__ = type.__hash__


class _SpoofFloatType(metaclass=_EqualFloatMeta):
    pass


class _RaisingEqMeta(type):
    def __eq__(cls, other):
        raise TypeError("hostile metaclass __eq__")

    __hash__ = type.__hash__


class _RaisingEqObj(metaclass=_RaisingEqMeta):
    pass


class _MockClassSpoof:
    """Non-mock object spoofing `__class__` as `unittest.mock.MagicMock`."""

    @property
    def __class__(self):
        return mock.MagicMock


class _JudgmentClassSpoof:
    """Non-Judgment object spoofing `__class__` as `page_delivery.Judgment`."""

    @property
    def __class__(self):
        return page_delivery.Judgment


class _BadTypeTz(tzinfo):
    """`tzinfo` whose `utcoffset()` returns a non-`timedelta`, causing CPython
    `datetime.utcoffset()` to raise `TypeError`."""

    def __init__(self, bad_value):
        self._bad = bad_value

    def utcoffset(self, dt):
        return self._bad

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "BADTYPE"


class _FlipTz(tzinfo):
    """`tzinfo` returning valid offset on call 1 and exploding on call 2."""

    def __init__(self, offset: timedelta = timedelta(hours=-3)):
        self._offset = offset
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return self._offset
        raise AssertionError("utcoffset() must be called at most once")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _HostileStrRefused(SendRefused):
    """`SendRefused` subclass whose `__str__` explodes if called."""

    def __init__(self, msg: str, *, for_one_recipient: bool = False):
        super().__init__(msg)
        self.for_one_recipient = for_one_recipient

    def __str__(self):
        raise AssertionError("str(exc) must never be called on SendRefused")


class _StepClock:
    def __init__(self, values):
        self._values = list(values)

    def __call__(self):
        return self._values.pop(0)


class _NoTouchConn:
    """Fails the test if any DB cursor or transaction is touched."""

    def __init__(
        self,
        *,
        closed=False,
        broken=False,
        autocommit=True,
        tx_status=TransactionStatus.IDLE,
    ):
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.cursor_calls = 0
        self.transaction_calls = 0

    def cursor(self):
        self.cursor_calls += 1
        raise AssertionError("database cursor must not be touched")

    def transaction(self):
        self.transaction_calls += 1
        raise AssertionError("database transaction must not be touched")


class _ScriptedCursor:
    def __init__(self, handler, *, conn=None, closed=False):
        self._handler = handler
        self._result = None
        self.calls: list[tuple[str, object]] = []
        if conn is not None:
            self.connection = conn
        self.closed = closed

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self.calls.append((compact, params))
        if compact.upper().startswith("SET TRANSACTION "):
            self._result = None
            return
        self._result = self._handler(compact, params)

    def fetchone(self):
        if type(self._result) is tuple and len(self._result) == 2 and self._result[0] == "__rows__":
            rows = self._result[1]
            return rows[0] if rows else None
        return self._result

    def fetchall(self):
        if type(self._result) is tuple and len(self._result) == 2 and self._result[0] == "__rows__":
            return list(self._result[1])
        if type(self._result) is list:
            return list(self._result)
        return []


class _ScriptedConn:
    def __init__(
        self,
        handler,
        *,
        autocommit=True,
        tx_status=TransactionStatus.IDLE,
        closed=False,
        broken=False,
        commit_exc_queue=None,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.calls: list[tuple[str, object]] = []
        self.transactions = 0
        self.committed_txs = 0
        self.rolled_back_txs = 0
        self._commit_exc_queue = list(commit_exc_queue or [])

    @contextmanager
    def cursor(self):
        cur = _ScriptedCursor(self._handler, conn=self)
        try:
            yield cur
        finally:
            self.calls.extend(cur.calls)

    @contextmanager
    def transaction(self):
        self.transactions += 1
        was_idle = self.info.transaction_status is TransactionStatus.IDLE
        if was_idle:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        except BaseException:
            self.rolled_back_txs += 1
            if was_idle:
                self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            if self._commit_exc_queue:
                exc = self._commit_exc_queue.pop(0)
                if exc is not None:
                    self.rolled_back_txs += 1
                    if was_idle:
                        self.info.transaction_status = TransactionStatus.IDLE
                    raise exc
            self.committed_txs += 1
            if was_idle:
                self.info.transaction_status = TransactionStatus.IDLE


# ═══════════════════════════════════════════════════════════════════════════
# #3582 [P1] — Judgment.judge(), clock/stop/judgment/out validation, SendRefused
# ═══════════════════════════════════════════════════════════════════════════
class Issue3582JudgmentPreCommitAndRefusedTest(unittest.TestCase):
    def test_judgment_judge_handles_huge_ints_and_metaclass_eq_without_crashing(self):
        for label, bad_val in (
            ("pos_huge_int", 10**400),
            ("neg_huge_int", -(10**400)),
            ("spoof_float_meta", _SpoofFloatType()),
            ("raising_eq_meta", _RaisingEqObj()),
            ("nan", float("nan")),
            ("pos_inf", float("inf")),
            ("neg_inf", float("-inf")),
            ("neg_int", -1),
            ("int_sub_zero", _IntSub(0)),
            ("bool_false", False),
            ("bool_true", True),
        ):
            with self.subTest(case=label):
                j_unans = page_delivery.Judgment()
                j_unans.judge(bad_val, answered=False)
                self.assertTrue(j_unans.found)

                j_ans = page_delivery.Judgment()
                j_ans.judge(bad_val, answered=True)
                self.assertFalse(j_ans.found)

        # Fast exact int 0 does not trip; exact int 1 trips
        j0 = page_delivery.Judgment()
        j0.judge(0, answered=False)
        self.assertFalse(j0.found)
        j1 = page_delivery.Judgment()
        j1.judge(1, answered=False)
        self.assertTrue(j1.found)

    def test_judgment_init_validates_clock_and_stop_up_front(self):
        for bad_clock in (None, 123, "clock", [], _HostileRepr()):
            with self.subTest(bad_clock=type(bad_clock).__name__):
                with self.assertRaises(TypeError):
                    page_delivery.Judgment(clock=bad_clock)

        for bad_stop in (123, True, False, "stop", [], _HostileRepr()):
            with self.subTest(bad_stop=type(bad_stop).__name__):
                with self.assertRaises(TypeError):
                    page_delivery.Judgment(stop=bad_stop)

        # Positive controls: callable clock + None or callable stop
        j_none = page_delivery.Judgment(clock=lambda: 0.0, stop=None)
        self.assertFalse(j_none.closed())
        j_stop = page_delivery.Judgment(clock=lambda: 0.0, stop=lambda: True)
        self.assertTrue(j_stop.closed())

    def test_beat_and_deliver_due_validate_judgment_before_any_db_transaction(self):
        forged_judgment = page_delivery.Judgment.__new__(page_delivery.Judgment)
        bad_judgments = (
            ("str", "bad"),
            ("int", 42),
            ("namespace", SimpleNamespace(closed=lambda: False, now=lambda: 0.0, judge=lambda *a, **kw: None, found=False)),
            ("subclass", _JudgmentSub()),
            ("forged_new", forged_judgment),
            ("class_spoof", _JudgmentClassSpoof()),
            ("hostile_repr", _HostileRepr()),
        )
        wire = SimpleNamespace(wire="fake")
        for label, bad_j in bad_judgments:
            with self.subTest(entry="beat", judgment=label):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(f"Must fail before any post-tenancy SQL, saw: {sql}")

                conn = _ScriptedConn(handler, autocommit=True)
                with self.assertRaises(TypeError):
                    page_delivery.beat(conn, tenant_id=TENANT_A, wire=wire, judgment=bad_j)
                self.assertEqual(conn.transactions, 0)

            with self.subTest(entry="deliver_due", judgment=label):
                no_touch = _NoTouchConn()
                with self.assertRaises(TypeError):
                    page_delivery.deliver_due(
                        no_touch, tenant_id=TENANT_A, wire=wire, judgment=bad_j
                    )
                self.assertEqual(no_touch.cursor_calls, 0)
                self.assertEqual(no_touch.transaction_calls, 0)

    def test_escalate_due_expire_backups_and_deliver_due_validate_out_before_db(self):
        wire = SimpleNamespace(wire="fake")
        bad_outs_common = (
            ("str", "bad", TypeError),
            ("int", 99, TypeError),
            ("list", [], TypeError),
            ("dict_sub", _DictSub(page_delivery._counts()), TypeError),
            ("empty_dict", {}, ValueError),
            ("manual_is_bool", {**page_delivery._counts(), "manual": False}, TypeError),
            ("manual_is_float", {**page_delivery._counts(), "manual": 0.0}, TypeError),
            ("manual_is_int_sub", {**page_delivery._counts(), "manual": _IntSub(0)}, TypeError),
            ("failed_not_dict", {**page_delivery._counts(), "failed": []}, TypeError),
            ("failed_val_bool", {**page_delivery._counts(), "failed": {"Err": True}}, TypeError),
            ("failed_key_int", {**page_delivery._counts(), "failed": {1: 1}}, TypeError),
            ("held_is_bool", {**page_delivery._counts(), "held": True}, TypeError),
            ("not_attempted_str", {**page_delivery._counts(), "not_attempted": "0"}, TypeError),
        )
        for label, bad_out, exc_type in bad_outs_common:
            for fn_name, call in (
                ("escalate_due", lambda c, o=bad_out: page_delivery.escalate_due(c, tenant_id=TENANT_A, out=o)),
                ("expire_backups", lambda c, o=bad_out: page_delivery.expire_backups(c, tenant_id=TENANT_A, out=o)),
                ("deliver_due", lambda c, o=bad_out: page_delivery.deliver_due(c, tenant_id=TENANT_A, wire=wire, out=o)),
            ):
                with self.subTest(fn=fn_name, out=label):
                    no_touch = _NoTouchConn()
                    with self.assertRaises(exc_type):
                        call(no_touch)
                    self.assertEqual(no_touch.cursor_calls, 0)
                    self.assertEqual(no_touch.transaction_calls, 0)

        # Missing specific required keys per entry point
        missing_esc = {k: v for k, v in page_delivery._counts().items() if k != "escalated"}
        with self.assertRaises(ValueError):
            page_delivery.escalate_due(_NoTouchConn(), tenant_id=TENANT_A, out=missing_esc)
        missing_failed = {k: v for k, v in page_delivery._counts().items() if k != "failed"}
        with self.assertRaises(ValueError):
            page_delivery.expire_backups(_NoTouchConn(), tenant_id=TENANT_A, out=missing_failed)
        missing_sent = {k: v for k, v in page_delivery._counts().items() if k != "sent"}
        with self.assertRaises(ValueError):
            page_delivery.deliver_due(_NoTouchConn(), tenant_id=TENANT_A, wire=wire, out=missing_sent)

    def test_attempt_never_calls_str_on_send_refused(self):
        for for_one, expect_found in ((True, False), (False, True)):
            with self.subTest(for_one_recipient=for_one):
                clock = _StepClock([10.0, 11.0, 11.0, 11.0])  # 1.0s >= WIRE_BOUND
                judgment = page_delivery.Judgment(clock=clock)
                out = page_delivery._counts()
                attempt_id = uuid.uuid4()

                class _RefusingWire:
                    wire = "fake"

                    def open_send(self, *, endpoint, body, client_ref):
                        raise _HostileStrRefused(
                            "carrier refused", for_one_recipient=for_one
                        )

                def handler(sql, _p):
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                        return ("escalation_task", TASK_ID, None, None, None)
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        return (None, None)
                    if sql.startswith("SELECT o.operator_id FROM spine.operators o") or sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                        return None
                    if "INSERT INTO spine.page_delivery_attempts" in sql:
                        return (attempt_id,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler, autocommit=True)
                settled = []
                with mock.patch.object(
                    page_delivery, "send_frozen", return_value=(False, False)
                ), mock.patch.object(
                    page_delivery,
                    "_settle",
                    side_effect=lambda *a, **kw: (settled.append(kw), PAGE_ID)[1],
                ):
                    page_delivery._attempt(
                        conn,
                        out,
                        tenant_id=TENANT_A,
                        wire=_RefusingWire(),
                        wire_name="fake",
                        page_id=PAGE_ID,
                        slot="primary",
                        try_no=1,
                        revision=1,
                        client_ref=attempt_id,
                        endpoint=EP_PRIMARY,
                        judgment=judgment,
                        attempt_id=attempt_id,
                    )
                self.assertEqual(len(settled), 1)
                self.assertEqual(settled[0]["outcome"], "refused")
                self.assertEqual(out["refused"], 1)
                self.assertEqual(out["sent"], 1)
                self.assertEqual(judgment.found, expect_found)


# ═══════════════════════════════════════════════════════════════════════════
# #3583 [P1] — Lock spine.operators FOR SHARE -> LOCK TABLE operator_roles SHARE
# ═══════════════════════════════════════════════════════════════════════════
class Issue3583SeatEligibilityLockingTest(unittest.TestCase):
    def test_escalate_one_locks_page_then_operators_for_share_then_operator_roles_share(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (None, FIXED_NOW)
            if "SELECT s.payload->>'cascade'" in sql:
                return ("__rows__", [("backup",)])
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if "max(m.revision)" in sql:
                return (2, EP_BACKUP)
            if "FROM spine.send_policy" in sql:
                return ({"minutes": 15}, 1)
            if "INSERT INTO spine.page_deliveries" in sql:
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        cur = _ScriptedCursor(handler)
        moved = page_delivery._escalate_one(cur, TENANT_A, PAGE_ID)
        self.assertEqual(moved, "escalated")
        sqls = [sql for sql, _ in cur.calls]
        page_idx = next(i for i, s in enumerate(sqls) if "FROM spine.pages" in s and "FOR UPDATE" in s)
        op_idx = next(
            (i for i, s in enumerate(sqls)
             if "FROM spine.operators o" in s and "ORDER BY o.operator_id ASC FOR SHARE" in s),
            -1,
        )
        role_idx = next(
            (i for i, s in enumerate(sqls) if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"),
            -1,
        )
        elig_idx = next(i for i, s in enumerate(sqls) if "max(m.revision)" in s)
        ins_idx = next(i for i, s in enumerate(sqls) if "INSERT INTO spine.page_deliveries" in s)
        self.assertGreater(role_idx, op_idx, f"operator_roles SHARE must follow operators FOR SHARE: {sqls}")
        self.assertGreater(page_idx, role_idx, f"_lock_page must follow operator_roles SHARE (global acyclic lock order): {sqls}")
        self.assertGreater(elig_idx, page_idx, f"eligibility SELECT must follow _lock_page: {sqls}")
        self.assertGreater(ins_idx, elig_idx)

    def test_attempt_open_locks_page_then_operators_for_share_then_operator_roles_share(self):
        attempt_id = uuid.uuid4()

        def handler(sql, _p):
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (None, None)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if "INSERT INTO spine.page_delivery_attempts" in sql:
                return None  # post-lock eligibility failed (e.g. concurrent shield promotion)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler, autocommit=True)
        out = page_delivery._counts()

        class _NeverSend:
            def send(self):
                raise AssertionError("wire_open.send() must not run after post-lock refusal")

            def close(self):
                pass

        with mock.patch.object(page_delivery, "send_frozen", return_value=(False, False)):
            page_delivery._attempt_open(
                conn,
                out,
                tenant_id=TENANT_A,
                wire_open=_NeverSend(),
                wire_name="fake",
                page_id=PAGE_ID,
                slot="primary",
                try_no=1,
                revision=1,
                client_ref=attempt_id,
                attempt_id=attempt_id,
                lease_token=uuid.uuid4(),
                judgment=page_delivery.Judgment(),
                opened_for=0.0,
                refusal=None,
            )
        sqls = [sql for sql, _ in conn.calls]
        page_idx = next(i for i, s in enumerate(sqls) if "FROM spine.pages" in s and "FOR UPDATE" in s)
        op_idx = next(
            (i for i, s in enumerate(sqls)
             if "FROM spine.operators o" in s and "ORDER BY o.operator_id ASC FOR SHARE" in s),
            -1,
        )
        role_idx = next(
            (i for i, s in enumerate(sqls) if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"),
            -1,
        )
        ins_idx = next(i for i, s in enumerate(sqls) if "INSERT INTO spine.page_delivery_attempts" in s)
        self.assertGreater(role_idx, op_idx, f"operator_roles SHARE must follow operators FOR SHARE: {sqls}")
        self.assertGreater(page_idx, role_idx, f"_lock_page must follow operator_roles SHARE (global acyclic lock order): {sqls}")
        self.assertGreater(ins_idx, page_idx, f"attempt INSERT must follow _lock_page: {sqls}")
        self.assertEqual(out["sent"], 0)


# ═══════════════════════════════════════════════════════════════════════════
# #3584 [P1] — open_task() kind, active INTRANS guard, BadTypeTz
# ═══════════════════════════════════════════════════════════════════════════
class Issue3584OpenTaskKindIntransAndBadTypeTzTest(unittest.TestCase):
    def test_open_task_rejects_invalid_kind_before_any_sql(self):
        bad_kinds = (
            ("empty", ""),
            ("spaces", "   "),
            ("zwsp", "\u200b"),
            ("zwj", "\u200d"),
            ("bom", "\ufeff"),
            ("braille_blank", "\u2800"),
            ("hangul_filler", "\u3164"),
            ("cgj", "\u034f"),
            ("leading_space", " notice_draft"),
            ("trailing_space", "notice_draft "),
            ("embedded_space", "notice draft"),
            ("nul", "notice\x00draft"),
            ("newline", "notice\ndraft"),
            ("cr", "notice\rdraft"),
            ("tab", "notice\tdraft"),
            ("ansi_esc", "notice\x1b[31mdraft"),
            ("del", "notice\x7fdraft"),
            ("c1_nel", "notice\x85draft"),
            ("line_sep", "notice\u2028draft"),
            ("para_sep", "notice\u2029draft"),
            ("bidi_rlo", "notice\u202edraft"),
            ("bidi_lri", "notice\u2066draft"),
            ("lone_surrogate", "notice\ud800draft"),
            ("over_64", "k" * 65),
            ("str_subclass", _StrSub("notice_draft")),
            ("none", None),
            ("int", 123),
            ("bytes", b"notice_draft"),
            ("hostile_repr", _HostileRepr()),
        )
        for label, bad_kind in bad_kinds:
            with self.subTest(kind=label):
                cur = _ScriptedCursor(
                    lambda sql, _p: (_ for _ in ()).throw(
                        AssertionError(f"Zero SQL may run for bad kind, saw: {sql}")
                    )
                )
                with self.assertRaises(ValueError):
                    escalation.open_task(
                        cur, tenant_id=TENANT_A, card_id=CARD_ID, kind=bad_kind
                    )
                self.assertEqual(cur.calls, [])

    def test_open_task_accepts_all_legitimate_kinds(self):
        legit = (
            "notice_draft",
            "card_waiting_received",
            "card_waiting_understanding",
            "card_waiting_triage_review",
            "card_waiting_routing_exception",
            "card_waiting_triaged",
            "assignment_ack",
            "card_waiting_owner_assigned",
            "handoff_unconfirmed",
            "ride_back_negatives",
            "living_audience_parked",
        )
        for kind in legit:
            with self.subTest(kind=kind):
                cur = _ScriptedCursor(
                    lambda sql, _p: (TASK_ID,) if "INSERT INTO spine.escalation_tasks" in sql else None
                )
                tid = escalation.open_task(cur, tenant_id=TENANT_A, card_id=CARD_ID, kind=kind)
                self.assertEqual(tid, TASK_ID)

    def test_open_task_enforces_active_intrans_and_live_cursor_connection(self):
        forged_intrans = int.__new__(TransactionStatus, 2)
        bad_cursors = (
            ("none_cursor", None),
            ("closed_cursor_true", _ScriptedCursor(lambda *a: None, closed=True)),
            ("closed_cursor_int1", _ScriptedCursor(lambda *a: None, closed=1)),
            ("closed_cursor_raising_bool", _ScriptedCursor(lambda *a: None, closed=_RaisingBool())),
            ("non_callable_execute", SimpleNamespace(closed=False, execute="nope")),
            ("conn_is_none", SimpleNamespace(closed=False, execute=lambda *a: None, connection=None)),
            ("conn_idle_autocommit_true", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
            )),
            ("conn_idle_autocommit_false", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
            )),
            ("conn_inerror", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INERROR)),
            )),
            ("conn_active", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.ACTIVE)),
            )),
            ("conn_unknown", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN)),
            )),
            ("conn_forged_intrans", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=forged_intrans)),
            )),
            ("conn_hostile_repr_status", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=_HostileRepr())),
            )),
            ("conn_closed_true", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=True, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            )),
            ("conn_closed_int1", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=1, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            )),
            ("conn_broken_true", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=True, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            )),
            ("conn_broken_int1", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=1, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            )),
            ("conn_bad_autocommit", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=1, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            )),
            ("conn_info_none", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=None),
            )),
            ("conn_missing_info_with_autocommit", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(closed=False, broken=False, autocommit=True),
            )),
            ("class_spoof_cursor", type("_SpoofCur", (_MockClassSpoof,), {
                "closed": False,
                "execute": lambda self, *a: (_ for _ in ()).throw(AssertionError("must not execute")),
                "connection": SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
            })()),
            ("mock_cursor_closed_true", mock.MagicMock(closed=True)),
            ("mock_cursor_wrapping_real_idle_conn", mock.MagicMock(
                closed=False,
                connection=SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
            )),
            ("cur_closed_attr_error_prop", type("_CurClosedAE", (), {
                "closed": property(lambda self: (_ for _ in ()).throw(AttributeError("closed boom"))),
                "execute": lambda self, *a: (_ for _ in ()).throw(AssertionError("must not execute")),
            })()),
            ("cur_connection_attr_error_prop", type("_CurConnAE", (), {
                "closed": False,
                "execute": lambda self, *a: (_ for _ in ()).throw(AssertionError("must not execute")),
                "connection": property(lambda self: (_ for _ in ()).throw(AttributeError("conn boom"))),
            })()),
            ("conn_closed_attr_error_prop", _ScriptedCursor(
                lambda *a: None,
                conn=type("_ConnClosedAE", (), {
                    "closed": property(lambda self: (_ for _ in ()).throw(AttributeError("closed boom"))),
                    "broken": False,
                    "autocommit": False,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                })(),
            )),
            ("conn_info_and_autocommit_attr_error_props", _ScriptedCursor(
                lambda *a: None,
                conn=type("_ConnBothAE", (), {
                    "closed": False,
                    "broken": False,
                    "autocommit": property(lambda self: (_ for _ in ()).throw(AttributeError("ac boom"))),
                    "info": property(lambda self: (_ for _ in ()).throw(AttributeError("info boom"))),
                })(),
            )),
        )
        for label, bad_cur in bad_cursors:
            with self.subTest(cursor=label):
                with self.assertRaises(RuntimeError):
                    escalation.open_task(
                        bad_cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft"
                    )

        # Positive controls: live INTRANS connection & genuine MagicMock cursor
        live_intrans_conn = SimpleNamespace(
            closed=False,
            broken=False,
            autocommit=False,
            info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
        )
        cur_ok = _ScriptedCursor(
            lambda sql, _p: (TASK_ID,) if "INSERT INTO spine.escalation_tasks" in sql else None,
            conn=live_intrans_conn,
        )
        self.assertEqual(
            escalation.open_task(cur_ok, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft"),
            TASK_ID,
        )
        m_cur = mock.MagicMock()
        m_cur.fetchone.return_value = (TASK_ID,)
        self.assertEqual(
            escalation.open_task(m_cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft"),
            TASK_ID,
        )

    def test_normalize_opened_at_converts_bad_type_tz_type_error_to_value_error_and_defeats_fliptz(self):
        for label, bad_val in (
            ("str_offset", "not-a-timedelta"),
            ("int_offset", 3600),
            ("object_offset", object()),
        ):
            with self.subTest(bad_utcoffset=label):
                bad_dt = datetime(2026, 12, 19, 12, 0, tzinfo=_BadTypeTz(bad_val))
                cur = _ScriptedCursor(
                    lambda sql, _p: (_ for _ in ()).throw(AssertionError(f"Zero SQL may run: {sql}"))
                )
                with self.assertRaises(ValueError):
                    escalation.open_task(
                        cur,
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        kind="notice_draft",
                        opened_at=bad_dt,
                    )
                self.assertEqual(cur.calls, [])

        flip = _FlipTz(timedelta(hours=-3))
        dt_flip = datetime(2026, 12, 19, 9, 0, tzinfo=flip)
        norm = escalation._normalize_opened_at(dt_flip)
        self.assertEqual(flip.calls, 1)
        self.assertIs(type(norm), datetime)
        self.assertIs(norm.tzinfo, timezone.utc)
        self.assertEqual(norm, datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc))


# ═══════════════════════════════════════════════════════════════════════════
# #3585 [P1] — _read_snapshot() hardening in escalation.py & page_delivery.py
# ═══════════════════════════════════════════════════════════════════════════
class Issue3585ReadSnapshotHardeningTest(unittest.TestCase):
    def test_both_read_snapshots_fail_closed_single_read_and_defeat_spoofs(self):
        forged_idle = int.__new__(TransactionStatus, 0)
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            bad_conns = (
                ("none_conn", None),
                ("closed_true", SimpleNamespace(closed=True, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("closed_int1", SimpleNamespace(closed=1, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("closed_str", SimpleNamespace(closed="no", broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("closed_int_sub0", SimpleNamespace(closed=_IntSub(0), broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("closed_raising_bool", SimpleNamespace(closed=_RaisingBool(), broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("broken_true", SimpleNamespace(closed=False, broken=True, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("broken_int1", SimpleNamespace(closed=False, broken=1, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("broken_raising_bool", SimpleNamespace(closed=False, broken=_RaisingBool(), autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("info_is_none", SimpleNamespace(closed=False, broken=False, autocommit=False, info=None)),
                ("missing_info_with_autocommit", SimpleNamespace(closed=False, broken=False, autocommit=True)),
                ("missing_tx_status", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace())),
                ("raw_int_tx_status", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=0))),
                ("hostile_repr_tx_status", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=_HostileRepr()))),
                ("forged_idle", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=forged_idle))),
                ("inerror", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
                ("active", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.ACTIVE))),
                ("unknown", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
                ("autocommit_int1", SimpleNamespace(closed=False, broken=False, autocommit=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("autocommit_int0", SimpleNamespace(closed=False, broken=False, autocommit=0, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("autocommit_str", SimpleNamespace(closed=False, broken=False, autocommit="yes", info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("missing_autocommit_on_idle", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("class_spoof_conn", type("_SpoofConn", (_MockClassSpoof,), {
                    "closed": False,
                    "broken": False,
                    "autocommit": False,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.INERROR),
                })()),
                ("mock_closed_true", mock.MagicMock(closed=True)),
                ("mock_broken_true", mock.MagicMock(closed=False, broken=True)),
                ("mock_info_none", mock.MagicMock(closed=False, broken=False, info=None)),
                ("closed_attr_error_prop", type("_ClosedAE", (), {
                    "closed": property(lambda self: (_ for _ in ()).throw(AttributeError("closed boom"))),
                    "broken": False,
                    "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                })()),
                ("broken_attr_error_prop", type("_BrokenAE", (), {
                    "closed": False,
                    "broken": property(lambda self: (_ for _ in ()).throw(AttributeError("broken boom"))),
                    "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                })()),
                ("info_and_autocommit_attr_error_props", type("_BothAE", (), {
                    "closed": False,
                    "broken": False,
                    "autocommit": property(lambda self: (_ for _ in ()).throw(AttributeError("ac boom"))),
                    "info": property(lambda self: (_ for _ in ()).throw(AttributeError("info boom"))),
                })()),
                ("tx_status_attr_error_prop", SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=True,
                    info=type("_InfoAE", (), {
                        "transaction_status": property(lambda self: (_ for _ in ()).throw(AttributeError("tx boom"))),
                    })(),
                )),
            )
            for label, bad_conn in bad_conns:
                with self.subTest(module=mod_name, case=label):
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(bad_conn):
                            pass

            # Single-read check on closed/broken (no hasattr+getattr double-read TOCTOU)
            reads = {"closed": 0, "broken": 0}

            class _CountingFlagConn(_ScriptedConn):
                @property
                def closed(self):
                    reads["closed"] += 1
                    return False

                @closed.setter
                def closed(self, _v):
                    pass

                @property
                def broken(self):
                    reads["broken"] += 1
                    return False

                @broken.setter
                def broken(self, _v):
                    pass

            c_cnt = _CountingFlagConn(lambda *a: None, autocommit=True, tx_status=TransactionStatus.IDLE)
            with mod._read_snapshot(c_cnt):
                pass
            self.assertEqual(reads, {"closed": 1, "broken": 1}, f"{mod_name} must read closed/broken once")

    def test_autocommit_true_idle_wraps_in_repeatable_read_transaction(self):
        # 1. escalation.read_stale_tasks on autocommit=True, IDLE
        def stale_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            return ("__rows__", [])

        conn_esc = _ScriptedConn(stale_handler, autocommit=True, tx_status=TransactionStatus.IDLE)
        self.assertEqual(escalation.read_stale_tasks(conn_esc, tenant_id=TENANT_A), [])
        self.assertEqual(conn_esc.transactions, 1)
        self.assertEqual(conn_esc.committed_txs, 1)
        self.assertEqual(
            conn_esc.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )
        self.assertIs(conn_esc.info.transaction_status, TransactionStatus.IDLE)

        # 2. page_delivery.escalate_due on autocommit=True, IDLE
        def esc_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            return ("__rows__", [])

        conn_pd = _ScriptedConn(esc_handler, autocommit=True, tx_status=TransactionStatus.IDLE)
        page_delivery.escalate_due(conn_pd, tenant_id=TENANT_A)
        self.assertEqual(conn_pd.transactions, 2)
        self.assertEqual(conn_pd.committed_txs, 2)
        self.assertEqual(
            conn_pd.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )
        self.assertIs(conn_pd.info.transaction_status, TransactionStatus.IDLE)

        # 3. page_delivery.expire_backups on autocommit=True, IDLE
        conn_exp = _ScriptedConn(esc_handler, autocommit=True, tx_status=TransactionStatus.IDLE)
        page_delivery.expire_backups(conn_exp, tenant_id=TENANT_A)
        self.assertEqual(conn_exp.transactions, 1)
        self.assertEqual(
            conn_exp.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )

    def test_intrans_verifies_repeatable_read_or_serializable(self):
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            for good_iso in ("repeatable read", "serializable"):
                with self.subTest(module=mod_name, good_iso=good_iso):
                    conn = _ScriptedConn(
                        lambda sql, _p, iso=good_iso: (iso,) if sql == "SHOW transaction_isolation" else None,
                        autocommit=False,
                        tx_status=TransactionStatus.INTRANS,
                    )
                    with mod._read_snapshot(conn):
                        pass
                    self.assertEqual(conn.transactions, 0)
                    self.assertTrue(any(s == "SHOW transaction_isolation" for s, _ in conn.calls))

            for bad_label, bad_iso in (
                ("read_committed", "read committed"),
                ("read_uncommitted", "read uncommitted"),
                ("str_sub", _StrSub("repeatable read")),
                ("int", 123),
                ("hostile_repr", _HostileRepr()),
            ):
                with self.subTest(module=mod_name, bad_iso=bad_label):
                    conn = _ScriptedConn(
                        lambda sql, _p, iso=bad_iso: (iso,) if sql == "SHOW transaction_isolation" else None,
                        autocommit=False,
                        tx_status=TransactionStatus.INTRANS,
                    )
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(conn):
                            pass

        # escalation.read_stale_tasks refuses INTRANS READ COMMITTED
        conn_rc = _ScriptedConn(
            lambda sql, _p: ("read committed",) if sql == "SHOW transaction_isolation" else (TENANT_A,),
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
        )
        with self.assertRaises(RuntimeError):
            escalation.read_stale_tasks(conn_rc, tenant_id=TENANT_A)


# ═══════════════════════════════════════════════════════════════════════════
# #3586 [P1] — record_manual_fallback() seat-ref & PII screen on reached_ref
# ═══════════════════════════════════════════════════════════════════════════
class Issue3586RecordManualFallbackPiiScreenTest(unittest.TestCase):
    def test_rejects_pii_and_bad_seat_refs_after_tenancy_without_echoing_value(self):
        local_phone = "-".join(("555", "0142"))
        local_compact = "".join(("555", "0142"))
        bad_refs = (
            ("fictional_email", "alice@example.edu"),
            ("at_sign", "a@b"),
            ("fictional_e164", "+12015550165"),
            ("fictional_local_phone", local_phone),
            ("fictional_local_compact", local_compact),
            ("tel_uri", "tel:" + local_phone),
            ("tel_uri_upper", "TEL:desk"),
            ("mailto_uri", "mailto:ops@example.edu"),
            ("sms_uri", "sms:" + local_phone),
            ("callto_uri", "callto:desk"),
            ("five_digits", "desk-12345"),
            ("five_zeros", "00000"),
            ("leading_space", " desk-1"),
            ("trailing_space", "desk-1 "),
            ("embedded_space", "desk 1"),
            ("embedded_zwsp", "desk\u200b1"),
            ("non_ascii", "d\u00e9sk-1"),
            ("over_64", "a" * 65),
            ("str_subclass", _StrSub("desk-2026")),
        )
        for label, bad_ref in bad_refs:
            with self.subTest(reached_ref=label):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(f"Must fail before page lock / write, saw: {sql}")

                conn = _ScriptedConn(handler, autocommit=True)
                with self.assertRaises(ValueError) as ctx:
                    page_delivery.record_manual_fallback(
                        conn,
                        tenant_id=TENANT_A,
                        page_id=PAGE_ID,
                        actor_ref="dean-rivera",
                        outcome="reached",
                        reached_ref=bad_ref,
                    )
                self.assertNotIsInstance(ctx.exception, page_delivery.ManualFallbackRefused)
                msg = str(ctx.exception)
                self.assertIn("reached_ref", msg)
                if len(bad_ref) >= 5:
                    self.assertNotIn(str(bad_ref), msg)
                self.assertEqual([s for s, _ in conn.calls], ["SELECT spine.current_tenant()"])

    def test_tenancy_still_runs_before_reached_ref_pii_screen(self):
        conn = _ScriptedConn(
            lambda sql, _p: (TENANT_B,) if sql == "SELECT spine.current_tenant()" else None,
            autocommit=True,
        )
        with self.assertRaises(ValueError) as ctx:
            page_delivery.record_manual_fallback(
                conn,
                tenant_id=TENANT_A,
                page_id=PAGE_ID,
                actor_ref="dean-rivera",
                outcome="reached",
                reached_ref="alice@example.edu",
            )
        msg = str(ctx.exception).lower()
        self.assertTrue("tenant" in msg or "campus" in msg or "session" in msg, msg)
        self.assertNotIn("reached_ref", msg)

    def test_accepts_valid_seat_refs_with_up_to_four_digits(self):
        for good_ref in ("desk-2026", "desk-1234", "oncall-backup", "a" * 64):
            with self.subTest(reached_ref=good_ref):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                        return ("escalation_task", TASK_ID, uuid.UUID(CARD_ID), None, None)
                    if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [])
                    if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                        return None
                    if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [])
                    if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [])
                    if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.pages p"):
                        return (False,)
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        return (None, FIXED_NOW)
                    if "FROM spine.page_deliveries d" in sql:
                        return ("manual_required", True, uuid.UUID(CARD_ID), False, "escalation_task", None)
                    if "INSERT INTO spine.page_manual_fallbacks" in sql:
                        return (uuid.UUID(ACTION_ID), uuid.UUID(PAGE_ID))
                    if "INSERT INTO spine.event_staging" in sql:
                        return None
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler, autocommit=True)
                page_delivery.record_manual_fallback(
                    conn,
                    tenant_id=TENANT_A,
                    page_id=PAGE_ID,
                    actor_ref="dean-rivera",
                    outcome="reached",
                    reached_ref=good_ref,
                )
                self.assertTrue(
                    any("INSERT INTO spine.page_manual_fallbacks" in s for s, _ in conn.calls)
                )


# ═══════════════════════════════════════════════════════════════════════════
# #3587 [P2] — sweep_appeal_clocks() no phantom cardless=1 on COMMIT failure
# ═══════════════════════════════════════════════════════════════════════════
class Issue3587SweepAppealClocksCardlessCommitTest(unittest.TestCase):
    def test_commit_failure_on_cardless_appeal_does_not_report_phantom_cardless(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return ("__rows__", [(APPEAL_ID, None)])
            if "FOR SHARE OF a" in sql:
                return ("dean-rivera",)
            if "SELECT a.routed_to FROM spine.appeals a" in sql:
                return ("dean-rivera",)
            if "INSERT INTO spine.appeal_clocks" in sql:
                return (1,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        # Tx 1 = pre-loop _read_snapshot (commits cleanly);
        # Tx 2 = per-appeal tx for cardless appeal (COMMIT fails with transient DB error).
        conn = _ScriptedConn(
            handler,
            autocommit=False,
            tx_status=TransactionStatus.IDLE,
            commit_exc_queue=[None, psycopg.errors.SerializationFailure("commit failed")],
        )
        with self.assertRaises(escalation.AppealClockPartial) as ctx:
            escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
        report = ctx.exception.report
        self.assertEqual(report["escalated"], 0)
        self.assertNotIn("cardless", report, f"Phantom cardless reported on failed COMMIT: {report}")
        self.assertEqual(report["failed"], {"SerializationFailure": 1})
        self.assertEqual(report["failed_appeals"], [APPEAL_ID])

    def test_cardless_counted_strictly_after_commit_across_mixed_outcomes(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return ("__rows__", [(APPEAL_ID, None), (APPEAL_ID_2, None)])
            if "FOR SHARE OF a" in sql:
                return ("dean-rivera",)
            if "SELECT a.routed_to FROM spine.appeals a" in sql:
                return ("dean-rivera",)
            if "INSERT INTO spine.appeal_clocks" in sql:
                return (1,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        # Pre-loop tx succeeds, appeal 1 COMMIT fails, appeal 2 COMMIT succeeds -> escalated=1, cardless=1
        conn = _ScriptedConn(
            handler,
            autocommit=False,
            tx_status=TransactionStatus.IDLE,
            commit_exc_queue=[None, psycopg.errors.SerializationFailure("commit failed"), None],
        )
        with self.assertRaises(escalation.AppealClockPartial) as ctx:
            escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
        report = ctx.exception.report
        self.assertEqual(report["escalated"], 1)
        self.assertEqual(report["cardless"], 1)
        self.assertEqual(report["failed_appeals"], [APPEAL_ID])


# ═══════════════════════════════════════════════════════════════════════════
# R2 Attacker & Mutant-Kill Regression Suite ([P1-1]..[P1-4], [P2-1], [P2-2])
# ═══════════════════════════════════════════════════════════════════════════
class _StealthDesc:
    """Non-`property` custom descriptor whose `__get__(None, cls)` AND
    `__get__(inst, cls)` both raise `AttributeError`."""

    def __get__(self, inst, owner=None):
        raise AttributeError("stealth descriptor boom")


class _CustomGetAttributeConn:
    """Custom `__getattribute__` raising `AttributeError` on probed attrs."""

    def __getattribute__(self, name):
        if name in ("closed", "broken", "autocommit", "info", "cursor", "transaction", "execute", "connection"):
            raise AttributeError(f"getattribute boom: {name}")
        return object.__getattribute__(self, name)


class _CustomGetAttrConn:
    """Custom `__getattr__` raising `AttributeError` on probed attrs."""

    def __getattr__(self, name):
        raise AttributeError(f"getattr boom: {name}")


class _UnsetSlotsConn:
    __slots__ = ("closed", "broken", "autocommit", "info", "cursor", "transaction")


class _UnsetSlotsCur:
    __slots__ = ("closed", "execute", "connection")


class _RaisingTz(tzinfo):
    def __init__(self, exc: Exception):
        self._exc = exc

    def utcoffset(self, dt):
        raise self._exc

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "BOOM"


class _TimedeltaSub(timedelta):
    pass


class _SubDeltaTz(tzinfo):
    def utcoffset(self, dt):
        return _TimedeltaSub(0)

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "SUB"


class Round2AttackerAndMutantKillRegressionTest(unittest.TestCase):
    def test_p1_1_stealth_descriptor_getattribute_getattr_and_unset_slots_fail_closed(self):
        # 1. StealthDesc on every probed conn/info attr in both _read_snapshot()
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            stealth_cases = (
                ("stealth_closed", type("_SC", (), {
                    "closed": _StealthDesc(), "broken": False, "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                })()),
                ("stealth_broken", type("_SB", (), {
                    "closed": False, "broken": _StealthDesc(), "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                })()),
                ("stealth_autocommit", type("_SA", (), {
                    "closed": False, "broken": False, "autocommit": _StealthDesc(),
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                })()),
                ("stealth_info", type("_SI", (), {
                    "closed": False, "broken": False, "autocommit": True,
                    "info": _StealthDesc(),
                })()),
                ("stealth_both_info_ac", type("_SBoth", (), {
                    "closed": False, "broken": False,
                    "autocommit": _StealthDesc(), "info": _StealthDesc(),
                })()),
                ("stealth_tx_status", SimpleNamespace(
                    closed=False, broken=False, autocommit=True,
                    info=type("_STx", (), {"transaction_status": _StealthDesc()})(),
                )),
                ("stealth_transaction", type("_STxn", (), {
                    "closed": False, "broken": False, "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                    "transaction": _StealthDesc(), "cursor": lambda self: None,
                })()),
                ("stealth_cursor_idle", type("_SCurI", (), {
                    "closed": False, "broken": False, "autocommit": True,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                    "transaction": lambda self: None, "cursor": _StealthDesc(),
                })()),
                ("stealth_cursor_intrans", type("_SCurT", (), {
                    "closed": False, "broken": False, "autocommit": False,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                    "cursor": _StealthDesc(),
                })()),
                ("custom_getattribute", _CustomGetAttributeConn()),
                ("custom_getattr", _CustomGetAttrConn()),
                ("unset_slots_conn", _UnsetSlotsConn()),
                ("runtime_error_closed", type("_REClosed", (), {
                    "closed": property(lambda self: (_ for _ in ()).throw(RuntimeError("boom"))),
                })()),
                ("runtime_error_broken", type("_REBroken", (), {
                    "closed": False,
                    "broken": property(lambda self: (_ for _ in ()).throw(RuntimeError("boom"))),
                })()),
                ("runtime_error_ac", type("_REAc", (), {
                    "closed": False, "broken": False,
                    "autocommit": property(lambda self: (_ for _ in ()).throw(RuntimeError("boom"))),
                })()),
                ("runtime_error_info", type("_REInfo", (), {
                    "closed": False, "broken": False, "autocommit": True,
                    "info": property(lambda self: (_ for _ in ()).throw(RuntimeError("boom"))),
                })()),
                ("runtime_error_tx_status", SimpleNamespace(
                    closed=False, broken=False, autocommit=True,
                    info=type("_RETx", (), {
                        "transaction_status": property(lambda self: (_ for _ in ()).throw(RuntimeError("boom"))),
                    })(),
                )),
            )
            for label, bad_conn in stealth_cases:
                with self.subTest(module=mod_name, case=label):
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(bad_conn):
                            pass

        # 2. StealthDesc / __getattribute__ / __getattr__ / unset __slots__ in open_task()
        bad_open_cursors = (
            ("stealth_cur_closed", type("_SCC", (), {
                "closed": _StealthDesc(), "execute": lambda self, *a: None,
            })()),
            ("stealth_cur_execute", type("_SCE", (), {
                "closed": False, "execute": _StealthDesc(),
            })()),
            ("stealth_cur_conn", type("_SCConn", (), {
                "closed": False, "execute": lambda self, *a: None,
                "connection": _StealthDesc(),
            })()),
            ("custom_getattribute_cur", _CustomGetAttributeConn()),
            ("custom_getattr_cur", _CustomGetAttrConn()),
            ("unset_slots_cur", _UnsetSlotsCur()),
            ("unset_slots_conn_on_cur", _ScriptedCursor(lambda *a: None, conn=_UnsetSlotsConn())),
            ("stealth_conn_broken_on_cur", _ScriptedCursor(
                lambda *a: None,
                conn=type("_SCB", (), {
                    "closed": False, "broken": _StealthDesc(), "autocommit": False,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                })(),
            )),
            ("stealth_conn_info_on_cur", _ScriptedCursor(
                lambda *a: None,
                conn=type("_SCI", (), {
                    "closed": False, "broken": False, "autocommit": False,
                    "info": _StealthDesc(),
                })(),
            )),
            ("stealth_tx_status_on_cur", _ScriptedCursor(
                lambda *a: None,
                conn=SimpleNamespace(
                    closed=False, broken=False, autocommit=False,
                    info=type("_STX", (), {"transaction_status": _StealthDesc()})(),
                ),
            )),
        )
        for label, bad_cur in bad_open_cursors:
            with self.subTest(open_task_case=label):
                with self.assertRaises(RuntimeError):
                    escalation.open_task(
                        bad_cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft"
                    )

        # 3. page_delivery._connection() rejects StealthDesc broken and broken=1, accepts missing broken
        stealth_broken_conn = type("_PDConnSB", (), {
            "closed": False, "broken": _StealthDesc(), "autocommit": True,
            "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        })()
        with self.assertRaises(RuntimeError):
            page_delivery._connection(stealth_broken_conn)
        with self.assertRaises(RuntimeError):
            page_delivery._connection(SimpleNamespace(
                closed=False, broken=1, autocommit=True,
                info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
            ))
        # Missing broken attribute on minimal idle autocommit stub still accepted
        page_delivery._connection(SimpleNamespace(
            closed=False, autocommit=True,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        ))

    def test_p1_2_normalize_opened_at_catches_all_tz_exceptions_and_pg_bounds(self):
        for exc in (RuntimeError("tz boom"), ZeroDivisionError("div0"), KeyError("k"), ValueError("v"), OverflowError("o")):
            with self.subTest(exc=type(exc).__name__):
                bad_dt = datetime(2026, 12, 19, 12, 0, tzinfo=_RaisingTz(exc))
                cur = _ScriptedCursor(
                    lambda sql, _p: (_ for _ in ()).throw(AssertionError(f"Zero SQL may run: {sql}"))
                )
                with self.assertRaises(ValueError):
                    escalation.open_task(
                        cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft", opened_at=bad_dt
                    )
                self.assertEqual(cur.calls, [])

        # Exact PG offset bounds: +/-15:59 accepted, +/-16:00 rejected, timedelta subclass rejected
        for hrs, mins in ((15, 59), (-15, -59)):
            dt_ok = datetime(2026, 12, 19, 12, 0, tzinfo=timezone(timedelta(hours=hrs, minutes=mins)))
            norm = escalation._normalize_opened_at(dt_ok)
            self.assertIs(norm.tzinfo, timezone.utc)
        for bad_dt in (
            datetime(2026, 12, 19, 12, 0, tzinfo=timezone(timedelta(hours=16))),
            datetime(2026, 12, 19, 12, 0, tzinfo=timezone(timedelta(hours=-16))),
            datetime(2026, 12, 19, 12, 0, tzinfo=_SubDeltaTz()),
            datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-5))),
            datetime(1, 1, 1, 1, 0, tzinfo=timezone(timedelta(hours=5))),
        ):
            with self.subTest(bad_dt=repr(bad_dt)):
                with self.assertRaises(ValueError):
                    escalation._normalize_opened_at(bad_dt)

    def test_p1_3_intrans_mock_row_and_non_sequence_row_rejected_on_non_mock_conn(self):
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            for label, bad_row in (
                ("none_row", None),
                ("empty_tuple", ()),
                ("mock_row", mock.MagicMock()),
                ("tuple_of_mock_iso", (mock.MagicMock(),)),
                ("non_seq_int", 123),
                ("non_seq_dict", {"iso": "repeatable read"}),
                ("non_seq_str", "repeatable read"),
            ):
                with self.subTest(module=mod_name, row=label):
                    conn = _ScriptedConn(
                        lambda sql, _p, r=bad_row: r if sql == "SHOW transaction_isolation" else None,
                        autocommit=False,
                        tx_status=TransactionStatus.INTRANS,
                    )
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(conn):
                            pass

            # Genuine MagicMock conn with INTRANS + mock row succeeds
            m_conn = mock.MagicMock()
            m_conn.info.transaction_status = TransactionStatus.INTRANS
            with mod._read_snapshot(m_conn):
                pass

            # Non-callable cursor in INTRANS fails closed
            bad_cur_conn = SimpleNamespace(
                closed=False, broken=False, autocommit=False,
                info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                cursor="not-callable",
            )
            with self.assertRaises(RuntimeError):
                with mod._read_snapshot(bad_cur_conn):
                    pass

            # require_repeatable_intrans=False skips SHOW transaction_isolation
            called = []
            rc_conn = _ScriptedConn(
                lambda sql, _p: (called.append(sql), None)[1],
                autocommit=False,
                tx_status=TransactionStatus.INTRANS,
            )
            with mod._read_snapshot(rc_conn, require_repeatable_intrans=False):
                pass
            self.assertEqual(called, [])

    def test_p1_4_mock_cursor_with_explicit_bad_connection_state_fails_closed(self):
        cases = (
            ("conn_closed_true", lambda m: setattr(m.connection, "closed", True)),
            ("conn_broken_true", lambda m: setattr(m.connection, "broken", True)),
            ("conn_autocommit_int1", lambda m: setattr(m.connection, "autocommit", 1)),
            ("conn_info_none", lambda m: setattr(m.connection, "info", None)),
            ("conn_idle", lambda m: setattr(m.connection.info, "transaction_status", TransactionStatus.IDLE)),
            ("conn_inerror", lambda m: setattr(m.connection.info, "transaction_status", TransactionStatus.INERROR)),
        )
        for label, configure in cases:
            with self.subTest(case=label):
                m_cur = mock.MagicMock()
                configure(m_cur)
                with self.assertRaises(RuntimeError):
                    escalation.open_task(
                        m_cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft"
                    )
                m_cur.execute.assert_not_called()

    def test_p2_1_judgment_slots_prevent_method_shadowing_and_validate_mutated_fields(self):
        j = page_delivery.Judgment()
        for attr in ("judge", "now", "closed", "extra"):
            with self.subTest(shadow=attr):
                with self.assertRaises(AttributeError):
                    setattr(j, attr, 123)

        # Mutated slot values fail _validate_judgment() before DB writes
        for label, mut in (
            ("bad_clock", lambda x: setattr(x, "_clock", "not-callable")),
            ("bad_stop", lambda x: setattr(x, "_stop", 123)),
            ("bad_found", lambda x: setattr(x, "found", 1)),
        ):
            with self.subTest(mutated=label):
                jm = page_delivery.Judgment()
                mut(jm)
                with self.assertRaises(TypeError):
                    page_delivery.deliver_due(
                        _NoTouchConn(), tenant_id=TENANT_A, wire=SimpleNamespace(wire="fake"), judgment=jm
                    )

        # Exact WIRE_BOUND & answered-identity boundaries
        j_fast = page_delivery.Judgment()
        j_fast.judge(0.0, answered=False)
        j_fast.judge(0.24, answered=False)
        self.assertFalse(j_fast.found)

        j_bound = page_delivery.Judgment()
        j_bound.judge(page_delivery.WIRE_BOUND, answered=False)
        self.assertTrue(j_bound.found)

        j_neg = page_delivery.Judgment()
        j_neg.judge(-0.001, answered=False)
        self.assertTrue(j_neg.found)

        j_truthy_ans = page_delivery.Judgment()
        j_truthy_ans.judge(1.0, answered=1)  # truthy non-bool must NOT suppress finding
        self.assertTrue(j_truthy_ans.found)

    def test_p2_2_mutant_killing_boundaries_flags_mocks_stubs_and_out_validation(self):
        # 1. Non-mock objects carrying MagicMock values for closed/broken/autocommit/info/tx_status must fail closed
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            non_mock_bad = (
                ("closed_mock", SimpleNamespace(closed=mock.MagicMock(), broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("broken_mock", SimpleNamespace(closed=False, broken=mock.MagicMock(), autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("autocommit_mock", SimpleNamespace(closed=False, broken=False, autocommit=mock.MagicMock(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
                ("info_mock", SimpleNamespace(closed=False, broken=False, autocommit=True, info=mock.MagicMock())),
                ("tx_status_mock", SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=mock.MagicMock()))),
                ("idle_bad_tx_fn", SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE), transaction="bad", cursor=lambda: None)),
                ("idle_bad_cur_fn", SimpleNamespace(closed=False, broken=False, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE), transaction=lambda: None, cursor="bad")),
                ("missing_info_ac_false", SimpleNamespace(closed=False, broken=False, autocommit=False)),
            )
            for label, bad_conn in non_mock_bad:
                with self.subTest(module=mod_name, case=label):
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(bad_conn):
                            pass

            # Positive controls: exact int 0 for closed/broken, lightweight stub without info/autocommit, MagicMock(spec)
            conn_zero = _ScriptedConn(lambda *a: None, closed=0, broken=0, autocommit=True, tx_status=TransactionStatus.IDLE)
            with mod._read_snapshot(conn_zero):
                pass
            with mod._read_snapshot(SimpleNamespace()):
                pass
            with mod._read_snapshot(mock.MagicMock(spec=["cursor"])):
                pass

        # 2. open_task: exact int 0 closed/broken, lightweight conn without info/autocommit, non-mock MagicMock attrs rejected
        cur_zero = _ScriptedCursor(
            lambda sql, _p: (TASK_ID,) if "INSERT INTO spine.escalation_tasks" in sql else None,
            conn=SimpleNamespace(closed=0, broken=0, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)),
            closed=0,
        )
        self.assertEqual(
            escalation.open_task(cur_zero, tenant_id=TENANT_A, card_id=CARD_ID, kind="!"),
            TASK_ID,
        )
        cur_max_kind = _ScriptedCursor(
            lambda sql, _p: (TASK_ID,) if "INSERT INTO spine.escalation_tasks" in sql else None,
            conn=SimpleNamespace(),  # lightweight stub (no info, no autocommit)
        )
        self.assertEqual(
            escalation.open_task(cur_max_kind, tenant_id=TENANT_A, card_id=CARD_ID, kind="~" * 64),
            TASK_ID,
        )
        for bad_kind in (" ", "\x7f", "caf\u00e9"):
            with self.subTest(boundary_kind=repr(bad_kind)):
                with self.assertRaises(ValueError):
                    escalation.open_task(cur_max_kind, tenant_id=TENANT_A, card_id=CARD_ID, kind=bad_kind)

        for label, bad_conn in (
            ("non_mock_cur_closed_mock", SimpleNamespace(closed=mock.MagicMock(), execute=lambda *a: None)),
            ("non_mock_conn_ac_mock", _ScriptedCursor(lambda *a: None, conn=SimpleNamespace(closed=False, broken=False, autocommit=mock.MagicMock(), info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)))),
            ("non_mock_conn_info_mock", _ScriptedCursor(lambda *a: None, conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=mock.MagicMock()))),
            ("non_mock_conn_tx_mock", _ScriptedCursor(lambda *a: None, conn=SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=mock.MagicMock())))),
        ):
            with self.subTest(open_task_non_mock=label):
                with self.assertRaises(RuntimeError):
                    escalation.open_task(bad_conn, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft")

        # 3. _validate_out() positive & negative boundary checks
        wire = SimpleNamespace(wire="fake")
        # deliver_due accepts out without 'failed' and with valid exact int 'held'/'not_attempted'
        out_no_failed = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0, "manual": 0, "held": 0, "not_attempted": 0}
        res_out = page_delivery._validate_out(out_no_failed, int_keys=page_delivery._DELIVER_OUT_KEYS, require_failed=False)
        self.assertIs(res_out, out_no_failed)
        for bad_failed in (
            {_StrSub("Err"): 1},
            {"Err": _IntSub(1)},
            _DictSub(),
        ):
            with self.subTest(bad_failed=type(bad_failed).__name__):
                with self.assertRaises(TypeError):
                    page_delivery.deliver_due(
                        _NoTouchConn(), tenant_id=TENANT_A, wire=wire, out={**page_delivery._counts(), "failed": bad_failed}
                    )

        # 4. _validate_reached_ref() exact boundaries (len 1, len 64, 4 digits, 5 digits)
        for good_ref in ("!", "~", "0000", "a" * 64):
            self.assertEqual(page_delivery._validate_reached_ref(good_ref), good_ref)
        for bad_ref in ("", "a" * 65, "00000"):
            with self.assertRaises(ValueError):
                page_delivery._validate_reached_ref(bad_ref)

        # 5. sweep_appeal_clocks() card-bearing appeal COMMIT does not add 'cardless'
        def card_appeal_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return ("__rows__", [(APPEAL_ID, CARD_ID)])
            if "FOR SHARE OF a" in sql:
                return ("dean-rivera",)
            if "SELECT a.routed_to FROM spine.appeals a" in sql:
                return ("dean-rivera",)
            if "INSERT INTO spine.appeal_clocks" in sql:
                return (1,)
            if "INSERT INTO spine.event_staging" in sql:
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_card = _ScriptedConn(card_appeal_handler, autocommit=False, tx_status=TransactionStatus.IDLE)
        out_card = escalation.sweep_appeal_clocks(conn_card, tenant_id=TENANT_A)
        self.assertEqual(out_card, {"escalated": 1})

    def test_p2_delta_surviving_mutant_kills(self):
        # esc_M32/M33 & pd_M28/M29: _ScriptedConn with MagicMock closed/broken
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            for label, kwargs in (
                ("closed_mock", {"closed": mock.MagicMock(), "broken": False}),
                ("broken_mock", {"closed": False, "broken": mock.MagicMock()}),
                ("closed_int_sub0", {"closed": _IntSub(0), "broken": False}),
                ("broken_int_sub0", {"closed": False, "broken": _IntSub(0)}),
            ):
                with self.subTest(module=mod_name, scripted=label):
                    conn = _ScriptedConn(
                        lambda *a: None,
                        autocommit=True,
                        tx_status=TransactionStatus.IDLE,
                        **kwargs,
                    )
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(conn):
                            pass

            # esc_M19 & pd_M24: _MockClassSpoof conn + _MockClassSpoof info + _MockClassSpoof tx_status
            spoof_info = type("_SpoofInfo", (_MockClassSpoof,), {
                "transaction_status": _MockClassSpoof(),
            })()
            spoof_conn = type("_SpoofConnFull", (_MockClassSpoof,), {
                "closed": False,
                "broken": False,
                "autocommit": False,
                "info": spoof_info,
            })()
            with self.subTest(module=mod_name, case="spoof_conn_info_tx"):
                with self.assertRaises(RuntimeError):
                    with mod._read_snapshot(spoof_conn):
                        pass

            # esc_M24: INTRANS with invalid autocommit="yes" even when SHOW transaction_isolation returns repeatable read
            with self.subTest(module=mod_name, case="intrans_bad_autocommit"):
                conn_bad_ac = _ScriptedConn(
                    lambda sql, _p: ("repeatable read",) if sql == "SHOW transaction_isolation" else None,
                    autocommit="yes",
                    tx_status=TransactionStatus.INTRANS,
                )
                with self.assertRaises(RuntimeError):
                    with mod._read_snapshot(conn_bad_ac):
                        pass

            # esc_M28: MagicMock conn with real IDLE TransactionStatus but mock autocommit
            with self.subTest(module=mod_name, case="mock_conn_idle_mock_autocommit"):
                m_idle = mock.MagicMock()
                m_idle.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError):
                    with mod._read_snapshot(m_idle):
                        pass

        # esc_M14/M15: conn.closed / conn.broken = MagicMock() on INTRANS _ScriptedCursor in open_task()
        for label, conn_ns in (
            ("conn_closed_mock", SimpleNamespace(closed=mock.MagicMock(), broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("conn_broken_mock", SimpleNamespace(closed=False, broken=mock.MagicMock(), autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("conn_closed_int_sub0", SimpleNamespace(closed=_IntSub(0), broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("conn_broken_int_sub0", SimpleNamespace(closed=False, broken=_IntSub(0), autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
        ):
            with self.subTest(open_task_case=label):
                cur = _ScriptedCursor(lambda *a: None, conn=conn_ns)
                with self.assertRaises(RuntimeError):
                    escalation.open_task(cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="notice_draft")

        # pd_M11: _JudgmentSub rejected by deliver_due() and _validate_judgment()
        with self.assertRaises(TypeError):
            page_delivery.deliver_due(
                _NoTouchConn(),
                tenant_id=TENANT_A,
                wire=SimpleNamespace(wire="fake"),
                judgment=_JudgmentSub(),
            )
        with self.assertRaises(TypeError):
            page_delivery._validate_judgment(_JudgmentSub())


# ═══════════════════════════════════════════════════════════════════════════
# PR #3709 R2 Side-Kick BLOCK Cures ([P1-1] READ COMMITTED, [P1-2] exact row)
# ═══════════════════════════════════════════════════════════════════════════
class _SpoofTupleRow:
    """Non-tuple spoofing `@property __class__ -> tuple` so `isinstance(x, tuple)`
    returns True while `len(x)` raises `TypeError`."""

    @property
    def __class__(self):
        return tuple


class _BadLenTuple(tuple):
    def __len__(self):
        raise ValueError("hostile __len__")


class _BadGetItemTuple(tuple):
    def __getitem__(self, idx):
        raise ValueError("hostile __getitem__")


class _BadLenList(list):
    def __len__(self):
        raise ValueError("hostile __len__")


class _BadGetItemList(list):
    def __getitem__(self, idx):
        raise ValueError("hostile __getitem__")


class PR3709SideKickBlockCuresTest(unittest.TestCase):
    def test_p1_1_escalate_due_refuses_intrans_repeatable_read_and_serializable_before_lock(self):
        for bad_iso in ("repeatable read", "serializable", "read uncommitted"):
            with self.subTest(isolation=bad_iso):
                def handler(sql, _p, iso=bad_iso):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql == "SHOW transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before page query or LOCK TABLE, saw: {sql}")

                conn = _ScriptedConn(handler, autocommit=False, tx_status=TransactionStatus.INTRANS)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery.escalate_due(conn, tenant_id=TENANT_A)
                self.assertIn("READ COMMITTED", str(ctx.exception))
                self.assertFalse(any("LOCK TABLE" in s for s, _ in conn.calls))

    def test_p1_1_deliver_due_refuses_intrans_repeatable_read_and_serializable(self):
        wire = SimpleNamespace(wire="fake")
        for bad_iso in ("repeatable read", "serializable"):
            with self.subTest(isolation=bad_iso):
                def handler(sql, _p, iso=bad_iso):
                    if sql == "SHOW transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before delivery queries or LOCK TABLE, saw: {sql}")

                conn = _ScriptedConn(handler, autocommit=False, tx_status=TransactionStatus.INTRANS)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery.deliver_due(conn, tenant_id=TENANT_A, wire=wire)
                self.assertIn("READ COMMITTED", str(ctx.exception))
                self.assertFalse(any("LOCK TABLE" in s for s, _ in conn.calls))

    def test_p1_1_beat_escalate_due_and_attempt_open_refuse_idle_non_rc_isolation(self):
        wire = SimpleNamespace(wire="fake")
        # (a) Client-side conn.isolation_level = REPEATABLE_READ / SERIALIZABLE / forged / hostile
        forged_rc = int.__new__(psycopg.IsolationLevel, 2)
        for label, bad_iso_level in (
            ("repeatable_read", psycopg.IsolationLevel.REPEATABLE_READ),
            ("serializable", psycopg.IsolationLevel.SERIALIZABLE),
            ("read_uncommitted", psycopg.IsolationLevel.READ_UNCOMMITTED),
            ("forged_rc", forged_rc),
            ("raw_str", "read committed"),
            ("hostile_repr", _HostileRepr()),
        ):
            with self.subTest(entry="beat", iso_level=label):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(f"Must fail on isolation_level before SQL: {sql}")

                conn = _ScriptedConn(handler, autocommit=True, tx_status=TransactionStatus.IDLE)
                conn.isolation_level = bad_iso_level
                with self.assertRaises(RuntimeError):
                    page_delivery.beat(conn, tenant_id=TENANT_A, wire=wire)

            with self.subTest(entry="attempt_open", iso_level=label):
                conn = _ScriptedConn(
                    lambda sql, _p: (_ for _ in ()).throw(AssertionError(f"No SQL before isolation check: {sql}")),
                    autocommit=True,
                    tx_status=TransactionStatus.IDLE,
                )
                conn.isolation_level = bad_iso_level
                with self.assertRaises(RuntimeError):
                    page_delivery._attempt_open(
                        conn,
                        page_delivery._counts(),
                        tenant_id=TENANT_A,
                        wire_open=SimpleNamespace(send=lambda: None, close=lambda: None),
                        wire_name="fake",
                        page_id=PAGE_ID,
                        slot="primary",
                        try_no=1,
                        revision=1,
                        client_ref=uuid.uuid4(),
                        attempt_id=uuid.uuid4(),
                        lease_token=uuid.uuid4(),
                        judgment=page_delivery.Judgment(),
                        opened_for=0.0,
                        refusal=None,
                    )

        # (b) StealthDesc / @property AttributeError on conn.isolation_level fails closed
        for label, desc in (
            ("prop_attr_err", property(lambda self: (_ for _ in ()).throw(AttributeError("iso boom")))),
            ("stealth_desc", _StealthDesc()),
        ):
            with self.subTest(entry="escalate_due", iso_desc=label):
                cls = type(f"_IsoDescConn_{label}", (_ScriptedConn,), {"isolation_level": desc})
                conn = cls(
                    lambda sql, _p: (TENANT_A,) if sql == "SELECT spine.current_tenant()" else None,
                    autocommit=True,
                    tx_status=TransactionStatus.IDLE,
                )
                with self.assertRaises(RuntimeError):
                    page_delivery.escalate_due(conn, tenant_id=TENANT_A)

        # (c) Session default_transaction_isolation = 'repeatable read' / 'serializable' on IDLE
        for bad_default in ("repeatable read", "serializable"):
            with self.subTest(entry="beat_default_iso", default_iso=bad_default):
                def handler(sql, _p, iso=bad_default):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql == "SHOW default_transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before synthetic/roster/writes: {sql}")

                conn = _ScriptedConn(handler, autocommit=True, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery.beat(conn, tenant_id=TENANT_A, wire=wire)
                self.assertIn("READ COMMITTED", str(ctx.exception))

            with self.subTest(entry="escalate_due_default_iso", default_iso=bad_default):
                def handler_esc(sql, _p, iso=bad_default):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql == "SHOW default_transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before due-pages query: {sql}")

                conn = _ScriptedConn(handler_esc, autocommit=True, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery.escalate_due(conn, tenant_id=TENANT_A)
                self.assertIn("READ COMMITTED", str(ctx.exception))

            with self.subTest(entry="deliver_due_default_iso", default_iso=bad_default):
                def handler_del(sql, _p, iso=bad_default):
                    if sql == "SHOW default_transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before delivery queries: {sql}")

                conn = _ScriptedConn(handler_del, autocommit=True, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery.deliver_due(conn, tenant_id=TENANT_A, wire=wire)
                self.assertIn("READ COMMITTED", str(ctx.exception))

        # (d) Direct _escalate_one() and _attempt_open() refuse REPEATABLE READ / SERIALIZABLE before _lock_page / LOCK TABLE
        for bad_iso in ("repeatable read", "serializable"):
            with self.subTest(entry="direct_escalate_one", iso=bad_iso):
                def handler_one(sql, _p, iso=bad_iso):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql == "SHOW transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before _lock_page / LOCK TABLE: {sql}")

                cur = _ScriptedCursor(handler_one)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery._escalate_one(cur, TENANT_A, PAGE_ID)
                self.assertIn("READ COMMITTED", str(ctx.exception))
                self.assertFalse(any("FOR UPDATE" in s or "LOCK TABLE" in s for s, _ in cur.calls))

            with self.subTest(entry="direct_attempt_open", iso=bad_iso):
                def handler_open(sql, _p, iso=bad_iso):
                    if sql == "SHOW transaction_isolation":
                        return (iso,)
                    raise AssertionError(f"Must refuse before _lock_page / LOCK TABLE: {sql}")

                conn = _ScriptedConn(handler_open, autocommit=True, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError) as ctx:
                    page_delivery._attempt_open(
                        conn,
                        page_delivery._counts(),
                        tenant_id=TENANT_A,
                        wire_open=SimpleNamespace(send=lambda: None, close=lambda: None),
                        wire_name="fake",
                        page_id=PAGE_ID,
                        slot="primary",
                        try_no=1,
                        revision=1,
                        client_ref=uuid.uuid4(),
                        attempt_id=uuid.uuid4(),
                        lease_token=uuid.uuid4(),
                        judgment=page_delivery.Judgment(),
                        opened_for=0.0,
                        refusal=None,
                    )
                self.assertIn("READ COMMITTED", str(ctx.exception))
                self.assertFalse(any("FOR UPDATE" in s or "LOCK TABLE" in s for s, _ in conn.calls))

    def test_p1_2_read_snapshot_and_read_committed_reject_spoofed_and_hostile_tuple_rows(self):
        hostile_rows = (
            ("SpoofTupleRow", _SpoofTupleRow()),
            ("BadLenTuple", _BadLenTuple(("repeatable read",))),
            ("BadGetItemTuple", _BadGetItemTuple(("repeatable read",))),
            ("BadLenList", _BadLenList(["repeatable read"])),
            ("BadGetItemList", _BadGetItemList(["repeatable read"])),
        )
        # 1. escalation._read_snapshot and page_delivery._read_snapshot (6/6+ -> RuntimeError)
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            for label, bad_row in hostile_rows:
                with self.subTest(module=mod_name, target="read_snapshot", row=label):
                    conn = _ScriptedConn(
                        lambda sql, _p, r=bad_row: r if sql == "SHOW transaction_isolation" else None,
                        autocommit=False,
                        tx_status=TransactionStatus.INTRANS,
                    )
                    with self.assertRaises(RuntimeError):
                        with mod._read_snapshot(conn):
                            pass

        # 2. page_delivery._require_read_committed -> RuntimeError (never TypeError / hostile ValueError)
        for label, bad_row in hostile_rows:
            with self.subTest(target="page_delivery._require_read_committed", row=label):
                cur = _ScriptedCursor(
                    lambda sql, _p, r=bad_row: r if sql == "SHOW transaction_isolation" else None
                )
                with self.assertRaises(RuntimeError):
                    page_delivery._require_read_committed(cur, default_only=False)

        # 3. escalation._require_read_committed -> _IsolationError (ValueError, never TypeError / hostile message)
        for label, bad_row in hostile_rows:
            with self.subTest(target="escalation._require_read_committed", row=label):
                cur = _ScriptedCursor(
                    lambda sql, _p, r=bad_row: r if sql == "SHOW transaction_isolation" else None
                )
                with self.assertRaises(escalation._IsolationError):
                    escalation._require_read_committed(cur, default_only=False)

    def test_p2_fec_mutant_killer_witnesses(self):
        # 1. fec_pd_M08: default_only=False still checks SHOW transaction_isolation even when conn.isolation_level == READ_COMMITTED
        cur_rr = _ScriptedCursor(
            lambda sql, _p: ("repeatable read",) if sql == "SHOW transaction_isolation" else None
        )
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(
                cur_rr,
                conn=SimpleNamespace(isolation_level=psycopg.IsolationLevel.READ_COMMITTED),
                default_only=False,
            )

        # 2. fec_pd_M09: default_only=True with explicit IsolationLevel.READ_COMMITTED succeeds even if server default is repeatable read
        cur_def_rr = _ScriptedCursor(
            lambda sql, _p: ("repeatable read",) if sql == "SHOW default_transaction_isolation" else None
        )
        page_delivery._require_read_committed(
            cur_def_rr,
            conn=SimpleNamespace(isolation_level=psycopg.IsolationLevel.READ_COMMITTED),
            default_only=True,
        )

        # 3. fec_pd_M02: non-mock conn with MagicMock isolation_level fails closed
        cur_rc = _ScriptedCursor(
            lambda sql, _p: ("read committed",) if "transaction_isolation" in sql else None
        )
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(
                cur_rc,
                conn=SimpleNamespace(isolation_level=mock.MagicMock()),
                default_only=False,
            )

        # 4. fec_pd_M06: conn=None resolves cur.connection and rejects REPEATABLE_READ
        cur_with_rr_conn = _ScriptedCursor(
            lambda sql, _p: ("read committed",) if "transaction_isolation" in sql else None,
            conn=SimpleNamespace(isolation_level=psycopg.IsolationLevel.REPEATABLE_READ),
        )
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(cur_with_rr_conn)

        # 5. fec_pd_M07: conn=None rejects cur.connection StealthDesc
        stealth_cur_cls = type("_StealthConnCur", (_ScriptedCursor,), {"connection": _StealthDesc()})
        cur_stealth_conn = stealth_cur_cls(
            lambda sql, _p: ("read committed",) if "transaction_isolation" in sql else None
        )
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(cur_stealth_conn)

        # 6. fec_pd_M10: MagicMock cur with non-mock conn fails closed on mock row
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(
                mock.MagicMock(),
                conn=SimpleNamespace(isolation_level=None),
            )

        # 7. fec_pd_M13 & fec_pd_M15: non-mock cur returning None, MagicMock(), (MagicMock(),)
        for label, bad_row in (
            ("none_row", None),
            ("mock_row", mock.MagicMock()),
            ("tuple_mock_iso", (mock.MagicMock(),)),
        ):
            with self.subTest(bad_rc_row=label):
                cur_bad = _ScriptedCursor(
                    lambda sql, _p, r=bad_row: r if "transaction_isolation" in sql else None
                )
                with self.assertRaises(RuntimeError):
                    page_delivery._require_read_committed(cur_bad, default_only=False)

        # 8. fec_pd_M16: non-mock cur returning (_StrSub("read committed"),) fails closed
        cur_str_sub = _ScriptedCursor(
            lambda sql, _p: (_StrSub("read committed"),) if "transaction_isolation" in sql else None
        )
        with self.assertRaises(RuntimeError):
            page_delivery._require_read_committed(cur_str_sub, default_only=False)

        # 9. fec_esc_M2: exact list ["repeatable read"] accepted by escalation._read_snapshot (and page_delivery._read_snapshot)
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            with self.subTest(module=mod_name, exact_list="repeatable read"):
                conn_list = _ScriptedConn(
                    lambda sql, _p: ["repeatable read"] if sql == "SHOW transaction_isolation" else None,
                    autocommit=False,
                    tx_status=TransactionStatus.INTRANS,
                )
                with mod._read_snapshot(conn_list):
                    pass

        # 10. fec_esc_M4: escalation._require_read_committed with empty tuple () raises _IsolationError (not IndexError)
        cur_empty = _ScriptedCursor(
            lambda sql, _p: () if sql == "SHOW transaction_isolation" else None
        )
        with self.assertRaises(escalation._IsolationError):
            escalation._require_read_committed(cur_empty, default_only=False)


if __name__ == "__main__":
    unittest.main()
