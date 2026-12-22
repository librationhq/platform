"""Batch 52B-1 regression tests for #3132 [P2], #3133 [P1], and #3134 [P1]
in `packages/spine/notify/serious_event.py`.

Zero-DB unit tests (fictional data only: example.edu, 555-01xx; explicit clocks;
compatible with both Python 3.12 `.venv` and stdlib-only Python 3.14):

  - #3134 [P1]:
      * Defect 1: Leading/trailing whitespace on `member_ref` refused (zero
        `.strip()` in boolean gates), and out-of-audience `member_ref` cannot
        bypass 100% E10.6 `declaration_revoked`.
      * Defect 2: All-reachable STOP + `no_endpoint` fallback never returns
        false `mode_applied=True`; zero-reachable (`no_endpoint`) channels are
        non-deliverable in `plan_channels_under_mode` and
        `evaluate_notice_dispatch_posture`.
      * Defect 3: Empty/blank `endpoint` (`""`, `"   "`, `"\u2800"`) treated as
        `no_endpoint` AND `spine.channel_suppressions` queries `e is not None`.
      * Defect 4: Explicit `notice_zone` walks quarantined `graph.edges`
        spatial containment (`contains`/`part_of`/`located_in`) and matches
        ancestor live serious-event mode.
  - #3133 [P1]:
      * `_require_serious_event_authority()` wraps `_check()` in
        `with conn.transaction():` whenever `transaction_status == IDLE`
        regardless of `autocommit`, so `autocommit=False, IDLE` never leaks
        `INTRANS` + `LOCK TABLE spine.operator_roles IN SHARE MODE` on success
        or `SeriousEventUnauthorized`.
      * `expire_serious_event_modes()` enforces `READ COMMITTED` and translates
        `CheckViolation` via `_translate_check_violation()`.
  - #3132 [P2]:
      * `validate_renewal_chain()` enforces `root_utc == existing_utc` when
        `prior_episode_count == 1` and `root_utc < existing_utc` when
        `prior_episode_count > 1`.
      * `SeriousEventEpisode._validate()` canonicalizes `tenant_id`, `mode_id`,
        and `supersedes_mode_id` UUID fields via `object.__setattr__`.
      * `_live_modes_ordered()` excludes `RESERVED_SCOPE_ZONES` and deduplicates
        by canonical `mode_id`.
      * `order_pending_outbox_items()` validates `ordinary_max_per_beat` BEFORE
        opening the DB transaction.
"""
from __future__ import annotations

import ast
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import serious_event as se  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
SERIOUS_EVENT_MOD = REPO / "packages" / "spine" / "notify" / "serious_event.py"

T_A = "00000000-0000-4000-8000-0000000000a1"
QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}
CAMPUS_TZ = "America/New_York"


def _tx_idle():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.IDLE
    except ImportError:
        return 0


def _tx_intrans():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.INTRANS
    except ImportError:
        return 2


def _active_mode(
    *,
    tenant_id: str = T_A,
    mode_id: str = "00000000-0000-4000-8000-000000000101",
    scope_zone: str | None = None,
    activated_at: datetime | None = None,
    ttl_minutes: int = 60,
    supersedes_mode_id: str | None = None,
) -> se.SeriousEventEpisode:
    act = activated_at or (QUIET_NOW - timedelta(minutes=10))
    return se.SeriousEventEpisode(
        tenant_id=tenant_id,
        mode_id=mode_id,
        activated_by="dean-rivera",
        reason="Active gas leak in Aspen Hall",
        scope_zone=scope_zone,
        activated_at=act,
        ttl_minutes=ttl_minutes,
        expires_at=act + timedelta(minutes=ttl_minutes),
        supersedes_mode_id=supersedes_mode_id,
    )


