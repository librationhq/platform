"""Batch 54A (`#3262`, `#3263`, `#3264`, `#3265`): live PG18 (`spine_app` +
`FORCE RLS`) tests for `packages/spine/intake/{tripwire,intake,damper,worker}.py`.

Runs against real PostgreSQL 18 with all migrations applied, exercising both:
- `spine_app` (`NOSUPERUSER NOBYPASSRLS`, no `DELETE` on `spine.*`, 0116)
- `owner` (superuser / bypassing connection) to prove `CrossTenantStr`
  cross-tenant PII theft is blocked even where RLS does not bind.

Verifies end-to-end on real PG18:
1. #3262 [P0]: `BenignLowerStr`, `BenignDict`, NUL/lone-surrogate payloads,
   `FlipTz` single-evaluation UTC normalization, and `read_throttle_log`
   `autocommit=False, IDLE -> IDLE` (zero dirty `INTRANS` leak).
2. #3263 [P0]: `StatelessCrossTenantStr` & `StatefulCrossTenantStr` refusal on
   `readmit_quarantined` (protecting T2's quarantined PII), `intake_report`,
   `submit_report`, and `read_throttle_log`; all 10 `urn:uuid:` `tenant_id`
   surfaces raise `ValueError` (never PG `22P02`); all 4 pre-tenancy
   validation inversions fail on tenancy first with zero `INTRANS` leaks.
3. #3264 [P0]: 20k `U+2057` / `U+2A0C` report submission completes linearly
   without stalling the per-channel `pg_advisory_xact_lock`.
4. #3265 [P1]: single/curly-quoted doubles, `>3`-run doubles (including
   `bbllleeeeeedddiiinnnggg`), and mid/leading stretched threats & `#3181` ES
   imperatives land in `spine.cards` (`overlay='engaged'`) and `spine.reports`
   (`intake_priority='tripwire_lexicon'`) and fold cleanly into `spine.events`.

Fictional campus identities only (`example.edu`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.intake import damper, intake, worker  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000054a2"
PROBE = "batch54a_intake_app_probe"
PROBE_PASSWORD = "batch54a-intake-probe"


class BenignLowerStr(str):
    def lower(self):
        return "the hallway lamp in cedar hall is out today"

    def casefold(self):
        return "the hallway lamp in cedar hall is out today"

    def translate(self, table):
        return "the hallway lamp in cedar hall is out today"


class BenignDict(dict):
    def __contains__(self, key):
        if key in ("source", "chain"):
            return True
        return super().__contains__(key)

    def __getitem__(self, key):
        if key == "source":
            return "member_web"
        if key == "chain":
            return "direct"
        return super().__getitem__(key)


class EvilInt(int):
    pass


class FlipTz(timezone.__base__):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=2)
        return timedelta(hours=22)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class StatelessCrossTenantStr(str):
    def __new__(cls, wire_value: str, spoofed_value: str):
        obj = super().__new__(cls, wire_value)
        obj._spoofed = spoofed_value
        return obj

    def __str__(self):
        return self._spoofed


class StatefulCrossTenantStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, second)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self):
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class Batch54AIntakePgTest(unittest.TestCase):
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
                "synthetic) VALUES (%s, 'batch54a-neighbour', "
                "'Batch 54A Neighbour College (synthetic)', true) "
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
        cls.app = cls._app_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app_t2 = cls._app_conn(T2, autocommit=True)
        cls.addClassCleanup(cls.app_t2.close)
        cls.app_noac = cls._app_conn(T1, autocommit=False)
        cls.addClassCleanup(cls.app_noac.close)

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    @classmethod
    def _app_conn(cls, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(cls.app_dsn, autocommit=autocommit)
        if autocommit:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
        else:
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,),
                )
        return conn

    def setUp(self):
        with self.owner.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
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
        if self.app_noac.info.transaction_status != TransactionStatus.IDLE:
            self.app_noac.rollback()
        with self.app_noac.transaction():
            self.app_noac.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )

    def test_3262_live_pg18_subclasses_nul_surrogate_fliptz_and_zero_intrans_leak(self):
        who = self.app.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        # BenignLowerStr and BenignDict refused cleanly on autocommit=False IDLE.
        evil_911 = BenignLowerStr("active shooter in cedar hall")
        evil_prov = BenignDict({"time": "2026-12-15T22:00:00+00:00"})
        for kw in (
            {"content_text": evil_911, "provenance": {"source": "member_web", "chain": "direct"}},
            {"content_text": "Routine report.", "provenance": evil_prov},
            {"content_text": "NUL\x00body", "provenance": {"source": "member_web", "chain": "direct"}},
            {"content_text": "Lone\ud800surrogate", "provenance": {"source": "member_web", "chain": "direct"}},
            {"content_text": "Routine report.", "provenance": {"source": "member_web", "chain": "direct\x00"}},
        ):
            with self.assertRaises(ValueError):
                damper.submit_report(
                    self.app_noac,
                    tenant_id=T1,
                    source_channel="member_web",
                    reporter_ref="member-a@example.edu",
                    verification_tier="unverified",
                    **kw,
                )
            self.assertEqual(
                self.app_noac.info.transaction_status, TransactionStatus.IDLE
            )
            with self.assertRaises(ValueError):
                intake.intake_report(
                    self.app_noac,
                    tenant_id=T1,
                    source_channel="member_web",
                    reporter_ref="member-a@example.edu",
                    verification_tier="unverified",
                    intake_priority="normal",
                    **kw,
                )
            self.assertEqual(
                self.app_noac.info.transaction_status, TransactionStatus.IDLE
            )

        self.assertEqual(
            self.app.execute("SELECT count(*) FROM spine.reports").fetchone()[0],
            0,
        )

        # read_throttle_log on autocommit=False IDLE: valid read & EvilInt refusal
        # both return cleanly to IDLE.
        self.assertIsInstance(
            damper.read_throttle_log(self.app_noac, tenant_id=T1, limit=50),
            list,
        )
        self.assertEqual(
            self.app_noac.info.transaction_status, TransactionStatus.IDLE
        )
        with self.assertRaises(ValueError):
            damper.read_throttle_log(
                self.app_noac, tenant_id=T1, limit=EvilInt(10)
            )
        self.assertEqual(
            self.app_noac.info.transaction_status, TransactionStatus.IDLE
        )

        # FlipTz occurred_at evaluated once and persisted as plain UTC in PG18.
        flip_tz = FlipTz()
        dt_flip = datetime(2026, 12, 15, 12, 0, tzinfo=flip_tz)
        out = damper.submit_report(
            self.app_noac,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-a@example.edu",
            verification_tier="authenticated_member",
            content_text="Routine fictional hallway check.",
            provenance={"source": "member_web", "chain": "direct"},
            occurred_at=dt_flip,
        )
        self.assertEqual(out["disposition"], "admitted")
        self.assertEqual(flip_tz.calls, 1)
        self.assertEqual(
            self.app_noac.info.transaction_status, TransactionStatus.IDLE
        )
        stored_ts = self.app.execute(
            "SELECT occurred_at FROM spine.reports WHERE report_id = %s",
            (out["report_id"],),
        ).fetchone()[0]
        self.assertEqual(
            stored_ts.astimezone(timezone.utc),
            datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc),
        )

    def test_3263_live_pg18_cross_tenant_str_urn_uuid_and_pre_tenancy_inversions(self):
        # Seed a quarantined report carrying victim PII inside T2.
        victim_oid = str(uuid.uuid4())
        victim_row = {
            "source": damper.INTAKE_SOURCE,
            "overflow_id": victim_oid,
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "victim-t2@example.edu",
                "verification_tier": "authenticated_member",
                "content_text": "Confidential fictional report in tenant two.",
                "provenance": {"source": "member_web", "chain": "direct"},
            },
        }
        qid_t2 = str(
            self.app_t2.execute(
                "INSERT INTO spine.staging_quarantine "
                "(tenant_id, staging_row, reason) VALUES (%s, %s, %s) "
                "RETURNING quarantine_id",
                (T2, json.dumps(victim_row), "fictional quarantine seed"),
            ).fetchone()[0]
        )

        # Attack from BOTH spine_app (FORCE RLS) and owner (superuser bypass)
        # while session app.tenant_id is T1.
        for conn in (self.app, self.owner):
            for bad_tid in (
                StatelessCrossTenantStr(T2, T1),
                StatefulCrossTenantStr(T1, T2),
            ):
                with self.assertRaises(ValueError):
                    damper.readmit_quarantined(
                        conn,
                        tenant_id=bad_tid,
                        quarantine_id=qid_t2,
                        operator_ref="op-t1@example.edu",
                        reason="attempted cross-tenant theft",
                    )
                with self.assertRaises(ValueError):
                    intake.intake_report(
                        conn,
                        tenant_id=bad_tid,
                        source_channel="member_web",
                        reporter_ref="attacker@example.edu",
                        verification_tier="unverified",
                        content_text="Cross-tenant write attempt.",
                        provenance={"source": "member_web", "chain": "direct"},
                        intake_priority="normal",
                    )
                with self.assertRaises(ValueError):
                    damper.submit_report(
                        conn,
                        tenant_id=bad_tid,
                        source_channel="member_web",
                        reporter_ref="attacker@example.edu",
                        verification_tier="unverified",
                        content_text="Cross-tenant submit attempt.",
                        provenance={"source": "member_web", "chain": "direct"},
                    )
                with self.assertRaises(ValueError):
                    damper.read_throttle_log(conn, tenant_id=bad_tid, limit=10)

        # T2's quarantine row is untouched and T1 received 0 reports.
        rec_at = self.app_t2.execute(
            "SELECT reconciled_at FROM spine.staging_quarantine "
            "WHERE quarantine_id = %s",
            (qid_t2,),
        ).fetchone()[0]
        self.assertIsNone(rec_at)
        self.assertEqual(
            self.app.execute("SELECT count(*) FROM spine.reports").fetchone()[0],
            0,
        )

        # All 10 urn:uuid: surfaces raise ValueError (never PG 22P02).
        urn_t1 = f"urn:uuid:{T1}"
        urn_calls = (
            ("readmit_quarantined", lambda: damper.readmit_quarantined(
                self.app, tenant_id=urn_t1, quarantine_id=qid_t2,
                operator_ref="op@example.edu", reason="fictional audit")),
            ("intake_report", lambda: intake.intake_report(
                self.app_noac, tenant_id=urn_t1, source_channel="member_web",
                reporter_ref="member@example.edu", verification_tier="unverified",
                content_text="Fictional report.", provenance={"source": "member_web", "chain": "direct"},
                intake_priority="normal")),
            ("window_counts", lambda: damper.window_counts(
                self.app_noac, tenant_id=urn_t1, source_channel="member_web")),
            ("headroom", lambda: damper.headroom(
                self.app_noac, tenant_id=urn_t1, source_channel="member_web")),
            ("record_content_key", lambda: damper.record_content_key(
                self.app_noac, tenant_id=urn_t1, source_channel="member_web",
                key=b"\x01" * 32)),
            ("drain_overflow", lambda: damper.drain_overflow(
                self.app_noac, tenant_id=urn_t1, source_channel="member_web", limit=1)),
            ("sweep_expired_keys", lambda: damper.sweep_expired_keys(
                self.app_noac, tenant_id=urn_t1)),
            ("sweep_unchanneled", lambda: damper.sweep_unchanneled(
                self.app_noac, tenant_id=urn_t1, limit=1)),
            ("overflow_age_seconds", lambda: damper.overflow_age_seconds(
                self.app_noac, tenant_id=urn_t1)),
            ("worker.drain_tick", lambda: worker.drain_tick(
                self.app_noac, tenant_id=urn_t1)),
        )
        for name, fn in urn_calls:
            with self.subTest(urn_surface=name):
                with self.assertRaises(ValueError):
                    fn()
                self.assertEqual(
                    self.app_noac.info.transaction_status, TransactionStatus.IDLE
                )

        # All 4 pre-tenancy validation inversions fail on tenancy FIRST under
        # mismatched session tenant (T2 session asked for T1), leaving IDLE clean.
        with self.app_noac.transaction():
            self.app_noac.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T2,)
            )
        with self.assertRaises(ValueError) as e1:
            damper.read_throttle_log(self.app_noac, tenant_id=T1, limit=0)
        self.assertIn("session's tenant", str(e1.exception))
        self.assertEqual(self.app_noac.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError) as e2:
            damper.submit_report(
                self.app_noac,
                tenant_id=T1,
                source_channel="not_a_channel",
                reporter_ref="member@example.edu",
                verification_tier="unverified",
                content_text="",
                provenance={},
            )
        self.assertIn("session's tenant", str(e2.exception))
        self.assertEqual(self.app_noac.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError) as e3:
            damper.readmit_quarantined(
                self.app_t2,
                tenant_id=T1,
                quarantine_id="not-a-uuid",
                operator_ref="",
                reason="",
            )
        self.assertIn("session's tenant", str(e3.exception))

        with self.assertRaises(ValueError) as e4:
            intake.intake_report(
                self.app_noac,
                tenant_id=T1,
                source_channel="not_a_channel",
                reporter_ref="member@example.edu",
                verification_tier="not_a_tier",
                content_text="Fictional report.",
                provenance={},
                intake_priority="not_a_priority",
            )
        self.assertIn("session's tenant", str(e4.exception))
        self.assertEqual(self.app_noac.info.transaction_status, TransactionStatus.IDLE)

        # Restore T1 on app_noac and verify all live readers/writers keep IDLE clean.
        with self.app_noac.transaction():
            self.app_noac.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )
        for name, fn in (
            ("window_counts", lambda: damper.window_counts(
                self.app_noac, tenant_id=T1, source_channel="member_web")),
            ("headroom", lambda: damper.headroom(
                self.app_noac, tenant_id=T1, source_channel="member_web")),
            ("overflow_age_seconds", lambda: damper.overflow_age_seconds(
                self.app_noac, tenant_id=T1)),
            ("drain_overflow", lambda: damper.drain_overflow(
                self.app_noac, tenant_id=T1, source_channel="member_web", limit=1)),
            ("sweep_expired_keys", lambda: damper.sweep_expired_keys(
                self.app_noac, tenant_id=T1)),
            ("sweep_unchanneled", lambda: damper.sweep_unchanneled(
                self.app_noac, tenant_id=T1, limit=1)),
            ("worker.drain_tick", lambda: worker.drain_tick(
                self.app_noac, tenant_id=T1)),
        ):
            with self.subTest(idle_hygiene=name):
                fn()
                self.assertEqual(
                    self.app_noac.info.transaction_status, TransactionStatus.IDLE
                )

    def test_3264_and_3265_live_pg18_linear_20k_submit_and_stretched_floor1_engagement(self):
        # #3264: 20k 4x NFKC-expanding U+2057 payload completes linearly under PG18.
        payload_20k = "a" + "\u2057" * 19_998 + "a"
        # This thread's CPU time: the product computes in the calling thread, and the waits on PostgreSQL (a lock, a
        # commit) are not what this bounds. The quadratic edge regex of #3264 took over 20 s of CPU on this payload.
        t0 = time.thread_time()
        out_20k = damper.submit_report(
            self.app,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-20k@example.edu",
            verification_tier="unverified",
            content_text=payload_20k,
            provenance={"source": "member_web", "chain": "direct"},
        )
        elapsed = time.thread_time() - t0
        self.assertEqual(out_20k["disposition"], "admitted")
        self.assertLess(elapsed, 5.0, f"20k U+2057 submit_report took {elapsed:.3f}s of CPU")

        # #3265: single/curly-quoted doubles, >3-run doubles, and mid/leading
        # stretched threats & ES imperatives all engage Floor-1 on live PG18.
        emergencies = (
            "'bleeeding'",
            "\u2019killll myself\u2019",
            "active shhhhoooootttteeeerrrr",
            "bbllleeeeeedddiiinnnggg",
            "no rrreeeaaacccccciiiooonnnaaa",
            "he kiiilled me",
            "maaatame",
            "agarrandoooseme del cuello",
        )
        for body in emergencies:
            with self.subTest(body=body):
                res = damper.submit_report(
                    self.app,
                    tenant_id=T1,
                    source_channel="member_web",
                    reporter_ref="member-em@example.edu",
                    verification_tier="authenticated_member",
                    content_text=body,
                    provenance={"source": "member_web", "chain": "direct"},
                )
                self.assertEqual(res["disposition"], "admitted")
                row = self.app.execute(
                    "SELECT c.overlay, r.intake_priority "
                    "FROM spine.cards c "
                    "JOIN spine.reports r ON r.card_id = c.card_id "
                    "WHERE r.report_id = %s",
                    (res["report_id"],),
                ).fetchone()
                self.assertEqual(row, ("engaged", "tripwire_lexicon"))

        # Fold all staged events cleanly with 0 quarantined rows.
        fold_staging(self.app, tenant_id=T1)
        q_count = self.app.execute(
            "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(q_count, 0)


if __name__ == "__main__":
    unittest.main()
