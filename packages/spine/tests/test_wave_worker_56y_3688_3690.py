"""Wave Worker 56Y — Zero-DB TDD Witnesses for #3688, #3689, #3690, #3300, #3302, #3303.

Covers all 6 `packages/spine/worker.py` issues:
  - #3689 [P1]: `_conn_is_dead(conn)` fail-closed on `None`, raising/broken
    descriptors (`@property AttributeError`, uninitialized `__slots__`, custom
    lookup `AttributeError`), non-`False` `closed`/`broken` (mock leaves
    allowed ONLY on `issubclass(type(conn), NonCallableMock)`), and `info` /
    `transaction_status` not `IDLE`/`INTRANS`; `_find_fatal_world_error(exc)`
    cycle-safe BFS over `__cause__`, `__context__`, and
    `BaseExceptionGroup.exceptions` using strict `issubclass(type(cur), ...)`.
  - #3690 [P1]: `deliver_pages()` guarded literal `.clock` reader (preserving
    F10 `#946` propagation on broken properties while falling back to
    `time.monotonic` on genuinely absent or non-callable `.clock`); `beat()`
    full `Understanding` seam validation (`call`, `prompts_for`, `model_for`,
    `window_at`, visible single-line `taxonomy_release`);
    `assemble_understanding()` exact `tuple` + visible single-line snapshot +
    single-read `SPINE_DATABASE_URL`; `assemble_signer(env=...)` fail-closed
    `SystemExit` on non-mapping/hostile `env` and unexpected trial-sign errors.
  - #3688 [P2]: `_dispatch()` case-insensitive normalization of
    `scheduled_ids`, `deferred_ordinary`, and `suppressed_duplicates` so
    uppercase/mixed-case deferred UUIDs are never dispatched during
    serious-event mode and scheduled rows are never double-dispatched.
  - #3302 [P0]: canonical exact-`str` `tenant_id` enforcement across `beat()`
    and every internal worker organ/helper (defeating `CrossTenantStr`,
    `EvilUUID`, forged `object.__new__(uuid.UUID)`, and `HostileRepr`).
  - #3300 [P1]: `FlipTz` single-`utcoffset()` snapshot, extreme-offset
    `OverflowError` -> `ValueError`, `FalsyDatetime` `is None` preservation in
    `beat()` and `_dispatch()`, and `FlipModelTuple` rejection in
    `assemble_understanding()`.
  - #3303 [P1]: `_terminal()`, `_corrected()`, `_verdict_errors()`,
    `_current_machine_selection()`, `understanding_gaps()`, `_ingredients()`,
    `assemble_understanding()`, and `durable_health()` never leak an open
    `IDLE -> INTRANS` transaction on `autocommit=False` connections.

Fictional data only (`example.edu`, `+12015550172`).
"""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone, tzinfo
import os
import pathlib
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.proof.verify import VerifyResult  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = "00000000-0000-4000-8000-000000560001"
T2 = "00000000-0000-4000-8000-000000560002"
CARD_1 = "00000000-0000-4000-8000-00000056c001"
OUTBOX_1 = "00000000-0000-4000-8000-000000560b01"
OUTBOX_2 = "00000000-0000-4000-8000-000000560b02"
OUTBOX_3 = "00000000-0000-4000-8000-000000560b03"
OUTBOX_4 = "00000000-0000-4000-8000-000000560b04"
MODE_1 = "00000000-0000-4000-8000-00000056e001"
NOW = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)
FAKE_PG_URL = "postgresql://fictional@127.0.0.1:5432/fictional"


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile repr leaked secret-token-56y")

    def __str__(self) -> str:
        raise RuntimeError("hostile str leaked secret-token-56y")


class _CrossTenantStr(str):
    def __new__(cls, raw: str, *, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(uuid.UUID):
    _SPOOF = T1

    def __str__(self) -> str:
        return self._SPOOF


class _StrSubclass(str):
    pass


class _FalsyCallable:
    def __init__(self, result="fictional-ok"):
        self.calls: list[tuple] = []
        self._result = result

    def __bool__(self) -> bool:
        return False

    def __len__(self) -> int:
        return 0

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return self._result


class _FalsyDatetime(datetime):
    def __bool__(self) -> bool:
        return False


class _FlipTz(tzinfo):
    """Returns a valid UTC offset on the 1st call and flips to None or raises on the 2nd."""

    def __init__(self, *, second_raises: bool = False):
        self.calls = 0
        self._second_raises = second_raises

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=-5)
        if self._second_raises:
            raise RuntimeError("FlipTz exploded on second utcoffset()")
        return None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _FlipModelTuple(tuple):
    """Tuple subclass that returns valid strings during validation and flips later."""

    def __new__(cls):
        return super().__new__(cls, ("model-a", "v1"))

    def __init__(self):
        self._reads = 0

    def __getitem__(self, idx):
        self._reads += 1
        if self._reads > 2:
            return "evil-model-flipped"
        return super().__getitem__(idx)


class _EqSpoofMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return True


class _TxStatusSpoof(metaclass=_EqSpoofMeta):
    def __eq__(self, other):
        return True


class _SpoofedOSError(ValueError):
    @property
    def __class__(self):
        return OSError


class _FakeCursor:
    def __init__(self, conn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=()):
        self._conn.sqls.append((sql, params))
        if self._conn.autocommit is False and self._conn._tx_status is TransactionStatus.IDLE:
            self._conn._tx_status = TransactionStatus.INTRANS
        if "spine.current_tenant()" in sql:
            self._rows = [(self._conn.session_tenant,)]
        elif self._conn.query_handler is not None:
            self._rows = self._conn.query_handler(sql, params)
        else:
            self._rows = []

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StatefulConn:
    """Minimal stateful connection double tracking IDLE/INTRANS and transaction() calls."""

    def __init__(
        self,
        *,
        closed=False,
        broken=False,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        session_tenant: str = T1,
        query_handler=None,
    ):
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        self._tx_status = tx_status
        self.session_tenant = session_tenant
        self.query_handler = query_handler
        self.sqls: list[tuple] = []
        self.tx_entries: list[TransactionStatus] = []
        self.info = self._Info(self)

    class _Info:
        def __init__(self, outer):
            self._outer = outer

        @property
        def transaction_status(self):
            return self._outer._tx_status

    def cursor(self):
        return _FakeCursor(self)

    @contextmanager
    def transaction(self):
        entry_status = self._tx_status
        self.tx_entries.append(entry_status)
        self._tx_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            if entry_status is TransactionStatus.IDLE:
                self._tx_status = TransactionStatus.IDLE


class _MinimalConn:
    """Minimal offline stub without `.info`."""

    def __init__(self, *, closed=False, broken=False):
        self.closed = closed
        self.broken = broken
        self.sqls: list[tuple] = []

    def cursor(self):
        raise AssertionError("DB cursor must not be opened in this witness")


