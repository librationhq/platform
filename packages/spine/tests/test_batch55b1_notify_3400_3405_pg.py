"""Batch 55B-1 live PG18 regression tests under `spine_app` + `FORCE RLS`
for #3400 and #3403.

Verifies against real PostgreSQL 18 + restricted `spine_app` (NOSUPERUSER,
NOBYPASSRLS, FORCE ROW LEVEL SECURITY) with explicit clocks and fictional
data only (`example.edu`, synthetic UUIDs):
  - #3400 [P1] (`packages/spine/notify/draft.py::assess_and_draft`):
      * Unset-tenant and wrong-tenant sessions fail with tenancy errors
        BEFORE urgency/argument validation, leaving 0 snapshots, 0 audience
        slots, 0 notices, and `cards.protect` unchanged.
      * `EvilUrgencyStr` (`str` subclass spoofing `"routine"`) and
        `"urn:uuid:..."` identifiers fail cleanly BEFORE Tx 1 for BOTH
        empty (`recipient_count == 0`) and non-empty (`recipient_count > 0`)
        audiences with zero snapshots, zero `impact.assessed` events, zero
        audience slots, and zero `protect` stranding.
      * Real PG18 `REPEATABLE READ` and `SERIALIZABLE` (both `autocommit=False`
        via `conn.isolation_level` and `autocommit=True` via
        `SET default_transaction_isolation`) plus active `INTRANS` fail
        cleanly BEFORE Tx 1 and Tx 2 with zero partial-commit stranding and
        leave `autocommit=False` connections cleanly `IDLE`.
      * Valid `READ COMMITTED` `autocommit=False, IDLE` succeeds cleanly for
        both `recipient_count == 0` and `recipient_count > 0` and returns
        the connection to `IDLE`.
  - #3403 [P1] (`packages/spine/notify/living_candidate.py::acquire_candidate`):
      * Against a real active notice under `spine_app`, `FlipTz` (returning
        `timedelta(0)` on call 1 and `None` on call 2) under non-UTC host
        `TZ` blocks inverted windows before SQL and produces exact unshifted
        UTC `consumed_inputs` with `FlipTz.calls == 1` on valid windows.
      * Valid non-UTC aware offsets (`+05:30`, `-04:00`) normalize cleanly
        to exact UTC instants.
"""
from __future__ import annotations

import os
import pathlib
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import living_candidate as lc_mod  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000005599"
NOW = datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)
SPACE_EMPTY = "space-b55b1-empty"
SPACE_LIVE = "space-b55b1-live"


class _EvilUrgencyStr(str):
    def __eq__(self, other):
        return other == "routine"

    def __hash__(self):
        return hash("routine")