def _episode_row(ep: se.SeriousEventEpisode) -> tuple:
    return (
        ep.tenant_id,
        ep.mode_id,
        ep.activated_by,
        ep.reason,
        ep.scope_zone,
        ep.activated_at,
        ep.ttl_minutes,
        ep.expires_at,
        ep.ended_at,
        ep.ended_reason,
        ep.ended_by,
        ep.end_reason_text,
        ep.supersedes_mode_id,
    )


def _make_posture_stub(
    *,
    epoch: dict,
    audience_rows: list[tuple],
    contact_rows: list[tuple],
    suppression_rows: list[tuple] | None = None,
    mode_row: tuple | None = None,
    tenant_tz: str | None = CAMPUS_TZ,
):
    """Build a lightweight zero-DB connection double for `evaluate_notice_dispatch_posture`."""
    executed: list[tuple[str, object]] = []
    supp_rows = list(suppression_rows or [])

    class _Cur:
        def __init__(self):
            self._one = None
            self._many: list[tuple] = []

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, sql, params=None):
            s = " ".join(str(sql).split())
            executed.append((s, params))
            self._one = None
            self._many = []
            if s.startswith("SET TRANSACTION ISOLATION LEVEL"):
                return
            if s.startswith("SELECT timezone FROM spine.tenants"):
                self._one = (tenant_tz,) if tenant_tz is not None else None
            elif "FROM spine.memberships" in s and "spine.declared_dependencies" in s:
                self._many = list(audience_rows)
            elif "FROM spine.member_contacts" in s:
                self._many = list(contact_rows)
            elif "FROM spine.channel_suppressions" in s:
                self._many = list(supp_rows)
            elif "FROM spine.serious_event_modes" in s:
                self._one = mode_row
            else:
                raise AssertionError(f"unexpected SQL in posture stub: {s}")

        def fetchone(self):
            return self._one

        def fetchall(self):
            return list(self._many)

    class _Conn:
        autocommit = True
        closed = False
        info = SimpleNamespace(transaction_status=_tx_idle())

        def transaction(self):
            class _Tx:
                def __enter__(self_tx):
                    return self_tx

                def __exit__(self_tx, *a):
                    return False

            return _Tx()

        def cursor(self):
            return _Cur()

    fake_dispatch = mock.MagicMock()

    class _FakeEpochStale(Exception):
        pass

    fake_dispatch.EpochStale = _FakeEpochStale
    fake_dispatch.verify_epoch_on_cursor.return_value = epoch
    return _Conn(), fake_dispatch, executed