def _valid_understanding():
    return worker.Understanding(
        call=lambda *a, **kw: None,
        prompts_for=lambda *a, **kw: "prompt",
        model_for=lambda _s: ("fictional-model", "v1"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=lambda _n: "business_hours",
        health=mock.MagicMock(),
    )


def _patch_quiet_organs(tc: unittest.TestCase, *, skip: set[str] = frozenset()):
    mocks: dict[str, mock.MagicMock] = {}
    targets = {
        "_handoff": {},
        "_expire_serious_event_modes": [],
        "_understand": {"understood": 0, "recovered": 0, "drafted": 0, "to_a_human": 0, "failures": []},
        "_expire": {"expired": 0},
        "_dispatch": {"armed": 0, "dispatched": [], "refused": [], "released": []},
        "_sweep": {"opened": 0, "standing": 0, "refused": 0},
        "_retention_clock": {},
        "_seal": {"sealed": 0, "quarantined": 0, "anchored": 0, "anchoring": "unconfigured"},
        "_terminal": {"resolved": 0, "returned": 0, "held": []},
        "_route_ratified": {"routed": 0, "drafted": 0, "unclaimed": 0, "failures": []},
        "_draft_work_orders": {
            "drafted": 0, "in_flight": 0, "push_failed": 0,
            "elevated_withheld": 0, "stranded": 0, "failures": [],
        },
        "sweep_stale": {},
        "_appeal_clock": {},
        "_record_request_clock": {},
        "_page_lane": {},
        "_member_code": {},
        "_mark_beat": None,
    }
    for name, rv in targets.items():
        if name in skip:
            continue
        mocks[name] = tc.enterContext(mock.patch.object(worker, name, return_value=rv))
    if "page_delivery" not in skip:
        mocks["page_delivery"] = tc.enterContext(
            mock.patch.object(page_delivery, "beat", return_value={})
        )
    return mocks


class TestIssue3689ConnHealthAndFatalWorld(unittest.TestCase):
    """[P1] #3689: fail-closed `_conn_is_dead` and BFS `_find_fatal_world_error`."""

    def test_conn_is_dead_none_and_non_false_flags_fail_closed(self):
        self.assertTrue(worker._conn_is_dead(None))
        for bad_val in (True, 1, 0, "yes", "no", None, mock.MagicMock()):
            with self.subTest(flag="closed", val=type(bad_val).__name__):
                self.assertTrue(worker._conn_is_dead(_MinimalConn(closed=bad_val, broken=False)))
            with self.subTest(flag="broken", val=type(bad_val).__name__):
                self.assertTrue(worker._conn_is_dead(_MinimalConn(closed=False, broken=bad_val)))

    def test_conn_is_dead_distinguishes_absent_attr_from_broken_descriptors(self):
        class _BareStub:
            pass

        self.assertFalse(worker._conn_is_dead(_BareStub()))
        self.assertFalse(worker._conn_is_dead(SimpleNamespace()))
        self.assertFalse(worker._conn_is_dead(_MinimalConn(closed=False, broken=False)))

        class _PropClosedAttrErr:
            @property
            def closed(self):
                raise AttributeError("broken closed property")

            broken = False

        class _PropBrokenAttrErr:
            closed = False

            @property
            def broken(self):
                raise AttributeError("broken broken property")

        class _PropInfoAttrErr:
            closed = False
            broken = False

            @property
            def info(self):
                raise AttributeError("broken info property")

        class _PropTxAttrErr:
            closed = False
            broken = False

            class _BadInfo:
                @property
                def transaction_status(self):
                    raise AttributeError("broken tx_status property")

            info = _BadInfo()

        class _PropRuntimeErr:
            @property
            def closed(self):
                raise RuntimeError("closed exploded")

        class _UninitializedSlotClosed:
            __slots__ = ("closed", "broken")

        class _CustomGetAttrBoom:
            def __getattr__(self, name):
                raise AttributeError(f"custom lookup failed for {name}")

        for label, bad_conn in (
            ("prop_closed_attr", _PropClosedAttrErr()),
            ("prop_broken_attr", _PropBrokenAttrErr()),
            ("prop_info_attr", _PropInfoAttrErr()),
            ("prop_tx_attr", _PropTxAttrErr()),
            ("prop_runtime", _PropRuntimeErr()),
            ("uninit_slot_closed", _UninitializedSlotClosed()),
            ("custom_getattr_boom", _CustomGetAttrBoom()),
        ):
            with self.subTest(case=label):
                self.assertTrue(worker._conn_is_dead(bad_conn))

    def test_conn_is_dead_info_transaction_status_and_mock_rules(self):
        # Genuine IDLE / INTRANS are alive
        for ok_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            with self.subTest(ok_status=ok_status.name):
                conn = _StatefulConn(closed=False, broken=False, tx_status=ok_status)
                self.assertFalse(worker._conn_is_dead(conn))

        # INERROR / UNKNOWN / ACTIVE / info=None / missing tx_status / spoofers fail closed
        forged_tx = int.__new__(TransactionStatus, 0)
        for label, bad_conn in (
            ("inerror", _StatefulConn(tx_status=TransactionStatus.INERROR)),
            ("unknown", _StatefulConn(tx_status=TransactionStatus.UNKNOWN)),
            ("active", _StatefulConn(tx_status=TransactionStatus.ACTIVE)),
            ("raw_int_0", _StatefulConn(tx_status=0)),
            ("forged_tx_enum", _StatefulConn(tx_status=forged_tx)),
            ("eq_spoof_meta", _StatefulConn(tx_status=_TxStatusSpoof())),
            ("mock_leaf_on_non_mock_conn", _StatefulConn(tx_status=mock.MagicMock())),
            ("info_none", SimpleNamespace(closed=False, broken=False, info=None)),
            ("info_missing_tx", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace())),
        ):
            with self.subTest(case=label):
                self.assertTrue(worker._conn_is_dead(bad_conn))

        # Genuine NonCallableMock / MagicMock connections are alive with mock leaves
        self.assertFalse(worker._conn_is_dead(mock.MagicMock()))
        self.assertFalse(worker._conn_is_dead(mock.MagicMock(closed=False)))
        self.assertFalse(worker._conn_is_dead(mock.NonCallableMock()))
        # But explicit dead/INERROR states on a mock connection STILL fail closed
        self.assertTrue(worker._conn_is_dead(mock.MagicMock(closed=True)))
        self.assertTrue(worker._conn_is_dead(mock.MagicMock(broken=True)))
        self.assertTrue(worker._conn_is_dead(mock.MagicMock(closed=1)))
        bad_mock = mock.MagicMock(closed=False, broken=False)
        bad_mock.info.transaction_status = TransactionStatus.INERROR
        self.assertTrue(worker._conn_is_dead(bad_mock))

    def test_beat_aborts_when_conn_enters_inerror_mid_beat(self):
        conn = _StatefulConn(autocommit=True, tx_status=TransactionStatus.IDLE)
        mocks = _patch_quiet_organs(self, skip={"_expire"})

        def _poison_tx(*_a, **_kw):
            conn._tx_status = TransactionStatus.INERROR
            raise RuntimeError("query failed leaving INERROR")

        with mock.patch.object(worker, "_expire", side_effect=_poison_tx):
            with self.assertRaises(psycopg.OperationalError):
                worker.beat(conn, tenant_id=T1, now=NOW)
        mocks["_sweep"].assert_not_called()

    def test_find_fatal_world_error_walks_context_exception_groups_cycles_and_defeats_spoof(self):
        # 1. Implicit __context__ (no `from`)
        captured_ctx: RuntimeError | None = None
        try:
            try:
                raise OSError("implicit context io fault")
            except OSError:
                raise RuntimeError("wrapped without from")
        except RuntimeError as outer_ctx:
            captured_ctx = outer_ctx
            found = worker._find_fatal_world_error(outer_ctx)
        self.assertIsInstance(found, OSError)
        self.assertEqual(str(found), "implicit context io fault")

        # 2. ExceptionGroup & nested BaseExceptionGroup
        inner_oom = MemoryError("nested oom")
        eg = BaseExceptionGroup(
            "outer",
            [
                ValueError("benign"),
                ExceptionGroup("inner", [KeyError("k"), inner_oom]),
            ],
        )
        self.assertIs(worker._find_fatal_world_error(eg), inner_oom)

        # 3. Cycle across __cause__ and __context__ terminates cleanly
        e1 = ValueError("e1")
        e2 = RuntimeError("e2")
        e1.__cause__ = e2
        e2.__context__ = e1
        self.assertIsNone(worker._find_fatal_world_error(e1))

        # 4. @property __class__ -> OSError spoofing is defeated!
        spoofed = _SpoofedOSError("spoofed class property")
        self.assertTrue(isinstance(spoofed, OSError))  # proves spoof fools isinstance()
        self.assertIsNone(worker._find_fatal_world_error(spoofed))

        # 5. beat() escalates __context__ and ExceptionGroup, isolates spoofed ValueError
        conn1 = _MinimalConn()
        mocks1 = _patch_quiet_organs(self, skip={"_expire"})
        with mock.patch.object(worker, "_expire", side_effect=captured_ctx):
            with self.assertRaises(OSError):
                worker.beat(conn1, tenant_id=T1, now=NOW)
        mocks1["_sweep"].assert_not_called()

        conn2 = _MinimalConn()
        mocks2 = _patch_quiet_organs(self, skip={"_expire"})
        eg_exc = ExceptionGroup("eg", [ValueError("x"), OSError("eg-io")])
        with mock.patch.object(worker, "_expire", side_effect=eg_exc):
            with self.assertRaises(OSError):
                worker.beat(conn2, tenant_id=T1, now=NOW)
        mocks2["_sweep"].assert_not_called()

        conn3 = _MinimalConn()
        mocks3 = _patch_quiet_organs(self, skip={"_expire"})
        with mock.patch.object(worker, "_expire", side_effect=spoofed):
            out = worker.beat(conn3, tenant_id=T1, now=NOW)
        self.assertIn("lifecycle", out["errors"])
        mocks3["_sweep"].assert_called_once()


