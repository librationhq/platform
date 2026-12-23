"""Adversarial attack witnesses for PR #3836 Round 2 (0166 counted record-request pages).

Witnesses three blocking defects remaining in PR #3836 Round 2's live-count
suppression, committing-transaction guards, and tenancy enforcement:

- D1 (`packages/spine/page_delivery.py:1269-1378`,
  `packages/spine/api/oncall_roster.py:418-442`): `record_manual_fallback`
  never checks `live_counted_page_counts`. When all carried record requests on
  a counted `record_request_unanswered` page are answered before/after
  `backup_deadline`, `expire_backups` refuses to promote `backup` to
  `manual_required`, `GET /api/console/pages/manual-required` omits the page,
  and `dispatch_read.open_dispatch` clears `manual_required_at`, yet
  `record_manual_fallback` still promotes `spine.page_deliveries.phase` from
  `'backup'` to `'manual_required'`, writes an append-only row to
  `spine.page_manual_fallbacks`, and seals `page.manual_fallback_recorded`
  into the immutable proof chain for zero waiting questions.
- D2 (`packages/spine/page_delivery.py:1176-1199, 1527-1566, 1626-1676,
  1740-1895`): unlike `_stale_arm`, `_escalate_one`, and `expire_backups`,
  `page_delivery`'s delivery intent (`_attempt_open`), blank-backup
  `manual_required` promotion, and unroutable-roster `_manual_unroutable_appeal`
  never re-check `live_counted_page_counts` inside their committing
  transaction. Answers committing while `open_send()` is open or during an
  earlier page's send still write intents/send untrue SMS counts (e.g.
  "4 questions are waiting" when 0 or 2 wait) or promote zero-waiting pages to
  `manual_required`.
- D3 (`packages/spine/record_requests.py:864-921`): `live_counted_page_counts`
  queries `spine.record_request_page_items` without calling
  `assert_session_tenant(cur, tenant_id)` first (violating the bypass-RLS
  tenancy tooth when `app.tenant_id` is unset or foreign, and returning
  without raising at all when no items match) and fails to canonicalize
  `page_fallbacks` UUID keys (so non-lowercase canonical UUIDs silently fall
  back to stale creation-time `item_count` instead of live count `0`).

Every identity, campus, seat, and endpoint here is fictional. All state and
clocks are held open by construction (zero wall-clock timing dependence).
"""
from __future__ import annotations

from datetime import timedelta
import os
import pathlib
import sys
import unittest
from unittest import mock
import uuid

_REPO_ROOT = os.environ.get("SPINE_REPO_ROOT")
if _REPO_ROOT:
    sys.path.insert(0, _REPO_ROOT)
else:
    _here = pathlib.Path(__file__).resolve()
    if len(_here.parents) >= 4 and (_here.parents[3] / "packages").is_dir():
        sys.path.insert(0, str(_here.parents[3]))

from packages.spine.tests.test_counted_record_pages_attack_3836_r1 import (  # noqa: E402
    AFTER_HOURS,
    BACKUP,
    EP_PRIMARY,
    ONCALL,
    TENANT,
    _FakeConn,
    _FakeWire,
    _SpineState,
)
from packages.spine import page_delivery, paging, record_requests  # noqa: E402
from packages.spine.console import dispatch_read  # noqa: E402

TENANT_B = "b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e"


class _R2AttackConn(_FakeConn):
    """Extends `_FakeConn` with `record_manual_fallback` SQL, SQL recording,
    and an optional deterministic hook fired after a matching SQL statement."""

    def __init__(self, state: _SpineState, *, on_after_sql=None):
        super().__init__(state)
        self.executed_sql: list[tuple[str, object]] = []
        self._on_after_sql = on_after_sql

    def cursor(self):
        return _R2AttackCursor(self)


