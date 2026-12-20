"""Post-#3453 Worker Hardening (Batch 55K) — Zero-DB Unit Witnesses.

Covers all 7 `packages/spine/worker.py`-only issues:
  - #3475 [P1]: `_is_fatal_world(conn, exc)` across `organ()`, `_expire()`,
    `_sweep()`, `serious_event_expiry`, `_handoff()`, `_mark_beat`, and all
    inner organ loops (`_understand`, `_dispatch`, `_route_ratified`,
    `_draft_work_orders`, `_seal`, `_terminal`); exact-bool `closed`/`broken`
    checks (no truthy proxy false-aborts).
  - #3476 [P1]: `beat()`, `_seal()`, `_terminal()`, and `_checkpoint_over()`
    require exact non-empty `bytes` validated once via `anchor._validate_ca_pem`
    before any DB write (defeating `SplitCA(bytes)`, mutable `bytearray`,
    empty `b""`, non-`bytes`, and invalid PEM).
  - #3478 [P1]: `_close_quietly(conn)` guards all cleanup `conn.close()` calls
    in `_connect()`, `run_forever()` `finally`, and `main()` `finally`.
  - #3479 [P1]: `deliver_pages()` safe `.clock` fallback; `assemble_understanding()`,
    `_ingredients()`, and `beat()` falsy callable `prompts_for` preservation,
    callable enforcement on `window_at`/`prompts_for`, visible
    `SPINE_DATABASE_URL` gap; `assemble_signer()` exact `str` + no-NUL
    validation converting failures cleanly to `SystemExit`.
  - #3480 [P2]: `_ARM_SNAPSHOT_UUID`, `_ARM_OUTBOX_NOTICE_UUID`, and
    `_arm_approved()` SQL enforce `jsonb_typeof(...) = 'object'`, full PG
    whitespace `E' \\t\\r\\n\\v\\f'`, and strict non-joining `snapshot_id`
    refusal.
  - #3533 [P1]: Canon E9.2 serious-event mode mid-batch re-check per card in
    `_understand()` and `_draft_work_orders()`, and before `assess_and_draft()`.
  - #3534 [P1]: canonical `tenant_id` in `_connect()`/`main()` (defending
    against `CrossTenantStr`, forged `object.__new__(uuid.UUID)`, `HostileRepr`),
    `sign is None or callable(sign)` before DB mutations in `beat()`/`_seal()`/
    `_terminal()`, `require_visible_single_line` for explicit `claimant`, and
    `type(model).__name__` in `assemble_understanding()`.

Fictional data only (`example.edu`, `+12015550171`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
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

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = "00000000-0000-4000-8000-000000550001"
T2 = "00000000-0000-4000-8000-000000550002"
CARD_1 = "00000000-0000-4000-8000-00000055c001"
CARD_2 = "00000000-0000-4000-8000-00000055c002"
OUTBOX_1 = "00000000-0000-4000-8000-000000550b01"
OUTBOX_2 = "00000000-0000-4000-8000-000000550b02"
MODE_1 = "00000000-0000-4000-8000-00000055e001"
NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
FAKE_PG_URL = "postgresql://fictional@127.0.0.1:5432/fictional"


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile repr leaked secret-token-55k")

    def __str__(self) -> str:
        raise RuntimeError("hostile str leaked secret-token-55k")


class _CrossTenantStr(str):
    def __new__(cls, raw: str, *, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _StrSubclass(str):
    pass


class _UuidSubclass(uuid.UUID):
    pass


class _SplitCA(bytes):
    """`bytes` subclass whose raw C buffer is `CA_B` while `__bytes__()`
    returns `CA_A` (#3476)."""

    def __new__(cls, raw_b: bytes, logical_a: bytes):
        obj = super().__new__(cls, raw_b)
        obj._logical_a = logical_a
        return obj

    def __bytes__(self) -> bytes:
        return self._logical_a


class _FalsyCallable:
    def __init__(self):
        self.calls: list[tuple] = []

    def __bool__(self) -> bool:
        return False

    def __len__(self) -> int:
        return 0

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return "fictional-prompt"


class _FakeConn:
    """Minimal zero-DB connection stub with controllable `closed`/`broken`."""

    def __init__(self, *, closed=False, broken=False, close_error=None):
        self.closed = closed
        self.broken = broken
        self.close_error = close_error
        self.closed_calls = 0
        self.sqls: list[tuple[str, tuple]] = []

    def cursor(self):
        return _FakeCursor(self)

    def transaction(self):
        return _NoopCtx()

    def close(self):
        self.closed_calls += 1
        if self.close_error is not None:
            raise self.close_error


class _NoopCtx:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=()):
        self._conn.sqls.append((sql, tuple(params) if params is not None else ()))
        if "spine.current_tenant()" in sql:
            self._rows = [(T1,)]
        else:
            self._rows = []

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


def _patch_quiet_organs(case: unittest.TestCase, *, skip: set[str] | None = None):
    """Stub all `beat()` organs to no-op dicts except those named in `skip`."""
    skip = skip or set()
    defaults = {
        "_handoff": {},
        "_expire_serious_event_modes": [],
        "_understand": {},
        "_expire": {},
        "_dispatch": {},
        "_sweep": {},
        "_retention_clock": {},
        "_seal": {},
        "_terminal": {},
        "_route_ratified": {},
        "_draft_work_orders": {},
        "sweep_stale": {},
        "_appeal_clock": {},
        "_record_request_clock": {},
        "_page_lane": {},
        "_member_code": {},
        "_mark_beat": None,
        "_stop_requested": False,
    }
    mocks = {}
    for name, value in defaults.items():
        if name in skip:
            continue
        mocks[name] = case.enterContext(
            mock.patch.object(worker, name, return_value=value)
        )
    if "page_delivery" not in skip:
        mocks["page_delivery"] = case.enterContext(
            mock.patch.object(page_delivery, "beat", return_value={})
        )
    return mocks