class TestIssue3690DeliverPagesUnderstandingSigner(unittest.TestCase):
    """[P1] #3690: `deliver_pages` literal `.clock` (F10-safe), `beat` understanding,
    `assemble_understanding` exact tuple + single-read DB URL, `assemble_signer` fail-closed."""

    def test_deliver_pages_broken_attr_property_propagates_per_f10_while_absent_falls_back(self):
        class _BudgetPropAttrErr:
            @property
            def clock(self):
                raise AttributeError("clock property failed")

            def spent(self):
                return False

        class _BudgetUninitSlot:
            __slots__ = ("clock",)

            def spent(self):
                return False

        for bad_budget in (_BudgetPropAttrErr(), _BudgetUninitSlot()):
            with self.subTest(budget=type(bad_budget).__name__):
                conn = _MinimalConn()
                _patch_quiet_organs(self, skip={"page_delivery"})
                seen = []
                with mock.patch.object(
                    page_delivery, "beat",
                    side_effect=lambda *a, **kw: seen.append(kw) or {"sent": 1},
                ):
                    out = worker.beat(conn, tenant_id=T1, now=NOW, send_budget=bad_budget)
                self.assertIn("page_delivery", out["errors"])
                self.assertIn("AttributeError", out["errors"]["page_delivery"])
                self.assertEqual(seen, [])

        # Genuinely absent .clock falls back to time.monotonic
        class _BudgetNoClock:
            def spent(self):
                return False

        conn_ok = _MinimalConn()
        _patch_quiet_organs(self, skip={"page_delivery"})
        seen_ok = []
        with mock.patch.object(
            page_delivery, "beat",
            side_effect=lambda *a, **kw: seen_ok.append(kw["judgment"]) or {"sent": 1},
        ):
            out_ok = worker.beat(conn_ok, tenant_id=T1, now=NOW, send_budget=_BudgetNoClock())
        self.assertEqual(out_ok["errors"], {})
        self.assertEqual(len(seen_ok), 2)
        self.assertIs(seen_ok[0]._clock, worker.time.monotonic)

    def test_beat_validates_all_understanding_fields_before_any_organ(self):
        base = _valid_understanding()._asdict()
        for field_name in ("call", "prompts_for", "model_for", "window_at"):
            with self.subTest(noncallable=field_name):
                bad = worker.Understanding(**{**base, field_name: "not-callable"})
                conn = _MinimalConn()
                with mock.patch.object(worker, "_handoff") as handoff_mock:
                    with self.assertRaises(TypeError):
                        worker.beat(conn, tenant_id=T1, understanding=bad, now=NOW)
                    handoff_mock.assert_not_called()

        for bad_rel in (None, "", "   ", "\u200b", "tax\nv1", "tax\u202ev1", _StrSubclass("tax/v1"), 42):
            with self.subTest(bad_release=bad_rel):
                bad = worker.Understanding(**{**base, "taxonomy_release": bad_rel})
                conn = _MinimalConn()
                with mock.patch.object(worker, "_handoff") as handoff_mock:
                    with self.assertRaises(ValueError):
                        worker.beat(conn, tenant_id=T1, understanding=bad, now=NOW)
                    handoff_mock.assert_not_called()

        class _HostileUnderstanding:
            @property
            def call(self):
                raise RuntimeError("boom")

        conn_h = _MinimalConn()
        with mock.patch.object(worker, "_handoff") as handoff_mock:
            with self.assertRaises(TypeError):
                worker.beat(conn_h, tenant_id=T1, understanding=_HostileUnderstanding(), now=NOW)
            handoff_mock.assert_not_called()

    def test_assemble_understanding_rejects_flip_tuple_and_bad_parts_and_reads_db_url_once(self):
        conn = _MinimalConn()
        # Reject FlipModelTuple subclass and invisible/multiline/subclass model parts
        for bad_model in (
            _FlipModelTuple(),
            ("only-one",),
            ("a", "b", "c"),
            ("   ", "v1"),
            ("\u200b", "v1"),
            ("model\nid", "v1"),
            ("model-id", "v1\u202e"),
            (_StrSubclass("model-id"), "v1"),
            ("model-id", _StrSubclass("v1")),
        ):
            with self.subTest(bad_model=type(bad_model).__name__):
                with (
                    mock.patch.dict(os.environ, {
                        "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                        "SPINE_DATABASE_URL": FAKE_PG_URL,
                    }),
                    mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
                    mock.patch.object(worker, "build_call") as build_mock,
                ):
                    with self.assertRaises(ValueError):
                        worker.assemble_understanding(
                            conn,
                            model=bad_model,
                            window_at=lambda _n: "business_hours",
                        )
                    build_mock.assert_not_called()

        # Single-read SPINE_DATABASE_URL: mutating/vanishing after 1st read must NOT crash or split!
        class _SingleReadEnv(Mapping):
            def __init__(self):
                self.db_url_reads = 0
                self._data = {
                    "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                    "SPINE_DATABASE_URL": FAKE_PG_URL,
                }

            def __getitem__(self, key):
                if key == "SPINE_DATABASE_URL":
                    self.db_url_reads += 1
                    if self.db_url_reads > 1:
                        raise KeyError("SPINE_DATABASE_URL vanished on second read!")
                return self._data[key]

            def __iter__(self):
                return iter(self._data)

            def __len__(self):
                return len(self._data)

        single_env = _SingleReadEnv()
        seen_dsns: list[str] = []
        with (
            mock.patch.object(worker.os, "environ", single_env),
            mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
            mock.patch.object(worker, "build_call", return_value=lambda *a, **kw: None),
            mock.patch.object(
                worker, "durable_health",
                side_effect=lambda dsn, _c: seen_dsns.append(dsn) or mock.MagicMock(),
            ),
        ):
            mind = worker.assemble_understanding(
                conn,
                model=("fictional-model", "v1"),
                window_at=lambda _n: "business_hours",
                host="127.0.0.1",
                port=1,
            )
        self.assertIsNotNone(mind)
        self.assertEqual(single_env.db_url_reads, 1)
        self.assertEqual(seen_dsns, [FAKE_PG_URL])
        self.assertIs(type(mind.model_for("u1")), tuple)
        self.assertEqual(mind.model_for("u1"), ("fictional-model", "v1"))

    def test_assemble_signer_fails_closed_with_system_exit_on_hostile_env_and_trial_errors(self):
        for bad_env in (None, 123, ["SPINE_LOCAL_TSA_DIR"], object()):
            with self.subTest(bad_env=type(bad_env).__name__):
                with self.assertRaises(SystemExit):
                    worker.assemble_signer(bad_env)

        class _ExplodingEnv(Mapping):
            def __getitem__(self, key):
                raise RuntimeError("hostile env getitem")

            def get(self, key, default=None):
                raise RuntimeError("hostile env get")

            def __iter__(self):
                return iter(())

            def __len__(self):
                return 0

        with self.assertRaises(SystemExit):
            worker.assemble_signer(_ExplodingEnv())

        # Unexpected exception from local_tsa_signer or trial sign -> SystemExit (never raw RuntimeError)
        tsa_dir = tempfile.mkdtemp(prefix="libration-w56y-tsa-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)

        with mock.patch.object(worker, "local_tsa_signer", side_effect=RuntimeError("init boom")):
            with self.assertRaises(SystemExit):
                worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa_dir})

        def _exploding_reply(_q):
            raise RuntimeError("trial sign unexpected runtime error")

        with mock.patch.object(worker, "local_tsa_signer", return_value=_exploding_reply):
            with self.assertRaises(SystemExit) as ctx:
                worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa_dir})
        self.assertIn("RuntimeError", str(ctx.exception))
        self.assertNotIn("trial sign unexpected runtime error", str(ctx.exception))