class _R2AttackCursor:
    def __init__(self, conn: _R2AttackConn):
        self._inner = _FakeConn.cursor(conn)
        self.conn = conn
        self.connection = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self.conn.executed_sql.append((q, params))
        st = self.conn.state
        self._rows = []

        handled = False
        if (q.startswith("SELECT d.phase, p.acked_at IS NULL, p.card_id,")
                and "d.backup_deadline <= clock_timestamp()" in q):
            tid, _t2, pid = params
            d = st.page_deliveries.get(pid)
            p = st.pages.get(pid)
            if d and p and d["tenant_id"] == tid and p["tenant_id"] == tid:
                overdue = (
                    d["backup_deadline"] is not None
                    and d["backup_deadline"] <= st.now
                )
                with_meta = "p.subject_kind" in q.split("FROM")[0]
                row = (d["phase"], p["acked_at"] is None, p["card_id"], overdue)
                if with_meta:
                    row = row + (p["subject_kind"], p["item_count"])
                self._rows = [row]
            handled = True
        elif q.startswith("SELECT subject_kind, item_count FROM spine.pages"):
            tid, pid = params
            p = st.pages.get(pid)
            if p and p["tenant_id"] == tid:
                self._rows = [(p["subject_kind"], p["item_count"])]
            handled = True
        elif q.startswith(
            "UPDATE spine.page_deliveries SET phase = 'manual_required', "
            "manual_required_at = backup_deadline"
        ):
            tid, pid = params
            d = st.page_deliveries.get(pid)
            if (d and d["tenant_id"] == tid and d["phase"] == "backup"
                    and d["backup_deadline"] is not None
                    and d["backup_deadline"] <= st.now):
                d["phase"] = "manual_required"
                d["manual_required_at"] = d["backup_deadline"]
                self._rows = [(pid,)]
            handled = True
        elif q.startswith("INSERT INTO spine.page_manual_fallbacks"):
            tid, pid, _actor_ref, _outcome, _reached_ref = params
            if (tid, pid) in st.page_manual_fallbacks:
                handled = True
            else:
                st.page_manual_fallbacks.add((tid, pid))
                self._rows = [(str(uuid.uuid4()), pid)]
                handled = True
        elif ("FROM spine.record_request_page_items" in q
                and "page_id = ANY(" in q):
            tid = params["t"] if isinstance(params, dict) else params[0]
            raw_pids = params["pages"] if isinstance(params, dict) else params[1]
            # Mirror PostgreSQL's uuid::text canonical lowercase matching.
            norm_pids = {str(uuid.UUID(str(x))) for x in raw_pids}
            self._rows = [
                (it["page_id"], it["subject_id"])
                for it in st.record_request_page_items
                if it["tenant_id"] == tid and it["page_id"] in norm_pids
            ]
            handled = True

        if not handled:
            self._inner.execute(sql, params)
            self._rows = self._inner._rows
        if self.conn._on_after_sql is not None:
            self.conn._on_after_sql(q, params)


class _OpenSendHookWire:
    """Seam implementing `#502 slice 2`'s `open_send()` protocol (matching
    `TwilioShapedSms`) so state transitions during provider connect or during
    an earlier page's send are held open deterministically by construction."""

    wire = "fake"

    def __init__(self, *, on_open=None, on_send=None):
        self._on_open = on_open
        self._on_send = on_send
        self.sent: list[tuple[str, str, str]] = []
        self.opened: list[tuple[str, str, str]] = []
        self.closed = 0

    def open_send(self, *, endpoint, body, client_ref):
        self.opened.append((endpoint, body, client_ref))
        if self._on_open is not None:
            self._on_open(endpoint, body, client_ref)
        wire = self

        class _Handle:
            def send(self_inner):
                wire.sent.append((endpoint, body, client_ref))
                if wire._on_send is not None:
                    wire._on_send(endpoint, body, client_ref)
                return f"fake-ref-{len(wire.sent)}"

            def close(self_inner):
                wire.closed += 1

        return _Handle()


_QUIET_HARM_RISK = {
    "harm_risk_pages": 0,
    "harm_risk_resolved": 0,
    "harm_risk_unpaged": 0,
    "harm_risk_suppressed": 0,
    "harm_risk_roster_unconfigured": False,
    "detector_errors": {},
}


def _seed_counted_backup_page():
    st = _SpineState()
    conn = _R2AttackConn(st)
    rids = [st.add_overdue_request() for _ in range(4)]
    with mock.patch(
        "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
        return_value=_QUIET_HARM_RISK,
    ):
        assert paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"] == 1
        wire = _FakeWire()
        assert page_delivery.beat(conn, tenant_id=TENANT, wire=wire)["sent"] == 1
        st.now += timedelta(minutes=31)
        assert paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["stale_pages"] == 1
    assert page_delivery.escalate_due(conn, tenant_id=TENANT)["escalated"] == 1
    [page_id] = list(st.pages)
    return st, conn, rids, page_id