class TestIssue3475FatalWorldAndTruthyClosed(unittest.TestCase):
    """[P1] #3475: `_is_fatal_world(conn, exc)` across `organ()` and every inner loop."""

    def test_organ_escalates_on_conn_broken_and_skips_later_organs(self):
        conn = _FakeConn(closed=False, broken=False)
        mocks = _patch_quiet_organs(self, skip={"_expire"})

        def _break_conn(*_a, **_kw):
            conn.broken = True
            raise RuntimeError("mid-organ transport fracture")

        with mock.patch.object(worker, "_expire", side_effect=_break_conn):
            with self.assertRaises(psycopg.OperationalError):
                worker.beat(conn, tenant_id=T1, now=NOW)
        mocks["_sweep"].assert_not_called()
        mocks["_seal"].assert_not_called()

    def test_organ_reraises_fatal_non_db_world_errors_verbatim(self):
        for exc in (
            psycopg.InterfaceError("closed cursor interface"),
            psycopg.InternalError("pg internal error"),
            OSError("disk full"),
            MemoryError("oom"),
        ):
            with self.subTest(exc=type(exc).__name__):
                conn = _FakeConn(closed=False, broken=False)
                mocks = _patch_quiet_organs(self, skip={"_expire"})
                with mock.patch.object(worker, "_expire", side_effect=exc):
                    with self.assertRaises(type(exc)) as ctx:
                        worker.beat(conn, tenant_id=T1, now=NOW)
                self.assertIs(ctx.exception, exc)
                mocks["_sweep"].assert_not_called()

    def test_truthy_non_bool_closed_proxy_does_not_abort_beat(self):
        # #3689: genuine NonCallableMock/MagicMock connections with mock leaves
        # stay alive; non-mock connections with non-False closed/broken fail closed.
        mock_conn = mock.MagicMock()
        mocks_ok = _patch_quiet_organs(self)
        out_ok = worker.beat(mock_conn, tenant_id=T1, now=NOW)
        self.assertEqual(out_ok["errors"], {})
        mocks_ok["_seal"].assert_called_once()
        mocks_ok["_mark_beat"].assert_called_once()

        for proxy in (1, "yes", mock.MagicMock()):
            with self.subTest(proxy=type(proxy).__name__):
                conn = _FakeConn(closed=proxy, broken=proxy)
                mocks = _patch_quiet_organs(self)
                with self.assertRaises(psycopg.OperationalError):
                    worker.beat(conn, tenant_id=T1, now=NOW)
                mocks["_seal"].assert_not_called()
                mocks["_mark_beat"].assert_not_called()

    def test_live_conn_operational_error_stays_isolated_organ_error(self):
        conn = _FakeConn(closed=False, broken=False)
        mocks = _patch_quiet_organs(self, skip={"_expire"})
        with mock.patch.object(
            worker, "_expire",
            side_effect=psycopg.errors.QueryCanceled("statement timeout"),
        ):
            out = worker.beat(conn, tenant_id=T1, now=NOW)
        self.assertIn("lifecycle", out["errors"])
        mocks["_sweep"].assert_called_once()
        mocks["_seal"].assert_called_once()

    def test_serious_event_expiry_handoff_and_mark_beat_escalate_fatal_world(self):
        # serious_event_expiry with conn.broken
        conn = _FakeConn(closed=False, broken=False)
        mocks = _patch_quiet_organs(self, skip={"_expire_serious_event_modes"})

        def _break_se(*_a, **_kw):
            conn.broken = True
            raise RuntimeError("broken during se expiry")

        with mock.patch.object(worker, "_expire_serious_event_modes", side_effect=_break_se):
            with self.assertRaises(psycopg.OperationalError):
                worker.beat(conn, tenant_id=T1, now=NOW)
        mocks["_expire"].assert_not_called()

        # serious_event_expiry with OSError
        conn2 = _FakeConn(closed=False, broken=False)
        mocks2 = _patch_quiet_organs(self, skip={"_expire_serious_event_modes"})
        with mock.patch.object(worker, "_expire_serious_event_modes", side_effect=OSError("io fail")):
            with self.assertRaises(OSError):
                worker.beat(conn2, tenant_id=T1, now=NOW)
        mocks2["_expire"].assert_not_called()

        # _mark_beat with MemoryError escapes beat()
        conn5 = _FakeConn(closed=False, broken=False)
        _patch_quiet_organs(self, skip={"_mark_beat"})
        with mock.patch.object(worker, "_mark_beat", side_effect=MemoryError("oom")):
            with self.assertRaises(MemoryError):
                worker.beat(conn5, tenant_id=T1, now=NOW)

    def test_handoff_escalates_on_broken_conn_and_preserves_partial_on_truthy_proxy(self):
        # _handoff with broken conn and non-empty report must re-raise, NOT _Partial
        conn3 = _FakeConn(closed=False, broken=False)

        def _handoff_break(_conn, *, tenant_id, fake, claimant, out):
            out["aged"] = 1
            conn3.broken = True
            raise RuntimeError("broken mid handoff")

        with mock.patch.object(worker, "sweep", side_effect=_handoff_break):
            with self.assertRaises(RuntimeError):
                worker._handoff(conn3, tenant_id=T1, fake=None, claimant="w-1")

        # #3689: genuine MagicMock conn with mock leaf preserves _Partial;
        # non-mock _FakeConn with non-False closed fails closed and re-raises.
        conn4_mock = mock.MagicMock(broken=False)

        def _handoff_live_err(_conn, *, tenant_id, fake, claimant, out):
            out["aged"] = 1
            raise ValueError("live error")

        with mock.patch.object(worker, "sweep", side_effect=_handoff_live_err):
            with self.assertRaises(worker._Partial):
                worker._handoff(conn4_mock, tenant_id=T1, fake=None, claimant="w-1")

        conn4_nonmock = _FakeConn(closed=mock.MagicMock(), broken=False)
        with mock.patch.object(worker, "sweep", side_effect=_handoff_live_err):
            with self.assertRaises(ValueError):
                worker._handoff(conn4_nonmock, tenant_id=T1, fake=None, claimant="w-1")

    def test_expire_and_sweep_reraise_fatal_world_even_with_prior_committed_work(self):
        conn = _FakeConn(closed=False, broken=False)
        # _expire: ride_back committed non-empty dict, expire_due_notices raises OSError
        with (
            mock.patch.object(worker.ride_back, "housekeep", return_value={"lapsed": 1}),
            mock.patch.object(worker, "expire_due_notices", side_effect=OSError("io")),
        ):
            with self.assertRaises(OSError):
                worker._expire(conn, tenant_id=T1)

        # _expire: ride_back itself raises InterfaceError
        with mock.patch.object(
            worker.ride_back, "housekeep", side_effect=psycopg.InterfaceError("if"),
        ):
            with self.assertRaises(psycopg.InterfaceError):
                worker._expire(conn, tenant_id=T1)

        # _sweep: observe_standing_notices returns {"enclosed": 1}, open_restore_reach_tasks raises InternalError
        with (
            mock.patch.object(worker, "observe_standing_notices", return_value={"enclosed": 1}),
            mock.patch.object(
                worker, "open_restore_reach_tasks",
                side_effect=psycopg.InternalError("internal"),
            ),
        ):
            with self.assertRaises(psycopg.InternalError):
                worker._sweep(conn, tenant_id=T1, now=NOW)

    def test_inner_organ_loops_stop_immediately_on_broken_or_fatal_world(self):
        # _understand inner loop (Card 1 breaks conn -> Card 2 never called)
        conn = _FakeConn(closed=False, broken=False)
        seen_cards: list[str] = []

        def _recover_break(_conn, *, tenant_id, card_id):
            seen_cards.append(card_id)
            conn.broken = True
            raise RuntimeError("broken in recover")

        und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for=lambda *a, **kw: "",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                return_value=None,
            ),
            mock.patch.object(
                worker, "_pending_cards",
                return_value=[(CARD_1, ["report:1"]), (CARD_2, ["report:2"])],
            ),
            mock.patch.object(worker, "_recover_sealed_strand", side_effect=_recover_break),
        ):
            with self.assertRaises(RuntimeError):
                worker._understand(conn, tenant_id=T1, understanding=und, now=NOW)
        self.assertEqual(seen_cards, [CARD_1])

        # _dispatch inner loop (Item 1 raises InterfaceError -> Item 2 never called)
        conn_d = _FakeConn(closed=False, broken=False)
        seen_outbox: list[str] = []

        def _send_if(_conn, *, outbox_id, **_kw):
            seen_outbox.append(outbox_id)
            raise psycopg.InterfaceError("if error")

        se_batch = SimpleNamespace(mode_applied=False, suppressed_duplicates=())
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_1, OUTBOX_2]),
            mock.patch.object(worker, "run_send", side_effect=_send_if),
        ):
            with self.assertRaises(psycopg.InterfaceError):
                worker._dispatch(
                    conn_d, tenant_id=T1, adapter=object(),
                    claimant="w-1", send_clock=NOW,
                )
        self.assertEqual(seen_outbox, [OUTBOX_1])

        # _route_ratified inner loop (Card 1 breaks conn -> Card 2 never called)
        conn_r = _FakeConn(closed=False, broken=False)
        seen_r: list[str] = []

        def _claims_break(_conn, *, tenant_id, card_id):
            seen_r.append(card_id)
            conn_r.broken = True
            raise RuntimeError("broken in ratified")

        class _RatCursor(_FakeCursor):
            def __init__(self, c):
                super().__init__(c)
                self._step = 0

            def execute(self, sql, params=()):
                self._step += 1
                if self._step == 1:
                    self._rows = [(CARD_1,), (CARD_2,)]
                else:
                    self._rows = [(0,)]

        with (
            mock.patch.object(conn_r, "cursor", return_value=_RatCursor(conn_r)),
            mock.patch.object(worker, "_ratified_claims", side_effect=_claims_break),
        ):
            with self.assertRaises(RuntimeError):
                worker._route_ratified(
                    conn_r, tenant_id=T1, window_at=lambda _n: "business_hours", now=NOW,
                )
        self.assertEqual(seen_r, [CARD_1])

        # _draft_work_orders inner loop (Card 1 raises OSError -> Card 2 never called)
        conn_w = _FakeConn(closed=False, broken=False)
        seen_w: list[str] = []

        def _wo_oserror(_conn, *, card_id, **_kw):
            seen_w.append(card_id)
            raise OSError("disk fail")

        class _WoCursor(_FakeCursor):
            def __init__(self, c):
                super().__init__(c)
                self._step = 0

            def execute(self, sql, params=()):
                self._step += 1
                if "spine.current_tenant()" in sql:
                    self._rows = [(T1,)]
                elif "SELECT c.card_id" in sql:
                    self._rows = [(CARD_1,), (CARD_2,)]
                else:
                    self._rows = [(0,)]

        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                return_value=None,
            ),
            mock.patch.object(conn_w, "cursor", return_value=_WoCursor(conn_w)),
            mock.patch.object(worker, "_card_is_elevated", return_value=False),
            mock.patch.object(worker, "draft_work_order", side_effect=_wo_oserror),
        ):
            with self.assertRaises(OSError):
                worker._draft_work_orders(conn_w, tenant_id=T1, now=NOW)
        self.assertEqual(seen_w, [CARD_1])

        # _seal re-raises fatal world error instead of wrapping in _Partial
        conn_s = _FakeConn(closed=False, broken=False)
        with (
            mock.patch.object(worker, "fold_staging", return_value={"sealed": 1}),
            mock.patch.object(worker, "_unanchored_cards", return_value=[CARD_1]),
            mock.patch.object(
                worker, "checkpoint_card",
                side_effect=psycopg.InterfaceError("broken during anchor"),
            ),
        ):
            with self.assertRaises(psycopg.InterfaceError):
                worker._seal(conn_s, tenant_id=T1, sign=lambda q: q)

        # _terminal verify_export_for_terminal_seal on broken conn MUST re-raise,
        # never fabricate a layer="export" hold!
        conn_t = _FakeConn(closed=False, broken=False)
        tsa_dir = tempfile.mkdtemp(prefix="libration-b55k-t-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)
        ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()

        class _TermCursor(_FakeCursor):
            def execute(self, sql, params=()):
                if "spine.current_tenant()" in sql:
                    self._rows = [(T1,)]
                elif "SELECT card_id::text, base FROM spine.cards" in sql:
                    self._rows = [(CARD_1, "resolved_pending_proof")]
                else:
                    self._rows = []

        def _verify_break(*_a, **_kw):
            conn_t.broken = True
            raise RuntimeError("dead conn during export")

        with (
            mock.patch.object(conn_t, "cursor", return_value=_TermCursor(conn_t)),
            mock.patch.object(worker, "complete_recalls", return_value=0),
            mock.patch.object(worker.ride_back, "terminal_close_candidates", return_value={}),
            mock.patch.object(worker, "_corrected", return_value={}),
            mock.patch.object(worker, "_verdict_errors", return_value=[]),
            mock.patch.object(worker, "verify_export_for_terminal_seal", side_effect=_verify_break),
        ):
            with self.assertRaises(RuntimeError):
                worker._terminal(conn_t, tenant_id=T1, sign=lambda q: q, trusted_ca_pem=ca_pem)

    def test_chained_fatal_world_errors_escape_partial_wrappers_and_organ(self):
        """[P2-2] #3475: `*Partial` wrapping a chained `_FATAL_WORLD_ERRORS`
        (direct or multi-hop `__cause__`, plus cycle safety) escapes `beat()`."""
        from contextlib import ExitStack
        from packages.spine import retention
        from packages.spine.escalation import AppealClockPartial
        from packages.spine.notify.restore_reach import RestoreReachPartial
        from packages.spine.paging import PageLanePartial

        def _quiet_in(stack: ExitStack, *, skip: set[str]):
            defaults = {
                "_handoff": {},
                "_expire_serious_event_modes": [],
                "_understand": {},
                "_expire": {},
                "_dispatch": {},
                "_sweep": {},
                "_retention_clock": {},
                "_seal": {},
                "_terminal": {},
                "_route_ratified": {},
                "_draft_work_orders": {},
                "sweep_stale": {},
                "_appeal_clock": {},
                "_record_request_clock": {},
                "_page_lane": {},
                "_member_code": {},
                "_mark_beat": None,
                "_stop_requested": False,
            }
            for name, val in defaults.items():
                if name not in skip:
                    stack.enter_context(mock.patch.object(worker, name, return_value=val))
            stack.enter_context(mock.patch.object(page_delivery, "beat", return_value={}))

        # 1. AppealClockPartial -> OSError (multi-hop) escapes _appeal_clock & beat()
        with ExitStack() as st:
            _quiet_in(st, skip={"_appeal_clock"})
            root_os = OSError("chained appeal io error")
            mid = RuntimeError("mid wrapper")
            mid.__cause__ = root_os
            ap_exc = AppealClockPartial({"escalated": 1}, "partial")
            ap_exc.__cause__ = mid
            st.enter_context(mock.patch.object(worker, "sweep_appeal_clocks", side_effect=ap_exc))
            with self.assertRaises(OSError) as ctx:
                worker.beat(_FakeConn(), tenant_id=T1, now=NOW)
            self.assertIs(ctx.exception, root_os)

        # 2. PageLanePartial -> InterfaceError escapes _page_lane & beat()
        with ExitStack() as st:
            _quiet_in(st, skip={"_page_lane"})
            root_if = psycopg.InterfaceError("chained page interface error")
            pl_exc = PageLanePartial({"paged": 1}, "partial")
            pl_exc.__cause__ = root_if
            st.enter_context(mock.patch.object(worker, "sweep_pages", side_effect=pl_exc))
            with self.assertRaises(psycopg.InterfaceError) as ctx2:
                worker.beat(
                    _FakeConn(), tenant_id=T1, window_at=lambda _n: "after_hours", now=NOW,
                )
            self.assertIs(ctx2.exception, root_if)

        # 3. RetentionSweepPartial -> InternalError escapes _retention_clock & beat()
        with ExitStack() as st:
            _quiet_in(st, skip={"_retention_clock"})
            root_int = psycopg.InternalError("chained retention internal error")
            ret_exc = retention.RetentionSweepPartial({"shredded": 1}, "partial")
            ret_exc.__cause__ = root_int
            st.enter_context(mock.patch.object(retention, "sweep_retention", side_effect=ret_exc))
            with self.assertRaises(psycopg.InternalError) as ctx3:
                worker.beat(_FakeConn(), tenant_id=T1, now=NOW)
            self.assertIs(ctx3.exception, root_int)

        # 4. RestoreReachPartial -> MemoryError escapes _sweep & beat()
        with ExitStack() as st:
            _quiet_in(st, skip={"_sweep"})
            root_mem = MemoryError("chained rr oom")
            rr_exc = RestoreReachPartial([], "partial", failed=1)
            rr_exc.__cause__ = root_mem
            st.enter_context(mock.patch.object(worker, "observe_standing_notices", return_value={}))
            st.enter_context(mock.patch.object(worker, "open_restore_reach_tasks", side_effect=rr_exc))
            with self.assertRaises(MemoryError) as ctx4:
                worker.beat(_FakeConn(), tenant_id=T1, now=NOW)
            self.assertIs(ctx4.exception, root_mem)

        # 5. Cyclic __cause__ chain without fatal world error terminates safely
        e1 = ValueError("cycle 1")
        e2 = RuntimeError("cycle 2")
        e1.__cause__ = e2
        e2.__cause__ = e1
        self.assertFalse(worker._is_fatal_world(_FakeConn(), e1))


class TestIssue3476TrustedCaPemHardening(unittest.TestCase):
    """[P1] #3476: exact non-empty PEM `bytes` validated once before any DB write."""

    @classmethod
    def setUpClass(cls):
        cls.tsa_a = tempfile.mkdtemp(prefix="libration-b55k-ca-a-")
        cls.tsa_b = tempfile.mkdtemp(prefix="libration-b55k-ca-b-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_a, True)
        cls.addClassCleanup(shutil.rmtree, cls.tsa_b, True)
        _generate_local_tsa(cls.tsa_a)
        _generate_local_tsa(cls.tsa_b)
        cls.ca_a = pathlib.Path(cls.tsa_a, "ca.crt").read_bytes()
        cls.ca_b = pathlib.Path(cls.tsa_b, "ca.crt").read_bytes()

    def _bad_cas(self):
        return [
            ("SplitCA(bytes)", _SplitCA(self.ca_b, self.ca_a)),
            ("bytearray", bytearray(self.ca_a)),
            ("memoryview", memoryview(self.ca_a)),
            ("empty_bytes", b""),
            ("str", self.ca_a.decode("ascii")),
            ("int", 42),
            ("non_pem_bytes", b"not a valid x509 certificate"),
        ]

    def test_beat_rejects_bad_trusted_ca_pem_before_any_organ_or_db_write(self):
        for label, bad_ca in self._bad_cas():
            with self.subTest(case=label):
                conn = _FakeConn()
                mocks = _patch_quiet_organs(self)
                with self.assertRaises(ValueError):
                    worker.beat(
                        conn, tenant_id=T1, sign=lambda q: q,
                        trusted_ca_pem=bad_ca, now=NOW,
                    )
                mocks["_handoff"].assert_not_called()
                mocks["_seal"].assert_not_called()
                mocks["_terminal"].assert_not_called()
                self.assertEqual(conn.sqls, [])

    def test_seal_rejects_bad_trusted_ca_pem_before_fold_staging(self):
        for label, bad_ca in self._bad_cas():
            with self.subTest(case=label):
                conn = _FakeConn()
                with mock.patch.object(worker, "fold_staging") as fold_mock:
                    with self.assertRaises(ValueError):
                        worker._seal(
                            conn, tenant_id=T1, sign=lambda q: q,
                            trusted_ca_pem=bad_ca,
                        )
                fold_mock.assert_not_called()

    def test_terminal_rejects_bad_or_none_trusted_ca_pem_before_complete_recalls(self):
        for label, bad_ca in [*self._bad_cas(), ("None", None)]:
            with self.subTest(case=label):
                conn = _FakeConn()
                with mock.patch.object(worker, "complete_recalls") as recalls_mock:
                    with self.assertRaises(ValueError):
                        worker._terminal(
                            conn, tenant_id=T1, sign=lambda q: q,
                            trusted_ca_pem=bad_ca,
                        )
                recalls_mock.assert_not_called()
                self.assertEqual(conn.sqls, [])

    def test_checkpoint_over_rejects_bad_or_none_trusted_ca_pem_before_sql(self):
        for label, bad_ca in [*self._bad_cas(), ("None", None)]:
            with self.subTest(case=label):
                conn = _FakeConn()
                with self.assertRaises(ValueError):
                    worker._checkpoint_over(
                        conn, tenant_id=T1, card_id=CARD_1,
                        trusted_ca_pem=bad_ca,
                    )
                self.assertEqual(conn.sqls, [])


class TestIssue3478CloseQuietly(unittest.TestCase):
    """[P1] #3478: cleanup `conn.close()` failures never mask WORLD errors or crash committed runs."""

    def test_connect_preserves_world_operational_error_when_close_fails(self):
        world_err = psycopg.OperationalError("server terminated connection")
        conn = _FakeConn(close_error=RuntimeError("close blew up"))

        class _FailCur(_FakeCursor):
            def execute(self, sql, params=()):
                raise world_err

        conn.cursor = lambda: _FailCur(conn)
        with mock.patch.object(worker.psycopg, "connect", return_value=conn):
            with self.assertRaises(psycopg.OperationalError) as ctx:
                worker._connect(FAKE_PG_URL, T1)
        self.assertIs(ctx.exception, world_err)
        self.assertEqual(conn.closed_calls, 1)

    def test_run_forever_once_returns_committed_beat_when_finally_close_fails(self):
        conn = _FakeConn(close_error=RuntimeError("close failed after commit"))
        expected = {"errors": {}, "chain": {"sealed": 1}}
        with (
            mock.patch.object(worker, "_connect", return_value=conn),
            mock.patch.object(worker, "beat", return_value=expected),
            mock.patch.object(worker, "_log_beat"),
        ):
            got = worker.run_forever(FAKE_PG_URL, tenant_id=T1, once=True)
        self.assertEqual(got, expected)
        self.assertEqual(conn.closed_calls, 1)

    def test_main_survives_close_errors_in_boot_finally_blocks(self):
        conn_w = _FakeConn(close_error=RuntimeError("window conn close failed"))
        conn_u = _FakeConn(close_error=RuntimeError("understanding conn close failed"))
        conns = iter([conn_w, conn_u])

        with (
            mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": FAKE_PG_URL,
                "SPINE_TENANT_ID": T1,
            }),
            mock.patch.object(worker, "assemble_wires", return_value=(None, "wires: off")),
            mock.patch.object(worker, "_install_signal_handlers"),
            mock.patch.object(worker, "assemble_signer", return_value=(None, "no signer")),
            mock.patch.object(worker, "_connect", side_effect=lambda *_a, **_kw: next(conns)),
            mock.patch.object(worker, "assemble_window", return_value=(None, "no window")),
            mock.patch.object(worker, "assemble_understanding", return_value=None),
            mock.patch.object(worker, "run_forever", return_value={"errors": {}}),
        ):
            rc = worker.main(["--once"])
        self.assertEqual(rc, 0)
        self.assertEqual(conn_w.closed_calls, 1)
        self.assertEqual(conn_u.closed_calls, 1)

    def test_main_does_not_mask_boot_error_when_finally_close_fails(self):
        conn_w = _FakeConn(close_error=RuntimeError("close mask"))
        boot_err = ValueError("real boot failure")
        with (
            mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": FAKE_PG_URL,
                "SPINE_TENANT_ID": T1,
            }),
            mock.patch.object(worker, "assemble_wires", return_value=(None, "wires: off")),
            mock.patch.object(worker, "_install_signal_handlers"),
            mock.patch.object(worker, "assemble_signer", return_value=(None, "no signer")),
            mock.patch.object(worker, "_connect", return_value=conn_w),
            mock.patch.object(worker, "assemble_window", side_effect=boot_err),
        ):
            with self.assertRaises(ValueError) as ctx:
                worker.main(["--once"])
        self.assertIs(ctx.exception, boot_err)
        self.assertEqual(conn_w.closed_calls, 1)