class Issue3134ConsentReachabilityAndZoneWalkTest(unittest.TestCase):
    """[P1] #3134: member_ref whitespace & 100% E10.6 revocation binding,
    no_endpoint non-deliverability, empty endpoint suppression query, and
    explicit notice_zone graph.edges spatial containment walk."""

    def test_3134_defect1_whitespace_padded_member_ref_rejected_pre_tx_and_on_cursor(self):
        nid = "00000000-0000-4000-8000-00000000b101"
        ref = "00000000-0000-4000-8000-00000000b201"
        traces = [{"reason_refs": [ref]}]
        tx_opened = False

        class _NoTxConn:
            autocommit = True
            closed = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        if " ".join(str(sql).split()) != "SELECT spine.current_tenant()":
                            raise AssertionError(f"unexpected SQL before member_ref validation: {sql}")

                    def fetchone(self_c):
                        return (T_A,)

                return _Cur()

            def transaction(self):
                nonlocal tx_opened
                tx_opened = True
                raise AssertionError("transaction must not open on whitespace-padded member_ref")

        padded_refs = (
            " m-revoked",
            "m-revoked ",
            " m-revoked ",
            "\tm-revoked",
            "m-revoked\n",
            "\u00a0m-revoked",
            "m-revoked\u3000",
            "\u200bm-revoked",
            "m-revoked\u2800",
        )
        for bad_ref in padded_refs:
            with self.subTest(entry="evaluate_notice_dispatch_posture", member_ref=repr(bad_ref)):
                with self.assertRaises(se.SeriousEventError):
                    se.evaluate_notice_dispatch_posture(
                        _NoTxConn(),
                        tenant_id=T_A,
                        notice_id=nid,
                        now=QUIET_NOW,
                        member_ref=bad_ref,
                    )
            with self.subTest(entry="_read_consent_posture_on_cursor", member_ref=repr(bad_ref)):
                cur = mock.MagicMock()
                cur.fetchone.return_value = (T_A,)
                cur.fetchall.return_value = [("m-revoked", False)]
                with self.assertRaises(se.SeriousEventError):
                    se._read_consent_posture_on_cursor(
                        cur,
                        tenant_id=T_A,
                        traces=traces,
                        channels=("sms", "email"),
                        member_ref=bad_ref,
                    )
        self.assertFalse(tx_opened)

    def test_3134_defect1_out_of_audience_member_ref_cannot_bypass_100pct_declaration_revoked(self):
        nid = "00000000-0000-4000-8000-00000000b102"
        ref = "00000000-0000-4000-8000-00000000b202"
        mode = _active_mode()
        epoch = {
            "urgency": "critical",
            "safety_adjacent": True,
            "harm_correction": False,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": 1,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": [{"reason_refs": [ref]}],
        }
        # 100% of signed audience withdrew their E10.6 declaration, while
        # out-of-audience `m-outsider@example.edu` has active contacts.
        conn, fake_dispatch, _ = _make_posture_stub(
            epoch=epoch,
            audience_rows=[("m-revoked@example.edu", False)],
            contact_rows=[
                ("m-outsider@example.edu", "sms", "+12015550111", False),
                ("m-outsider@example.edu", "email", "outsider@example.edu", False),
            ],
            mode_row=_episode_row(mode),
        )
        # #3227 / P1-1 D1a: out-of-audience `member_ref` fails closed with
        # `SeriousEventRefused` BEFORE checking revocation or contacts, blocking
        # both 100%-revoked bypass and revocation-state oracle.
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}), \
             mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn,
                    tenant_id=T_A,
                    notice_id=nid,
                    now=QUIET_NOW,
                    member_ref="m-outsider@example.edu",
                )

    def test_3134_defect1_zero_strip_in_member_ref_and_consent_helpers(self):
        src = SERIOUS_EVENT_MOD.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(SERIOUS_EVENT_MOD))
        target_funcs = {
            "_validate_member_ref",
            "_is_blank_endpoint",
            "_read_consent_posture_on_cursor",
            "_read_consent_and_reachability_on_cursor",
            "evaluate_notice_dispatch_posture",
        }
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name in target_funcs:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
                        self.assertNotIn(
                            sub.func.attr,
                            ("strip", "lstrip", "rstrip"),
                            f"forbidden .{sub.func.attr}() found in {node.name}",
                        )

    def test_3134_defect2_all_reachable_stop_plus_no_endpoint_fallback_never_reports_mode_applied(self):
        nid = "00000000-0000-4000-8000-00000000b103"
        ref = "00000000-0000-4000-8000-00000000b203"
        mode = _active_mode()
        # R1 harm_correction under live serious-event mode:
        # SMS is STOPPED; email has NO contact row (`no_endpoint`).
        epoch = {
            "urgency": "urgent",
            "safety_adjacent": True,
            "harm_correction": True,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": 1,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": [{"reason_refs": [ref]}],
        }
        conn, fake_dispatch, _ = _make_posture_stub(
            epoch=epoch,
            audience_rows=[("m-harm@example.edu", True)],
            contact_rows=[
                ("m-harm@example.edu", "sms", "+12015550112", True),
                # email omitted -> no_endpoint
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}), \
             mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            plan = se.evaluate_notice_dispatch_posture(
                conn,
                tenant_id=T_A,
                notice_id=nid,
                now=QUIET_NOW,
                channels=("sms", "email"),
            )
        by_ch = {c.channel: c for c in plan.channels}
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertTrue(plan.consent_suppressed)
        self.assertFalse(plan.stop_override_granted)
        self.assertTrue(by_ch["sms"].refused)
        self.assertTrue(by_ch["email"].refused)
        self.assertIn("no_endpoint", by_ch["email"].reason or "")

        # Urgent life-safety (not harm_correction): Q-38 overrides SMS STOP,
        # while email (`no_endpoint`) MUST remain refused (never falsely deliverable).
        epoch_urg = dict(epoch, harm_correction=False)
        conn_urg, fake_dispatch_urg, _ = _make_posture_stub(
            epoch=epoch_urg,
            audience_rows=[("m-urg@example.edu", True)],
            contact_rows=[
                ("m-urg@example.edu", "sms", "+12015550113", True),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch_urg}), \
             mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            urg_plan = se.evaluate_notice_dispatch_posture(
                conn_urg,
                tenant_id=T_A,
                notice_id=nid,
                now=QUIET_NOW,
                channels=("sms", "email"),
            )
        urg_by_ch = {c.channel: c for c in urg_plan.channels}
        self.assertTrue(urg_plan.mode_applied)
        self.assertTrue(urg_plan.stop_override_granted)
        self.assertFalse(urg_by_ch["sms"].refused)
        self.assertTrue(urg_by_ch["email"].refused)
        self.assertIn("no_endpoint", urg_by_ch["email"].reason or "")

        # Direct plan_channels_under_mode validation for no_endpoint_channels
        for bad_ne in ("email", b"email", ("pigeon",), 123):
            with self.subTest(bad_no_endpoint_channels=bad_ne):
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="urgent",
                        safety_adjacent=True,
                        channels=("sms", "email"),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=15,
                        now=QUIET_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        no_endpoint_channels=bad_ne,  # type: ignore[arg-type]
                    )

    def test_3134_defect3_empty_endpoint_treated_as_no_endpoint_and_queried_in_suppressions(self):
        nid = "00000000-0000-4000-8000-00000000b104"
        ref = "00000000-0000-4000-8000-00000000b204"
        mode = _active_mode()
        epoch = {
            "urgency": "urgent",
            "safety_adjacent": True,
            "harm_correction": False,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": 1,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": [{"reason_refs": [ref]}],
        }
        # Contact rows exist with empty string "" on sms and blank "   " on email:
        # 1) spine.channel_suppressions MUST still be queried (e is not None, not `if e`).
        # 2) Both empty and blank endpoints MUST be treated as `no_endpoint` (non-deliverable).
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=epoch,
            audience_rows=[("m-blank@example.edu", True)],
            contact_rows=[
                ("m-blank@example.edu", "sms", "", False),
                ("m-blank@example.edu", "email", "   ", False),
            ],
            suppression_rows=[("sms", "")],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}), \
             mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            plan = se.evaluate_notice_dispatch_posture(
                conn,
                tenant_id=T_A,
                notice_id=nid,
                now=QUIET_NOW,
                channels=("sms", "email"),
            )
        supp_queries = [
            (sql, params)
            for sql, params in executed
            if "FROM spine.channel_suppressions" in sql
        ]
        self.assertEqual(len(supp_queries), 1, "empty endpoint must still query channel_suppressions")
        self.assertIn("", supp_queries[0][1][2])
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertTrue(all(ch.refused for ch in plan.channels))
        self.assertTrue(all("no_endpoint" in (ch.reason or "") for ch in plan.channels))

        # Empty string endpoint on another member must NEVER mask a stopped member's SMS STOP.
        ref2 = "00000000-0000-4000-8000-00000000b294"
        cur = mock.MagicMock()
        cur.fetchone.return_value = (T_A,)
        cur.fetchall.side_effect = [
            [("m-stopped@example.edu", True), ("m-empty@example.edu", True)],
            [
                ("m-stopped@example.edu", "sms", "+12015550114", True),
                ("m-empty@example.edu", "sms", "", False),
                ("m-empty@example.edu", "email", "empty@example.edu", False),
            ],
            [],
        ]
        suppressed = se._read_suppressed_channels_on_cursor(
            cur,
            tenant_id=T_A,
            traces=[{"reason_refs": [ref]}, {"reason_refs": [ref2]}],
            channels=("sms", "email"),
        )
        self.assertEqual(suppressed, frozenset({"sms"}))

    def test_3134_defect4_explicit_notice_zone_walks_graph_edges_containment(self):
        nid = "00000000-0000-4000-8000-00000000b105"
        ref = "00000000-0000-4000-8000-00000000b205"
        # Active mode is on parent building `bldg-aspen`, while caller passes
        # child space `notice_zone="space-aspen-101"`.
        parent_mode = _active_mode(
            mode_id="00000000-0000-4000-8000-00000000b305",
            scope_zone="bldg-aspen",
        )
        epoch = {
            "urgency": "urgent",
            "safety_adjacent": True,
            "harm_correction": False,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": 1,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": [{"reason_refs": [ref]}],
        }
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=epoch,
            audience_rows=[("m-aspen@example.edu", True)],
            contact_rows=[
                ("m-aspen@example.edu", "sms", "+12015550115", False),
                ("m-aspen@example.edu", "email", "aspen@example.edu", False),
            ],
            mode_row=_episode_row(parent_mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}), \
             mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            plan = se.evaluate_notice_dispatch_posture(
                conn,
                tenant_id=T_A,
                notice_id=nid,
                now=QUIET_NOW,
                notice_zone="space-aspen-101",
            )
        mode_queries = [
            (sql, params)
            for sql, params in executed
            if "FROM spine.serious_event_modes" in sql
        ]
        self.assertEqual(len(mode_queries), 1)
        mode_sql, mode_params = mode_queries[0]
        self.assertIn("JOIN graph.edges e", mode_sql)
        self.assertNotIn("spine.graph_edges", mode_sql)
        self.assertIn("e.edge_type = 'contains'", mode_sql)
        self.assertIn("'part_of', 'located_in'", mode_sql)
        self.assertIn("lower(btrim(m.scope_zone)) <> ALL(%(reserved)s::text[])", mode_sql)
        self.assertIsInstance(mode_params, dict)
        self.assertEqual(mode_params["zone"], "space-aspen-101")
        self.assertEqual(mode_params["release_id"], "rel/v1")
        # Returned ancestor mode `bldg-aspen` MUST bind cleanly to plan_channels_under_mode!
        self.assertTrue(plan.mode_applied)
        self.assertEqual(plan.serious_event_mode_id, parent_mode.mode_id)