class CountedRecordPagesAttackR2(unittest.TestCase):

    def test_D1_record_manual_fallback_refuses_suppressed_zero_waiting_counted_page(self):
        """D1 (BLOCKING): When all 4 carried questions on an escalated backup
        counted page are answered and `backup_deadline` passes, `expire_backups`
        suppresses `backup -> manual_required`, `GET /manual-required` omits
        the page, and `open_dispatch` clears `manual_required_at`. Calling
        `record_manual_fallback` MUST raise `ManualFallbackRefused`, leave
        `page_deliveries.phase == 'backup'`, write zero fallback rows, and seal
        zero `page.manual_fallback_recorded` events."""
        st, conn, rids, page_id = _seed_counted_backup_page()
        for rid in rids:
            st.answer(rid)
        st.now += timedelta(minutes=16)

        exp = page_delivery.expire_backups(conn, tenant_id=TENANT)
        self.assertEqual(exp["manual"], 0)
        self.assertEqual(st.page_deliveries[page_id]["phase"], "backup")

        disp = dispatch_read.open_dispatch(conn, tenant_id=TENANT)
        self.assertEqual(disp.pages[0].item_count, 0)
        self.assertIsNone(disp.pages[0].manual_required_at)

        with self.assertRaises(
            page_delivery.ManualFallbackRefused,
            msg="record_manual_fallback promoted suppressed 0-waiting backup page to manual_required",
        ):
            page_delivery.record_manual_fallback(
                conn, tenant_id=TENANT, page_id=page_id,
                actor_ref=ONCALL, outcome="attempted",
            )
        self.assertEqual(st.page_deliveries[page_id]["phase"], "backup")
        self.assertEqual(st.page_manual_fallbacks, set())
        manual_seals = [
            e for e in st.event_staging
            if e["literal"] == "page.manual_fallback_recorded"
        ]
        self.assertEqual(manual_seals, [])

    def test_D1b_record_manual_fallback_refuses_already_manual_counted_page_once_zero_waiting(self):
        """D1b (BLOCKING): Even if `page_deliveries.phase` reached
        `manual_required` before all 4 questions were answered, once all 4
        questions are answered (`live_count == 0`, omitted from
        `GET /manual-required` and `manual_required_at is None` on
        `open_dispatch`), `record_manual_fallback` must refuse rather than
        sealing a fallback for zero waiting questions."""
        st, conn, rids, page_id = _seed_counted_backup_page()
        st.now += timedelta(minutes=16)
        self.assertEqual(
            page_delivery.expire_backups(conn, tenant_id=TENANT)["manual"], 1,
        )
        self.assertEqual(st.page_deliveries[page_id]["phase"], "manual_required")

        for rid in rids:
            st.answer(rid)
        disp = dispatch_read.open_dispatch(conn, tenant_id=TENANT)
        self.assertIsNone(disp.pages[0].manual_required_at)

        with self.assertRaises(page_delivery.ManualFallbackRefused):
            page_delivery.record_manual_fallback(
                conn, tenant_id=TENANT, page_id=page_id,
                actor_ref=ONCALL, outcome="attempted",
            )
        self.assertEqual(st.page_manual_fallbacks, set())

    def test_D2a_attempt_open_rechecks_live_count_under_intent_tx(self):
        """D2a (BLOCKING): `_attempt` checks live count before `open_send()`,
        so answers committing while the wire connects must be caught inside
        `_attempt_open`'s intent transaction (closing unwritten with zero
        attempt row and zero SMS). Both all-answered (`4 -> 0`) and partial
        count drift (`4 -> 2`) must never send a stale '4 questions are
        waiting' SMS."""
        # Case 1: all 4 answered during open_send() -> close unwritten, 0 SMS.
        st = _SpineState()
        conn = _R2AttackConn(st)
        rids = [st.add_overdue_request() for _ in range(4)]
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=_QUIET_HARM_RISK,
        ):
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )

        def answer_all(_ep, _body, _ref):
            for rid in rids:
                st.answer(rid)

        wire = _OpenSendHookWire(on_open=answer_all)
        res = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
        self.assertEqual(
            wire.sent, [],
            "_attempt_open sent SMS saying '4 questions are waiting' when 0 waited at intent commit",
        )
        self.assertEqual(res["sent"], 0)
        self.assertEqual(st.page_delivery_attempts, [])
        self.assertGreaterEqual(wire.closed, 1)

        # Case 2: 2 of 4 answered during open_send() -> close stale body
        # unwritten; next beat sends truthful '2 questions are waiting'.
        st2 = _SpineState()
        conn2 = _R2AttackConn(st2)
        rids2 = [st2.add_overdue_request() for _ in range(4)]
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=_QUIET_HARM_RISK,
        ):
            self.assertEqual(
                paging.sweep_pages(conn2, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )

        def answer_two(_ep, _body, _ref):
            st2.answer(rids2[0])
            st2.answer(rids2[1])

        wire2 = _OpenSendHookWire(on_open=answer_two)
        res2 = page_delivery.beat(conn2, tenant_id=TENANT, wire=wire2)
        self.assertEqual(
            wire2.sent, [],
            "_attempt_open sent stale '4 questions are waiting' when only 2 waited at intent commit",
        )
        self.assertEqual(res2["sent"], 0)
        self.assertEqual(st2.page_delivery_attempts, [])

        wire2_next = _FakeWire()
        res2_next = page_delivery.beat(conn2, tenant_id=TENANT, wire=wire2_next)
        self.assertEqual(res2_next["sent"], 1)
        self.assertEqual(len(wire2_next.sent), 1)
        self.assertIn("2 questions are waiting", wire2_next.sent[0][1])

    def test_D2b_blank_backup_and_unroutable_roster_recheck_live_count_inside_tx(self):
        """D2b (BLOCKING): Both the blank-endpoint backup promotion loop and
        `_manual_unroutable_appeal` must re-check live count inside their
        committing transactions after `_lock_page`, never promoting a counted
        page to `manual_required` once all carried questions are answered."""
        # Part 1: Blank-endpoint backup Page 2 answered while Page 1's backup
        # SMS is in flight during the same `_deliver_due` pass.
        st = _SpineState()
        conn = _R2AttackConn(st)
        p1 = str(uuid.uuid4())
        st.pages[p1] = {
            "page_id": p1, "tenant_id": TENANT, "subject_kind": "escalation_task",
            "subject_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "contact_ref": ONCALL, "channel": "seam",
            "sent_at": st.now - timedelta(minutes=40),
            "ack_deadline": st.now - timedelta(minutes=10),
            "acked_at": None, "acked_by": None,
            "stale_sealed_at": st.now - timedelta(minutes=5),
            "item_count": None,
        }
        st.page_deliveries[p1] = {
            "tenant_id": TENANT, "page_id": p1, "sealed_cascade": "backup",
            "roster_revision": 1, "phase": "backup",
            "escalated_at": st.now - timedelta(minutes=5),
            "backup_deadline": st.now + timedelta(minutes=10),
            "manual_required_at": None,
        }
        rids = [st.add_overdue_request() for _ in range(4)]
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=_QUIET_HARM_RISK,
        ):
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )
        p2 = next(pid for pid in st.pages if pid != p1)
        st.pages[p2]["stale_sealed_at"] = st.now - timedelta(minutes=1)
        st.roster.append((TENANT, 2, "primary", ONCALL, EP_PRIMARY))
        st.roster.append((TENANT, 2, "backup", BACKUP, "   "))
        st.page_deliveries[p2] = {
            "tenant_id": TENANT, "page_id": p2, "sealed_cascade": "backup",
            "roster_revision": 2, "phase": "backup",
            "escalated_at": st.now - timedelta(minutes=1),
            "backup_deadline": st.now + timedelta(minutes=14),
            "manual_required_at": None,
        }

        def answer_p2_during_p1(_ep, _body, _ref):
            for rid in rids:
                st.answer(rid)

        wire = _OpenSendHookWire(on_send=answer_p2_during_p1)
        res = page_delivery.deliver_due(conn, tenant_id=TENANT, wire=wire)
        self.assertEqual(
            res["manual"], 0,
            "blank-backup loop promoted 0-waiting Page 2 to manual_required using stale pre-loop live_count",
        )
        self.assertEqual(st.page_deliveries[p2]["phase"], "backup")

        # Part 2: Unroutable roster answered immediately after the pre-loop
        # `due_live` snapshot finishes, before `_manual_unroutable_appeal`
        # opens its committing transaction.
        st2 = _SpineState()
        st2.roster = [(TENANT, 1, "primary", ONCALL, "   ")]
        rids2 = [st2.add_overdue_request() for _ in range(4)]
        setup_conn = _R2AttackConn(st2)
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=_QUIET_HARM_RISK,
        ):
            self.assertEqual(
                paging.sweep_pages(setup_conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )
        answered_once = [False]

        def answer_after_due_live_snapshot(q, _params):
            if (not answered_once[0]
                    and q.startswith("SELECT r.request_id, r.seal_salt FROM spine.record_requests r")):
                answered_once[0] = True
                for rid in rids2:
                    st2.answer(rid)

        conn2 = _R2AttackConn(st2, on_after_sql=answer_after_due_live_snapshot)
        res2 = page_delivery.deliver_due(conn2, tenant_id=TENANT, wire=_FakeWire())
        self.assertTrue(answered_once[0], "hook did not observe due_live snapshot")
        self.assertEqual(
            res2["manual"], 0,
            "_manual_unroutable_appeal opened manual_required on 0-waiting page",
        )
        self.assertEqual(st2.page_deliveries, {})

    def test_D3_live_counted_page_counts_enforces_tenancy_first_and_canonical_keys(self):
        """D3 (BLOCKING): `record_requests.live_counted_page_counts` must
        enforce `assert_session_tenant(cur, tenant_id)` BEFORE querying
        `spine.record_request_page_items` (both when items are absent and when
        items exist) and must canonicalize `page_fallbacks` UUID keys so
        non-lowercase canonical UUIDs never silently fall back to stale
        creation-time `item_count`."""
        # Case 1: foreign session tenant + no matching items -> must raise
        # ValueError and never query spine.record_request_page_items.
        st = _SpineState()
        st.tenant = TENANT_B
        conn = _R2AttackConn(st)
        with self.assertRaises(
            ValueError,
            msg="live_counted_page_counts returned fallback on foreign session tenant without tenancy check",
        ):
            record_requests.live_counted_page_counts(
                conn, tenant_id=TENANT, page_fallbacks={str(uuid.uuid4()): 4},
            )
        self.assertFalse(
            any("record_request_page_items" in q for q, _p in conn.executed_sql),
            f"queried spine.record_request_page_items before tenancy check: {conn.executed_sql}",
        )

        # Case 2: foreign session tenant + populated items for TENANT -> must
        # fail at assert_session_tenant BEFORE querying record_request_page_items.
        st2 = _SpineState()
        setup_conn = _R2AttackConn(st2)
        rids = [st2.add_overdue_request() for _ in range(2)]
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=_QUIET_HARM_RISK,
        ):
            self.assertEqual(
                paging.sweep_pages(setup_conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )
        [page_id] = list(st2.pages)
        st2.tenant = TENANT_B
        conn2 = _R2AttackConn(st2)
        with self.assertRaises(ValueError):
            record_requests.live_counted_page_counts(
                conn2, tenant_id=TENANT, page_fallbacks={page_id: 2},
            )
        self.assertFalse(
            any("record_request_page_items" in q for q, _p in conn2.executed_sql),
            f"queried spine.record_request_page_items cross-tenant before assert_session_tenant: {conn2.executed_sql}",
        )

        # Case 3: non-lowercase canonical UUID key when all carried questions
        # are answered -> must return 0, never stale fallback 2.
        st2.tenant = TENANT
        for rid in rids:
            st2.answer(rid)
        conn3 = _R2AttackConn(st2)
        upper_pid = page_id.upper()
        live_map = record_requests.live_counted_page_counts(
            conn3, tenant_id=TENANT, page_fallbacks={upper_pid: 2},
        )
        self.assertEqual(
            set(live_map.values()), {0},
            f"live_counted_page_counts returned stale fallback for uppercase UUID key: {live_map!r}",
        )
        self.assertEqual(
            page_delivery._live_record_request_count(
                conn3, tenant_id=TENANT, page_id=upper_pid, fallback_count=2,
            ),
            0,
            "_live_record_request_count returned stale fallback for uppercase page_id",
        )


if __name__ == "__main__":
    unittest.main()