class TestIssue3479SeamAndSignerHardening(unittest.TestCase):
    """[P1] #3479: `send_budget.clock`, falsy/non-callable seams, `SPINE_DATABASE_URL`, `assemble_signer`."""

    def test_deliver_pages_handles_duck_typed_send_budget_without_or_noncallable_clock(self):
        class _BudgetNoClock:
            def spent(self) -> bool:
                return False

        class _BudgetBadClock:
            clock = "not-a-callable"

            def spent(self) -> bool:
                return False

        class _BudgetHostileClockRuntime:
            @property
            def clock(self):
                raise RuntimeError("hostile clock property exploded")

            def spent(self) -> bool:
                return False

        class _BudgetHostileClockOS:
            @property
            def clock(self):
                raise OSError("hostile clock OSError")

            def spent(self) -> bool:
                return False

        for budget in (
            _BudgetNoClock(),
            _BudgetBadClock(),
        ):
            with self.subTest(budget=type(budget).__name__):
                conn = _FakeConn()
                _patch_quiet_organs(self, skip={"page_delivery"})
                seen_judgments = []

                def _fake_pd_beat(_conn, *, tenant_id, wire, now, judgment):
                    seen_judgments.append(judgment)
                    return {"sent": 1}

                with mock.patch.object(page_delivery, "beat", side_effect=_fake_pd_beat):
                    out = worker.beat(
                        conn, tenant_id=T1, now=NOW, send_budget=budget,
                    )
                self.assertEqual(out["errors"], {}, out)
                self.assertEqual(len(seen_judgments), 2)
                self.assertIs(seen_judgments[0], seen_judgments[1])
                self.assertIs(seen_judgments[0]._clock, worker.time.monotonic)

        # Raising non-WORLD .clock property (F10 test_page_round_bound) fails
        # closed inside the page_delivery organ without aborting the beat.
        conn = _FakeConn()
        _patch_quiet_organs(self, skip={"page_delivery"})
        seen_judgments = []

        def _fake_pd_beat_unused(_conn, *, tenant_id, wire, now, judgment):
            seen_judgments.append(judgment)
            return {"sent": 1}

        with mock.patch.object(page_delivery, "beat", side_effect=_fake_pd_beat_unused):
            out = worker.beat(
                conn, tenant_id=T1, now=NOW, send_budget=_BudgetHostileClockRuntime(),
            )
        self.assertEqual(
            out["errors"].get("page_delivery"),
            "RuntimeError: hostile clock property exploded; "
            "RuntimeError: hostile clock property exploded",
        )
        self.assertEqual(seen_judgments, [])

        # Raising WORLD OSError from .clock propagates as fatal world fault
        # rather than silently falling back to time.monotonic.
        conn_os = _FakeConn()
        _patch_quiet_organs(self, skip={"page_delivery"})
        with mock.patch.object(page_delivery, "beat", side_effect=_fake_pd_beat_unused):
            with self.assertRaises(OSError):
                worker.beat(
                    conn_os, tenant_id=T1, now=NOW, send_budget=_BudgetHostileClockOS(),
                )
        self.assertEqual(seen_judgments, [])

    def test_assemble_understanding_preserves_falsy_callable_prompts_for(self):
        conn = _FakeConn()
        falsy_prompts = _FalsyCallable()
        with (
            mock.patch.dict(os.environ, {
                "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                "SPINE_DATABASE_URL": FAKE_PG_URL,
            }),
            mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
            mock.patch.object(worker, "build_call", return_value=lambda *a, **kw: None),
            mock.patch.object(worker, "durable_health", return_value=mock.MagicMock()),
        ):
            mind = worker.assemble_understanding(
                conn,
                model=("fictional-model", "v1"),
                prompts_for=falsy_prompts,
                window_at=lambda _n: "business_hours",
                host="127.0.0.1",
                port=1,
            )
        self.assertIsNotNone(mind)
        self.assertIs(mind.prompts_for, falsy_prompts)

    def test_noncallable_window_at_and_prompts_for_fail_closed(self):
        conn = _FakeConn()
        # _ingredients / understanding_gaps / assemble_understanding
        with self.assertRaises(TypeError):
            worker.understanding_gaps(conn, window_at="business_hours")
        with self.assertRaises(TypeError):
            worker.assemble_understanding(conn, window_at="business_hours")
        with self.assertRaises(TypeError):
            worker.assemble_understanding(
                conn, prompts_for="not-callable", window_at=lambda _n: "business_hours",
            )
        # beat() rejects non-callable window_at and non-callable understanding seams
        _patch_quiet_organs(self)
        with self.assertRaises(TypeError):
            worker.beat(conn, tenant_id=T1, window_at="business_hours", now=NOW)
        bad_und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for="not-callable",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with self.assertRaises(TypeError):
            worker.beat(conn, tenant_id=T1, understanding=bad_und, now=NOW)

    def test_understanding_gaps_and_assemble_require_visible_spine_database_url(self):
        conn = _FakeConn()
        for bad_url in (None, "", "   ", "\u200b"):
            with self.subTest(bad_url=bad_url):
                env = {"ANTHROPIC_API_KEY": "sk-fictional-test-key"}
                if bad_url is not None:
                    env["SPINE_DATABASE_URL"] = bad_url
                with (
                    mock.patch.dict(os.environ, env, clear=True),
                    mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
                    mock.patch.object(worker, "build_call") as build_mock,
                ):
                    gaps = worker.understanding_gaps(
                        conn,
                        model=("fictional-model", "v1"),
                        window_at=lambda _n: "business_hours",
                    )
                    self.assertIn("SPINE_DATABASE_URL", gaps)
                    self.assertIsNone(
                        worker.assemble_understanding(
                            conn,
                            model=("fictional-model", "v1"),
                            window_at=lambda _n: "business_hours",
                        )
                    )
                    build_mock.assert_not_called()

    def test_ingredients_rejects_non_str_env_values_for_key_and_database_url(self):
        """[P2-1] #3479: non-`str` values (`int`, `bytes`, `list`) in `os.environ`
        for `key_env` or `SPINE_DATABASE_URL` report as gaps without crashing or
        failing open."""
        conn = _FakeConn()
        for bad_val in (123, b"sk-fictional", ["a"], _StrSubclass("sk-fictional")):
            with self.subTest(bad_val=type(bad_val).__name__):
                fake_env = {
                    "ANTHROPIC_API_KEY": bad_val,
                    "SPINE_DATABASE_URL": bad_val,
                }
                with (
                    mock.patch.object(worker.os, "environ", fake_env),
                    mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
                ):
                    gaps = worker.understanding_gaps(
                        conn,
                        model=("fictional-model", "v1"),
                        window_at=lambda _n: "business_hours",
                    )
                self.assertIn("ANTHROPIC_API_KEY", gaps)
                self.assertIn("SPINE_DATABASE_URL", gaps)

    def test_assemble_signer_rejects_nul_and_non_str_paths_as_system_exit(self):
        tsa_dir = tempfile.mkdtemp(prefix="libration-b55k-sig-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)

        for label, env in (
            ("tsa_dir_bytes", {"SPINE_LOCAL_TSA_DIR": tsa_dir.encode()}),
            ("tsa_dir_nul", {"SPINE_LOCAL_TSA_DIR": tsa_dir + "\x00evil"}),
            ("tsa_dir_int", {"SPINE_LOCAL_TSA_DIR": 123}),
            ("tsa_dir_hostile", {"SPINE_LOCAL_TSA_DIR": _HostileRepr()}),
            ("tsa_dir_sub", {"SPINE_LOCAL_TSA_DIR": _StrSubclass(tsa_dir)}),
            ("ca_nul", {"SPINE_LOCAL_TSA_DIR": tsa_dir, "SPINE_TSA_CA": "/tmp/ca.crt\x00x"}),
            ("ca_bytes", {"SPINE_LOCAL_TSA_DIR": tsa_dir, "SPINE_TSA_CA": b"/tmp/ca.crt"}),
            ("ca_hostile", {"SPINE_LOCAL_TSA_DIR": tsa_dir, "SPINE_TSA_CA": _HostileRepr()}),
        ):
            with self.subTest(case=label):
                with self.assertRaises(SystemExit):
                    worker.assemble_signer(env)


class TestIssue3480ArmApprovedSqlHardening(unittest.TestCase):
    """[P2] #3480: `_arm_approved()` SQL trims `\\v`/`\\f`, checks JSONB object,
    and forbids non-joining `snapshot_id` fail-open."""

    def test_uuid_expressions_trim_full_pg_whitespace_and_require_jsonb_object(self):
        for expr_name, expr in (
            ("_ARM_SNAPSHOT_UUID", worker._ARM_SNAPSHOT_UUID),
            ("_ARM_OUTBOX_NOTICE_UUID", worker._ARM_OUTBOX_NOTICE_UUID),
        ):
            with self.subTest(expr=expr_name):
                self.assertIn(r"E' \t\r\n\v\f'", expr)
                self.assertIn("jsonb_typeof(", expr)
                self.assertIn("= 'object'", expr)

    def test_arm_approved_sql_requires_object_artifact_and_forbids_left_join_fail_open(self):
        conn = _FakeConn()
        worker._arm_approved(conn, tenant_id=T1, fictional_only=False)
        insert_sqls = [sql for sql, _ in conn.sqls if "INSERT INTO spine.outbox" in sql]
        self.assertEqual(len(insert_sqls), 1)
        sql = insert_sqls[0]
        self.assertIn("jsonb_typeof(ap.artifact) = 'object'", sql)
        self.assertNotIn("NOT COALESCE(s.harm_correction, FALSE)", sql)
        self.assertIn("NOT (ap.artifact ? 'snapshot_id')", sql)
        self.assertIn("s.snapshot_id IS NULL", sql)
        self.assertIn("s.snapshot_id IS NOT NULL AND NOT s.harm_correction", sql)


class TestIssue3533MidBatchSeriousEventSuspension(unittest.TestCase):
    """[P1] #3533: Canon E9.2 mid-batch serious-event mode re-checks."""

    def test_understand_suspends_before_assess_and_draft_and_before_card_2(self):
        conn = _FakeConn()
        se_live = SimpleNamespace(mode_id=MODE_1)
        se_state = {"live": None}

        def _check_se(*_a, **_kw):
            return se_state["live"]

        walk_calls: list[str] = []
        draft_calls: list[str] = []

        def _walk_side_effect(_conn, *, card_id, **_kw):
            walk_calls.append(card_id)
            # Campus-wide serious-event mode activates while Card 1 is understanding!
            se_state["live"] = se_live
            return {
                "route": "continue",
                "outcome": Assignment(
                    owner_ref="facilities-oncall@example.edu",
                    backups=(),
                    accepted_sla=timedelta(minutes=30),
                    ack_deadline=NOW + timedelta(minutes=30),
                    release_id="g/v1",
                    rule_path=(("rule", "r-1", "matched"),),
                ),
                "urgency": "routine",
                "safety_adjacent": False,
                "entities": ["hall-north"],
            }

        und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for=lambda *a, **kw: "",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                side_effect=_check_se,
            ),
            mock.patch.object(
                worker, "_pending_cards",
                return_value=[(CARD_1, ["report:1"]), (CARD_2, ["report:2"])],
            ),
            mock.patch.object(worker, "_recover_sealed_strand", return_value=False),
            mock.patch.object(worker, "graph_release_in_force", return_value="g/v1"),
            mock.patch.object(worker, "understand_and_route", side_effect=_walk_side_effect),
            mock.patch.object(worker, "_card_intake_distress", return_value=False),
            mock.patch.object(
                worker, "assess_and_draft",
                side_effect=lambda *a, **kw: (draft_calls.append(kw["card_id"]), {"notice_id": "n-1"})[1],
            ),
        ):
            report = worker._understand(conn, tenant_id=T1, understanding=und, now=NOW)
        self.assertEqual(walk_calls, [CARD_1])
        self.assertEqual(draft_calls, [])
        self.assertEqual(report["understood"], 1)
        self.assertEqual(report["drafted"], 0)
        self.assertEqual(report.get("suspended_by_serious_event_mode"), MODE_1)

    def test_understand_suspends_between_card_1_and_card_2(self):
        conn = _FakeConn()
        se_live = SimpleNamespace(mode_id=MODE_1)
        se_state = {"live": None}
        walk_calls: list[str] = []

        def _draft_then_activate(*_a, **kw):
            se_state["live"] = se_live
            return {"notice_id": "n-1"}

        und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for=lambda *a, **kw: "",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                side_effect=lambda *_a, **_kw: se_state["live"],
            ),
            mock.patch.object(
                worker, "_pending_cards",
                return_value=[(CARD_1, ["report:1"]), (CARD_2, ["report:2"])],
            ),
            mock.patch.object(worker, "_recover_sealed_strand", return_value=False),
            mock.patch.object(worker, "graph_release_in_force", return_value="g/v1"),
            mock.patch.object(
                worker, "understand_and_route",
                side_effect=lambda _c, *, card_id, **_kw: (
                    walk_calls.append(card_id),
                    {
                        "route": "continue",
                        "outcome": Assignment(
                            owner_ref="facilities-oncall@example.edu",
                            backups=(),
                            accepted_sla=timedelta(minutes=30),
                            ack_deadline=NOW + timedelta(minutes=30),
                            release_id="g/v1",
                            rule_path=(("rule", "r-1", "matched"),),
                        ),
                        "urgency": "routine",
                        "safety_adjacent": False,
                        "entities": ["hall-north"],
                    },
                )[1],
            ),
            mock.patch.object(worker, "_card_intake_distress", return_value=False),
            mock.patch.object(worker, "assess_and_draft", side_effect=_draft_then_activate),
        ):
            report = worker._understand(conn, tenant_id=T1, understanding=und, now=NOW)
        self.assertEqual(walk_calls, [CARD_1])
        self.assertEqual(report["understood"], 1)
        self.assertEqual(report["drafted"], 1)
        self.assertEqual(report.get("suspended_by_serious_event_mode"), MODE_1)

    def test_draft_work_orders_suspends_between_card_1_and_card_2(self):
        conn = _FakeConn()
        se_live = SimpleNamespace(mode_id=MODE_1)
        se_state = {"live": None}
        drafted_cards: list[str] = []

        class _WoCursor(_FakeCursor):
            def execute(self, sql, params=()):
                if "spine.current_tenant()" in sql:
                    self._rows = [(T1,)]
                elif "SELECT c.card_id" in sql:
                    self._rows = [(CARD_1,), (CARD_2,)]
                else:
                    self._rows = [(0,)]

        def _draft_wo(_conn, *, card_id, **_kw):
            drafted_cards.append(card_id)
            se_state["live"] = se_live
            return ("wo-1", "pushed")

        with (
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                side_effect=lambda *_a, **_kw: se_state["live"],
            ),
            mock.patch.object(conn, "cursor", return_value=_WoCursor(conn)),
            mock.patch.object(worker, "_card_is_elevated", return_value=False),
            mock.patch.object(worker, "draft_work_order", side_effect=_draft_wo),
        ):
            report = worker._draft_work_orders(conn, tenant_id=T1, now=NOW)
        self.assertEqual(drafted_cards, [CARD_1])
        self.assertEqual(report["drafted"], 1)
        self.assertEqual(report.get("suspended_by_serious_event_mode"), MODE_1)

    def test_production_beat_now_none_advances_se_clock_mid_batch(self):
        """[P1-1] #3533: when `beat(..., now=None)` runs in production, serious-event
        checks read a live UTC clock (not frozen beat-entry `T0`) so activation at
        `T0 + dt` mid-beat suspends remaining `_understand` and `_draft_work_orders`."""
        conn = _FakeConn()
        _patch_quiet_organs(self, skip={"_understand", "_draft_work_orders"})
        t0 = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
        clock = {"now": t0}
        activated_at: dict[str, datetime | None] = {"ts": None}
        se_seen_times: list[datetime] = []

        class _FakeDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return clock["now"]

        def _fake_active_se(_conn, *, tenant_id, now, scope_zone=None):
            se_seen_times.append(now)
            ts = activated_at["ts"]
            if ts is not None and ts <= now:
                return SimpleNamespace(mode_id=MODE_1)
            return None

        walk_calls: list[str] = []
        draft_calls: list[str] = []
        wo_calls: list[str] = []

        def _walk_and_advance(_conn, *, card_id, **_kw):
            walk_calls.append(card_id)
            # Advance wall clock strictly past beat start T0 and activate SE mode at T0+15s!
            clock["now"] = t0 + timedelta(seconds=15)
            activated_at["ts"] = t0 + timedelta(seconds=15)
            return {
                "route": "continue",
                "outcome": Assignment(
                    owner_ref="facilities-oncall@example.edu",
                    backups=(),
                    accepted_sla=timedelta(minutes=30),
                    ack_deadline=t0 + timedelta(minutes=30),
                    release_id="g/v1",
                    rule_path=(("rule", "r-1", "matched"),),
                ),
                "urgency": "routine",
                "safety_adjacent": False,
                "entities": ["hall-north"],
            }

        class _WoCursor(_FakeCursor):
            def execute(self, sql, params=()):
                if "spine.current_tenant()" in sql:
                    self._rows = [(T1,)]
                elif "SELECT c.card_id" in sql:
                    self._rows = [(CARD_1,), (CARD_2,)]
                else:
                    self._rows = [(0,)]

        und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for=lambda *a, **kw: "",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with (
            mock.patch.object(worker, "datetime", _FakeDatetime),
            mock.patch(
                "packages.spine.notify.serious_event.active_serious_event_mode",
                side_effect=_fake_active_se,
            ),
            mock.patch.object(
                worker, "_pending_cards",
                return_value=[(CARD_1, ["report:1"]), (CARD_2, ["report:2"])],
            ),
            mock.patch.object(worker, "_recover_sealed_strand", return_value=False),
            mock.patch.object(worker, "graph_release_in_force", return_value="g/v1"),
            mock.patch.object(worker, "understand_and_route", side_effect=_walk_and_advance),
            mock.patch.object(worker, "_card_intake_distress", return_value=False),
            mock.patch.object(
                worker, "assess_and_draft",
                side_effect=lambda *a, **kw: (draft_calls.append(kw["card_id"]), {"notice_id": "n-1"})[1],
            ),
            mock.patch.object(conn, "cursor", return_value=_WoCursor(conn)),
            mock.patch.object(worker, "_card_is_elevated", return_value=False),
            mock.patch.object(
                worker, "draft_work_order",
                side_effect=lambda *a, **kw: (wo_calls.append(kw["card_id"]), ("wo-1", "pushed"))[1],
            ),
        ):
            out = worker.beat(conn, tenant_id=T1, understanding=und, now=None)

        self.assertEqual(walk_calls, [CARD_1])
        self.assertEqual(draft_calls, [])
        self.assertEqual(out["understanding"]["understood"], 1)
        self.assertEqual(out["understanding"]["drafted"], 0)
        self.assertEqual(out["understanding"].get("suspended_by_serious_event_mode"), MODE_1)
        self.assertEqual(wo_calls, [])
        self.assertEqual(out["workorder"].get("suspended_by_serious_event_mode"), MODE_1)
        self.assertTrue(any(ts > t0 for ts in se_seen_times), se_seen_times)