class Issue3133TransactionHygieneAndExpiryIsolationTest(unittest.TestCase):
    """[P1] #3133: autocommit=False IDLE transaction hygiene in
    `_require_serious_event_authority` + `READ COMMITTED` and
    `_translate_check_violation` in `expire_serious_event_modes`."""

    def _make_auth_conn(
        self,
        *,
        autocommit: bool,
        initial_status,
        holds_approver: bool = True,
        is_shield: bool = False,
    ):
        tx_events: list[str] = []

        class _Cur:
            def __init__(self):
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if conn.info.transaction_status == _tx_idle() and not conn.autocommit:
                    # Simulate psycopg3 implicit BEGIN on autocommit=False when no
                    # explicit conn.transaction() was opened.
                    conn.info.transaction_status = _tx_intrans()
                if s == "SHOW transaction_isolation":
                    self._one = ("read committed",)
                elif "FROM spine.operators o" in s and "o.active" in s:
                    self._one = (True,)
                elif s.startswith("LOCK TABLE spine.operator_roles"):
                    self._one = None
                elif "shield_officer" in s and "shield_backup" in s:
                    self._one = (is_shield,)
                elif "FROM spine.operator_roles r" in s and "SELECT EXISTS" in s:
                    self._one = (holds_approver,)
                else:
                    raise AssertionError(f"unexpected SQL in auth double: {s}")

            def fetchone(self):
                return self._one

        class _Conn:
            def __init__(self):
                self.autocommit = autocommit
                self.closed = False
                self.info = SimpleNamespace(transaction_status=initial_status)
                self._cur = _Cur()

            def transaction(self):
                outer = self

                class _Tx:
                    def __enter__(self_tx):
                        tx_events.append("tx_enter")
                        outer.info.transaction_status = _tx_intrans()
                        return self_tx

                    def __exit__(self_tx, exc_type, exc, tb):
                        tx_events.append("tx_rollback" if exc_type else "tx_commit")
                        outer.info.transaction_status = _tx_idle()
                        return False

                return _Tx()

            def cursor(self):
                return self._cur

        conn = _Conn()
        return conn, tx_events

    def test_3133_authority_wraps_idle_non_autocommit_on_success_and_unauthorized(self):
        # 1) autocommit=False, IDLE -> success MUST commit cleanly and return to IDLE
        conn_ok, events_ok = self._make_auth_conn(
            autocommit=False, initial_status=_tx_idle(), holds_approver=True
        )
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            role = se.require_serious_event_authority(
                conn_ok, tenant_id=T_A, actor_ref="dean-rivera", scope_zone=None
            )
        self.assertEqual(role, "approver")
        self.assertEqual(events_ok, ["tx_enter", "tx_commit"])
        self.assertEqual(conn_ok.info.transaction_status, _tx_idle())

        # 2) autocommit=False, IDLE -> SeriousEventUnauthorized MUST roll back cleanly to IDLE
        conn_bad, events_bad = self._make_auth_conn(
            autocommit=False, initial_status=_tx_idle(), holds_approver=False
        )
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            with self.assertRaises(se.SeriousEventUnauthorized):
                se.require_serious_event_authority(
                    conn_bad, tenant_id=T_A, actor_ref="ops-lead", scope_zone=None
                )
        self.assertEqual(events_bad, ["tx_enter", "tx_rollback"])
        self.assertEqual(conn_bad.info.transaction_status, _tx_idle())

        # 3) autocommit=False, INTRANS -> stays in caller's active transaction
        conn_in, events_in = self._make_auth_conn(
            autocommit=False, initial_status=_tx_intrans(), holds_approver=True
        )
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            role_in = se.require_serious_event_authority(
                conn_in, tenant_id=T_A, actor_ref="dean-rivera", scope_zone=None
            )
        self.assertEqual(role_in, "approver")
        self.assertEqual(events_in, [])
        self.assertEqual(conn_in.info.transaction_status, _tx_intrans())

    def test_3133_expire_serious_event_modes_enforces_read_committed_and_translates_check_violation(self):
        # 1) REPEATABLE READ / SERIALIZABLE must be refused with ValueError naming READ COMMITTED
        for bad_iso in ("repeatable read", "serializable"):
            sql_log: list[str] = []

            class _IsoCur:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    sql_log.append(" ".join(str(sql).split()))

                def fetchone(self):
                    return (bad_iso,)

                def fetchall(self):
                    raise AssertionError("UPDATE must not run under non-READ COMMITTED")

            class _IsoConn:
                def transaction(self):
                    class _Tx:
                        def __enter__(self):
                            return self

                        def __exit__(self, *a):
                            return False

                    return _Tx()

                def cursor(self):
                    return _IsoCur()

            with self.subTest(isolation=bad_iso):
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
                    with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                        se.expire_serious_event_modes(
                            _IsoConn(), tenant_id=T_A, now=QUIET_NOW
                        )
                self.assertEqual(sql_log, ["SHOW transaction_isolation"])

        # 2) CheckViolation during UPDATE is translated via _translate_check_violation
        for msg, expected_exc in (
            ("0154 check failed: ended_at must equal expires_at", se.SeriousEventRefused),
            ("Ruling 140 shield role violation", se.SeriousEventUnauthorized),
        ):
            class _ErrCur:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    s = " ".join(str(sql).split())
                    if s == "SHOW transaction_isolation":
                        return
                    if s.startswith("UPDATE spine.serious_event_modes"):
                        raise se.CheckViolation(msg)
                    raise AssertionError(f"unexpected SQL: {s}")

                def fetchone(self):
                    return ("read committed",)

            class _ErrConn:
                def transaction(self):
                    class _Tx:
                        def __enter__(self):
                            return self

                        def __exit__(self, *a):
                            return False

                    return _Tx()

                def cursor(self):
                    return _ErrCur()

            with self.subTest(check_msg=msg):
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
                    with self.assertRaises(expected_exc):
                        se.expire_serious_event_modes(
                            _ErrConn(), tenant_id=T_A, now=QUIET_NOW
                        )