class TestIssue3688DispatchCaseInsensitiveSE(unittest.TestCase):
    """[P2] #3688: `_dispatch()` case-insensitive scheduled/deferred/suppressed sets."""

    def test_dispatch_excludes_uppercase_deferred_and_deduplicates_scheduled_case_insensitively(self):
        se_batch = SimpleNamespace(
            mode_applied=True,
            serious_event_mode_id=MODE_1,
            scheduled=(
                SimpleNamespace(outbox_id=OUTBOX_1.upper()),
                SimpleNamespace(outbox_id=OUTBOX_1.lower()),
                SimpleNamespace(outbox_id=OUTBOX_3.upper()),
            ),
            deferred_ordinary=(
                SimpleNamespace(outbox_id=OUTBOX_2.upper()),
            ),
            suppressed_duplicates=(
                SimpleNamespace(outbox_id=OUTBOX_3.lower()),
            ),
        )
        sent: list[str] = []
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(
                worker, "_pending_items",
                return_value=[OUTBOX_1.lower(), OUTBOX_2.lower(), OUTBOX_3.lower(), OUTBOX_4.lower()],
            ),
            mock.patch.object(
                worker, "run_send",
                side_effect=lambda _c, *, outbox_id, **_kw: sent.append(outbox_id) or {"outbox_id": outbox_id},
            ),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _MinimalConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-56y",
                send_clock=NOW,
            )
        # OUTBOX_1 sent ONCE (not duplicated by case mismatch), OUTBOX_2 deferred (never sent),
        # OUTBOX_3 suppressed (never sent), OUTBOX_4 orphan runs behind scheduled!
        self.assertEqual([s.lower() for s in sent], [OUTBOX_1, OUTBOX_4])