class _FlipTz(tzinfo):
    def __init__(self, first: timedelta = timedelta(0)):
        self._first = first
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class Batch55b1Notify3400And3403PgTest(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM spine.graph_releases "
                "WHERE tenant_id = %s ORDER BY release_id DESC LIMIT 1",
                (T1,),
            )
            rel_id, ont_id = cur.fetchone()
            for sp, label in (
                (SPACE_EMPTY, "Batch 55B1 Empty Annex"),
                (SPACE_LIVE, "Batch 55B1 Live Hall"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                    " epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    " '{\"source_document\":\"b55b1.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, rel_id, ont_id, sp, label),
                )
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, 'm-b55b1-res@example.edu', %s, 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, SPACE_LIVE, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW - timedelta(hours=1)),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, 'm-b55b1-res@example.edu', 'email', 'b55b1-res@example.edu', false, "
                " 'sis.housing', %s, %s) ON CONFLICT DO NOTHING",
                (T1, NOW - timedelta(hours=1), NOW - timedelta(hours=1)),
            )

    def _app_conn(self, tenant_id: str | None = T1, *, autocommit: bool = True):
        dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        conn = psycopg.connect(dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            if autocommit:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            else:
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _make_card(self) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') "
                "RETURNING card_id",
                (T1,),
            )
            return str(cur.fetchone()[0])

    def _card_state(self, card_id: str) -> tuple[str, int, int, int, int]:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            protect = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            snaps = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.audiences WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            auds = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            notices = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'impact.assessed'",
                (T1, card_id),
            )
            events = cur.fetchone()[0]
        return (protect, snaps, auds, notices, events)

    def _with_tz(self, tz_name: str):
        old_tz = os.environ.get("TZ")

        def _restore():
            if old_tz is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = old_tz
            if hasattr(time, "tzset"):
                time.tzset()

        self.addCleanup(_restore)
        os.environ["TZ"] = tz_name
        if hasattr(time, "tzset"):
            time.tzset()

    # ── #3400 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3400_unset_and_wrong_tenant_refused_before_urgency_with_zero_mutations(self):
        card = self._make_card()
        unset_conn = self._app_conn(tenant_id=None, autocommit=False)
        wrong_conn = self._app_conn(tenant_id=T2, autocommit=False)

        for bad_urgency in ("p99-invalid", _EvilUrgencyStr("p99-forged")):
            with self.assertRaisesRegex(ValueError, "no tenant context|app.tenant_id"):
                assess_and_draft(
                    unset_conn,
                    tenant_id=T1,
                    card_id=card,
                    entities=[SPACE_LIVE],
                    owner_ref="ops-lead",
                    now=NOW,
                    urgency=bad_urgency,
                )
            self.assertEqual(unset_conn.info.transaction_status, TransactionStatus.IDLE)

            with self.assertRaisesRegex(ValueError, "session's tenant"):
                assess_and_draft(
                    wrong_conn,
                    tenant_id=T1,
                    card_id=card,
                    entities=[SPACE_LIVE],
                    owner_ref="ops-lead",
                    now=NOW,
                    urgency=bad_urgency,
                )
            self.assertEqual(wrong_conn.info.transaction_status, TransactionStatus.IDLE)

        self.assertEqual(self._card_state(card), ("impact_assessing", 0, 0, 0, 0))

    def test_pg_3400_evil_urgency_str_and_urn_uuid_zero_stranding_empty_and_nonempty(self):
        conn = self._app_conn(T1, autocommit=True)
        card_empty = self._make_card()
        card_live = self._make_card()

        # Empty audience (recipient_count == 0): EvilUrgencyStr must NOT seal or move protect!
        with self.assertRaisesRegex(ValueError, "urgency"):
            assess_and_draft(
                conn,
                tenant_id=T1,
                card_id=card_empty,
                entities=[SPACE_EMPTY],
                owner_ref="ops-lead",
                now=NOW,
                urgency=_EvilUrgencyStr("p99-forged"),
            )
        self.assertEqual(self._card_state(card_empty), ("impact_assessing", 0, 0, 0, 0))

        # Non-empty audience (recipient_count > 0): EvilUrgencyStr must NOT strand in guiding!
        with self.assertRaisesRegex(ValueError, "urgency"):
            assess_and_draft(
                conn,
                tenant_id=T1,
                card_id=card_live,
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency=_EvilUrgencyStr("p99-forged"),
            )
        self.assertEqual(self._card_state(card_live), ("impact_assessing", 0, 0, 0, 0))

        # Non-canonical urn:uuid tenant_id and card_id refused cleanly with ValueError (never 22P02).
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            assess_and_draft(
                conn,
                tenant_id=f"urn:uuid:{T1}",
                card_id=card_live,
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        with self.assertRaisesRegex(ValueError, "card_id"):
            assess_and_draft(
                conn,
                tenant_id=T1,
                card_id=f"urn:uuid:{card_live}",
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(self._card_state(card_live), ("impact_assessing", 0, 0, 0, 0))

    def test_pg_3400_bad_owner_ref_zero_stranding_empty_and_nonempty_and_tenancy_first(self):
        class _EvilOwnerStr(str):
            pass

        conn = self._app_conn(T1, autocommit=False)
        card_empty = self._make_card()
        card_live = self._make_card()
        bad_owners = (
            "",
            "   ",
            "\u200b",
            "ops\nlead",
            "ops\u202elead",
            None,
            123,
            _EvilOwnerStr("ops-lead"),
        )
        for bad_owner in bad_owners:
            with self.subTest(owner=repr(bad_owner), cls=type(bad_owner).__name__):
                for card_id, space in ((card_empty, SPACE_EMPTY), (card_live, SPACE_LIVE)):
                    with self.assertRaises(ValueError):
                        assess_and_draft(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            entities=[space],
                            owner_ref=bad_owner,  # type: ignore[arg-type]
                            now=NOW,
                            urgency="routine",
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    self.assertEqual(
                        self._card_state(card_id), ("impact_assessing", 0, 0, 0, 0)
                    )

        # Unset and wrong-tenant sessions with bad owner_ref still fail tenancy FIRST.
        unset_conn = self._app_conn(tenant_id=None, autocommit=False)
        wrong_conn = self._app_conn(tenant_id=T2, autocommit=False)
        with self.assertRaisesRegex(ValueError, "no tenant context|app.tenant_id"):
            assess_and_draft(
                unset_conn,
                tenant_id=T1,
                card_id=card_live,
                entities=[SPACE_LIVE],
                owner_ref="   ",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(unset_conn.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            assess_and_draft(
                wrong_conn,
                tenant_id=T1,
                card_id=card_live,
                entities=[SPACE_LIVE],
                owner_ref="   ",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(wrong_conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card_live), ("impact_assessing", 0, 0, 0, 0))

    def test_pg_3400_repeatable_read_serializable_and_intrans_zero_partial_commit_stranding(self):
        card = self._make_card()

        # 1) REPEATABLE READ on autocommit=False
        rr_conn = self._app_conn(T1, autocommit=False)
        rr_conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            assess_and_draft(
                rr_conn,
                tenant_id=T1,
                card_id=card,
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(rr_conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card), ("impact_assessing", 0, 0, 0, 0))

        # 2) SERIALIZABLE on autocommit=False
        ser_conn = self._app_conn(T1, autocommit=False)
        ser_conn.isolation_level = psycopg.IsolationLevel.SERIALIZABLE
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            assess_and_draft(
                ser_conn,
                tenant_id=T1,
                card_id=card,
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(ser_conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card), ("impact_assessing", 0, 0, 0, 0))

        # 3) REPEATABLE READ via session default_transaction_isolation on autocommit=True
        ac_rr = self._app_conn(T1, autocommit=True)
        with ac_rr.cursor() as cur:
            cur.execute("SET default_transaction_isolation = 'repeatable read'")
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            assess_and_draft(
                ac_rr,
                tenant_id=T1,
                card_id=card,
                entities=[SPACE_LIVE],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(self._card_state(card), ("impact_assessing", 0, 0, 0, 0))

        # 4) Active outer transaction (INTRANS) refused before Tx 1
        in_conn = self._app_conn(T1, autocommit=False)
        with in_conn.transaction():
            with self.assertRaisesRegex(ValueError, "IDLE"):
                assess_and_draft(
                    in_conn,
                    tenant_id=T1,
                    card_id=card,
                    entities=[SPACE_LIVE],
                    owner_ref="ops-lead",
                    now=NOW,
                    urgency="routine",
                )
        self.assertEqual(in_conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card), ("impact_assessing", 0, 0, 0, 0))

    def test_pg_3400_read_committed_autocommit_false_idle_succeeds_cleanly(self):
        non_ac = self._app_conn(T1, autocommit=False)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # recipient_count == 0
        card_empty = self._make_card()
        res0 = assess_and_draft(
            non_ac,
            tenant_id=T1,
            card_id=card_empty,
            entities=[SPACE_EMPTY],
            owner_ref="ops-lead",
            now=NOW,
            urgency="routine",
        )
        self.assertEqual(res0["recipient_count"], 0)
        self.assertIsNone(res0["notice_id"])
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card_empty), ("impact_estimated", 1, 0, 0, 1))

        # recipient_count > 0
        card_live = self._make_card()
        res1 = assess_and_draft(
            non_ac,
            tenant_id=T1,
            card_id=card_live,
            entities=[SPACE_LIVE],
            owner_ref="ops-lead",
            now=NOW,
            urgency="routine",
        )
        self.assertEqual(res1["recipient_count"], 1)
        self.assertIsInstance(res1["notice_id"], str)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._card_state(card_live), ("guiding", 1, 1, 1, 1))

    # ── #3403 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3403_living_candidate_fliptz_and_non_utc_offsets_under_spine_app(self):
        app_conn = self._app_conn(T1, autocommit=True)
        card = self._make_card()
        drafted = assess_and_draft(
            app_conn,
            tenant_id=T1,
            card_id=card,
            entities=[SPACE_LIVE],
            owner_ref="ops-lead",
            now=NOW,
            urgency="routine",
        )
        notice_id = drafted["notice_id"]
        compose_mod.record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id,
            approver_ref="dean-rivera",
            reason="Verified batch55b1 living_candidate witness",
        )
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (NOW + timedelta(days=2), T1, notice_id),
            )

        # 1) Inverted window with FlipTz under TZ=Asia/Tokyo fails before SQL!
        self._with_tz("Asia/Tokyo")
        flip_inv = _FlipTz(timedelta(0))
        with self.assertRaises(lc_mod.CandidateUnavailable) as caught:
            lc_mod.acquire_candidate(
                app_conn,
                tenant_id=T1,
                card_id=card,
                notice_id=notice_id,
                seeds=[SPACE_LIVE],
                window_start=datetime(2026, 10, 12, 12, 0, tzinfo=flip_inv),
                window_end=datetime(2026, 10, 12, 11, 0, tzinfo=timezone.utc),
                evaluation_at=NOW,
                depth_bound=2,
                freshness_threshold=timedelta(days=2),
            )
        self.assertEqual(caught.exception.code, "invalid-input")
        self.assertEqual(caught.exception.field, "window_end")
        self.assertEqual(flip_inv.calls, 1)

        # 2) Valid window with FlipTz under TZ=America/New_York succeeds with exact UTC (no TZ shift)
        self._with_tz("America/New_York")
        flip_ws = _FlipTz(timedelta(0))
        flip_we = _FlipTz(timedelta(0))
        flip_ev = _FlipTz(timedelta(0))
        cand = lc_mod.acquire_candidate(
            app_conn,
            tenant_id=T1,
            card_id=card,
            notice_id=notice_id,
            seeds=[SPACE_LIVE],
            window_start=datetime(2026, 10, 11, 12, 0, tzinfo=flip_ws),
            window_end=datetime(2026, 10, 19, 12, 0, tzinfo=flip_we),
            evaluation_at=datetime(2026, 10, 12, 12, 0, tzinfo=flip_ev),
            depth_bound=2,
            freshness_threshold=timedelta(days=2),
        )
        self.assertEqual(flip_ws.calls, 1)
        self.assertEqual(flip_we.calls, 1)
        self.assertEqual(flip_ev.calls, 1)
        self.assertEqual(cand["observed_count"], 1)
        self.assertEqual(
            cand["consumed_inputs"]["window_start"],
            datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            cand["consumed_inputs"]["window_end"],
            datetime(2026, 10, 19, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            cand["consumed_inputs"]["evaluation_at"],
            datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc),
        )

        # 3) Valid non-UTC aware offsets (+05:30 and -04:00) normalize to exact UTC
        ist = timezone(timedelta(hours=5, minutes=30))
        edt = timezone(timedelta(hours=-4))
        cand_tz = lc_mod.acquire_candidate(
            app_conn,
            tenant_id=T1,
            card_id=card,
            notice_id=notice_id,
            seeds=[SPACE_LIVE],
            window_start=datetime(2026, 10, 11, 17, 30, tzinfo=ist),  # 12:00Z
            window_end=datetime(2026, 10, 19, 8, 0, tzinfo=edt),  # 12:00Z
            evaluation_at=datetime(2026, 10, 12, 8, 0, tzinfo=edt),  # 12:00Z
            depth_bound=2,
            freshness_threshold=timedelta(days=2),
        )
        self.assertEqual(cand_tz["observed_count"], 1)
        self.assertEqual(
            cand_tz["consumed_inputs"]["window_start"],
            datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            cand_tz["consumed_inputs"]["window_end"],
            datetime(2026, 10, 19, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            cand_tz["consumed_inputs"]["evaluation_at"],
            datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc),
        )


if __name__ == "__main__":
    unittest.main()
