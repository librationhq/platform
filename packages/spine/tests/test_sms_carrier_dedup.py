"""Live-PostgreSQL integration tests for issue #486 (S3-B2-6, R9 D+E).

Exercises `POST /webhooks/sms/inbound`, `packages.spine.intake.sms_dedup`,
`packages.spine.intake.worker.drain_tick`, `packages.spine.worker.beat`,
`spine_app` role grants and RLS isolation against a real PostgreSQL cluster.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import importlib
import os
import pathlib
import sys
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402
import psycopg  # noqa: E402

from packages.spine.intake import damper, sms_dedup  # noqa: E402
from packages.spine.intake import worker as intake_worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

UTC = timezone.utc
PHONE_A = "+12015550171"
PHONE_B = "+12015550172"
FIXED_CLOCK = datetime(2026, 12, 3, 16, 0, 0, tzinfo=UTC)


class CarrierSmsDedupLiveTests(unittest.TestCase):
    """End-to-end carrier message-ID dedup guarantees backed by PostgreSQL."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.tenant = db_util.TENANT

    def _post(self, payload: dict, *, client=None):
        return (client or self.client).post("/webhooks/sms/inbound", json=payload)

    def _seed_member(self, member_ref: str, endpoint: str, *, opted_out: bool = False):
        self.conn.execute(
            "INSERT INTO spine.member_contacts ("
            "    tenant_id, member_ref, channel, endpoint, source, "
            "    as_of, mirrored_at, opted_out"
            ") VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, %s)",
            (
                self.tenant,
                member_ref,
                endpoint,
                FIXED_CLOCK - timedelta(hours=1),
                FIXED_CLOCK,
                opted_out,
            ),
        )

    def _counts(self) -> dict[str, int]:
        queries = {
            "reports": "SELECT count(*) FROM spine.reports WHERE tenant_id = %s",
            "cards": "SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
            "overflow": "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
            "staged": "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
            "dedup": "SELECT count(*) FROM intake_meta.sms_inbound_dedup WHERE tenant_id = %s",
        }
        return {
            name: self.conn.execute(sql, (self.tenant,)).fetchone()[0]
            for name, sql in queries.items()
        }

    def test_empty_and_missing_message_sid_handling(self):
        for bad_sid in ("", "   ", "\u200b", " SM-bad", "SM-bad ", "x" * 257):
            with self.subTest(bad_sid=repr(bad_sid)):
                r = self._post(
                    {"from_number": PHONE_A, "body": "Gate stuck", "message_sid": bad_sid}
                )
                self.assertEqual(r.status_code, 400, r.text)
                self.assertEqual(r.json(), {"detail": "Invalid inbound message."})
        self.assertEqual(self._counts()["reports"], 0)
        self.assertEqual(self._counts()["dedup"], 0)

        # Missing/omitted SID stays supported and uncollapsed.
        r1 = self._post({"from_number": PHONE_A, "body": "Gate stuck"})
        r2 = self._post({"from_number": PHONE_A, "body": "Gate stuck", "message_sid": None})
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(self._counts()["reports"], 2)
        self.assertEqual(self._counts()["dedup"], 0)

    def test_duplicate_report_admitted_and_overflowed_creates_one_each(self):
        # Admitted report replayed.
        r1 = self._post(
            {
                "from_number": PHONE_A,
                "body": "East courtyard light is out",
                "message_sid": "SM-admit-a1",
            }
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        snap = self._counts()
        self.assertEqual(snap["reports"], 1)
        self.assertEqual(snap["cards"], 1)
        self.assertEqual(snap["dedup"], 1)

        r2 = self._post(
            {
                "from_number": PHONE_A,
                "body": "East courtyard light is out",
                "message_sid": "SM-admit-a1",
            }
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(r2.json(), r1.json())
        self.assertEqual(self._counts(), snap)

        # Overflowed (`queued`) report replayed, even after the window re-opens.
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            q1 = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "Hallway leak near stairs",
                    "message_sid": "SM-queue-b2",
                }
            )
        self.assertEqual(q1.status_code, 200, q1.text)
        self.assertEqual(q1.json()["disposition"], "queued")
        snap_q = self._counts()
        self.assertEqual(snap_q["overflow"], 1)
        self.assertEqual(snap_q["reports"], 1)

        q2 = self._post(
            {
                "from_number": PHONE_A,
                "body": "Hallway leak near stairs",
                "message_sid": "SM-queue-b2",
            }
        )
        self.assertEqual(q2.status_code, 200, q2.text)
        self.assertEqual(q2.json(), q1.json())
        self.assertEqual(self._counts(), snap_q)

    def test_distinct_message_sids_with_identical_words_remain_separate(self):
        for sid in ("SM-same-words-1", "SM-same-words-2", "SM-same-words-3"):
            r = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "there is smoke",
                    "message_sid": sid,
                }
            )
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted")
            self.assertTrue(r.json()["emergency_redirect"])
        counts = self._counts()
        self.assertEqual(counts["reports"], 3)
        self.assertEqual(counts["cards"], 3)
        self.assertEqual(counts["dedup"], 3)

    def test_emergency_replay_creates_one_report_one_card_and_one_handoff_page(self):
        # An isolated tenant has no ratified artifact (`artifact_missing`) and
        # needs a configured on-call contact so `emergency_handoff` writes the
        # owed manual emergency page on the first beat.
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)",
            (self.tenant, "fictional-dedup-oncall"),
        )
        _path, fake = gh.cutc_fake(self)

        e1 = self._post(
            {
                "from_number": PHONE_A,
                "body": "there is smoke in north dorm",
                "message_sid": "SM-emg-handoff-1",
            }
        )
        e2 = self._post(
            {
                "from_number": PHONE_A,
                "body": "there is smoke in north dorm",
                "message_sid": "SM-emg-handoff-1",
            }
        )
        self.assertEqual(e1.status_code, 200, e1.text)
        self.assertEqual(e2.json(), e1.json())
        self.assertEqual(self._counts()["reports"], 1)
        self.assertEqual(self._counts()["cards"], 1)

        out = gh.cutc_beat(self, fake, "fictional-dedup-beat")
        self.assertIn("emergency_handoff", out)
        self.assertIn("page_delivery", out)
        self.assertEqual(gh.cutc_episodes(self), 1, out)
        self.assertEqual(len(gh.cutc_pages(self)), 1, out)

    def test_stop_start_stop_all_help_info_replay_and_stale_order(self):
        self._seed_member("dedup-member-a", PHONE_A, opted_out=False)

        # STOP -> START -> stale STOP retry leaves member opted IN.
        s_stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-stop-first"}
        )
        s_start = self._post(
            {"from_number": PHONE_A, "body": "START", "message_sid": "SM-start-second"}
        )
        history_before = self.conn.execute(
            "SELECT count(*) FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = 'dedup-member-a'",
            (self.tenant,),
        ).fetchone()[0]
        supp_before = self.conn.execute(
            "SELECT count(*) FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND endpoint = %s",
            (self.tenant, PHONE_A),
        ).fetchone()[0]

        stale_stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-stop-first"}
        )
        self.assertEqual(stale_stop.status_code, 200, stale_stop.text)
        self.assertEqual(stale_stop.json(), s_stop.json())
        live_opt = self.conn.execute(
            "SELECT opted_out, source FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = 'dedup-member-a' "
            "AND superseded_at IS NULL",
            (self.tenant,),
        ).fetchone()
        self.assertEqual(live_opt, (False, "member_sms_start"))
        live_supp = self.conn.execute(
            "SELECT suppressed, source FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
            "AND superseded_at IS NULL",
            (self.tenant, PHONE_A),
        ).fetchone()
        self.assertEqual(live_supp, (False, "sms_start"))
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = 'dedup-member-a'",
                (self.tenant,),
            ).fetchone()[0],
            history_before,
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND endpoint = %s",
                (self.tenant, PHONE_A),
            ).fetchone()[0],
            supp_before,
        )

        # START -> STOP -> stale START retry leaves endpoint opted OUT.
        self._seed_member("dedup-member-b", PHONE_B, opted_out=True)
        b_start = self._post(
            {"from_number": PHONE_B, "body": "START", "message_sid": "SM-b-start"}
        )
        b_stop = self._post(
            {"from_number": PHONE_B, "body": "STOP", "message_sid": "SM-b-stop"}
        )
        self.assertEqual(b_start.status_code, 200)
        self.assertEqual(b_stop.status_code, 200)
        stale_start = self._post(
            {"from_number": PHONE_B, "body": "START", "message_sid": "SM-b-start"}
        )
        self.assertEqual(stale_start.json(), b_start.json())
        self.assertEqual(
            self.conn.execute(
                "SELECT opted_out FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = 'dedup-member-b' "
                "AND superseded_at IS NULL",
                (self.tenant,),
            ).fetchone()[0],
            True,
        )

        # Cross-kind replay: STOP SID replayed with emergency text -> STOP reply, 0 reports.
        reports_before = self._counts()["reports"]
        xk = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-stop-first"}
        )
        self.assertEqual(xk.json(), s_stop.json())
        self.assertEqual(self._counts()["reports"], reports_before)

        # STOP ALL replay.
        sa1 = self._post(
            {"from_number": PHONE_A, "body": "STOP ALL", "message_sid": "SM-stopall-1"}
        )
        self.assertEqual(sa1.status_code, 200, sa1.text)
        sa2 = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-stopall-1"}
        )
        self.assertEqual(sa2.json(), sa1.json())
        self.assertEqual(sa1.json()["reply"], self.api.SMS_STOP_ALL_REPLY)
        self.assertEqual(self._counts()["reports"], reports_before)

        # HELP replay + INFO cross-kind replay.
        h1 = self._post(
            {"from_number": PHONE_A, "body": "HELP", "message_sid": "SM-help-1"}
        )
        h2 = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-help-1"}
        )
        self.assertEqual(h1.json(), h2.json())
        self.assertTrue(h1.json()["emergency_redirect"])
        self.assertEqual(self._counts()["reports"], reports_before + 1)

        i1 = self._post(
            {"from_number": PHONE_A, "body": "INFO", "message_sid": "SM-info-1"}
        )
        i2 = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-info-1"}
        )
        self.assertEqual(i1.json(), i2.json())
        self.assertEqual(i1.json()["disposition"], "help")

    def test_concurrent_duplicate_delivery_race_creates_one_report(self):
        workers = 8
        barrier = threading.Barrier(workers)
        results = []
        errors = []
        lock = threading.Lock()

        def deliver():
            try:
                with TestClient(self.api.app, raise_server_exceptions=False) as c:
                    barrier.wait(timeout=15)
                    resp = c.post(
                        "/webhooks/sms/inbound",
                        json={
                            "from_number": PHONE_A,
                            "body": "Library west door broken",
                            "message_sid": "SM-race-same-1",
                        },
                    )
                    with lock:
                        results.append((resp.status_code, resp.json()))
            except BaseException as exc:  # pragma: no cover
                with lock:
                    errors.append(repr(exc))

        threads = [threading.Thread(target=deliver) for _ in range(workers)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        self.assertEqual(errors, [])
        self.assertEqual(len(results), workers)
        self.assertTrue(all(code == 200 for code, _ in results), results)
        first_body = results[0][1]
        for _, body in results:
            self.assertEqual(body, first_body)
        counts = self._counts()
        self.assertEqual(counts["reports"], 1)
        self.assertEqual(counts["cards"], 1)
        self.assertEqual(counts["dedup"], 1)

    def test_concurrent_distinct_message_sids_same_words_all_land(self):
        workers = 4
        barrier = threading.Barrier(workers)
        results = []
        errors = []
        lock = threading.Lock()

        def deliver(idx: int):
            try:
                with TestClient(self.api.app, raise_server_exceptions=False) as c:
                    barrier.wait(timeout=15)
                    resp = c.post(
                        "/webhooks/sms/inbound",
                        json={
                            "from_number": PHONE_A,
                            "body": "there is smoke",
                            "message_sid": f"SM-race-distinct-{idx}",
                        },
                    )
                    with lock:
                        results.append((resp.status_code, resp.json()))
            except BaseException as exc:  # pragma: no cover
                with lock:
                    errors.append(repr(exc))

        threads = [threading.Thread(target=deliver, args=(i,)) for i in range(workers)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        self.assertEqual(errors, [])
        self.assertEqual(len(results), workers)
        self.assertTrue(all(code == 200 for code, _ in results), results)
        counts = self._counts()
        self.assertEqual(counts["reports"], workers)
        self.assertEqual(counts["cards"], workers)
        self.assertEqual(counts["dedup"], workers)

    def test_spine_app_role_permissions_rls_isolation_and_expiry_sweep(self):
        other = "00000000-0000-4000-8000-000000000299"
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'dedup-neighbour', 'Fictional Dedup Neighbour', true) "
            "ON CONFLICT DO NOTHING",
            (other,),
        )

        @contextmanager
        def app_role_conn():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SET ROLE spine_app")
                yield conn
            finally:
                conn.close()

        for priv in ("SELECT", "INSERT", "UPDATE", "DELETE"):
            allowed = self.conn.execute(
                "SELECT has_table_privilege('spine_app', 'intake_meta.sms_inbound_dedup', %s)",
                (priv,),
            ).fetchone()[0]
            self.assertTrue(allowed, f"spine_app missing {priv} on sms_inbound_dedup")

        # Full webhook -> replay -> worker expiry sweep executing strictly as `spine_app`.
        with mock.patch.object(self.api, "_conn", side_effect=app_role_conn):
            r1 = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "Pathway flooded",
                    "message_sid": "SM-rls-shared",
                }
            )
            r2 = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "Pathway flooded",
                    "message_sid": "SM-rls-shared",
                }
            )
            self.assertEqual(r1.status_code, 200, r1.text)
            self.assertEqual(r2.json(), r1.json())
            self.assertEqual(self._counts()["reports"], 1)

            # Same message_sid in another tenant is completely isolated and admitted independently.
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": other}):
                other_resp = self._post(
                    {
                        "from_number": PHONE_B,
                        "body": "STOP",
                        "message_sid": "SM-rls-shared",
                    }
                )
            self.assertEqual(other_resp.status_code, 200, other_resp.text)
            self.assertEqual(other_resp.json()["disposition"], "consent")

        # Under `spine_app` + `other` GUC, tenant `self.tenant`'s rows are invisible and untouchable.
        with self.conn.transaction():
            self.conn.execute("SET LOCAL ROLE spine_app")
            self.conn.execute("SELECT set_config('app.tenant_id', %s, true)", (other,))
            visible = self.conn.execute(
                "SELECT count(*) FROM intake_meta.sms_inbound_dedup "
                "WHERE tenant_id = %s",
                (self.tenant,),
            ).fetchone()[0]
            self.assertEqual(visible, 0)
            deleted = self.conn.execute(
                "DELETE FROM intake_meta.sms_inbound_dedup "
                "WHERE tenant_id = %s RETURNING message_sid",
                (self.tenant,),
            ).fetchall()
            self.assertEqual(deleted, [])

        # Expiry + `intake_worker.drain_tick` sweep as `spine_app`.
        self.conn.execute(
            "UPDATE intake_meta.sms_inbound_dedup "
            "SET created_at = now() - interval '73 hours', "
            "    expires_at = now() - interval '1 hour' "
            "WHERE tenant_id = %s AND message_sid = 'SM-rls-shared'",
            (self.tenant,),
        )
        with app_role_conn() as role_conn:
            role_conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (self.tenant,)
            )
            out = intake_worker.drain_tick(role_conn, tenant_id=self.tenant)
            self.assertEqual(out["expired_sms_dedup"], 1)

        # Once expired & swept, the same `message_sid` is accepted cleanly again.
        r3 = self._post(
            {
                "from_number": PHONE_A,
                "body": "Pathway flooded again",
                "message_sid": "SM-rls-shared",
            }
        )
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(self._counts()["reports"], 2)

    def test_dd050_dedup_sql_failures_keep_emergency_and_stop_via_savepoint(self):
        def abort_savepoint(cur, **_kwargs):
            cur.execute("SELECT 1 FROM intake_meta.nonexistent_dd050_probe")

        # Lookup SQL error aborts only its savepoint; 911 emergency report commits.
        with mock.patch.object(sms_dedup, "lookup", side_effect=abort_savepoint):
            r_911 = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "911 fire in west stairwell",
                    "message_sid": "SM-dd050-live-911",
                }
            )
        self.assertEqual(r_911.status_code, 200, r_911.text)
        self.assertTrue(r_911.json()["emergency_redirect"])
        self.assertEqual(self._counts()["reports"], 1)
        self.assertEqual(self._counts()["dedup"], 0)

        # Record SQL error aborts only its savepoint; STOP suppression still commits.
        with mock.patch.object(sms_dedup, "record", side_effect=abort_savepoint):
            r_stop = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "STOP",
                    "message_sid": "SM-dd050-live-stop",
                }
            )
        self.assertEqual(r_stop.status_code, 200, r_stop.text)
        self.assertEqual(r_stop.json()["disposition"], "consent")
        live_supp = self.conn.execute(
            "SELECT suppressed, source FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
            "AND superseded_at IS NULL",
            (self.tenant, PHONE_A),
        ).fetchone()
        self.assertEqual(live_supp, (True, "sms_stop"))
        self.assertEqual(self._counts()["dedup"], 0)


if __name__ == "__main__":
    unittest.main()
