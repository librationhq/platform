"""Wave notify-56ac-56ae fail-first zero-DB witnesses for #3699 and #3708.

Covers every post-landing audit finding in one cohesive zero-DB suite:
  - #3699 [P1] (`packages/spine/notify/confession.py`, shared with `correction.py`):
      1. `conn_is_mock = issubclass(type(conn), _MockBase)` computed once
         (defeating `@property __class__ -> NonCallableMock` spoofs on both
         `conn` and leaf attributes); `_MockBase` leaves (`closed`, `broken`,
         `autocommit`, `info`, `transaction_status`) permitted ONLY on genuine
         `_MockBase` connections, while invalid non-mock leaves on genuine
         `MagicMock`/`Mock` connections still fail closed.
      2. Descriptor-aware literal attribute readers (`_TYPE_DIR = type.__dir__`
         + `exc.__traceback__.tb_next`) distinguish genuinely absent attributes
         on minimal stubs from broken `@property`, custom descriptor `__get__`,
         unset `__slots__` (even with lying `__dir__`), and custom `__getattr__`
         failures, failing closed with `ValueError`.
      3. Single-read connection inspection eliminates the 2-read `IDLE -> INERROR`
         TOCTOU in `_read_only_tx_if_idle()` and `_run_under_confession_lease()`.
      4. Exact `TransactionStatus` identity, `type(val) is bool`, and exact
         `int` rules defeat `_IntSub(0)`/`_IntSub(1)`, forged
         `int.__new__(TransactionStatus, 99)`, `@property __class__` spoofs,
         and metaclass `__eq__` spoofs.
      5. `_safe_label()` reports only bounded metadata (`<str len=...>`,
         `None`, `<TypeName>`) with zero raw caller characters/ANSI/PII while
         closed schema event literals (`notice.approved`) remain readable.
  - #3708 [P1] (`packages/spine/notify/{locking,owed,templates,reassess}.py`):
      1. Strict `allow_mock=issubclass(type(conn/cur), _MockBase)` gating across
         all four modules, including rejecting non-mock cursors carrying
         `cur.closed = MagicMock()` or `cur.connection = MagicMock()`.
      2. Route-census-clean descriptor-aware literal attribute readers across
         all four modules failing closed with `RuntimeError` (`_DeadConnectionError`
         in `owed.py`) on broken `@property`, descriptors, unset `__slots__`,
         and custom `__getattr__`.
      3. Genuine `MagicMock`/`Mock` connections and cursors with invalid
         non-mock leaves still fail closed; `_IntSub` and `@property __class__`
         spoofs are defeated.
      4. `owed._is_fatal_db_exception()` uses C-level `issubclass(type(node),
         _FATAL_DB_ERRORS)` (defeating `@property __class__ -> OperationalError`)
         and performs cycle-safe traversal over `__cause__`, `__context__`, and
         `BaseExceptionGroup.exceptions`.

Fictional data only (`example.edu`, `+120155501xx`). No database required.
"""
from __future__ import annotations

import contextlib
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402
from packages.spine.notify import locking as locking_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import reassess as reassess_mod  # noqa: E402
from packages.spine.notify import templates as templates_mod  # noqa: E402
from packages.spine.tests.test_pii import _asm  # noqa: E402

TENANT_A = "00003699-0000-4000-8000-0000a0003708"
CARD_1 = "11113699-1111-4111-8111-1111a1113708"
NOTICE_1 = "22223699-2222-4222-8222-2222a2223708"
EVENT_1 = "33333699-3333-4333-8333-3333a3333708"
SNAP_1 = "44443699-4444-4444-8444-4444a4443708"
TASK_1 = "55553699-5555-4555-8555-5555a5553708"
OP_1 = "66663699-6666-4666-8666-6666a6663708"

AUTHORIZER = {"operator_id": OP_1, "handle": "ops-lead"}
FUTURE_EXPIRY = datetime(2099, 7, 1, 12, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
SECRET_PII = _asm("fictional.person", "@", "notexample", ".org")


class _IntSub(int):
    pass


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("HOSTILE_REPR_INVOKED")

    def __str__(self) -> str:
        raise RuntimeError("HOSTILE_STR_INVOKED")


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise RuntimeError("HOSTILE_REPR_STR_INVOKED")


class _MockClassSpoofLeaf:
    """Non-mock object pretending `isinstance(x, _MockBase)` is True."""

    @property
    def __class__(self):
        return mock.NonCallableMock


class _TxStatusClassSpoof:
    """Non-enum object pretending `isinstance(x, TransactionStatus)` is True."""

    @property
    def __class__(self):
        return TransactionStatus


class _EqAllMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False


class _EqAllToken(metaclass=_EqAllMeta):
    pass


class _LyingDirMeta(type):
    __hash__ = type.__hash__

    def __dir__(cls):
        return []


class _BadDescriptor:
    def __init__(self, exc_factory):
        self._exc_factory = exc_factory

    def __get__(self, inst, owner=None):
        if inst is None:
            return self
        raise self._exc_factory()


class _SpyCursor:
    def __init__(self, conn=None, *, closed=False, include_connection=True):
        self.closed = closed
        if include_connection:
            self.connection = conn
        self.queries: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        self.queries.append((" ".join(sql.split()), params))

    def fetchone(self):
        return None

    def fetchall(self):
        return []


class _SpyConn:
    def __init__(
        self,
        *,
        closed=False,
        broken=False,
        autocommit=True,
        info=...,
        tx_status=TransactionStatus.IDLE,
    ):
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        if info is ...:
            self.info = SimpleNamespace(transaction_status=tx_status)
        else:
            self.info = info
        self.queries: list[tuple[str, object]] = []
        self.cursor_calls = 0

    def cursor(self):
        self.cursor_calls += 1
        cur = _SpyCursor(self)
        cur.queries = self.queries
        return cur

    @contextlib.contextmanager
    def transaction(self):
        yield


class _MinimalStubConn:
    """Minimal stub connection exposing only cursor() and transaction()."""

    def __init__(self, *, fetchone_row=None):
        self._fetchone_row = fetchone_row
        self.queries: list[tuple[str, object]] = []

    def cursor(self):
        outer = self

        class _MinCur:
            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=()):
                outer.queries.append((" ".join(sql.split()), params))

            def fetchone(self):
                return outer._fetchone_row

            def fetchall(self):
                return []

        return _MinCur()

    @contextlib.contextmanager
    def transaction(self):
        yield