class TestIssue3534ConnectSignerClaimantHostileRepr(unittest.TestCase):
    """[P1] #3534: canonical `tenant_id`, callable `sign`, validated `claimant`, `HostileRepr`."""

    @classmethod
    def setUpClass(cls):
        cls.tsa = tempfile.mkdtemp(prefix="libration-b55k-3534-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        cls.ca = pathlib.Path(cls.tsa, "ca.crt").read_bytes()

    def test_connect_and_main_reject_unvalidated_forged_and_cross_tenant_ids_before_connecting(self):
        forged_empty = object.__new__(uuid.UUID)
        forged_neg = object.__new__(uuid.UUID)
        object.__setattr__(forged_neg, "int", -1)
        forged_huge = object.__new__(uuid.UUID)
        object.__setattr__(forged_huge, "int", 1 << 128)
        forged_bool = object.__new__(uuid.UUID)
        object.__setattr__(forged_bool, "int", True)

        bad_tenants = [
            ("empty", ""),
            ("malformed", "not-a-uuid"),
            ("urn", f"urn:uuid:{T1}"),
            ("newline", f"{T1}\n"),
            ("padded", f" {T1} "),
            ("CrossTenantStr", _CrossTenantStr(T2, spoof=T1)),
            ("UuidSubclass", _UuidSubclass(T1)),
            ("forged_empty_uuid", forged_empty),
            ("forged_neg_uuid", forged_neg),
            ("forged_huge_uuid", forged_huge),
            ("forged_bool_uuid", forged_bool),
            ("HostileRepr", _HostileRepr()),
        ]
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                with mock.patch.object(worker.psycopg, "connect") as conn_mock:
                    with self.assertRaises(ValueError):
                        worker._connect(FAKE_PG_URL, bad_tid)
                conn_mock.assert_not_called()

        # main() also rejects malformed SPINE_TENANT_ID before assemble_signer / _connect
        with (
            mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": FAKE_PG_URL,
                "SPINE_TENANT_ID": "not-a-uuid",
            }),
            mock.patch.object(worker, "assemble_wires", return_value=(None, "wires: off")),
            mock.patch.object(worker, "_install_signal_handlers"),
            mock.patch.object(worker, "_connect") as connect_mock,
        ):
            with self.assertRaises(ValueError):
                worker.main(["--once"])
        connect_mock.assert_not_called()

    def test_connect_canonicalizes_valid_uuid_forms_before_set_config(self):
        for raw in (T1.upper(), f"{{{T1.upper()}}}", T1.replace("-", ""), uuid.UUID(T1)):
            with self.subTest(raw=type(raw).__name__):
                conn = _FakeConn()
                with mock.patch.object(worker.psycopg, "connect", return_value=conn):
                    got = worker._connect(FAKE_PG_URL, raw)
                self.assertIs(got, conn)
                self.assertEqual(len(conn.sqls), 1)
                self.assertEqual(conn.sqls[0][1], (T1,))

    def test_noncallable_sign_rejected_before_db_mutations_in_beat_seal_terminal(self):
        for bad_sign in (True, 123, "signer", object()):
            with self.subTest(sign=type(bad_sign).__name__):
                conn = _FakeConn()
                with mock.patch.object(worker, "_handoff") as handoff_mock:
                    with self.assertRaises(TypeError):
                        worker.beat(
                            conn, tenant_id=T1, sign=bad_sign,
                            trusted_ca_pem=self.ca, now=NOW,
                        )
                    handoff_mock.assert_not_called()
                self.assertEqual(conn.sqls, [])

                with mock.patch.object(worker, "fold_staging") as fold_mock:
                    with self.assertRaises(TypeError):
                        worker._seal(
                            conn, tenant_id=T1, sign=bad_sign,
                            trusted_ca_pem=self.ca,
                        )
                fold_mock.assert_not_called()

                with mock.patch.object(worker, "complete_recalls") as recalls_mock:
                    with self.assertRaises(TypeError):
                        worker._terminal(
                            conn, tenant_id=T1, sign=bad_sign,
                            trusted_ca_pem=self.ca,
                        )
                recalls_mock.assert_not_called()

    def test_explicit_claimant_validated_with_require_visible_single_line(self):
        bad_claimants = [
            ("empty", ""),
            ("spaces", "   "),
            ("zwsp", "\u200b"),
            ("int", 12345),
            ("str_subclass", _StrSubclass("worker-1")),
            ("newline_ansi_bidi", "w\n\x1b[31m\u202e"),
            ("HostileRepr", _HostileRepr()),
        ]
        for label, bad_claimant in bad_claimants:
            with self.subTest(case=label):
                conn = _FakeConn()
                with mock.patch.object(worker, "_handoff") as handoff_mock:
                    with self.assertRaises(ValueError):
                        worker.beat(conn, tenant_id=T1, claimant=bad_claimant, now=NOW)
                    handoff_mock.assert_not_called()
                with self.assertRaises(ValueError):
                    worker._handoff(conn, tenant_id=T1, fake=None, claimant=bad_claimant)
                with self.assertRaises(ValueError):
                    worker._dispatch(
                        conn, tenant_id=T1, adapter=object(),
                        claimant=bad_claimant, send_clock=NOW,
                    )

        # claimant=None still defaults cleanly to spine.worker:<pid>
        conn_ok = _FakeConn()
        mocks_ok = _patch_quiet_organs(self)
        out = worker.beat(conn_ok, tenant_id=T1, claimant=None, now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(
            mocks_ok["_handoff"].call_args.kwargs["claimant"],
            f"spine.worker:{os.getpid()}",
        )

    def test_assemble_understanding_hostile_repr_model_reports_type_name_without_crash(self):
        conn = _FakeConn()
        with (
            mock.patch.dict(os.environ, {
                "ANTHROPIC_API_KEY": "sk-fictional-test-key",
                "SPINE_DATABASE_URL": FAKE_PG_URL,
            }),
            mock.patch.object(worker, "_taxonomy_release_in_force", return_value="tax/v1"),
        ):
            with self.assertRaises(ValueError) as ctx:
                worker.assemble_understanding(
                    conn,
                    model=_HostileRepr(),
                    window_at=lambda _n: "business_hours",
                )
        msg = str(ctx.exception)
        self.assertIn("_HostileRepr", msg)
        self.assertNotIn("secret-token-55k", msg)


if __name__ == "__main__":
    unittest.main()
