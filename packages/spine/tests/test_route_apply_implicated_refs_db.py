"""Live PostgreSQL 18 witness for #2098: W6-3 `implicated_refs` monotonicity in `route/apply.py::_write`.

Proves against real PostgreSQL 18 + `console.queue` (migration 0038) that:
  1. `implicated_refs=[]` NEVER wipes existing `implicated_refs`.
  2. Re-routing with a disjoint chain or subset UNIONS into `implicated_refs`
     instead of overwriting or shrinking it.
  3. `implicated_refs=None` preserves existing `implicated_refs` (and keeps NULL
     as NULL).
  4. Duplicate, NULL, and blank elements are deduplicated, stripped, and sorted
     deterministically (`COLLATE "C"`).
  5. Re-routing an elevated card across two different chains keeps ALL seats from
     both chains blinded in `console.queue`, while unimplicated seats and
     no-claim readers still see the shielded row.
  6. Concurrent `commit_action` writers on the same card serialize on the row
     lock and monotonically union at SQL level without dropping either writer's
     implicated refs.
"""
from __future__ import annotations

import pathlib
import sys
import threading
import time
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import READER_ROLE  # noqa: E402
from packages.spine.route.apply import (  # noqa: E402
    _write, commit_action, route_card)
from packages.spine.route.resolve import RoutingException  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    Base, CardState, Overlay, Protect, Resolve)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)


class _ObservedCursor(psycopg.Cursor):
    def execute(self, query, params=None, **kwargs):
        if self.connection.before_sql:
            self.connection.before_sql(str(query), params)
        return super().execute(query, params, **kwargs)


class _ObservedConnection(psycopg.Connection):
    before_sql = None


class RouteApplyImplicatedRefsDBTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        self.threads = []
        self.releases = []
        self.connections = []
        self.addCleanup(self._cleanup_workers)

    def _cleanup_workers(self):
        for ev in self.releases:
            ev.set()
        for t in self.threads:
            t.join(15)
        for c in self.connections:
            if any(t.is_alive() for t in self.threads):
                c.cancel()
        for t in self.threads:
            t.join(5)
        for c in self.connections:
            c.close()

    def _triaged_card(self, *, implicated_refs=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s::text[]) RETURNING card_id",
                (T1, implicated_refs),
            )
            return str(cur.fetchone()[0])

    def _elevate(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'elevated', "
                "'a matter under shield', '{}', 'normal')",
                (T1, card_id),
            )

    def _implicated_refs(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT implicated_refs FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            return cur.fetchone()[0]

    def _ratify(self, card_id, *, implicated_refs, literal="claim.ratified",
                conn=None):
        return commit_action(
            conn or self.conn, T1, card_id, "operator_ratify",
            {"_actor": {"type": "system_job", "ref": "w6_3.witness"}},
            expect_base="triaged", implicated_refs=implicated_refs,
            literal=literal,
        )

    def _queue_cards(self, *, seat=None):
        with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
            with fresh.transaction():
                with fresh.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)", (T1,)
                    )
                    if seat is not None:
                        cur.execute(
                            "SELECT set_config('app.reader_seat', %s, true)",
                            (seat,),
                        )
                    cur.execute("SELECT card_id::text FROM console.queue")
                    return [r[0] for r in cur.fetchall()]

    def test_empty_list_never_wipes_existing_implicated_refs(self):
        card = self._triaged_card(implicated_refs=["op_a", "op_b"])
        self._ratify(card, implicated_refs=[])
        self.assertEqual(
            self._implicated_refs(card), ["op_a", "op_b"],
            "passing implicated_refs=[] wiped existing W6-3 implicated_refs in PG",
        )

    def test_reroute_with_disjoint_or_subset_unions_monotonically(self):
        card = self._triaged_card(implicated_refs=["op_a", "op_b"])
        self._ratify(card, implicated_refs=["op_c"], literal="claim.ratified")
        self.assertEqual(self._implicated_refs(card), ["op_a", "op_b", "op_c"])

        self._ratify(card, implicated_refs=["op_a"], literal="claim.reratified")
        self.assertEqual(self._implicated_refs(card), ["op_a", "op_b", "op_c"])

    def test_none_preserves_existing_and_null_with_empty_stays_null(self):
        kept = self._triaged_card(implicated_refs=["op_a"])
        self._ratify(kept, implicated_refs=None)
        self.assertEqual(self._implicated_refs(kept), ["op_a"])

        untouched = self._triaged_card(implicated_refs=None)
        self._ratify(untouched, implicated_refs=[], literal="claim.ratified")
        self.assertIsNone(self._implicated_refs(untouched))
        self._ratify(untouched, implicated_refs=[None, ""],
                     literal="claim.reratified")
        self.assertIsNone(self._implicated_refs(untouched))

    def test_deduplicates_strips_nulls_and_sorts_deterministically(self):
        from_null = self._triaged_card(implicated_refs=None)
        self._ratify(
            from_null,
            implicated_refs=["op_b", "op_a", "op_a", None, "", "   ", "\u200b"],
        )
        self.assertEqual(self._implicated_refs(from_null), ["op_a", "op_b"])

        from_empty = self._triaged_card(implicated_refs=[])
        self._ratify(from_empty, implicated_refs=["op_a", "op_a"])
        self.assertEqual(self._implicated_refs(from_empty), ["op_a"])

        # Pre-existing messy DB array (duplicates, unsorted, NULL element)
        # is cleaned and unioned atomically in SQL.
        messy = self._triaged_card(implicated_refs=["op_b", None, "op_a", "op_a"])
        self._ratify(messy, implicated_refs=["op_c", None])
        self.assertEqual(self._implicated_refs(messy), ["op_a", "op_b", "op_c"])

    def test_preserves_preexisting_blank_strings_under_0160_monotonic_trigger(self):
        """Migration 0160 (`cards_monotonic_state_guard`) preserves ALL non-NULL
        elements in OLD.implicated_refs verbatim (including '' / '   ').
        `commit_action` with `implicated_refs=None` or new refs must never trip
        23514 CheckViolation by stripping pre-existing blank entries."""
        card = self._triaged_card(implicated_refs=["op_a", "   "])
        self._ratify(card, implicated_refs=None, literal="claim.ratified")
        self.assertEqual(self._implicated_refs(card), ["   ", "op_a"])

        self._ratify(
            card,
            implicated_refs=["op_b", "", "   "],
            literal="claim.reratified",
        )
        self.assertEqual(self._implicated_refs(card), ["   ", "op_a", "op_b"])

    def test_direct_write_preserves_and_unions_in_sql(self):
        card = self._triaged_card(implicated_refs=["op_a", "op_b"])
        before = CardState(base=Base.TRIAGED, resolve=Resolve.NONE,
                           protect=Protect.NONE, overlay=Overlay.NONE)
        after = CardState(base=Base.TRIAGED, resolve=Resolve.NONE,
                          protect=Protect.NONE, overlay=Overlay.NONE)
        with self.conn.transaction(), self.conn.cursor() as cur:
            _write(cur, T1, card, "operator_ratify", before, after, [], 0)
        self.assertEqual(self._implicated_refs(card), ["op_a", "op_b"])

        with self.conn.transaction(), self.conn.cursor() as cur:
            _write(cur, T1, card, "operator_ratify", before, after, ["op_c"], 0)
        self.assertEqual(self._implicated_refs(card), ["op_a", "op_b", "op_c"])

    def test_rerouting_elevated_card_keeps_BOTH_chains_blinded_in_console_queue(self):
        card = self._triaged_card()
        self._elevate(card)

        out1 = route_card(
            self.conn, tenant_id=T1, card_id=card,
            issue_class="access.entrance",
            entities=["asset-opener-aspen-w"], urgency="urgent",
            calendar_window="business_hours", now=NOW,
        )
        self.assertIsInstance(out1, RoutingException)
        first_refs = list(self._implicated_refs(card))
        self.assertIn("seat-doors-access", first_refs)

        # Simulate re-routing the elevated card on a second classification/asset.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET base = 'triaged' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card),
            )
        out2 = route_card(
            self.conn, tenant_id=T1, card_id=card,
            issue_class="access.vertical_transport",
            entities=["asset-elev-aspen-3"], urgency="urgent",
            calendar_window="business_hours", now=NOW,
        )
        self.assertIsInstance(out2, RoutingException)
        combined = self._implicated_refs(card)
        self.assertIn("seat-doors-access", combined,
                      "re-routing dropped the first walk's implicated seat")
        self.assertIn("seat-vertical-transport", combined,
                      "re-routing failed to add the second walk's implicated seat")
        for ref in first_refs:
            self.assertIn(ref, combined)
        self.assertEqual(combined, sorted(set(combined)))

        # W6-3 enforcement in console.queue: EVERY seat from BOTH walks is blinded.
        for seat in ("seat-doors-access", "seat-vertical-transport"):
            with self.subTest(implicated_seat=seat):
                self.assertNotIn(
                    card, self._queue_cards(seat=seat),
                    f"implicated seat {seat!r} regained visibility after re-routing",
                )
        # Unimplicated seat and no-claim reader still see the shielded row.
        self.assertIn(card, self._queue_cards(seat="seat-grounds-night"))
        self.assertIn(card, self._queue_cards(seat=None))

    def test_concurrent_writers_union_without_dropping_either_implicated_set(self):
        card = self._triaged_card(implicated_refs=["op_a"])

        c1 = _ObservedConnection.connect(
            db_util.DSN, autocommit=True, cursor_factory=_ObservedCursor
        )
        c2 = _ObservedConnection.connect(
            db_util.DSN, autocommit=True, cursor_factory=_ObservedCursor
        )
        self.connections.extend([c1, c2])
        for c in (c1, c2):
            c.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            c.execute("SET statement_timeout = '12s'")

        reached, release = threading.Event(), threading.Event()
        self.releases.append(release)

        def pause_before_update(query, _params):
            if query.startswith("UPDATE spine.cards SET base ="):
                c1.before_sql = None
                reached.set()
                if not release.wait(10):
                    raise AssertionError("barrier timed out")

        c1.before_sql = pause_before_update

        out1, out2 = {}, {}

        def run1():
            try:
                self._ratify(card, implicated_refs=["op_b"],
                             literal="claim.ratified", conn=c1)
            except Exception as exc:  # noqa: BLE001
                out1["error"] = exc
            finally:
                out1["done"] = True

        def run2():
            try:
                self._ratify(card, implicated_refs=["op_c"],
                             literal="claim.reratified", conn=c2)
            except Exception as exc:  # noqa: BLE001
                out2["error"] = exc
            finally:
                out2["done"] = True

        t1 = threading.Thread(target=run1)
        t2 = threading.Thread(target=run2)
        self.threads.extend([t1, t2])
        t1.start()
        self.assertTrue(reached.wait(8), "writer 1 never reached its card UPDATE")

        t2.start()
        # Prove writer 2 genuinely blocks on writer 1's row lock before releasing.
        deadline = time.monotonic() + 8
        pace = threading.Event()
        blocked = False
        while time.monotonic() < deadline:
            if out2.get("done"):
                break
            pids = self.conn.execute(
                "SELECT pg_blocking_pids(%s)", (c2.info.backend_pid,)
            ).fetchone()[0]
            if c1.info.backend_pid in pids:
                blocked = True
                break
            pace.wait(0.01)
        self.assertTrue(blocked, "writer 2 did not block on writer 1's card lock")

        release.set()
        t1.join(15)
        t2.join(15)
        self.assertNotIn("error", out1)
        self.assertNotIn("error", out2)
        self.assertEqual(
            self._implicated_refs(card), ["op_a", "op_b", "op_c"],
            "concurrent writers dropped an implicated ref",
        )


if __name__ == "__main__":
    unittest.main()