class _MinimalStubCursor:
    """Minimal stub cursor exposing only execute/fetchone/fetchall."""

    def __init__(self, *, rows=None):
        self._rows = list(rows or [])
        self.queries: list[tuple[str, object]] = []

    def execute(self, sql: str, params=()):
        self.queries.append((" ".join(sql.split()), params))

    def fetchone(self):
        if self._rows:
            return self._rows.pop(0)
        return None

    def fetchall(self):
        return []


def _make_broken_attr_obj(attr: str, kind: str, base_attrs: dict):
    """Build an object whose `attr` fails in one of 6 descriptor/slot/lookup ways."""
    if kind == "property_attr_error":
        ns = dict(base_attrs)
        ns[attr] = property(lambda self: (_ for _ in ()).throw(AttributeError(f"broken {attr}")))
        return type(f"_PropAttrErr_{attr}", (), ns)()
    if kind == "property_runtime_error":
        ns = dict(base_attrs)
        ns[attr] = property(lambda self: (_ for _ in ()).throw(RuntimeError(f"boom {attr}")))
        return type(f"_PropRuntimeErr_{attr}", (), ns)()
    if kind == "descriptor_attr_error":
        ns = dict(base_attrs)
        ns[attr] = _BadDescriptor(lambda: AttributeError(f"desc {attr}"))
        return type(f"_DescAttrErr_{attr}", (), ns)()
    if kind == "unset_slot":
        slot_names = tuple(dict.fromkeys((attr, *base_attrs.keys())))

        class _Slotted(metaclass=_LyingDirMeta):
            __slots__ = slot_names

            def __dir__(self):
                return []

        obj = _Slotted()
        for k, v in base_attrs.items():
            setattr(obj, k, v)
        return obj
    if kind == "custom_getattr":
        ns = dict(base_attrs)

        def _ga(self, name):
            if name == attr:
                raise AttributeError(f"custom getattr {name}")
            raise AttributeError(name)

        ns["__getattr__"] = _ga
        return type(f"_CustomGetAttr_{attr}", (), ns)()
    raise AssertionError(f"unknown kind {kind}")


def _attach_cursor_tx_methods(obj):
    def _fail_cursor(*_a, **_k):
        raise AssertionError("cursor() must never be opened on unhealthy conn")

    def _fail_tx(*_a, **_k):
        raise AssertionError("transaction() must never be opened on unhealthy conn")

    if hasattr(type(obj), "__slots__"):
        return obj
    obj.cursor = _fail_cursor
    obj.transaction = _fail_tx
    return obj


