"""Live PG18 witnesses for #2518, #2519, and #2521 (paging & page delivery).

Exercises real PostgreSQL 18 schema constraints (0120, 0134:112, 0134:130)
and `fold_staging` on isolated synthetic campuses:
  #2518  `sweep_pages` rejects malformed/unknown `window_at` returns before any
         sweep write (no stale seals, no pages, no quarantine marks).
  #2519  (a) `beat` and `deliver_due` reject invalid `wire.wire` tokens before
         committing `escalate_due`/`expire_backups` or opening the wire.
         (b) `deliver_due` settles `None`/blank/invisible `provider_ref` safely
         as `('unknown', NULL)` under 0134:130 without stranding `'submitting'`
         or aborting remaining due pages.
  #2521  `acknowledge_page` and `record_manual_fallback` write canonical
         `page_id` from PostgreSQL `RETURNING` into `page.acknowledged` and
         `page.manual_fallback_recorded` seals so exact JSONB correlation
         `payload->>'page_id' = p.page_id::text` holds after folding even for
         uppercase, `{braced}`, and 32-hex UUID inputs.

Fictional data only: `+12015550171`, `+12015550172`, fictional seat handles,
explicit clocks.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.paging import acknowledge_page, sweep_pages  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

ONCALL = "oncall-2518-primary"
BACKUP = "oncall-2518-backup"
EP_PRIMARY = "+12015550171"
EP_BACKUP = "+12015550172"
FIXED_NOW = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731


class _VirtualClock:
    def __init__(self, start: float = 500.0):
        self.t = start

    def __call__(self) -> float:
        return self.t


class _BadNameWire:
    """Wire carrying an invalid `.wire` token; fails if ever opened/sent."""

    def __init__(self, wire_name):
        self.wire = wire_name
        self.opened = 0

    def open_send(self, *, endpoint, body, client_ref):
        self.opened += 1
        raise AssertionError("wire.open_send must not be called")

    def send(self, *, endpoint, body, client_ref):
        self.opened += 1
        raise AssertionError("wire.send must not be called")


class _ScriptedSendWire:
    """Wire returning scripted `provider_ref` values in order."""

    wire = "fake"

    def __init__(self, results):
        self._results = list(results)
        self.calls = []

    def send(self, *, endpoint, body, client_ref):
        self.calls.append((endpoint, body, client_ref))
        return self._results.pop(0)


class PagingDelivery251825192521PG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def _fresh_campus(self, *, with_backup: bool = False):
        tenant = str(uuid.uuid4())
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional 2518 College', true)",
                (tenant, "fix2518-" + tenant[:8]))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", (tenant, ONCALL))
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                "%s, 'fixture')", (tenant, ONCALL, EP_PRIMARY))
            if with_backup:
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES (%s, 1, "
                    "'backup', %s, %s, 'fixture')",
                    (tenant, BACKUP, EP_BACKUP))
        return conn, tenant

    def _breach_task(self, conn, tenant):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'received') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - "
                "interval '300 minutes' WHERE tenant_id = %s AND card_id = %s",
                (tenant, card))
        sweep_stale(conn, tenant_id=tenant)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND resolved_at IS NULL", (tenant, card))
            return card, cur.fetchone()[0]

    def _breach_page(self, conn, tenant):
        card, task = self._breach_task(conn, tenant)
        sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS,
                    now=FIXED_NOW)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = 'escalation_task' "
                "  AND subject_id = %s", (tenant, task))
            return cur.fetchone()[0], card, task

    # ── #2518 ──────────────────────────────────────────────────────────
    def test_2518_invalid_window_regime_raises_before_any_sweep_writes(self):
        conn, tenant = self._fresh_campus()
        # Seed an open escalation task AND a fold-quarantine row AND an
        # overdue unsealed page so every arm would write if executed.
        page_existing, _, _ = self._breach_page(conn, tenant)
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '5 minutes' WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_existing))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s, %s, 'witness-2518') "
                "RETURNING quarantine_id::text",
                (tenant, json.dumps({"literal": "claim.ratified"})))
            qid = cur.fetchone()[0]
        self._breach_task(conn, tenant)

        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.pages WHERE tenant_id = %s",
                        (tenant,))
            pages_before = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s", (tenant,))
            staging_before = cur.fetchone()[0]

        for bad in (None, "", "BUSINESS_HOURS", "daytime", "open",
                    "after_hours\n"):
            with self.subTest(regime=repr(bad)):
                with self.assertRaises(ValueError):
                    sweep_pages(conn, tenant_id=tenant,
                                window_at=lambda _m, v=bad: v, now=FIXED_NOW)

        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.pages WHERE tenant_id = %s",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], pages_before)
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s", (tenant,))
            self.assertEqual(cur.fetchone()[0], staging_before)
            cur.execute("SELECT stale_sealed_at FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (tenant, page_existing))
            self.assertIsNone(cur.fetchone()[0])
            cur.execute("SELECT paged_at FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s AND quarantine_id = %s",
                        (tenant, qid))
            self.assertIsNone(cur.fetchone()[0])

    # ── #2519 (wire.wire) ──────────────────────────────────────────────
    def test_2519_invalid_wire_name_refused_before_escalation_or_open(self):
        conn, tenant = self._fresh_campus(with_backup=True)
        stale_page, _, _ = self._breach_page(conn, tenant)
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '5 minutes' WHERE tenant_id = %s AND page_id = %s",
                (tenant, stale_page))
        sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS,
                    now=FIXED_NOW)
        fresh_page, _, _ = self._breach_page(conn, tenant)

        for bad in ("BadWire", "fake\n", "1bad", "", "a" + "0" * 32, None):
            with self.subTest(wire=repr(bad)):
                wire = _BadNameWire(bad)
                with self.assertRaises(ValueError):
                    page_delivery.beat(
                        conn, tenant_id=tenant, wire=wire,
                        judgment=page_delivery.Judgment(clock=_VirtualClock()))
                self.assertEqual(wire.opened, 0)
                with self.assertRaises(ValueError):
                    page_delivery.deliver_due(
                        conn, tenant_id=tenant, wire=wire,
                        judgment=page_delivery.Judgment(clock=_VirtualClock()))
                self.assertEqual(wire.opened, 0)

        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.page_deliveries "
                        "WHERE tenant_id = %s", (tenant,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "beat escalated before rejecting bad wire.wire")
            cur.execute("SELECT count(*) FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (tenant, fresh_page))
            self.assertEqual(cur.fetchone()[0], 0)

    # ── #2519 (provider_ref + 0134:130) ────────────────────────────────
    def test_2519_blank_or_none_provider_ref_settles_unknown_and_continues(self):
        for bad_ref in (None, "", "   ", "\u200b"):
            with self.subTest(provider_ref=repr(bad_ref)):
                conn, tenant = self._fresh_campus()
                p1, _, _ = self._breach_page(conn, tenant)
                p2, _, _ = self._breach_page(conn, tenant)
                wire = _ScriptedSendWire([bad_ref, "SM-fictional-ok-2"])
                out = page_delivery.beat(
                    conn, tenant_id=tenant, wire=wire,
                    judgment=page_delivery.Judgment(clock=_VirtualClock()))
                self.assertEqual(out["sent"], 2, out)
                self.assertEqual(out["unknown"], 1, out)
                self.assertEqual(out["accepted"], 1, out)
                self.assertEqual(out["refused"], 0, out)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT page_id::text, state, provider_ref, "
                        "lease_token IS NULL "
                        "FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s ORDER BY created_at, attempt_id",
                        (tenant,))
                    rows = cur.fetchall()
                by_page = {pid: (st, pref, cleared)
                           for pid, st, pref, cleared in rows}
                self.assertEqual(by_page[p1], ("unknown", None, True))
                self.assertEqual(
                    by_page[p2], ("accepted", "SM-fictional-ok-2", True))
                fold_staging(conn, tenant_id=tenant)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT payload->>'outcome' FROM spine.events "
                        "WHERE tenant_id = %s "
                        "  AND literal = 'page.delivery_attempted' "
                        "  AND payload->>'page_id' = %s", (tenant, p1))
                    self.assertEqual(cur.fetchall(), [("unknown",)])

    # ── #2521 ──────────────────────────────────────────────────────────
    def test_2521_acknowledge_and_manual_fallback_seal_canonical_page_id(self):
        conn, tenant = self._fresh_campus()
        forms = (
            ("uppercase", lambda u: str(u).upper()),
            ("braced", lambda u: "{" + str(u) + "}"),
            ("hex32", lambda u: u.hex),
        )
        for label, fmt in forms:
            with self.subTest(act="acknowledge_page", form=label):
                page_id, _, _ = self._breach_page(conn, tenant)
                supplied = fmt(uuid.UUID(page_id))
                self.assertNotEqual(supplied, page_id)
                acknowledge_page(
                    conn, tenant_id=tenant, page_id=supplied,
                    actor_ref=ONCALL)
                fold_staging(conn, tenant_id=tenant)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT e.payload->>'page_id' "
                        "FROM spine.events e "
                        "JOIN spine.pages p ON p.tenant_id = e.tenant_id "
                        "  AND e.payload->>'page_id' = p.page_id::text "
                        "WHERE e.tenant_id = %s "
                        "  AND e.literal = 'page.acknowledged' "
                        "  AND p.page_id = %s", (tenant, page_id))
                    self.assertEqual(cur.fetchall(), [(page_id,)])

        for label, fmt in forms:
            with self.subTest(act="record_manual_fallback", form=label):
                page_id, _, _ = self._breach_page(conn, tenant)
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '5 minutes' WHERE tenant_id = %s "
                        "  AND page_id = %s", (tenant, page_id))
                sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS,
                            now=FIXED_NOW)
                out = page_delivery.beat(conn, tenant_id=tenant, wire=None)
                self.assertEqual(out.get("manual"), 1, out)
                supplied = fmt(uuid.UUID(page_id))
                self.assertNotEqual(supplied, page_id)
                page_delivery.record_manual_fallback(
                    conn, tenant_id=tenant, page_id=supplied,
                    actor_ref=ONCALL, outcome="reached",
                    reached_ref="desk-2521")
                fold_staging(conn, tenant_id=tenant)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT e.payload->>'page_id' "
                        "FROM spine.events e "
                        "JOIN spine.pages p ON p.tenant_id = e.tenant_id "
                        "  AND e.payload->>'page_id' = p.page_id::text "
                        "WHERE e.tenant_id = %s "
                        "  AND e.literal = 'page.manual_fallback_recorded' "
                        "  AND p.page_id = %s", (tenant, page_id))
                    self.assertEqual(cur.fetchall(), [(page_id,)])


if __name__ == "__main__":
    unittest.main()
