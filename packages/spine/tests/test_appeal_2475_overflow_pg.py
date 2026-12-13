"""Issue #2475 · Live PG18 (`spine_app` + `FORCE RLS`) tests for Ruling 165
durable throttle logging and shared `member_web` advisory lock canonicalization
in `appeal.submit_appeal()`.

Runs the product as `spine_app` (0116: `NOSUPERUSER NOBYPASSRLS`, no `DELETE`
on any `spine.*` table) against real PostgreSQL 18 with all migrations applied,
verifying:
1. Un-anchored normal, un-anchored LEP, and anchored emergency appeals queued
   past `member_web`'s cap all stage card-free `degrade.entered` rows into
   `spine.event_staging` (`scope='intake.damper'`, `cause='channel_cap'`) in
   the same transaction as `spine.intake_overflow`, with zero PII, appeal
   words, or receipt tokens.
2. `fold_staging()` seals every staged throttle event into insert-only,
   hash-chained `spine.events` with `0` quarantined rows (0127 `card_scope`).
3. Durable throttle logs survive `damper.drain_overflow()` (`_FINISH_SQL`
   Ruling-160 scrub to `{'source_channel': 'member_web'}`) AND maintenance
   purge (`DELETE FROM spine.intake_overflow WHERE drained_at IS NOT NULL`,
   Ruling 172), while every queued appeal opens cleanly into `spine.appeals`.
4. Real PostgreSQL advisory-lock mutual exclusion: holding
   `pg_advisory_xact_lock(hashtext(f"{T1}:member_web"))` (the exact lock
   `damper.submit_report()` holds) blocks `appeal.submit_appeal()` called with
   uppercase (`T1.upper()`) and braced (`f"{{{T1}}}"`) UUIDs until
   `lock_timeout` raises `LockNotAvailable` — proving zero lock-key split.
5. Multi-tenant RLS isolation (`T1` vs `T2`) and `assert_session_tenant`
   fail-closed on unset or mismatched `app.tenant_id`.
6. Pre-queue validation rejects blank `by` and NUL characters without writing
   poisoned rows into `spine.intake_overflow` or staging throttle logs.

Fictional campus identities only (`example.edu`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
# T2 intentionally carries hex letters (`247a`) so T2.upper() != T2 tests real
# uppercase UUID lock-key canonicalization against PostgreSQL's `hashtext()`.
T2 = "00000000-0000-4000-8000-00000000247a"
PROBE = "appeal_2475_app_probe"
PROBE_PASSWORD = "appeal-2475-probe"
TEST_SECRET = "test-session-secret-appeal-2475-pg"


class AppealOverflowThrottleLogPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION"
            )
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'appeal-2475-neighbour', "
                "'Appeal 2475 Neighbour College (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=PROBE,
            password=PROBE_PASSWORD,
            options="-c role=spine_app",
        )
        cls.app = cls._app_conn(T1)
        cls.addClassCleanup(cls.app.close)
        cls.app_t2 = cls._app_conn(T2)
        cls.addClassCleanup(cls.app_t2.close)

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    @classmethod
    def _app_conn(cls, tenant_id: str):
        conn = psycopg.connect(cls.app_dsn, autocommit=True)
        conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
        )
        return conn

    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": TEST_SECRET}))
        with self.owner.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute("DELETE FROM spine.appeal_clocks")
            cur.execute("DELETE FROM spine.appeals")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            tenants = cur.execute(
                "SELECT DISTINCT tenant_id FROM spine.cards"
            ).fetchall()
            for (tenant,) in tenants:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (str(tenant),),
                )
                cur.execute(
                    "DELETE FROM spine.cards WHERE tenant_id = %s", (tenant,)
                )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )
        self.app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.app_t2.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        self._seen_oids = {
            row["overflow_id"]
            for row in damper.read_throttle_log(self.app, tenant_id=T1, limit=500)
        }

    def _new_throttle_logs(self, conn=None, tenant_id: str = T1) -> list[dict]:
        rows = damper.read_throttle_log(
            conn or self.app, tenant_id=tenant_id, limit=500
        )
        return [r for r in rows if r["overflow_id"] not in self._seen_oids]

    def _seed_web_report(self, text: str = "Loop Hall corridor lamp is out.") -> dict:
        out = damper.submit_report(
            self.app,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="seed-reporter@example.edu",
            verification_tier="unverified",
            content_text=text,
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertEqual(out["disposition"], "admitted")
        return out

    def test_queued_unanchored_lep_and_anchored_emergency_appeals_seal_and_survive_drain_and_purge(self):
        # Verify runtime connection is genuinely restricted spine_app.
        who = self.app.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        seeded = self._seed_web_report()
        signed_receipt = receipt_door.token(T1, seeded["report_id"])
        self.assertEqual(self._new_throttle_logs(), [])

        calm_by = "clara.appeal@example.edu"
        calm_words = "The south study room in Loop Hall was closed and there is no notice on the door."
        lep_by = "diego.appeal@example.edu"
        lep_words = "Nadie nos avisó sobre el cierre del laboratorio sur hoy."
        alarm_words = "There is smoke and fire in Loop Hall west stairwell right now."
        self.assertEqual(damper.priority_of(calm_words, source_channel="member_web"), "normal")
        self.assertEqual(damper.priority_of(lep_words, source_channel="member_web"), "lep_low_confidence")
        self.assertEqual(damper.priority_of(alarm_words, source_channel="member_web"), "tripwire_lexicon")

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1}):
            # Calm anchored appeal is NOT cap-gated -> 0 throttle logs.
            calm_anchored = appeal.submit_appeal(
                self.app,
                tenant_id=T1,
                by=None,
                words="The corridor lamp was still broken after it was closed.",
                receipt=signed_receipt,
                provenance={"source": "member_web", "chain": "direct"},
            )
            self.assertEqual(calm_anchored["disposition"], "appealed")
            self.assertEqual(self._new_throttle_logs(), [])

            # Three queued appeals across all three priority lanes.
            q_normal = appeal.submit_appeal(
                self.app,
                tenant_id=T1,
                by=calm_by,
                words=calm_words,
                where="Loop Hall south study room",
                when="Monday",
                provenance={"source": "member_web", "chain": "direct"},
            )
            q_lep = appeal.submit_appeal(
                self.app,
                tenant_id=T1,
                by=lep_by,
                words=lep_words,
                where="Laboratorio Sur",
                when="Hoy",
                provenance={"source": "member_web", "chain": "direct"},
            )
            q_alarm = appeal.submit_appeal(
                self.app,
                tenant_id=T1,
                by=None,
                words=alarm_words,
                receipt=signed_receipt,
                provenance={"source": "member_web", "chain": "direct"},
            )

        for res in (q_normal, q_lep, q_alarm):
            self.assertEqual(res["disposition"], "queued")
            self.assertIn("overflow_id", res)

        # Fold as spine_app -> 0127 card_scope CHECK must pass with 0 quarantined.
        folded = fold_staging(self.app, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0, f"throttle events quarantined: {folded}")

        logs = self._new_throttle_logs()
        by_oid = {r["overflow_id"]: r for r in logs}
        self.assertEqual(
            set(by_oid),
            {q_normal["overflow_id"], q_lep["overflow_id"], q_alarm["overflow_id"]},
        )

        self.assertEqual(by_oid[q_normal["overflow_id"]]["priority_lane"], "normal")
        self.assertEqual(by_oid[q_lep["overflow_id"]]["priority_lane"], "lep_low_confidence")
        self.assertEqual(by_oid[q_alarm["overflow_id"]]["priority_lane"], "tripwire_lexicon")
        for entry in by_oid.values():
            self.assertTrue(entry["sealed"])
            self.assertEqual(entry["scope"], damper.THROTTLE_EVENT_SCOPE)
            self.assertEqual(entry["cause"], damper.THROTTLE_CAUSE_CAP)
            self.assertEqual(entry["channel"], "member_web")
            self.assertFalse(entry["deferred"])
            self.assertEqual(entry["deferral_seconds"], 0)
            self.assertIsNone(entry["not_before"])

        # Zero PII, appeal words, where/when, report_id, or receipt in any throttle log.
        blob = json.dumps(logs)
        self.assertFalse(signed_receipt in blob)
        for forbidden in (
            calm_by, lep_by, "Loop Hall", "study room", "Laboratorio",
            "smoke", "fire", seeded["report_id"],
        ):
            self.assertNotIn(forbidden, blob)
        self.assertEqual(non_fictional_pii(blob), [])

        # Drain as spine_app -> all 3 open into appeals and overflow rows scrub cleanly.
        drained = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained), 3)
        self.assertEqual(drained[0]["priority"], "tripwire_lexicon")

        bad_scrub = self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NOT NULL "
            "AND payload <> jsonb_build_object('source_channel', source_channel)",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(bad_scrub, 0)

        # Ruling 172 maintenance purge removes finished overflow rows.
        self.owner.execute(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NOT NULL",
            (T1,),
        )
        remaining = self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(remaining, 0)

        # Durable throttle logs survive drain, scrub, and purge.
        survived = {r["overflow_id"]: r for r in self._new_throttle_logs()}
        self.assertEqual(set(survived), set(by_oid))

    def test_uppercase_and_braced_tenant_uuid_shares_real_pg_advisory_lock_with_submit_report(self):
        """Hold the exact PostgreSQL advisory lock `damper.submit_report()`
        takes (`hashtext(f"{lowercase_uuid}:member_web")`) on `holder`, and
        prove `appeal.submit_appeal()` called with uppercase (`T2.upper() != T2`)
        and braced (`f"{{{T2}}}"`) UUIDs blocks on that exact same lock
        (raising `LockNotAvailable`)."""
        self.assertNotEqual(T2.upper(), T2, "T2 must contain hex letters a-f")
        holder = self._app_conn(T2)
        contender = self._app_conn(T2)
        self.addCleanup(holder.close)
        self.addCleanup(contender.close)

        with holder.transaction():
            holder.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{T2}:member_web",),
            )
            contender.execute("SET lock_timeout = '150ms'")
            try:
                for spelling in (T2.upper(), f"{{{T2}}}", f"urn:uuid:{T2}"):
                    with self.subTest(spelling=spelling):
                        with self.assertRaises(psycopg.errors.LockNotAvailable):
                            appeal.submit_appeal(
                                contender,
                                tenant_id=spelling,
                                by="contender@example.edu",
                                words="Testing advisory lock mutual exclusion.",
                                where="East Annex",
                                when="now",
                                provenance={"source": "member_web", "chain": "direct"},
                            )
            finally:
                contender.execute("SET lock_timeout = '0'")

        # Once released, uppercase tenant_id queues and logs under canonical lowercase T2.
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out = appeal.submit_appeal(
                contender,
                tenant_id=T2.upper(),
                by="after-release@example.edu",
                words="Appeal after advisory lock released.",
                where="East Annex",
                when="now",
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(out["disposition"], "queued")
        logs = {
            r["overflow_id"]
            for r in damper.read_throttle_log(self.app_t2, tenant_id=T2, limit=500)
        }
        self.assertIn(out["overflow_id"], logs)

    def test_multi_tenant_rls_isolation_and_assert_session_tenant_fail_closed(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out = appeal.submit_appeal(
                self.app,
                tenant_id=T1,
                by="tenant-one@example.edu",
                words="Queued appeal on campus one.",
                where="Hall One",
                when="today",
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(out["disposition"], "queued")
        fold_staging(self.app, tenant_id=T1)

        # T2 under spine_app + FORCE RLS sees 0 throttle logs from T1.
        t2_logs = damper.read_throttle_log(self.app_t2, tenant_id=T2, limit=100)
        self.assertNotIn(out["overflow_id"], {r["overflow_id"] for r in t2_logs})

        # Mismatched tenant_id vs session GUC fails closed.
        with self.assertRaises(ValueError):
            appeal.submit_appeal(
                self.app_t2,
                tenant_id=T1,
                by="cross@example.edu",
                words="Cross-tenant appeal attempt.",
                provenance={"source": "member_web", "chain": "direct"},
            )

        # Unset app.tenant_id fails closed naming app.tenant_id.
        self.app_t2.execute("SELECT set_config('app.tenant_id', '', false)")
        try:
            with self.assertRaises(ValueError) as err:
                appeal.submit_appeal(
                    self.app_t2,
                    tenant_id=T2,
                    by="unset@example.edu",
                    words="Unset GUC appeal attempt.",
                    provenance={"source": "member_web", "chain": "direct"},
                )
            self.assertIn("app.tenant_id", str(err.exception))
        finally:
            self.app_t2.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T2,)
            )

    def test_pre_queue_validation_rejects_blank_by_and_nul_without_poisoning_overflow(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            for bad_kwargs in (
                dict(by=None, words="Valid body.", where="Hall A", when="today"),
                dict(by="   ", words="Valid body.", where="Hall A", when="today"),
                dict(by="a@example.edu", words="Body\x00NUL.", where="Hall A", when="today"),
                dict(by="a@example.edu", words="Valid body.", where="Hall\x00A", when="today"),
            ):
                with self.subTest(bad_kwargs=bad_kwargs):
                    with self.assertRaises(ValueError):
                        appeal.submit_appeal(
                            self.app,
                            tenant_id=T1,
                            provenance={"source": "member_web", "chain": "direct"},
                            **bad_kwargs,
                        )
        queued = self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(queued, 0)
        self.assertEqual(self._new_throttle_logs(), [])


if __name__ == "__main__":
    unittest.main()