class TestIssue3699ConfessionAndCorrectionHardening(unittest.TestCase):
    """#3699 [P1]: confession.py / correction.py single-read connection inspector,
    mock-leaf gating, descriptor-aware readers, and _safe_label() redaction."""

    def _all_confession_correction_calls(self):
        return [
            ("mint_correction_audience", lambda c: confession_mod.mint_correction_audience(
                c, tenant_id=TENANT_A, card_id=CARD_1,
                corrected_notice_id=NOTICE_1, harmed_recipients=["m1@example.edu"])),
            ("compose_and_approve_confession", lambda c: confession_mod.compose_and_approve_confession(
                c, tenant_id=TENANT_A, card_id=CARD_1, confession_snapshot_id=SNAP_1,
                approver_ref="dean-rivera", reason="wrong hall",
                authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("authorize_confession_send", lambda c: confession_mod.authorize_confession_send(
                c, tenant_id=TENANT_A, card_id=CARD_1, correction_event_id=EVENT_1,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("confession_reach", lambda c: confession_mod.confession_reach(
                c, tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("confession_told_first", lambda c: confession_mod.confession_told_first(
                c, tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("issue_correction", lambda c: correction_mod.issue_correction(
                c, tenant_id=TENANT_A, card_id=CARD_1, corrects_event_id=EVENT_1,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("reopen_for_correction", lambda c: correction_mod.reopen_for_correction(
                c, tenant_id=TENANT_A, card_id=CARD_1,
                actor_ref="dean-rivera", reason="harm found")),
            ("correction_holds", lambda c: correction_mod.correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_1)),
            ("active_correction_holds", lambda c: correction_mod.active_correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_1)),
        ]

    def test_3699_non_mock_conn_cannot_smuggle_mockbase_leaves(self):
        bad_cases = [
            ("closed_magicmock", lambda: _SpyConn(closed=mock.MagicMock())),
            ("broken_magicmock", lambda: _SpyConn(broken=mock.MagicMock())),
            ("autocommit_magicmock", lambda: _SpyConn(autocommit=mock.MagicMock())),
            ("info_unconfigured_magicmock", lambda: _SpyConn(info=mock.MagicMock())),
            ("tx_status_magicmock", lambda: _SpyConn(tx_status=mock.MagicMock())),
        ]
        for label, make_conn in bad_cases:
            for ep_name, call in self._all_confession_correction_calls():
                with self.subTest(case=label, entrypoint=ep_name):
                    conn = make_conn()
                    with self.assertRaises(ValueError):
                        call(conn)
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.cursor_calls, 0)

    def test_3699_property_class_spoof_to_noncallablemock_is_defeated(self):
        class _SpoofedMockConn(_SpyConn):
            @property
            def __class__(self):
                return mock.NonCallableMock

        spoofed_cases = [
            ("spoof_conn_closed_mock", lambda: _SpoofedMockConn(closed=mock.MagicMock())),
            ("spoof_conn_broken_mock", lambda: _SpoofedMockConn(broken=mock.MagicMock())),
            ("spoof_conn_autocommit_mock", lambda: _SpoofedMockConn(autocommit=mock.MagicMock())),
            ("spoof_conn_info_mock", lambda: _SpoofedMockConn(info=mock.MagicMock())),
            ("spoof_leaf_closed", lambda: _SpyConn(closed=_MockClassSpoofLeaf())),
            ("spoof_leaf_broken", lambda: _SpyConn(broken=_MockClassSpoofLeaf())),
            ("spoof_leaf_autocommit", lambda: _SpyConn(autocommit=_MockClassSpoofLeaf())),
            ("spoof_leaf_tx_status", lambda: _SpyConn(tx_status=_MockClassSpoofLeaf())),
        ]
        for label, make_conn in spoofed_cases:
            with self.subTest(case=label):
                conn = make_conn()
                with self.assertRaises(ValueError):
                    confession_mod.confession_reach(conn, tenant_id=TENANT_A, notice_id=NOTICE_1)
                self.assertEqual(conn.cursor_calls, 0)

    def test_3699_genuine_magicmock_allows_mock_leaves_but_fails_closed_on_bad_non_mock_leaves(self):
        # Unconfigured MagicMock passes _require_open_conn and _read_only_tx_if_idle.
        m_ok = mock.MagicMock()
        confession_mod._require_open_conn(m_ok, action="test")
        with confession_mod._read_only_tx_if_idle(m_ok):
            pass

        forged_99 = int.__new__(TransactionStatus, 99)
        bad_configs = [
            ("closed_str", lambda c: setattr(c, "closed", "bad")),
            ("closed_true", lambda c: setattr(c, "closed", True)),
            ("closed_int_sub_0", lambda c: setattr(c, "closed", _IntSub(0))),
            ("broken_str", lambda c: setattr(c, "broken", "bad")),
            ("broken_int_sub_1", lambda c: setattr(c, "broken", _IntSub(1))),
            ("autocommit_str", lambda c: setattr(c, "autocommit", "bad")),
            ("autocommit_int_sub_0", lambda c: setattr(c, "autocommit", _IntSub(0))),
            ("autocommit_spoof_leaf", lambda c: setattr(c, "autocommit", _MockClassSpoofLeaf())),
            ("info_none", lambda c: setattr(c, "info", None)),
            ("tx_inerror", lambda c: setattr(c.info, "transaction_status", TransactionStatus.INERROR)),
            ("tx_unknown", lambda c: setattr(c.info, "transaction_status", TransactionStatus.UNKNOWN)),
            ("tx_forged_99", lambda c: setattr(c.info, "transaction_status", forged_99)),
            ("tx_class_spoof", lambda c: setattr(c.info, "transaction_status", _TxStatusClassSpoof())),
            ("tx_eq_meta_spoof", lambda c: setattr(c.info, "transaction_status", _EqAllToken)),
        ]
        for label, configure in bad_configs:
            for mock_cls in (mock.MagicMock, mock.Mock):
                with self.subTest(case=label, mock_cls=mock_cls.__name__):
                    m_bad = mock_cls()
                    configure(m_bad)
                    with self.assertRaises(ValueError):
                        confession_mod.confession_reach(
                            m_bad, tenant_id=TENANT_A, notice_id=NOTICE_1
                        )
                    m_bad.cursor.assert_not_called()

    def test_3699_descriptor_property_slot_and_getattr_errors_fail_closed_while_minimal_stub_works(self):
        # Minimal stub without closed/broken/autocommit/info passes inspector.
        stub = _MinimalStubConn()
        confession_mod._require_open_conn(stub, action="test")
        with confession_mod._read_only_tx_if_idle(stub):
            pass

        kinds = (
            "property_attr_error",
            "property_runtime_error",
            "descriptor_attr_error",
            "unset_slot",
            "custom_getattr",
        )
        conn_attrs = ("closed", "broken", "autocommit", "info")
        for attr in conn_attrs:
            for kind in kinds:
                with self.subTest(target="conn", attr=attr, kind=kind):
                    base = {
                        "closed": False,
                        "broken": False,
                        "autocommit": True,
                        "info": SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                    }
                    base.pop(attr)
                    conn = _attach_cursor_tx_methods(_make_broken_attr_obj(attr, kind, base))
                    with self.assertRaises(ValueError):
                        confession_mod.confession_reach(
                            conn, tenant_id=TENANT_A, notice_id=NOTICE_1
                        )
                    with self.assertRaises(ValueError):
                        correction_mod.issue_correction(
                            conn, tenant_id=TENANT_A, card_id=CARD_1,
                            corrects_event_id=EVENT_1, reason="r", actor_ref="dean-rivera"
                        )

        for kind in kinds:
            with self.subTest(target="info", attr="transaction_status", kind=kind):
                bad_info = _make_broken_attr_obj("transaction_status", kind, {})
                conn = _SpyConn(autocommit=True, info=bad_info)
                with self.assertRaises(ValueError):
                    confession_mod.confession_reach(
                        conn, tenant_id=TENANT_A, notice_id=NOTICE_1
                    )
                self.assertEqual(conn.cursor_calls, 0)

    def test_3699_read_only_tx_if_idle_and_lease_single_read_defeats_toctou_flip(self):
        class _FlipReadConn:
            closed = False
            broken = False

            def __init__(self, *, autocommit=False, first=TransactionStatus.IDLE, second=TransactionStatus.INERROR):
                self._autocommit = autocommit
                self._first = first
                self._second = second
                self.info_reads = 0
                self.tx_reads = 0
                self.ac_reads = 0
                self.queries: list[str] = []

            @property
            def autocommit(self):
                self.ac_reads += 1
                if self.ac_reads > 1:
                    raise AssertionError("autocommit must be read at most once")
                return self._autocommit

            @property
            def info(self):
                self.info_reads += 1
                if self.info_reads > 1:
                    raise AssertionError("info must be read at most once")
                outer = self

                class _Info:
                    @property
                    def transaction_status(self):
                        outer.tx_reads += 1
                        return outer._first if outer.tx_reads == 1 else outer._second

                return _Info()

            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                outer = self

                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *_exc):
                        return False

                    def execute(self, sql: str, params=()):
                        outer.queries.append(" ".join(sql.split()))

                    def fetchone(self):
                        return None

                    def fetchall(self):
                        return []

                return _Cur()

        # 1. autocommit=False, IDLE -> INERROR flip: single read sees IDLE and wraps READ ONLY.
        c1 = _FlipReadConn(autocommit=False, first=TransactionStatus.IDLE, second=TransactionStatus.INERROR)
        with confession_mod._read_only_tx_if_idle(c1):
            pass
        self.assertEqual(c1.info_reads, 1)
        self.assertEqual(c1.tx_reads, 1)
        self.assertEqual(c1.ac_reads, 1)
        self.assertEqual(c1.queries, ["SET TRANSACTION READ ONLY"])

        # 2. autocommit=True, IDLE -> INERROR flip: single read, zero second read!
        c2 = _FlipReadConn(autocommit=True, first=TransactionStatus.IDLE, second=TransactionStatus.INERROR)
        with confession_mod._read_only_tx_if_idle(c2):
            pass
        self.assertEqual(c2.info_reads, 1)
        self.assertEqual(c2.tx_reads, 1)
        self.assertEqual(c2.ac_reads, 1)

        # 3. authorize_confession_send on autocommit=False fails cleanly with single info/ac read!
        c3 = _FlipReadConn(autocommit=False, first=TransactionStatus.IDLE, second=TransactionStatus.INERROR)
        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                c3, tenant_id=TENANT_A, card_id=CARD_1, correction_event_id=EVENT_1,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER
            )
        self.assertEqual(c3.info_reads, 1)
        self.assertEqual(c3.tx_reads, 1)
        self.assertEqual(c3.ac_reads, 1)

    def test_3699_safe_label_never_reflects_raw_strings_ansi_or_pii(self):
        raw_payloads = [
            SECRET_PII,
            "\x1b[31mINJECTED_ANSI_ESCAPE\x1b[0m",
            "arbitrary-secret-token-xyz-999",
        ]
        for raw in raw_payloads:
            with self.subTest(payload_len=len(raw)):
                label = confession_mod._safe_label(raw)
                self.assertNotIn(raw, label)
                self.assertNotIn("\x1b", label)
                self.assertIn(f"len={len(raw)}", label)

                # Drive through compose_and_approve_confession urgency refusal
                conn = _SpyConn(autocommit=True)
                orig_cursor = conn.cursor

                def _tenancy_cur():
                    c = orig_cursor()
                    c.fetchone = lambda: (TENANT_A,)
                    return c

                conn.cursor = _tenancy_cur
                with self.assertRaises(ValueError) as caught:
                    confession_mod.compose_and_approve_confession(
                        conn, tenant_id=TENANT_A, card_id=CARD_1,
                        confession_snapshot_id=SNAP_1, approver_ref="dean-rivera",
                        reason="wrong hall", authorizer=AUTHORIZER,
                        expiry=FUTURE_EXPIRY, urgency=raw,
                    )
                self.assertNotIn(raw, str(caught.exception))
                self.assertNotIn("\x1b", str(caught.exception))

                # Drive through correction._read_correction_snapshot ended_mode refusal
                with self.assertRaises(ValueError) as caught_em:
                    correction_mod._read_correction_snapshot(
                        _MinimalStubCursor(), TENANT_A, CARD_1,
                        ended_mode=raw,
                    )
                self.assertNotIn(raw, str(caught_em.exception))

        # Closed schema event literal ('notice.approved') stays named for diagnostic clarity;
        # arbitrary non-schema literal is redacted.
        for lit, expect_present in (("notice.approved", True), (SECRET_PII, False), (_HostileRepr(), False)):
            with self.subTest(literal=type(lit).__name__, expect_present=expect_present):
                rows = [(TENANT_A,), (lit, "human", "dean-rivera", {}, CARD_1)]

                class _LitConn(_SpyConn):
                    def cursor(self):
                        return _MinimalStubCursorCtx(rows=rows)

                class _MinimalStubCursorCtx(_MinimalStubCursor):
                    def __enter__(self):
                        return self

                    def __exit__(self, *_exc):
                        return False

                with mock.patch.object(confession_mod, "_refuse_under_freeze"):
                    with self.assertRaises(ValueError) as caught_lit:
                        confession_mod._authorize_under_the_lease_record(
                            _LitConn(autocommit=True),
                            tenant_id=TENANT_A, card_id=CARD_1,
                            correction_event_id=EVENT_1, expiry=FUTURE_EXPIRY,
                            authorizer=AUTHORIZER, urgency="urgent",
                        )
                msg = str(caught_lit.exception)
                if expect_present:
                    self.assertIn("notice.approved", msg)
                else:
                    if type(lit) is str:
                        self.assertNotIn(lit, msg)
                    self.assertNotIn("HOSTILE_REPR_INVOKED", msg)

        # HostileRepr / HostileReprStr never invoke __repr__.
        self.assertEqual(confession_mod._safe_label(None), "None")
        self.assertEqual(confession_mod._safe_label(_HostileRepr()), "<_HostileRepr>")
        self.assertEqual(confession_mod._safe_label(_HostileReprStr("secret")), "<_HostileReprStr>")


class TestIssue3708NotifyFourModulesHardening(unittest.TestCase):
    """#3708 [P1]: locking.py, owed.py, templates.py, reassess.py mock-leaf gating,
    descriptor-aware readers, non-mock cursor.connection=MagicMock rejection,
    and owed._is_fatal_db_exception C-level type + BaseExceptionGroup traversal."""

    def _drive_conn_modules(self, conn):
        return [
            ("locking", RuntimeError, lambda: locking_mod.lock_notice_parent(
                _SpyCursor(conn), tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("owed.resolve_holder", owed_mod._DeadConnectionError, lambda: owed_mod.resolve_holder(
                _SpyCursor(conn), tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("owed.ack_window", owed_mod._DeadConnectionError, lambda: owed_mod.ack_window(
                conn, None, tenant_id=TENANT_A, owner_ref="seat-duty", urgency="urgent")),
            ("owed.hold", owed_mod._DeadConnectionError, lambda: owed_mod.hold(
                conn, _SpyCursor(conn), tenant_id=TENANT_A, task_id=TASK_1, notice_id=NOTICE_1)),
            ("owed.hold_unheld", owed_mod._DeadConnectionError, lambda: owed_mod.hold_unheld(
                conn, tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("templates.release_in_force", RuntimeError, lambda: templates_mod.release_in_force(conn)),
            ("templates.select_and_fill", RuntimeError, lambda: templates_mod.select_and_fill(
                conn, tenant_id=TENANT_A, entities=["space-1"],
                urgency="routine", harm_correction=False)),
            ("templates.render_body", RuntimeError, lambda: templates_mod.render_body(
                conn, tenant_id=TENANT_A, notice_id=NOTICE_1)),
            ("reassess.reassess_notice", RuntimeError, lambda: reassess_mod.reassess_notice(
                conn, tenant_id=TENANT_A, card_id=CARD_1, notice_id=NOTICE_1,
                entities=["space-1"], now=NOW)),
            ("reassess._approved_people", RuntimeError, lambda: reassess_mod._approved_people(
                _SpyCursor(conn), tenant_id=TENANT_A, traces=[], count=0)),
        ]

    def test_3708_non_mock_conn_cannot_smuggle_mockbase_leaves_across_all_four_modules(self):
        class _SpoofedMockConn(_SpyConn):
            @property
            def __class__(self):
                return mock.NonCallableMock

        bad_conns = [
            ("closed_magicmock", lambda: _SpyConn(closed=mock.MagicMock(), tx_status=TransactionStatus.INTRANS)),
            ("broken_magicmock", lambda: _SpyConn(broken=mock.MagicMock(), tx_status=TransactionStatus.INTRANS)),
            ("autocommit_magicmock", lambda: _SpyConn(autocommit=mock.MagicMock(), tx_status=TransactionStatus.INTRANS)),
            ("info_magicmock", lambda: _SpyConn(info=mock.MagicMock())),
            ("tx_status_magicmock", lambda: _SpyConn(tx_status=mock.MagicMock())),
            ("spoofed_conn_closed_mock", lambda: _SpoofedMockConn(closed=mock.MagicMock(), tx_status=TransactionStatus.INTRANS)),
            ("spoofed_conn_tx_mock", lambda: _SpoofedMockConn(tx_status=mock.MagicMock())),
            ("closed_spoof_leaf", lambda: _SpyConn(closed=_MockClassSpoofLeaf(), tx_status=TransactionStatus.INTRANS)),
            ("broken_spoof_leaf", lambda: _SpyConn(broken=_MockClassSpoofLeaf(), tx_status=TransactionStatus.INTRANS)),
            ("autocommit_spoof_leaf", lambda: _SpyConn(autocommit=_MockClassSpoofLeaf(), tx_status=TransactionStatus.INTRANS)),
            ("tx_class_spoof", lambda: _SpyConn(tx_status=_TxStatusClassSpoof())),
            ("tx_eq_meta_spoof", lambda: _SpyConn(tx_status=_EqAllToken)),
            ("closed_int_sub_0", lambda: _SpyConn(closed=_IntSub(0), tx_status=TransactionStatus.INTRANS)),
            ("broken_int_sub_0", lambda: _SpyConn(broken=_IntSub(0), tx_status=TransactionStatus.INTRANS)),
            ("autocommit_int_sub_0", lambda: _SpyConn(autocommit=_IntSub(0), tx_status=TransactionStatus.INTRANS)),
            ("autocommit_int_sub_1", lambda: _SpyConn(autocommit=_IntSub(1), tx_status=TransactionStatus.INTRANS)),
        ]
        for label, make_conn in bad_conns:
            for mod_name, err_cls, call in self._drive_conn_modules(make_conn()):
                with self.subTest(case=label, module=mod_name):
                    with self.assertRaises(err_cls):
                        call()

    def test_3708_non_mock_cursor_rejects_mock_closed_and_mock_connection_across_modules(self):
        class _SpoofedMockCur(_SpyCursor):
            @property
            def __class__(self):
                return mock.NonCallableMock

        healthy_intrans = _SpyConn(autocommit=False, tx_status=TransactionStatus.INTRANS)
        bad_cursors = [
            ("cur_closed_magicmock", lambda: _SpyCursor(healthy_intrans, closed=mock.MagicMock())),
            ("cur_closed_int_sub_0", lambda: _SpyCursor(healthy_intrans, closed=_IntSub(0))),
            ("cur_closed_spoof_leaf", lambda: _SpyCursor(healthy_intrans, closed=_MockClassSpoofLeaf())),
            ("cur_connection_magicmock", lambda: _SpyCursor(mock.MagicMock(), closed=False)),
            ("spoof_cur_closed_mock", lambda: _SpoofedMockCur(healthy_intrans, closed=mock.MagicMock())),
            ("spoof_cur_connection_mock", lambda: _SpoofedMockCur(mock.MagicMock(), closed=False)),
        ]
        for label, make_cur in bad_cursors:
            with self.subTest(case=label, module="locking"):
                cur = make_cur()
                with self.assertRaises(RuntimeError):
                    locking_mod.lock_notice_parent(cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                self.assertEqual(cur.queries, [])

            with self.subTest(case=label, module="owed.resolve_holder"):
                cur = make_cur()
                with self.assertRaises(owed_mod._DeadConnectionError):
                    owed_mod.resolve_holder(cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                self.assertEqual(cur.queries, [])

            with self.subTest(case=label, module="owed.ack_window"):
                cur = make_cur()
                with self.assertRaises(owed_mod._DeadConnectionError):
                    owed_mod.ack_window(
                        healthy_intrans, cur, tenant_id=TENANT_A,
                        owner_ref="seat-duty", urgency="urgent"
                    )
                self.assertEqual(cur.queries, [])

            with self.subTest(case=label, module="owed.hold"):
                cur = make_cur()
                conn_arg = cur.connection if isinstance(cur.connection, mock.Base) else healthy_intrans
                with self.assertRaises(owed_mod._DeadConnectionError):
                    owed_mod.hold(
                        conn_arg, cur, tenant_id=TENANT_A,
                        task_id=TASK_1, notice_id=NOTICE_1
                    )
                self.assertEqual(cur.queries, [])

            with self.subTest(case=label, module="reassess._approved_people"):
                cur = make_cur()
                with self.assertRaises(RuntimeError):
                    reassess_mod._approved_people(cur, tenant_id=TENANT_A, traces=[], count=0)
                self.assertEqual(cur.queries, [])

    def test_3708_genuine_magicmock_with_invalid_non_mock_leaves_still_fails_closed(self):
        forged_99 = int.__new__(TransactionStatus, 99)
        bad_conn_configs = [
            ("closed_str", lambda c: setattr(c, "closed", "bad")),
            ("closed_int_sub_0", lambda c: setattr(c, "closed", _IntSub(0))),
            ("broken_str", lambda c: setattr(c, "broken", "bad")),
            ("autocommit_str", lambda c: setattr(c, "autocommit", "bad")),
            ("autocommit_int_sub_0", lambda c: setattr(c, "autocommit", _IntSub(0))),
            ("autocommit_spoof_leaf", lambda c: setattr(c, "autocommit", _MockClassSpoofLeaf())),
            ("info_none", lambda c: setattr(c, "info", None)),
            ("tx_forged_99", lambda c: setattr(c.info, "transaction_status", forged_99)),
            ("tx_class_spoof", lambda c: setattr(c.info, "transaction_status", _TxStatusClassSpoof())),
        ]
        for label, configure in bad_conn_configs:
            with self.subTest(target="conn", case=label):
                m_conn = mock.MagicMock()
                configure(m_conn)
                m_cur = mock.MagicMock()
                m_cur.connection = m_conn
                with self.assertRaises(RuntimeError):
                    locking_mod.lock_notice_parent(m_cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                with self.assertRaises(owed_mod._DeadConnectionError):
                    owed_mod.ack_window(m_conn, None, tenant_id=TENANT_A, owner_ref="seat-duty", urgency="urgent")
                with self.assertRaises(RuntimeError):
                    templates_mod.release_in_force(m_conn)
                with self.assertRaises(RuntimeError):
                    reassess_mod.reassess_notice(
                        m_conn, tenant_id=TENANT_A, card_id=CARD_1,
                        notice_id=NOTICE_1, entities=["space-1"], now=NOW
                    )

        # Genuine MagicMock cursor with invalid non-mock closed leaf fails closed!
        for bad_closed in ("bad", _IntSub(0), _MockClassSpoofLeaf()):
            with self.subTest(target="cur", bad_closed=type(bad_closed).__name__):
                m_cur = mock.MagicMock()
                m_cur.closed = bad_closed
                with self.assertRaises(RuntimeError):
                    locking_mod.lock_notice_parent(m_cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                with self.assertRaises(owed_mod._DeadConnectionError):
                    owed_mod.resolve_holder(m_cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                with self.assertRaises(RuntimeError):
                    reassess_mod._approved_people(m_cur, tenant_id=TENANT_A, traces=[], count=0)

        # Unconfigured MagicMock connection still works cleanly in templates.release_in_force.
        m_ok = mock.MagicMock()
        m_ok.cursor.return_value.__enter__.return_value.fetchone.return_value = ("tpl/v1",)
        self.assertEqual(templates_mod.release_in_force(m_ok), "tpl/v1")

    def test_3708_descriptor_property_slot_and_getattr_errors_fail_closed_across_all_four_modules(self):
        # Minimal stubs without optional attributes still work cleanly.
        locking_mod._require_active_transaction(_MinimalStubCursor())
        owed_mod._require_conn_alive(_MinimalStubConn())
        owed_mod._require_cursor_alive(_MinimalStubCursor())
        templates_mod._check_conn_health(_MinimalStubConn())
        reassess_mod._require_conn_healthy(_MinimalStubConn(), op="test")
        reassess_mod._require_cursor_healthy(_MinimalStubCursor(), op="test")

        kinds = (
            "property_attr_error",
            "property_runtime_error",
            "descriptor_attr_error",
            "unset_slot",
            "custom_getattr",
        )
        for attr in ("closed", "broken", "autocommit", "info"):
            for kind in kinds:
                base = {
                    "closed": False,
                    "broken": False,
                    "autocommit": False,
                    "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                }
                base.pop(attr)
                bad_conn = _attach_cursor_tx_methods(_make_broken_attr_obj(attr, kind, base))
                for mod_name, err_cls, call in self._drive_conn_modules(bad_conn):
                    with self.subTest(target="conn", attr=attr, kind=kind, module=mod_name):
                        with self.assertRaises(err_cls):
                            call()

        for kind in kinds:
            bad_info = _make_broken_attr_obj("transaction_status", kind, {})
            conn = _SpyConn(autocommit=False, info=bad_info)
            for mod_name, err_cls, call in self._drive_conn_modules(conn):
                with self.subTest(target="info", kind=kind, module=mod_name):
                    with self.assertRaises(err_cls):
                        call()

        healthy_intrans = _SpyConn(autocommit=False, tx_status=TransactionStatus.INTRANS)
        for attr in ("closed", "connection"):
            for kind in kinds:
                base = {"closed": False, "connection": healthy_intrans}
                base.pop(attr)
                bad_cur = _make_broken_attr_obj(attr, kind, base)
                with self.subTest(target="cur", attr=attr, kind=kind, module="locking"):
                    with self.assertRaises(RuntimeError):
                        locking_mod.lock_notice_parent(bad_cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                with self.subTest(target="cur", attr=attr, kind=kind, module="owed.resolve_holder"):
                    with self.assertRaises(owed_mod._DeadConnectionError):
                        owed_mod.resolve_holder(bad_cur, tenant_id=TENANT_A, notice_id=NOTICE_1)
                with self.subTest(target="cur", attr=attr, kind=kind, module="owed.hold"):
                    with self.assertRaises(owed_mod._DeadConnectionError):
                        owed_mod.hold(
                            healthy_intrans, bad_cur, tenant_id=TENANT_A,
                            task_id=TASK_1, notice_id=NOTICE_1
                        )
                with self.subTest(target="cur", attr=attr, kind=kind, module="owed.ack_window"):
                    with self.assertRaises(owed_mod._DeadConnectionError):
                        owed_mod.ack_window(
                            healthy_intrans, bad_cur, tenant_id=TENANT_A,
                            owner_ref="seat-duty", urgency="urgent"
                        )
                with self.subTest(target="cur", attr=attr, kind=kind, module="reassess._approved_people"):
                    with self.assertRaises(RuntimeError):
                        reassess_mod._approved_people(bad_cur, tenant_id=TENANT_A, traces=[], count=0)

    def test_3708_owed_is_fatal_db_exception_defeats_class_spoof_and_walks_exception_groups(self):
        healthy_conn = _SpyConn(autocommit=True, tx_status=TransactionStatus.IDLE)
        healthy_cur = _SpyCursor(healthy_conn)

        # 1. @property __class__ -> psycopg.OperationalError spoof on ValueError must NOT be fatal.
        class _SpoofOpError(ValueError):
            @property
            def __class__(self):
                return psycopg.OperationalError

        spoof_exc = _SpoofOpError("non-fatal value error spoofing OperationalError")
        self.assertIsInstance(spoof_exc, psycopg.OperationalError)
        self.assertFalse(owed_mod._is_fatal_db_exception(healthy_conn, healthy_cur, spoof_exc))

        # Drive through public ack_window: spoofed ValueError falls back instead of re-raising!
        with mock.patch.object(owed_mod, "_release_in_force", side_effect=spoof_exc):
            got = owed_mod.ack_window(
                healthy_conn, healthy_cur, tenant_id=TENANT_A,
                owner_ref="seat-duty", urgency="urgent"
            )
        self.assertEqual(got[1], "ungoverned")

        # 2. ExceptionGroup / BaseExceptionGroup containing fatal DB errors (flat, nested, chained, cyclic).
        flat_eg = ExceptionGroup("batch", [ValueError("minor"), psycopg.OperationalError("link down")])
        nested_eg = ExceptionGroup(
            "outer",
            [
                KeyError("k"),
                ExceptionGroup("inner", [psycopg.InterfaceError("closed")]),
            ],
        )
        base_eg = BaseExceptionGroup(
            "base",
            [owed_mod._DeadConnectionError("dead")],
        )
        caused_by_eg = RuntimeError("wrapper")
        caused_by_eg.__cause__ = nested_eg

        # Cyclic ExceptionGroup + __cause__ / __context__
        cyclic_leaf = ValueError("cycle")
        cyclic_eg = ExceptionGroup("cyclic", [cyclic_leaf, psycopg.OperationalError("boom")])
        cyclic_leaf.__cause__ = cyclic_eg
        cyclic_leaf.__context__ = cyclic_leaf

        for label, exc in (
            ("flat_eg", flat_eg),
            ("nested_eg", nested_eg),
            ("base_eg", base_eg),
            ("caused_by_eg", caused_by_eg),
            ("cyclic_eg_with_fatal", cyclic_eg),
        ):
            with self.subTest(fatal_group=label):
                self.assertTrue(owed_mod._is_fatal_db_exception(healthy_conn, healthy_cur, exc))

        # Drive nested ExceptionGroup through public ack_window -> MUST re-raise!
        with mock.patch.object(owed_mod, "_release_in_force", side_effect=nested_eg):
            with self.assertRaises(ExceptionGroup):
                owed_mod.ack_window(
                    healthy_conn, healthy_cur, tenant_id=TENANT_A,
                    owner_ref="seat-duty", urgency="urgent"
                )

        # 3. Cyclic ExceptionGroup with ONLY non-fatal errors terminates cleanly and returns False.
        nf_a = ValueError("a")
        nf_eg = ExceptionGroup("non-fatal", [nf_a, KeyError("b")])
        nf_a.__context__ = nf_eg
        self.assertFalse(owed_mod._is_fatal_db_exception(healthy_conn, healthy_cur, nf_eg))

        # 4. Non-mock cursor carrying MagicMock closed/connection or broken property returns True.
        self.assertTrue(
            owed_mod._is_fatal_db_exception(
                healthy_conn, _SpyCursor(healthy_conn, closed=mock.MagicMock()), ValueError("x")
            )
        )
        self.assertTrue(
            owed_mod._is_fatal_db_exception(
                healthy_conn, _SpyCursor(mock.MagicMock(), closed=False), ValueError("x")
            )
        )
        bad_cur = _make_broken_attr_obj("closed", "property_attr_error", {"connection": healthy_conn})
        self.assertTrue(
            owed_mod._is_fatal_db_exception(healthy_conn, bad_cur, ValueError("x"))
        )


if __name__ == "__main__":
    unittest.main()