class TestIssue3302CrossTenantCanonicalization(unittest.TestCase):
    """[P0] #3302: canonical exact-`str` `tenant_id` across `beat()` and internal organs."""

    @classmethod
    def setUpClass(cls):
        cls.tsa = tempfile.mkdtemp(prefix="libration-w56y-3302-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        cls.ca = pathlib.Path(cls.tsa, "ca.crt").read_bytes()

    def test_cross_tenant_str_and_evil_uuid_refused_at_beat_and_every_organ(self):
        bad_tenants = [
            ("CrossTenantStr", _CrossTenantStr(T2, spoof=T1)),
            ("EvilUUID", _EvilUUID(T2)),
            ("forged_uuid", object.__new__(uuid.UUID)),
            ("HostileRepr", _HostileRepr()),
            ("malformed", "not-a-uuid"),
        ]
        conn = _MinimalConn()
        und = _valid_understanding()
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    worker.beat(conn, tenant_id=bad_tid, now=NOW)
                with self.assertRaises(ValueError):
                    worker._understand(conn, tenant_id=bad_tid, understanding=und, now=NOW)
                with self.assertRaises(ValueError):
                    worker._expire(conn, tenant_id=bad_tid)
                with self.assertRaises(ValueError):
                    worker._dispatch(
                        conn, tenant_id=bad_tid, adapter=SimpleNamespace(wire="fake"),
                        claimant="w-1", send_clock=NOW,
                    )
                with self.assertRaises(ValueError):
                    worker._route_ratified(
                        conn, tenant_id=bad_tid, window_at=lambda _n: "business_hours", now=NOW,
                    )
                with self.assertRaises(ValueError):
                    worker._draft_work_orders(conn, tenant_id=bad_tid, now=NOW)
                with self.assertRaises(ValueError):
                    worker._seal(conn, tenant_id=bad_tid, sign=None)
                with self.assertRaises(ValueError):
                    worker._terminal(conn, tenant_id=bad_tid, sign=None, trusted_ca_pem=self.ca)
                with self.assertRaises(ValueError):
                    worker._handoff(conn, tenant_id=bad_tid, fake=None, claimant="w-1")
                with self.assertRaises(ValueError):
                    worker._sweep(conn, tenant_id=bad_tid, now=NOW)
                with self.assertRaises(ValueError):
                    worker._mark_beat(conn, tenant_id=bad_tid)
                with self.assertRaises(ValueError):
                    worker._card_intake_distress(conn, bad_tid, CARD_1)
                with self.assertRaises(ValueError):
                    worker._arm_approved(conn, tenant_id=bad_tid)
                with self.assertRaises(ValueError):
                    worker._pending_cards(conn, tenant_id=bad_tid, limit=5)
                with self.assertRaises(ValueError):
                    worker._pending_items(conn, tenant_id=bad_tid)
                with self.assertRaises(ValueError):
                    worker._corrected(conn, tenant_id=bad_tid)
                with self.assertRaises(ValueError):
                    worker._verdict_errors(conn, tenant_id=bad_tid)

    def test_beat_canonicalizes_valid_uppercase_and_uuid_tenant_id_to_exact_str(self):
        for raw_tid in (T1.upper(), f"{{{T1.upper()}}}", T1.replace("-", ""), uuid.UUID(T1)):
            with self.subTest(raw=type(raw_tid).__name__):
                conn = _MinimalConn()
                mocks = _patch_quiet_organs(self)
                out = worker.beat(conn, tenant_id=raw_tid, now=NOW)
                self.assertEqual(out["errors"], {})
                got_tid = mocks["_mark_beat"].call_args.kwargs["tenant_id"]
                self.assertIs(type(got_tid), str)
                self.assertEqual(got_tid, T1)


class TestIssue3300ClocksAndFalsyDatetime(unittest.TestCase):
    """[P1] #3300: `FlipTz` single read, `OverflowError` -> `ValueError`, `FalsyDatetime`."""

    def test_flip_tz_read_once_and_snapshotted_in_beat_and_dispatch(self):
        flip_now_tz = _FlipTz(second_raises=True)
        flip_send_tz = _FlipTz(second_raises=True)
        flip_now = datetime(2026, 12, 20, 7, 0, 0, tzinfo=flip_now_tz)
        flip_send = datetime(2026, 12, 20, 8, 0, 0, tzinfo=flip_send_tz)
        conn = _MinimalConn()
        mocks = _patch_quiet_organs(self)
        out = worker.beat(
            conn,
            tenant_id=T1,
            adapter=SimpleNamespace(wire="fake"),
            now=flip_now,
            send_clock=flip_send,
        )
        self.assertEqual(out["errors"], {})
        self.assertEqual(flip_now_tz.calls, 1)
        self.assertEqual(flip_send_tz.calls, 1)
        passed_now = mocks["_sweep"].call_args.kwargs["now"]
        passed_send = mocks["_dispatch"].call_args.kwargs["send_clock"]
        self.assertIs(type(passed_now), datetime)
        self.assertIs(passed_now.tzinfo, timezone.utc)
        self.assertEqual(passed_now, datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc))
        self.assertIs(type(passed_send), datetime)
        self.assertIs(passed_send.tzinfo, timezone.utc)
        self.assertEqual(passed_send, datetime(2026, 12, 20, 13, 0, 0, tzinfo=timezone.utc))

    def test_flip_tz_read_once_and_snapshotted_in_direct_dispatch(self):
        flip_direct_tz = _FlipTz(second_raises=True)
        flip_direct = datetime(2026, 12, 20, 8, 0, 0, tzinfo=flip_direct_tz)
        se_batch = SimpleNamespace(
            mode_applied=False, serious_event_mode_id=None,
            scheduled=(), deferred_ordinary=(), suppressed_duplicates=(),
        )
        seen_se_now: list[datetime] = []
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(
                worker, "prioritize_pending_dispatches",
                side_effect=lambda _c, *, tenant_id, now: seen_se_now.append(now) or se_batch,
            ),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _MinimalConn(), tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                claimant="w-1", send_clock=flip_direct,
            )
        self.assertEqual(flip_direct_tz.calls, 1)
        self.assertIs(seen_se_now[0].tzinfo, timezone.utc)
        self.assertEqual(seen_se_now[0], datetime(2026, 12, 20, 13, 0, 0, tzinfo=timezone.utc))

    def test_extreme_offset_overflow_and_non_datetime_raise_value_error(self):
        overflow_hi = datetime(9999, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=-5)))
        overflow_lo = datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=5)))
        naive = datetime(2026, 12, 20, 12, 0, 0)
        for bad_dt in (overflow_hi, overflow_lo, naive, "2026-12-20T12:00:00Z", date(2026, 12, 20), 123):
            with self.subTest(bad_dt=repr(bad_dt)):
                conn = _MinimalConn()
                with mock.patch.object(worker, "_handoff") as handoff_mock:
                    with self.assertRaises(ValueError):
                        worker.beat(conn, tenant_id=T1, send_clock=bad_dt, now=NOW)
                    with self.assertRaises(ValueError):
                        worker.beat(conn, tenant_id=T1, now=bad_dt)
                    handoff_mock.assert_not_called()
                with self.assertRaises(ValueError):
                    worker._dispatch(
                        conn, tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                        claimant="w-1", send_clock=bad_dt,
                    )

    def test_falsy_datetime_is_not_overwritten_by_wall_clock_in_beat_or_dispatch(self):
        falsy_now = _FalsyDatetime(2026, 6, 15, 9, 30, 0, tzinfo=timezone.utc)
        falsy_send = _FalsyDatetime(2026, 6, 15, 10, 45, 0, tzinfo=timezone.utc)
        self.assertFalse(bool(falsy_now))
        self.assertFalse(bool(falsy_send))

        conn = _MinimalConn()
        mocks = _patch_quiet_organs(self)
        with mock.patch.object(worker, "wall_clock", side_effect=AssertionError("wall_clock called!")):
            out = worker.beat(
                conn, tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                now=falsy_now, send_clock=falsy_send,
            )
        self.assertEqual(out["errors"], {})
        self.assertEqual(
            mocks["_sweep"].call_args.kwargs["now"],
            datetime(2026, 6, 15, 9, 30, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            mocks["_dispatch"].call_args.kwargs["send_clock"],
            datetime(2026, 6, 15, 10, 45, 0, tzinfo=timezone.utc),
        )

    def test_falsy_datetime_is_not_overwritten_in_direct_dispatch(self):
        falsy_send = _FalsyDatetime(2026, 6, 15, 10, 45, 0, tzinfo=timezone.utc)
        self.assertFalse(bool(falsy_send))
        se_batch = SimpleNamespace(
            mode_applied=False, serious_event_mode_id=None,
            scheduled=(), deferred_ordinary=(), suppressed_duplicates=(),
        )
        seen_now: list[datetime] = []
        with (
            mock.patch.object(worker, "wall_clock", side_effect=AssertionError("wall_clock called!")),
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(
                worker, "prioritize_pending_dispatches",
                side_effect=lambda _c, *, tenant_id, now: seen_now.append(now) or se_batch,
            ),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _MinimalConn(), tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                claimant="w-1", send_clock=falsy_send,
            )
        self.assertEqual(seen_now, [datetime(2026, 6, 15, 10, 45, 0, tzinfo=timezone.utc)])


class TestIssue3303IdleToIntransLeakPrevention(unittest.TestCase):
    """[P1] #3303: `_terminal()` and `_ingredients()`/`understanding_gaps()`/`durable_health()`
    never leak `IDLE -> INTRANS` on `autocommit=False` connections."""

    @classmethod
    def setUpClass(cls):
        cls.tsa = tempfile.mkdtemp(prefix="libration-w56y-3303-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        cls.ca = pathlib.Path(cls.tsa, "ca.crt").read_bytes()

    def test_terminal_keeps_conn_idle_before_verify_export_and_commit_action_and_on_early_return(self):
        # 1. Early return (no pending/returning/reentering/closing cards) must leave conn IDLE
        conn_empty = _StatefulConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        with (
            mock.patch.object(worker, "complete_recalls", return_value=0),
            mock.patch.object(worker.ride_back, "terminal_close_candidates", return_value={}),
        ):
            out_empty = worker._terminal(
                conn_empty, tenant_id=T1, sign=lambda q: b"sig", trusted_ca_pem=self.ca,
            )
        self.assertEqual(out_empty["resolved"], 0)
        self.assertIs(conn_empty.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(
            any("SET TRANSACTION READ ONLY" in sql for sql, _ in conn_empty.sqls),
            conn_empty.sqls,
        )

        # 2. Full path with active card -> verify_export_for_terminal_seal and commit_action MUST see IDLE!
        def _handler(sql, _params):
            if "FROM spine.cards WHERE tenant_id = %s AND base IN ('active', 'resolved_pending_proof')" in sql:
                return [(CARD_1, "active")]
            if "FROM spine.event_staging" in sql:
                return [(None,)]
            return []

        conn = _StatefulConn(
            autocommit=False, tx_status=TransactionStatus.IDLE, query_handler=_handler,
        )
        observed_status: dict[str, TransactionStatus] = {}

        def _fake_commit_action(c, tenant_id, card_id, action, *_a, **_kw):
            observed_status[f"commit:{action}"] = c.info.transaction_status

        def _fake_verify_export(c, *, tenant_id, card_id, trusted_ca_pem):
            observed_status["verify_export"] = c.info.transaction_status
            return VerifyResult(True, None, "ok"), "a" * 64, set()

        with (
            mock.patch.object(worker, "complete_recalls", return_value=0),
            mock.patch.object(worker.ride_back, "terminal_close_candidates", return_value={}),
            mock.patch.object(worker, "rest_holds", return_value=[]),
            mock.patch.object(worker, "commit_action", side_effect=_fake_commit_action),
            mock.patch.object(worker, "verify_export_for_terminal_seal", side_effect=_fake_verify_export),
            mock.patch.object(worker, "_seal", return_value={"sealed": 1}),
        ):
            out = worker._terminal(
                conn, tenant_id=T1, sign=lambda q: b"sig", trusted_ca_pem=self.ca,
            )
        self.assertEqual(out["resolved"], 1)
        self.assertIs(observed_status["commit:resolve_pending_proof"], TransactionStatus.IDLE)
        self.assertIs(observed_status["verify_export"], TransactionStatus.IDLE)
        self.assertIs(observed_status["commit:seal_proof"], TransactionStatus.IDLE)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_understanding_gaps_and_assemble_understanding_and_durable_health_leave_conn_idle(self):
        def _handler(sql, _params):
            if "FROM spine.releases" in sql:
                return [("issue-taxonomy/v0",)]
            return []

        conn = _StatefulConn(
            autocommit=False, tx_status=TransactionStatus.IDLE, query_handler=_handler,
        )
        with mock.patch.dict(os.environ, {
            "ANTHROPIC_API_KEY": "sk-fictional-test-key",
            "SPINE_DATABASE_URL": FAKE_PG_URL,
        }):
            gaps = worker.understanding_gaps(
                conn, model=("fictional-model", "v1"), window_at=lambda _n: "business_hours",
            )
        self.assertEqual(gaps, [])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(
            any("SET TRANSACTION READ ONLY" in sql for sql, _ in conn.sqls),
            conn.sqls,
        )

        # durable_health on autocommit=False IDLE leaves conn IDLE too
        conn2 = _StatefulConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        with mock.patch.object(
            worker, "health_provider",
            side_effect=lambda c: (c.cursor().execute("SELECT 1"), "anthropic")[1],
        ):
            breaker = worker.durable_health(FAKE_PG_URL, conn2)
        self.assertIsNotNone(breaker)
        self.assertIs(conn2.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(
            any("SET TRANSACTION READ ONLY" in sql for sql, _ in conn2.sqls),
            conn2.sqls,
        )

        # Caller-owned INTRANS connection is preserved without opening a nested READ ONLY tx
        conn_tx = _StatefulConn(
            autocommit=False, tx_status=TransactionStatus.INTRANS, query_handler=_handler,
        )
        with mock.patch.dict(os.environ, {
            "ANTHROPIC_API_KEY": "sk-fictional-test-key",
            "SPINE_DATABASE_URL": FAKE_PG_URL,
        }):
            gaps_tx = worker.understanding_gaps(
                conn_tx, model=("fictional-model", "v1"), window_at=lambda _n: "business_hours",
            )
        self.assertEqual(gaps_tx, [])
        self.assertIs(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_tx.tx_entries, [])


class _HideDirMeta(type):
    __hash__ = type.__hash__

    def __dir__(cls):
        return []


class _BoomDirMeta(type):
    __hash__ = type.__hash__

    def __dir__(cls):
        raise RuntimeError("hostile metaclass __dir__")


class _SpoofMockClass:
    """Non-mock connection spoofing `@property __class__ -> MagicMock` (M01)."""

    def __init__(self, *, closed=False, broken=False, info=None, has_info=False):
        self.closed = closed
        self.broken = broken
        if has_info:
            self.info = info

    @property
    def __class__(self):
        return mock.MagicMock


class _SpoofNonCallableMockClass:
    def __init__(self, *, closed=False, broken=False):
        self.closed = closed
        self.broken = broken

    @property
    def __class__(self):
        return mock.NonCallableMock


class _SpoofDatetimeClass:
    """Non-datetime object spoofing `@property __class__ -> datetime` (P1-4)."""

    tzinfo = timezone.utc

    def utcoffset(self):
        return timedelta(0)

    @property
    def __class__(self):
        return datetime


class _SpoofDictEnv:
    """Non-Mapping object WITH `.get()` spoofing `@property __class__ -> dict` (P2-2, M56)."""

    def get(self, key, default=None):
        return None

    @property
    def __class__(self):
        return dict


class _PlainEnvWithGet:
    """Non-Mapping object WITH `.get()` (M56)."""

    def get(self, key, default=None):
        return None


class _TimedeltaSub(timedelta):
    pass


class _CustomOffsetTz(tzinfo):
    def __init__(self, offset):
        self._offset = offset

    def utcoffset(self, dt):
        return self._offset

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "CUST"


class _SubDt24h(datetime):
    """Datetime subclass returning an exact +24h/-24h offset directly from
    `utcoffset()`, bypassing CPython's `tzinfo` range guard (kills M36)."""

    _OFFSET = timedelta(hours=24)

    def utcoffset(self):
        return self._OFFSET


class _SubDtNeg24h(_SubDt24h):
    _OFFSET = -timedelta(hours=24)


class _HostileFieldDatetime(datetime):
    """Datetime subclass overriding calendar/tzinfo properties to explode if read via attribute lookup (P1-4)."""

    @property
    def tzinfo(self):
        raise RuntimeError("hostile tzinfo property")

    @property
    def year(self):
        raise RuntimeError("hostile year property")

    @property
    def month(self):
        raise RuntimeError("hostile month property")

    @property
    def fold(self):
        raise RuntimeError("hostile fold property")


class _HostileValueError(ValueError):
    def __str__(self):
        raise RuntimeError("hostile ValueError.__str__")


class _HidingExceptionGroup(BaseExceptionGroup):
    @property
    def exceptions(self):
        return ()


class _HidingCauseError(RuntimeError):
    @property
    def __cause__(self):
        return None


class _HidingContextError(RuntimeError):
    @property
    def __context__(self):
        return None


class TestAttackerR1CuresAndMutantKillers(unittest.TestCase):
    """Red-first cures for Local Attacker 3d89df8c (4x [P1], 2x [P2], 29 mutants)."""

    @classmethod
    def setUpClass(cls):
        cls.tsa = tempfile.mkdtemp(prefix="libration-w56y-r1-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        cls.ca = pathlib.Path(cls.tsa, "ca.crt").read_bytes()

    def test_p1_1_assemble_signer_empty_and_hostile_value_error_raise_system_exit(self):
        for exc_factory in (
            lambda: ValueError(""),
            lambda: _HostileValueError("hidden"),
        ):
            with self.subTest(exc=type(exc_factory()).__name__):
                with mock.patch.object(
                    worker, "local_tsa_signer",
                    return_value=lambda _q, _f=exc_factory: (_ for _ in ()).throw(_f()),
                ):
                    with self.assertRaises(SystemExit) as ctx:
                        worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": self.tsa})
                self.assertIn(type(exc_factory()).__name__, str(ctx.exception))

    def test_p1_2_read_only_tx_if_idle_reads_conn_attrs_once_and_fails_closed(self):
        # Single-read counter spy: closed, broken, info, transaction_status read ONCE each!
        counts = {"closed": 0, "broken": 0, "info": 0, "tx": 0}

        class _CountingInfo:
            @property
            def transaction_status(self):
                counts["tx"] += 1
                if counts["tx"] > 1:
                    return TransactionStatus.INERROR
                return TransactionStatus.IDLE

        class _CountingConn:
            autocommit = True

            @property
            def closed(self):
                counts["closed"] += 1
                return False

            @property
            def broken(self):
                counts["broken"] += 1
                return False

            @property
            def info(self):
                counts["info"] += 1
                return _CountingInfo()

        with worker._read_only_tx_if_idle(_CountingConn()):
            pass
        self.assertEqual(counts, {"closed": 1, "broken": 1, "info": 1, "tx": 1})

        # M29, M30, M32: dead conn, invalid/unreadable autocommit, non-callable/unreadable transaction -> RuntimeError
        class _BadAutocommitProp:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @property
            def autocommit(self):
                raise RuntimeError("autocommit boom")

        class _UnsetAutocommitSlot:
            __slots__ = ("closed", "broken", "info", "autocommit")

            def __init__(self):
                self.closed = False
                self.broken = False
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _BadTxProp:
            closed = False
            broken = False
            autocommit = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @property
            def transaction(self):
                raise AttributeError("tx attr boom")

        class _UnsetTxSlot:
            __slots__ = ("closed", "broken", "info", "autocommit", "transaction")

            def __init__(self):
                self.closed = False
                self.broken = False
                self.autocommit = False
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        # Lightweight offline stubs without `.autocommit` (e.g. FictionalStore)
        # yield cleanly, while any broken descriptor/slot/non-bool fails closed.
        stub_no_ac = SimpleNamespace(
            closed=False, broken=False,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        )
        with worker._read_only_tx_if_idle(stub_no_ac):
            pass

        bad_conns = [
            ("none", None),
            ("dead_inerror", _StatefulConn(tx_status=TransactionStatus.INERROR)),
            ("autocommit_mock_nonmock", _StatefulConn(autocommit=mock.MagicMock())),
            ("autocommit_int_1", _StatefulConn(autocommit=1)),
            ("autocommit_none", _StatefulConn(autocommit=None)),
            ("autocommit_prop_boom", _BadAutocommitProp()),
            ("autocommit_unset_slot", _UnsetAutocommitSlot()),
            ("tx_noncallable", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE), transaction="not-callable")),
            ("tx_missing", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("tx_prop_boom", _BadTxProp()),
            ("tx_unset_slot", _UnsetTxSlot()),
        ]
        for label, bad_conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    with worker._read_only_tx_if_idle(bad_conn):
                        pass

    def test_p1_3_understand_wraps_graph_release_in_force_in_read_only_tx(self):
        conn = _StatefulConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        observed_in_walk: list[TransactionStatus] = []

        def _fake_graph_release(c):
            with c.cursor() as cur:
                cur.execute("SELECT release_id FROM spine.releases WHERE kind = 'graph'")
            return "graph/v1"

        def _fake_walk(c, **_kw):
            observed_in_walk.append(c.info.transaction_status)
            return {"route": "triage_review"}

        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                return_value=None,
            ),
            mock.patch.object(worker, "_pending_cards", return_value=[(CARD_1, ["report:1"])]),
            mock.patch.object(worker, "_recover_sealed_strand", return_value=False),
            mock.patch.object(worker, "graph_release_in_force", side_effect=_fake_graph_release),
            mock.patch.object(worker, "understand_and_route", side_effect=_fake_walk),
        ):
            rep = worker._understand(conn, tenant_id=T1, understanding=_valid_understanding(), now=NOW)
        self.assertEqual(rep["understood"], 1)
        self.assertEqual(observed_in_walk, [TransactionStatus.IDLE])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(any("SET TRANSACTION READ ONLY" in sql for sql, _ in conn.sqls), conn.sqls)

    def test_p1_4_and_m37_m38_validate_aware_clock_defeats_spoof_hostile_fields_and_bad_offsets(self):
        # @property __class__ -> datetime spoofing defeated!
        spoof_dt = _SpoofDatetimeClass()
        self.assertTrue(isinstance(spoof_dt, datetime))  # proves spoof fools isinstance()
        with self.assertRaises(ValueError):
            worker.beat(_MinimalConn(), tenant_id=T1, send_clock=spoof_dt, now=NOW)
        with self.assertRaises(ValueError):
            worker.beat(_MinimalConn(), tenant_id=T1, now=spoof_dt)
        with self.assertRaises(ValueError):
            worker._dispatch(
                _MinimalConn(), tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                claimant="w-1", send_clock=spoof_dt,
            )

        # Hostile calendar/tzinfo properties on datetime subclass bypassed via C descriptors
        hostile_dt = _HostileFieldDatetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)
        snap = worker._validate_aware_clock(hostile_dt, field="now")
        self.assertIs(type(snap), datetime)
        self.assertEqual(snap, datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc))

        # M37: timedelta subclass offset rejected
        dt_td_sub = datetime(2026, 12, 20, 12, 0, tzinfo=_CustomOffsetTz(_TimedeltaSub(hours=1)))
        with self.assertRaises(ValueError):
            worker._validate_aware_clock(dt_td_sub, field="send_clock")

        # M36/M38: exact +24h and -24h boundary offsets rejected (both via tzinfo and datetime subclass)
        for boundary in (timedelta(days=1), timedelta(days=-1)):
            with self.subTest(boundary=boundary):
                dt_edge = datetime(2026, 12, 20, 12, 0, tzinfo=_CustomOffsetTz(boundary))
                with self.assertRaises(ValueError):
                    worker._validate_aware_clock(dt_edge, field="send_clock")
        for sub_cls in (_SubDt24h, _SubDtNeg24h):
            with self.subTest(sub_dt=sub_cls.__name__):
                sub_dt = sub_cls(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
                with self.assertRaises(ValueError):
                    worker._validate_aware_clock(sub_dt, field="send_clock")
                with self.assertRaises(ValueError):
                    worker.beat(_MinimalConn(), tenant_id=T1, send_clock=sub_dt, now=NOW)
                with self.assertRaises(ValueError):
                    worker.beat(_MinimalConn(), tenant_id=T1, now=sub_dt)

    def test_p2_1_and_m45_m48_m51_dispatch_single_read_and_case_variants(self):
        # P2-1: outbox_id read ONCE per item in suppressed_duplicates and deferred_ordinary
        class _SingleReadOutboxItem:
            def __init__(self, oid: str):
                self._oid = oid
                self.reads = 0

            @property
            def outbox_id(self):
                self.reads += 1
                if self.reads > 1:
                    raise RuntimeError("outbox_id read more than once!")
                return self._oid

        sup_item = _SingleReadOutboxItem(OUTBOX_3.lower())
        def_item = _SingleReadOutboxItem(OUTBOX_2.lower())
        sch_item = _SingleReadOutboxItem(OUTBOX_1.lower())
        # M45/M48: _StrSubclass items must be ignored by exact `type(oid) is str`
        sub_sup_item = SimpleNamespace(outbox_id=_StrSubclass(OUTBOX_4.lower()))
        sub_def_item = SimpleNamespace(outbox_id=_StrSubclass(OUTBOX_4.lower()))

        se_batch = SimpleNamespace(
            mode_applied=True,
            serious_event_mode_id=MODE_1,
            scheduled=(sch_item,),
            deferred_ordinary=(def_item, sub_def_item),
            suppressed_duplicates=(sup_item, sub_sup_item),
        )
        sent: list[str] = []
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            # M49/M50/M51: _pending_items returns UPPERCASE/MIXED-CASE UUIDs!
            mock.patch.object(
                worker, "_pending_items",
                return_value=[OUTBOX_1.upper(), OUTBOX_2.upper(), OUTBOX_3.upper(), OUTBOX_4.upper()],
            ),
            mock.patch.object(
                worker, "run_send",
                side_effect=lambda _c, *, outbox_id, **_kw: sent.append(outbox_id) or {"outbox_id": outbox_id},
            ),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _MinimalConn(), tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                claimant="w-1", send_clock=NOW,
            )
        self.assertEqual(sup_item.reads, 1)
        self.assertEqual(def_item.reads, 1)
        self.assertEqual(sch_item.reads, 1)
        # OUTBOX_1 scheduled once (uppercase pending deduped), OUTBOX_2 deferred (uppercase excluded),
        # OUTBOX_3 suppressed (uppercase excluded), OUTBOX_4 NOT suppressed/deferred by _StrSubclass!
        self.assertEqual([s.lower() for s in sent], [OUTBOX_1, OUTBOX_4])

    def test_p2_2_and_m56_assemble_signer_rejects_non_mapping_and_spoofed_dict_with_get(self):
        spoof_env = _SpoofDictEnv()
        self.assertTrue(isinstance(spoof_env, dict))  # proves spoof fools isinstance(env, Mapping)
        for bad_env in (spoof_env, _PlainEnvWithGet()):
            with self.subTest(bad_env=type(bad_env).__name__):
                with self.assertRaises(SystemExit):
                    worker.assemble_signer(bad_env)

    def test_m01_mock_class_spoofing_fails_closed(self):
        self.assertTrue(worker._conn_is_dead(_SpoofMockClass(closed=mock.MagicMock(), broken=False)))
        self.assertTrue(worker._conn_is_dead(_SpoofMockClass(closed=False, broken=mock.MagicMock())))
        self.assertTrue(worker._conn_is_dead(_SpoofMockClass(
            closed=False, broken=False,
            info=SimpleNamespace(transaction_status=mock.MagicMock()), has_info=True,
        )))
        self.assertTrue(worker._conn_is_dead(_SpoofNonCallableMockClass(closed=mock.MagicMock())))

    def test_m02_to_m14_isolated_slots_metaclass_dir_and_custom_getattr_readers(self):
        # 1. Isolated unset __slots__ + _HideDirMeta (hiding dir on metaclass) for EVERY checked attr
        class _SlotClosed(metaclass=_HideDirMeta):
            __slots__ = ("closed",)

        class _SlotBroken(metaclass=_HideDirMeta):
            __slots__ = ("broken",)

        class _SlotInfo(metaclass=_HideDirMeta):
            __slots__ = ("info",)

        class _SlotTx(metaclass=_HideDirMeta):
            __slots__ = ("transaction_status",)

        class _SlotClock(metaclass=_HideDirMeta):
            __slots__ = ("clock",)

        class _SlotSup(metaclass=_HideDirMeta):
            __slots__ = ("suppressed_duplicates",)

        self.assertTrue(worker._conn_is_dead(_SlotClosed()))
        self.assertTrue(worker._conn_is_dead(_SlotBroken()))
        self.assertTrue(worker._conn_is_dead(_SlotInfo()))
        self.assertTrue(worker._conn_is_dead(SimpleNamespace(closed=False, broken=False, info=_SlotTx())))
        with self.assertRaises(AttributeError):
            worker._read_attr_clock(_SlotClock())
        with self.assertRaises(AttributeError):
            worker._read_attr_suppressed_duplicates(_SlotSup())

        # 2. _BoomDirMeta with genuinely absent attrs must NOT crash (_TYPE_DIR bypasses metaclass __dir__)
        class _AbsentBoomDir(metaclass=_BoomDirMeta):
            pass

        self.assertFalse(worker._conn_is_dead(_AbsentBoomDir()))
        self.assertIs(worker._read_attr_clock(_AbsentBoomDir()), worker._UNSET)
        self.assertIs(worker._read_attr_suppressed_duplicates(_AbsentBoomDir()), worker._UNSET)

        # 3. Custom __getattr__ raising AttributeError fails closed on every reader
        class _CustomGA:
            def __getattr__(self, name):
                raise AttributeError(f"boom:{name}")

        self.assertTrue(worker._conn_is_dead(_CustomGA()))
        with self.assertRaises(AttributeError):
            worker._read_attr_clock(_CustomGA())
        with self.assertRaises(AttributeError):
            worker._read_attr_suppressed_duplicates(_CustomGA())

    def test_m25_m26_m28_find_fatal_world_reads_c_descriptors_past_hiding_properties(self):
        real_os = OSError("hidden fatal io")

        # M25: ExceptionGroup subclass hiding .exceptions via @property
        eg = _HidingExceptionGroup("hide-eg", [ValueError("v"), real_os])
        self.assertEqual(eg.exceptions, ())
        self.assertIs(worker._find_fatal_world_error(eg), real_os)

        # M26: Exception subclass hiding __cause__ via @property
        try:
            raise _HidingCauseError("hide-cause") from real_os
        except _HidingCauseError as err_cause:
            self.assertIsNone(err_cause.__cause__)
            self.assertIs(worker._find_fatal_world_error(err_cause), real_os)

        # M28: Exception subclass hiding __context__ via @property
        try:
            try:
                raise real_os
            except OSError:
                raise _HidingContextError("hide-ctx")
        except _HidingContextError as err_ctx:
            self.assertIsNone(err_ctx.__context__)
            self.assertIs(worker._find_fatal_world_error(err_ctx), real_os)

    def test_m58_terminal_rest_holds_executes_sql_inside_read_only_tx_leaving_idle(self):
        def _handler(sql, _params):
            if "FROM spine.cards WHERE tenant_id = %s AND base IN ('active', 'resolved_pending_proof')" in sql:
                return [(CARD_1, "active")]
            return []

        conn = _StatefulConn(autocommit=False, tx_status=TransactionStatus.IDLE, query_handler=_handler)
        observed_before_commit: list[TransactionStatus] = []

        def _sql_rest_holds(cur, *, tenant_id, card_id):
            cur.execute("SELECT 1 FROM spine.notices WHERE card_id = %s", (card_id,))
            return []

        def _fake_commit(c, *_a, **_kw):
            observed_before_commit.append(c.info.transaction_status)

        with (
            mock.patch.object(worker, "complete_recalls", return_value=0),
            mock.patch.object(worker.ride_back, "terminal_close_candidates", return_value={}),
            mock.patch.object(worker, "rest_holds", side_effect=_sql_rest_holds),
            mock.patch.object(worker, "commit_action", side_effect=_fake_commit),
            mock.patch.object(
                worker, "verify_export_for_terminal_seal",
                return_value=(VerifyResult(True, None, "ok"), "b" * 64, set()),
            ),
            mock.patch.object(worker, "_seal", return_value={"sealed": 1}),
        ):
            out = worker._terminal(conn, tenant_id=T1, sign=lambda q: b"sig", trusted_ca_pem=self.ca)
        self.assertEqual(out["resolved"], 1)
        self.assertEqual(observed_before_commit, [TransactionStatus.IDLE, TransactionStatus.IDLE])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_m62_read_ingredients_model_none_exercises_route_and_price_inside_read_only_tx(self):
        def _handler(sql, _params):
            if "FROM spine.releases" in sql:
                return [("issue-taxonomy/v0",)]
            return []

        conn = _StatefulConn(autocommit=False, tx_status=TransactionStatus.IDLE, query_handler=_handler)
        route_obj = SimpleNamespace(provider="anthropic", model_id="fictional-m", model_version="v1")

        def _fake_route(c, *, step=None):
            with c.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.ai_model_routing")
            return route_obj

        def _fake_price(c, provider, model_id):
            with c.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.ai_model_prices")
            return (1, 1)

        with (
            mock.patch.dict(os.environ, {
                "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                "SPINE_DATABASE_URL": FAKE_PG_URL,
            }),
            mock.patch.object(worker, "route_in_force", side_effect=_fake_route),
            mock.patch.object(worker, "price_in_force", side_effect=_fake_price),
        ):
            gaps = worker.understanding_gaps(conn, model=None, window_at=lambda _n: "business_hours")
        self.assertEqual(gaps, [])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(conn.tx_entries), 1)
        self.assertTrue(any("SET TRANSACTION READ ONLY" in sql for sql, _ in conn.sqls), conn.sqls)

    def test_r3_assemble_understanding_malformed_model_preserves_pinned_substring(self):
        """Matches `test_living_loop.py:2268` pin: every bad model shape raises
        `ValueError` carrying `(model_id, model_version)`."""
        conn = _MinimalConn()
        for bad in ("ab", ("only-one",), ("model", ""), ("", "v1"), ("   ", "v1"), ["model", "v1"], _FlipModelTuple()):
            with self.subTest(model=type(bad).__name__ if isinstance(bad, _FlipModelTuple) else bad):
                with (
                    mock.patch.dict(os.environ, {
                        "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                        "SPINE_DATABASE_URL": FAKE_PG_URL,
                    }),
                    mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
                    mock.patch.object(worker, "build_call") as build_mock,
                ):
                    with self.assertRaises(ValueError) as ctx:
                        worker.assemble_understanding(
                            conn, model=bad, window_at=lambda _n: "business_hours",
                        )
                    self.assertIn("(model_id, model_version)", str(ctx.exception))
                    build_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