class Issue3132CausalRenewalCanonicalUuidsLiveModesAndPreTxBoundTest(unittest.TestCase):
    """[P2] #3132: validate_renewal_chain causal bounds, canonical UUIDs on
    SeriousEventEpisode, reserved-scope exclusion & mode_id dedup in
    _live_modes_ordered, and pre-tx ordinary_max_per_beat validation."""

    def test_3132_validate_renewal_chain_enforces_root_vs_existing_causality(self):
        t0 = QUIET_NOW
        # prior_episode_count == 1 requires root_utc == existing_utc
        for label, root_ts in (
            ("future_root_bypasses_ceiling", t0 + timedelta(minutes=30)),
            ("earlier_root_mismatch", t0 - timedelta(minutes=30)),
        ):
            with self.subTest(prior_count=1, case=label):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_renewal_chain(
                        prior_episode_count=1,
                        root_activated_at=root_ts,
                        existing_activated_at=t0,
                        now=t0 + timedelta(minutes=15),
                        ttl_minutes=30,
                    )

        # prior_episode_count > 1 requires root_utc < existing_utc
        for label, root_ts in (
            ("equal_root_and_existing", t0),
            ("root_after_existing", t0 + timedelta(minutes=5)),
        ):
            with self.subTest(prior_count=2, case=label):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_renewal_chain(
                        prior_episode_count=2,
                        root_activated_at=root_ts,
                        existing_activated_at=t0,
                        now=t0 + timedelta(minutes=15),
                        ttl_minutes=30,
                    )

        # Valid chains pass
        se.validate_renewal_chain(
            prior_episode_count=1,
            root_activated_at=t0,
            existing_activated_at=t0,
            now=t0 + timedelta(minutes=15),
            ttl_minutes=30,
        )
        se.validate_renewal_chain(
            prior_episode_count=2,
            root_activated_at=t0 - timedelta(minutes=30),
            existing_activated_at=t0,
            now=t0 + timedelta(minutes=15),
            ttl_minutes=30,
        )

    def test_3132_episode_validate_canonicalizes_uuid_fields(self):
        tid_upper = "0000ABCD-0000-4000-8000-0000000000A1"
        mid_hex = "000000000000400080000000000001AA"
        sup_braced = "{00000000-0000-4000-8000-0000000001BB}"
        ep = _active_mode(
            tenant_id=tid_upper,
            mode_id=mid_hex,
            supersedes_mode_id=sup_braced,
        )
        self.assertEqual(ep.tenant_id, "0000abcd-0000-4000-8000-0000000000a1")
        self.assertEqual(ep.mode_id, "00000000-0000-4000-8000-0000000001aa")
        self.assertEqual(ep.supersedes_mode_id, "00000000-0000-4000-8000-0000000001bb")

        # Also applies to _from_persisted hydration
        act = QUIET_NOW - timedelta(minutes=10)
        persisted = se.SeriousEventEpisode._from_persisted(
            tenant_id=tid_upper,
            mode_id=mid_hex,
            activated_by="dean-rivera",
            reason="Hydrated legacy episode",
            scope_zone="bldg-aspen",
            activated_at=act,
            ttl_minutes=60,
            expires_at=act + timedelta(minutes=60),
            supersedes_mode_id=sup_braced,
        )
        self.assertEqual(persisted.tenant_id, "0000abcd-0000-4000-8000-0000000000a1")
        self.assertEqual(persisted.mode_id, "00000000-0000-4000-8000-0000000001aa")
        self.assertEqual(persisted.supersedes_mode_id, "00000000-0000-4000-8000-0000000001bb")

    def test_3132_live_modes_ordered_excludes_reserved_scopes_and_deduplicates_mode_id(self):
        act = QUIET_NOW - timedelta(minutes=10)
        exp = act + timedelta(minutes=60)
        legacy_campus = se.SeriousEventEpisode._from_persisted(
            tenant_id=T_A,
            mode_id="00000000-0000-4000-8000-000000000901",
            activated_by="dean-rivera",
            reason="Legacy campus scope",
            scope_zone="campus",
            activated_at=act,
            ttl_minutes=60,
            expires_at=exp,
        )
        legacy_damper = se.SeriousEventEpisode._from_persisted(
            tenant_id=T_A,
            mode_id="00000000-0000-4000-8000-000000000902",
            activated_by="dean-rivera",
            reason="Legacy damper scope",
            scope_zone="INTAKE.DAMPER",
            activated_at=act,
            ttl_minutes=60,
            expires_at=exp,
        )
        real_aspen_1 = _active_mode(
            mode_id="00000000-0000-4000-8000-000000000903",
            scope_zone="bldg-aspen",
            activated_at=act,
        )
        real_aspen_dup = _active_mode(
            mode_id="00000000-0000-4000-8000-000000000903".upper(),
            scope_zone="bldg-aspen",
            activated_at=act,
        )
        ordered = se._live_modes_ordered(
            [legacy_campus, legacy_damper, real_aspen_1, real_aspen_dup],
            tenant_id=T_A,
            now_utc=QUIET_NOW,
        )
        self.assertEqual([ep.mode_id for ep in ordered], [real_aspen_1.mode_id])

        # schedule_pending_notices must not leak reserved scopes or duplicate mode_ids
        batch = se.schedule_pending_notices(
            [
                se.NoticeScheduleItem(
                    notice_id="ord-1",
                    created_at=QUIET_NOW - timedelta(seconds=10),
                    urgency="routine",
                    notice_zone="bldg-aspen",
                )
            ],
            mode=[legacy_campus, legacy_damper, real_aspen_1, real_aspen_dup],
            tenant_id=T_A,
            now=QUIET_NOW,
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.active_mode_ids, (real_aspen_1.mode_id,))

    def test_3132_order_pending_outbox_items_validates_ordinary_max_per_beat_before_db_tx(self):
        tx_opened = False

        class _NoTxConn:
            autocommit = True
            closed = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def transaction(self):
                nonlocal tx_opened
                tx_opened = True
                raise AssertionError("DB transaction must not open for invalid ordinary_max_per_beat")

            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        if " ".join(str(sql).split()) != "SELECT spine.current_tenant()":
                            raise AssertionError(
                                f"unexpected SQL before ordinary_max_per_beat validation: {sql}"
                            )

                    def fetchone(self_c):
                        return (T_A,)

                return _Cur()

        for bad_max in (-1, True, False, "2", 1.5, None):
            with self.subTest(ordinary_max_per_beat=repr(bad_max)):
                with self.assertRaises(se.SeriousEventError):
                    se.order_pending_outbox_items(
                        _NoTxConn(),
                        tenant_id=T_A,
                        now=QUIET_NOW,
                        ordinary_max_per_beat=bad_max,  # type: ignore[arg-type]
                    )
        self.assertFalse(tx_opened)


if __name__ == "__main__":
    unittest.main()
