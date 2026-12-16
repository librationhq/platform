"""Issue #2581 live PostgreSQL 18 witness under spine_app + FORCE RLS.

Proves end-to-end against real PG18 + `spine_app` (NOSUPERUSER NOBYPASSRLS,
FORCE ROW LEVEL SECURITY) with fixed clocks and fictional data only:
  1. Waiting `intake_overflow` alarm under `member_web` flood (`appeal.submit_appeal()`
     past `damper.ADMISSION['unverified_per_window'] = 0`, leaving
     `spine.cards.overlay = 'none'` and `spine.reports.intake_priority = 'normal'`):
       - `walk.understand_and_route()` seals `clarify_responder_only: true` on
         `understand.pipeline_completed`, seals `intake_distress: true` on
         `route.resolved`, and returns `urgency='critical'`, `safety_adjacent=True`,
         `intake_distress=True`.
       - `worker._card_intake_distress()` returns `True`.
       - `assess_and_draft()` and direct `compose_notice()` persist
         `urgency='critical'`, `safety_adjacent=True`, and the critical template
         even if called with `urgency='routine', safety_adjacent=False`.
       - Quiet-hours planning (`cascade.plan_channels`) overrides quiet hours and
         fires in parallel rather than holding the emergency notice.
  2. Direct `route_card()` and `worker._route_ratified()` with waiting overflow
     alarm AND under a concurrent web-door lock (`pg_advisory_xact_lock` on
     `{tenant}:member_web`): fails tight to `urgency='critical'`, seals
     `intake_distress: true`, never deadlocks, and leaves zero advisory locks held.
  3. Inter-tx TOCTOU into `assess_and_draft()` and `compose_notice()`:
       - Concurrent overlay engagement or waiting overflow alarm arriving DURING
         `_assess()` or BETWEEN slot-0 seating and `compose_notice()` persists
         `urgency='critical'`, `safety_adjacent=True`, critical template.
       - True two-connection PG18 lock serialization: Conn 1 updates
         `spine.cards SET overlay = 'engaged'` and pauses before commit; Conn 2
         runs `compose_notice(..., urgency='routine', safety_adjacent=False)`,
         waits on `FOR SHARE`, sees `overlay = 'engaged'` on commit, and persists
         `urgency='critical'`, `safety_adjacent=True` (zero deadlocks).
       - True two-connection door-busy race: Conn 1 holds
         `pg_advisory_xact_lock(hashtext(f'{T1}:member_web'))`; Conn 2 runs
         `compose_notice(..., urgency='routine', safety_adjacent=False)`, never
         blocks on the door lock, fails tight to `urgency='critical'`,
         `safety_adjacent=True`, and leaves zero advisory locks held.
  4. `harm_correction=True` lawful confession keeps `urgency='urgent'` on a
     distressed card; ordinary card (and calm/drained overflow rows) keep
     `urgency='routine'`, `safety_adjacent=False`.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import sys
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine import walk  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    Audience,
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Recipient,
    dedupe,
    seal_assessment,
)
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify import cascade  # noqa: E402
from packages.spine.notify import compose as notify_compose  # noqa: E402
from packages.spine.notify import draft as notify_draft  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import ratify  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T1 = db_util.TENANT
T_HEX = "00000000-0000-4000-8000-00000000a1b2"
RELEASE = "meridian-ridge-graph/v0"
ONTOLOGY = "synthetic-campus-ontology/v0"
FIXED_NOW = datetime(2026, 9, 16, 15, 0, tzinfo=timezone.utc)
QUIET_NIGHT = datetime(2026, 9, 16, 3, 14, tzinfo=timezone.utc)
REPORTER = "member-2581-pg@example.edu"
RECEIPT_SECRET = "fictional-test-receipt-secret-2581"
BOUND = 15.0


def _injected_routine_call():
    common = {"rationale": "Fictional routine claim.", "confidence": 0.98}
    answers = {
        "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
        "u2": {"leaf": "access.entrance"},
        "u3": {
            "graph_release_ref": RELEASE,
            "candidates": [{"entity_ref": "entr-aspen-west", "rank": 1, "score": 0.99}],
        },
        "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
        "u6": {
            "missing": ["which latch"],
            "drafted_question": "Can you walk over and check the west door latch?",
        },
        "u7": {"issue_description": "A minor door latch check."},
        "u8": {"affected_entities": ["bldg-aspen"]},
    }

    def call(step, prompt, on_progress):
        on_progress()
        return {**common, **answers[step]}

    return call


class DistressFloor2581LivePg(unittest.TestCase):
    """Live PG18 + spine_app + FORCE RLS witness for issue #2581."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        cls.conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            assert who == ("spine_app", False, False), f"expected spine_app, got {who}"
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self):
        self.enterContext(
            patch.dict(
                os.environ,
                {"SPINE_SESSION_SECRET": RECEIPT_SECRET},
            )
        )
        self.enterContext(
            patch.dict(damper.ADMISSION, {"unverified_per_window": 500})
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self._clear_overflow()

    def _clear_overflow(self):
        # Fixture reset only: 0116 grants `spine_app` SELECT/INSERT/UPDATE (no
        # DELETE) on `spine.*`; every runtime call below runs on `spine_app`.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            admin.execute(
                "DELETE FROM spine.intake_overflow WHERE tenant_id = %s",
                (T1,),
            )

    def _app_conn(self, tenant_id: str = T1):
        c = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(c.close)
        with c.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return c

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _admin_q(self, tenant_id: str, sql: str, *params):
        # Fixture setup only: 0160's cards_monotonic_state_guard forbids
        # non-superuser shortcut jumps on spine.cards; all runtime calls
        # remain on spine_app.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.transaction():
                with admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (str(tenant_id),))
                    cur.execute(sql, params)
                    return cur.fetchall() if cur.description else []

    def _deadlocks(self) -> int:
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            return admin.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = current_database()"
            ).fetchone()[0]

    def _advisory_locks_held(self, conn) -> int:
        pid = conn.info.backend_pid
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            return admin.execute(
                "SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype = 'advisory'",
                (pid,),
            ).fetchone()[0]

    def _normal_report(self, text: str = "Aspen Hall west door latch sticks slightly.") -> dict:
        return intake_report(
            self.conn,
            tenant_id=T1,
            source_channel="member_web",
            verification_tier="authenticated_member",
            content_text=text,
            reporter_ref=REPORTER,
            provenance={"source": "member_web", "chain": "direct", "time": FIXED_NOW.isoformat()},
            intake_priority="normal",
        )

    def _queue_anchored_alarm(self, report_id: str, words: str = "Thick smoke in Aspen Hall stairwell!"):
        receipt = receipt_door.token(T1, report_id)
        with patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            queued = appeal.submit_appeal(
                self.conn,
                tenant_id=T1,
                by=REPORTER,
                words=words,
                provenance={"source": "member_web", "chain": "direct", "time": FIXED_NOW.isoformat()},
                receipt=receipt,
            )
        self.assertEqual(queued["disposition"], "queued", queued)
        return queued

    def _seed_membership(self, member_ref: str, entity_ref: str = "entr-aspen-west"):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                "source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T1,
                    member_ref,
                    entity_ref,
                    FIXED_NOW - timedelta(days=30),
                    FIXED_NOW - timedelta(hours=1),
                    FIXED_NOW,
                ),
            )

    def _seal_snapshot(self, card_id: str, *, prefix: str, harm_correction: bool = False):
        recipients = tuple(
            Recipient(
                member_ref=f"{prefix}-{i:02d}",
                entity_ref="entr-aspen-west",
                entity_path=(("entr-aspen-west", "contains", "entr-aspen-west"),),
                relation="residence",
                source="sis.housing",
                as_of=FIXED_NOW - timedelta(hours=1),
                membership_ref=hashlib.blake2b(f"{prefix}/{i}".encode(), digest_size=8).hexdigest(),
            )
            for i in range(3)
        )
        return seal_assessment(
            self.conn,
            audience=dedupe(
                Audience(
                    recipients=recipients,
                    tenant_id=T1,
                    card_id=card_id,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    freshness_threshold_seconds=172800,
                    thresholds={
                        "depth_bound": 3,
                        "doubt_expansion": {"doubt": False, "relations": None},
                    },
                )
            ),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
            },
            harm_correction=harm_correction,
        )

    def test_waiting_overflow_alarm_under_flood_floors_walk_route_and_draft_end_to_end(self):
        """Waiting anchored tripwire alarm in spine.intake_overflow (cards.overlay='none',
        reports.intake_priority='normal') enforces the distress floor across
        run_pipeline, route_card, worker._card_intake_distress, assess_and_draft,
        and compose_notice."""
        got = self._normal_report()
        card_id, report_id = got["card_id"], got["report_id"]
        self._seed_membership("flood-member-01@example.edu")
        self._queue_anchored_alarm(report_id)

        # Precondition: overlay is still 'none' and report priority is still 'normal'
        self.assertEqual(
            self._q("SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s", T1, card_id),
            [("none",)],
        )
        self.assertEqual(
            self._q(
                "SELECT intake_priority FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
                T1,
                report_id,
            ),
            [("normal",)],
        )
        self.assertTrue(worker._card_intake_distress(self.conn, T1, card_id))

        walked = walk.understand_and_route(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            call=_injected_routine_call(),
            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
            input_refs=[f"report:{report_id}"],
            model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
            calendar_window="business_hours",
            now=FIXED_NOW,
            health=P.ProviderHealth(),
        )
        self.assertEqual(walked["route"], "continue")
        self.assertEqual(walked["urgency"], "critical")
        self.assertIs(walked["safety_adjacent"], True)
        self.assertIs(walked.get("intake_distress"), True)
        self.assertIsInstance(walked["outcome"], Assignment)

        [(pipe_payload,)] = self._q(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'understand.pipeline_completed'",
            T1,
            card_id,
        )
        self.assertIs(pipe_payload.get("clarify_responder_only"), True)
        [(route_payload,)] = self._q(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'route.resolved'",
            T1,
            card_id,
        )
        self.assertIs(route_payload.get("intake_distress"), True)

        # Even if assess_and_draft is called directly with stale routine args, it floors!
        drafted = notify_draft.assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=["entr-aspen-west"],
            owner_ref=walked["outcome"].owner_ref,
            now=FIXED_NOW,
            urgency="routine",
            safety_adjacent=False,
        )
        self.assertIsNotNone(drafted["notice_id"])
        [(urgency, safety_adjacent, template_id)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            drafted["notice_id"],
        )
        self.assertEqual(urgency, "critical")
        self.assertIs(safety_adjacent, True)
        self.assertIn("critical", template_id)

        # Quiet-hours check: critical + safety_adjacent overrides quiet hours & fires parallel
        plans = cascade.plan_channels(
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            channels=("sms", "email"),
            tenant_timezone="UTC",
            quiet_hours={"start": "21:00", "end": "08:00"},
            cascade_window_minutes=15,
            now=QUIET_NIGHT,
        )
        self.assertTrue(all(p.deferred_until is None and not p.refused for p in plans), plans)
        self.assertEqual(self._advisory_locks_held(self.conn), 0)

    def test_direct_route_card_and_worker_route_ratified_with_overflow_and_busy_door(self):
        """Waiting overflow alarm and busy web door both floor route_card() and
        worker._route_ratified() with zero deadlocks and zero leaked advisory locks."""
        d0 = self._deadlocks()
        # (a) worker._route_ratified with waiting overflow alarm
        g1 = self._normal_report("Aspen Hall west door squeaks.")
        c1, r1 = g1["card_id"], g1["report_id"]
        self._seed_membership("ratified-overflow-01@example.edu")
        self._admin_q(
            T1,
            "UPDATE spine.cards SET base = 'triage_review' WHERE tenant_id = %s AND card_id = %s",
            T1,
            c1,
        )
        ratify(
            self.conn,
            tenant_id=T1,
            card_id=c1,
            actor_ref="ops-lead@example.edu",
            issue_class="access.entrance",
            entity_ref="entr-aspen-west",
            urgency="routine",
            safety_adjacent=False,
            reason="Fictional stale routine ratification before flood alarm.",
        )
        fold_staging(self.conn, tenant_id=T1)
        self._queue_anchored_alarm(r1)

        summary = worker._route_ratified(
            self.conn,
            tenant_id=T1,
            window_at=lambda _now: "business_hours",
            now=FIXED_NOW,
        )
        self.assertEqual(summary["failures"], [])
        [(u1, sa1, tid1)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND card_id = %s",
            T1,
            c1,
        )
        self.assertEqual(u1, "critical")
        self.assertIs(sa1, True)
        self.assertIn("critical", tid1)

        # (b) direct route_card() while another session holds member_web advisory lock
        self._clear_overflow()
        g2 = self._normal_report("Aspen Hall west door hinge loose.")
        c2 = g2["card_id"]
        self._admin_q(
            T1,
            "UPDATE spine.cards SET base = 'triaged' WHERE tenant_id = %s AND card_id = %s",
            T1,
            c2,
        )
        door = self._app_conn()
        distress_cb = []
        with door.transaction():
            door.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{T1}:member_web",),
            )
            out = route_card(
                self.conn,
                tenant_id=T1,
                card_id=c2,
                issue_class="access.entrance",
                entities=["entr-aspen-west"],
                urgency="routine",
                calendar_window="business_hours",
                now=FIXED_NOW,
                on_distress=lambda: distress_cb.append(True),
            )
        self.assertIsInstance(out, Assignment)
        self.assertEqual(distress_cb, [True])
        [(r2_payload,)] = self._q(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'route.resolved'",
            T1,
            c2,
        )
        self.assertIs(r2_payload.get("intake_distress"), True)
        self.assertEqual(self._advisory_locks_held(self.conn), 0)
        self.assertEqual(self._deadlocks(), d0)

    def test_inter_tx_toctou_during_assess_and_concurrent_compose_notice_serialization(self):
        """Proves both:
        (a) alarm engaging DURING _assess() inside assess_and_draft() is caught
            and floored before notice insert;
        (b) two-connection PG18 lock serialization: Conn 1 updates overlay='engaged'
            (holding spine.cards lock), Conn 2 calls compose_notice() and blocks on
            FOR SHARE until Conn 1 commits, then sees overlay='engaged' and persists
            critical + safety_adjacent=True;
        (c) two-connection door-busy race on compose_notice() fails tight without
            blocking or deadlocking."""
        d0 = self._deadlocks()

        # (a) Alarm queued into intake_overflow DURING _assess()
        g1 = self._normal_report("Aspen Hall west entrance light flickering.")
        c1, r1 = g1["card_id"], g1["report_id"]
        self._seed_membership("toctou-assess-01@example.edu")
        self._admin_q(
            T1,
            "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
            "protect = 'impact_assessing' WHERE tenant_id = %s AND card_id = %s",
            T1,
            c1,
        )
        real_assess = notify_draft._assess
        alarm_conn = self._app_conn()

        def assess_then_overflow(conn, **kw):
            res = real_assess(conn, **kw)
            receipt = receipt_door.token(T1, r1)
            with patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
                queued = appeal.submit_appeal(
                    alarm_conn,
                    tenant_id=T1,
                    by=REPORTER,
                    words="Smoke pouring out of Aspen Hall stairwell!",
                    provenance={"source": "member_web", "chain": "direct", "time": FIXED_NOW.isoformat()},
                    receipt=receipt,
                )
            self.assertEqual(queued["disposition"], "queued")
            return res

        with patch.object(notify_draft, "_assess", side_effect=assess_then_overflow):
            drafted = notify_draft.assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=c1,
                entities=["entr-aspen-west"],
                owner_ref="seat-aspen-ops",
                now=FIXED_NOW,
                urgency="routine",
                safety_adjacent=False,
            )
        [(u1, sa1, tid1)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            drafted["notice_id"],
        )
        self.assertEqual(u1, "critical")
        self.assertIs(sa1, True)
        self.assertIn("critical", tid1)

        # (b) Two-connection PG18 lock serialization on compose_notice()
        self._clear_overflow()
        g2 = self._normal_report("Aspen Hall west entrance sign loose.")
        c2 = g2["card_id"]
        self._admin_q(
            T1,
            "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
            "protect = 'guiding' WHERE tenant_id = %s AND card_id = %s",
            T1,
            c2,
        )
        self._q(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, 0)",
            T1,
            c2,
        )
        self._seal_snapshot(c2, prefix="serial-race")

        updater = self._app_conn()
        composer = self._app_conn()
        watcher = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watcher.close)
        updater.execute("SET statement_timeout = '15s'")
        composer.execute("SET statement_timeout = '15s'")

        box: dict = {}
        waited = False

        def run_compose():
            try:
                box["notice_id"] = notify_compose.compose_notice(
                    composer,
                    tenant_id=T1,
                    card_id=c2,
                    audience_idx=0,
                    owner_ref="seat-aspen-ops",
                    entities=["entr-aspen-west"],
                    urgency="routine",
                    safety_adjacent=False,
                )
            except BaseException as exc:  # noqa: BLE001
                box["error"] = exc

        with updater.transaction():
            updater.execute(
                "UPDATE spine.cards SET overlay = 'engaged' WHERE tenant_id = %s AND card_id = %s",
                (T1, c2),
            )
            t = threading.Thread(target=run_compose)
            t.start()
            cpid = composer.info.backend_pid
            deadline = time.monotonic() + BOUND
            while time.monotonic() < deadline:
                row = watcher.execute(
                    "SELECT wait_event_type FROM pg_stat_activity WHERE pid = %s",
                    (cpid,),
                ).fetchone()
                if row and row[0] == "Lock":
                    waited = True
                    break
                time.sleep(0.02)
        t.join(BOUND)
        self.assertFalse(t.is_alive(), "compose_notice thread did not finish")
        self.assertTrue(waited, "compose_notice did not block on spine.cards FOR SHARE")
        self.assertNotIn("error", box, box)
        [(u2, sa2, tid2)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            box["notice_id"],
        )
        self.assertEqual(u2, "critical")
        self.assertIs(sa2, True)
        self.assertIn("critical", tid2)
        self.assertEqual(self._advisory_locks_held(composer), 0)

        # (c) Two-connection door-busy fail-tight on compose_notice() (zero block/deadlock)
        g3 = self._normal_report("Aspen Hall west entrance mat shifted.")
        c3 = g3["card_id"]
        self._admin_q(
            T1,
            "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
            "protect = 'guiding' WHERE tenant_id = %s AND card_id = %s",
            T1,
            c3,
        )
        self._q(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, 0)",
            T1,
            c3,
        )
        self._seal_snapshot(c3, prefix="door-busy")

        door = self._app_conn()
        with door.transaction():
            door.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{T1}:member_web",),
            )
            nid3 = notify_compose.compose_notice(
                self.conn,
                tenant_id=T1,
                card_id=c3,
                audience_idx=0,
                owner_ref="seat-aspen-ops",
                entities=["entr-aspen-west"],
                urgency="routine",
                safety_adjacent=False,
            )
        [(u3, sa3, tid3)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            nid3,
        )
        self.assertEqual(u3, "critical")
        self.assertIs(sa3, True)
        self.assertIn("critical", tid3)
        self.assertEqual(self._advisory_locks_held(self.conn), 0)
        self.assertEqual(self._deadlocks(), d0)

    def test_harm_correction_and_ordinary_negative_controls_preserved(self):
        """Lawful harm_correction=True confession keeps urgency='urgent' on a
        distressed card; ordinary card (and calm/drained overflow) stays routine."""
        # (a) Distressed card confession keeps urgency='urgent'
        g_distress = intake_report(
            self.conn,
            tenant_id=T1,
            source_channel="member_web",
            verification_tier="authenticated_member",
            content_text="Fire in Aspen Hall north stairwell.",
            reporter_ref=REPORTER,
            provenance={"source": "member_web", "chain": "direct", "time": FIXED_NOW.isoformat()},
            intake_priority="tripwire_lexicon",
        )
        cd = g_distress["card_id"]
        self._q(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, 0)",
            T1,
            cd,
        )
        self._seal_snapshot(cd, prefix="confess-distress", harm_correction=True)
        confession_id = notify_compose.compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=cd,
            audience_idx=0,
            owner_ref="dean-rivera@example.edu",
            entities=[],
            urgency="urgent",
            safety_adjacent=True,
            harm_correction=True,
        )
        [(cu, csa, ctid)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            confession_id,
        )
        self.assertEqual(cu, "urgent")
        self.assertIs(csa, True)
        self.assertEqual(ctid, "correction.urgent")

        # (b) Ordinary card with a calm waiting overflow row & a drained alarm stays routine
        g_ord = self._normal_report("Aspen Hall west bulletin board crooked.")
        co, ro = g_ord["card_id"], g_ord["report_id"]
        self._q(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) VALUES (%s, %s, 'normal')",
            T1,
            json.dumps(
                {
                    "source_channel": "member_web",
                    "reporter_ref": None,
                    "verification_tier": "unverified",
                    "content_text": "Calm contest of bulletin board.",
                    "provenance": {},
                    "occurred_at": None,
                    "appeal": {"where": None, "when": None, "report_id": ro},
                }
            ),
        )
        self._q(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority, drained_at) "
            "VALUES (%s, %s, 'tripwire_lexicon', now())",
            T1,
            json.dumps({"source_channel": "member_web"}),
        )
        self.assertFalse(worker._card_intake_distress(self.conn, T1, co))
        self._q(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, 0)",
            T1,
            co,
        )
        self._seal_snapshot(co, prefix="ordinary-ctrl", harm_correction=False)
        ord_id = notify_compose.compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=co,
            audience_idx=0,
            owner_ref="seat-aspen-ops",
            entities=["entr-aspen-west"],
            urgency="routine",
            safety_adjacent=False,
        )
        [(ou, osa, otid)] = self._q(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            T1,
            ord_id,
        )
        self.assertEqual(ou, "routine")
        self.assertIs(osa, False)
        self.assertEqual(otid, "ordinary.routine")

    def test_non_canonical_tenant_id_matches_canonical_door_lock_on_pg18(self):
        """Attacker P1 finding (live PG18 + spine_app + FORCE RLS): uppercase,
        braced `{...}`, and `urn:uuid:...` tenant_id spellings hash the SAME
        canonical `{tid}:member_web` advisory lock key that `appeal.submit_appeal()`
        and `damper.submit_report()` hold, failing tight across `compose_notice`,
        `assess_and_draft`, `route_card`, and `_seal_pipeline`."""
        self.assertNotEqual(T_HEX.upper(), T_HEX)
        d0 = self._deadlocks()

        # Seed synthetic hex-letter tenant + graph copy on admin conn (fixture setup).
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            admin.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'hex-distress-2581', 'Hex Distress College (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_HEX,),
            )
            admin.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "SELECT %s, release_id, ontology_release, compiled_from "
                "FROM spine.graph_releases WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (T_HEX, T1),
            )
            admin.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance, attrs) "
                "SELECT %s, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs "
                "FROM spine.graph_nodes WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (T_HEX, T1),
            )
            admin.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "SELECT %s, release_id, ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs "
                "FROM spine.graph_edges WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (T_HEX, T1),
            )

        hex_conn = self._app_conn(T_HEX)
        door = self._app_conn(T_HEX)
        with hex_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                "source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'entr-aspen-west', 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T_HEX,
                    "hex-member-01@example.edu",
                    FIXED_NOW - timedelta(days=30),
                    FIXED_NOW - timedelta(hours=1),
                    FIXED_NOW,
                ),
            )

        def new_hex_card(base: str, *, resolve: str = "none", protect: str = "none") -> str:
            got = intake_report(
                hex_conn,
                tenant_id=T_HEX,
                source_channel="member_web",
                verification_tier="authenticated_member",
                content_text="Aspen Hall west entrance latch check.",
                reporter_ref=REPORTER,
                provenance={"source": "member_web", "chain": "direct", "time": FIXED_NOW.isoformat()},
                intake_priority="normal",
            )
            cid = got["card_id"]
            self._admin_q(
                T_HEX,
                "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s "
                "WHERE tenant_id = %s AND card_id = %s",
                base,
                resolve,
                protect,
                T_HEX,
                cid,
            )
            return cid

        spellings = (
            ("uppercase", T_HEX.upper()),
            ("braced", f"{{{T_HEX}}}"),
            ("hex32", T_HEX.replace("-", "")),
            ("urn_uuid", f"urn:uuid:{T_HEX}"),
        )
        for label, spelling in spellings:
            # Prepare four fresh cards BEFORE taking the canonical web-door lock.
            c_compose = new_hex_card("active", resolve="owner_assigned", protect="guiding")
            with hex_conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                    "VALUES (%s, %s, 0)",
                    (T_HEX, c_compose),
                )
            recipients = (
                Recipient(
                    member_ref=f"hex-comp-{label}-01",
                    entity_ref="entr-aspen-west",
                    entity_path=(("entr-aspen-west", "contains", "entr-aspen-west"),),
                    relation="residence",
                    source="sis.housing",
                    as_of=FIXED_NOW - timedelta(hours=1),
                    membership_ref=hashlib.blake2b(
                        f"hex-comp/{label}".encode(), digest_size=8
                    ).hexdigest(),
                ),
            )
            seal_assessment(
                hex_conn,
                audience=dedupe(
                    Audience(
                        recipients=recipients,
                        tenant_id=T_HEX,
                        card_id=c_compose,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        freshness_threshold_seconds=172800,
                        thresholds={
                            "depth_bound": 3,
                            "doubt_expansion": {"doubt": False, "relations": None},
                        },
                    )
                ),
                criteria_version="criteria/v1",
                registry_thresholds={
                    "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                },
                harm_correction=False,
            )
            c_draft = new_hex_card("active", resolve="owner_assigned", protect="impact_assessing")
            c_route = new_hex_card("triaged")
            c_seal = new_hex_card("understanding")

            with self.subTest(spelling=label):
                with door.transaction():
                    door.execute(
                        "SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{T_HEX}:member_web",),
                    )
                    # 1. compose_notice
                    if label == "urn_uuid":
                        # #3231: compose_notice canonicalizes tenant_id via
                        # require_canonical_uuid and refuses urn:uuid: cleanly
                        # with ValueError (never raw 22P02 or lock-key drift).
                        nid = None
                        with self.assertRaises(ValueError):
                            notify_compose.compose_notice(
                                hex_conn,
                                tenant_id=spelling,
                                card_id=c_compose,
                                audience_idx=0,
                                owner_ref="seat-aspen-ops",
                                entities=["entr-aspen-west"],
                                urgency="routine",
                                safety_adjacent=False,
                            )
                    else:
                        nid = notify_compose.compose_notice(
                            hex_conn,
                            tenant_id=spelling,
                            card_id=c_compose,
                            audience_idx=0,
                            owner_ref="seat-aspen-ops",
                            entities=["entr-aspen-west"],
                            urgency="routine",
                            safety_adjacent=False,
                        )
                    # 2. assess_and_draft
                    if label == "urn_uuid":
                        # #3451: tenancy._canonical / assert_session_tenant refuse
                        # non-PostgreSQL urn:uuid: spellings cleanly with ValueError.
                        drafted = None
                        with self.assertRaises(ValueError):
                            notify_draft.assess_and_draft(
                                hex_conn,
                                tenant_id=spelling,
                                card_id=c_draft,
                                entities=["entr-aspen-west"],
                                owner_ref="seat-aspen-ops",
                                now=FIXED_NOW,
                                urgency="routine",
                                safety_adjacent=False,
                            )
                        cb = []
                        routed = None
                        with self.assertRaises(ValueError):
                            route_card(
                                hex_conn,
                                tenant_id=spelling,
                                card_id=c_route,
                                issue_class="access.entrance",
                                entities=["entr-aspen-west"],
                                urgency="routine",
                                calendar_window="business_hours",
                                now=FIXED_NOW,
                                on_distress=lambda: cb.append(True),
                            )
                        sealed_distress = None
                        with self.assertRaises(ValueError):
                            P._seal_pipeline(
                                hex_conn,
                                spelling,
                                c_seal,
                                "understand.pipeline_completed",
                                [],
                                [],
                                gated=False,
                                route="continue",
                                clarify_responder_only=False,
                                has_drafted_question=True,
                            )
                    else:
                        drafted = notify_draft.assess_and_draft(
                            hex_conn,
                            tenant_id=spelling,
                            card_id=c_draft,
                            entities=["entr-aspen-west"],
                            owner_ref="seat-aspen-ops",
                            now=FIXED_NOW,
                            urgency="routine",
                            safety_adjacent=False,
                        )
                        # 3. route_card
                        cb = []
                        routed = route_card(
                            hex_conn,
                            tenant_id=spelling,
                            card_id=c_route,
                            issue_class="access.entrance",
                            entities=["entr-aspen-west"],
                            urgency="routine",
                            calendar_window="business_hours",
                            now=FIXED_NOW,
                            on_distress=lambda: cb.append(True),
                        )
                        # 4. _seal_pipeline
                        sealed_distress = P._seal_pipeline(
                            hex_conn,
                            spelling,
                            c_seal,
                            "understand.pipeline_completed",
                            [],
                            [],
                            gated=False,
                            route="continue",
                            clarify_responder_only=False,
                            has_drafted_question=True,
                        )

                if label == "urn_uuid":
                    self.assertEqual(cb, [])
                    self.assertEqual(self._advisory_locks_held(hex_conn), 0)
                    continue

                with hex_conn.cursor() as cur:
                    if nid is not None:
                        cur.execute(
                            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T_HEX, nid),
                        )
                        u_c, sa_c, tid_c = cur.fetchone()
                    cur.execute(
                        "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T_HEX, drafted["notice_id"]),
                    )
                    u_d, sa_d, tid_d = cur.fetchone()
                    cur.execute(
                        "SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'route.resolved'",
                        (T_HEX, c_route),
                    )
                    route_payload = cur.fetchone()[0]
                    cur.execute(
                        "SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'understand.pipeline_completed'",
                        (T_HEX, c_seal),
                    )
                    seal_payload = cur.fetchone()[0]

                if nid is not None:
                    self.assertEqual((u_c, sa_c, tid_c), ("critical", True, "ordinary.critical"))
                self.assertEqual((u_d, sa_d, tid_d), ("critical", True, "ordinary.critical"))
                self.assertIsInstance(routed, Assignment)
                self.assertEqual(cb, [True])
                self.assertIs(route_payload.get("intake_distress"), True)
                self.assertIs(sealed_distress, True)
                self.assertIs(seal_payload.get("clarify_responder_only"), True)
                self.assertEqual(self._advisory_locks_held(hex_conn), 0)

        self.assertEqual(self._deadlocks(), d0)


if __name__ == "__main__":
    unittest.main()
