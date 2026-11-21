"""Q-37 — AN ENDPOINT'S OPT-OUT IS HONORED EVEN BEFORE WE KNOW WHOSE IT IS.

The one TCPA promise the system must not break: an unmatched STOP (a number
the SIS mirror does not yet know) had nowhere to record its opt-out, so a
later roster sync could text a number that already said STOP. The fix is
`channel_suppressions` — endpoint-keyed, mirroring member_contacts' five
immutability laws — written on every STOP and consulted at the send mint.

The load-bearing witness (SuppressionMint) is the D4 carve-out fixture with
ONE change: the member's belief says opted_out=FALSE (a sync that never saw
the STOP), and the suppression rides ONLY the endpoint row — so a routine
notice is still suppressed, and an urgent one still overrides, on the
endpoint suppression alone.
"""
import json
import os
import pathlib
import secrets
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from infra.fictional_role import enable_fictional_role  # noqa: E402
from packages.spine.api import app  # noqa: E402
from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "q37-suppression-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SUPPRESSED_EP = "+15550188"     # 555-01xx fictional; opted out via endpoint
URGENT_EP = "+15550199"         # a DISTINCT endpoint — channel_suppressions
                                # is immutable + one-live, so each test that
                                # inserts a live row needs its own endpoint
CLEAN_EP = "+15550177"          # never suppressed — the control


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class SuppressionMint(unittest.TestCase):
    """The Q-37 fix at the mint: a live endpoint suppression stops a send
    even when member_contacts.opted_out is FALSE."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.tenants SET timezone = "
                        "'America/Los_Angeles' WHERE tenant_id = %s", (T1,))
            # a quiet window that does NOT cover NOW, so a routine notice
            # SUPPRESSES on the opt-out rather than deferring on quiet
            # hours (else sent==[] would pass for the wrong reason).
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"03:00\", \"end\": \"03:01\"}' "
                        "WHERE policy_key = 'quiet_hours'")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q-37)',"
                "'2026-08-08','the suppression campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q37"}'))
            for sfx in ("urgent", "routine", "control", "login-clean", "login-stopped"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-q37-{sfx}",
                     f"Q37 Hall {sfx}", '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = NULL "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"22:00\", \"end\": \"07:00\"}' "
                        "WHERE policy_key = 'quiet_hours'")
        cls.conn.close()

    def _notice(self, sfx, urgency, *, endpoint, suppressed):
        space = f"space-q37-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"q37-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            # THE MEMBER BELIEF SAYS OPTED-OUT=FALSE — a roster sync that
            # never saw the STOP. The opt-out, if any, is ONLY on the
            # endpoint row below.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))
            if suppressed:
                cur.execute(
                    "INSERT INTO spine.channel_suppressions (tenant_id, "
                    "channel, endpoint, suppressed, source, as_of) VALUES "
                    "(%s,'sms',%s,true,'sms_stop',%s)",
                    (T1, endpoint, NOW - timedelta(hours=2)))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Q37 Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            return cur.fetchone()

    def test_a_ROUTINE_notice_is_stopped_by_the_endpoint_suppression(self):
        """THE LOAD-BEARING LAW: member_contacts says opted_out=false, but
        the endpoint said STOP — the routine notice must NOT go."""
        notice, outbox = self._notice("routine", "routine",
                                      endpoint=SUPPRESSED_EP, suppressed=True)
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-q37-r", adapter=adapter)
        self.assertEqual(adapter.sent, [],
                         "a routine notice reached an endpoint that said "
                         "STOP — the unmatched opt-out was dropped")
        self.assertEqual(self._state(notice), ("endpoint_suppressed",
                                               "opted_out"))

    def test_an_URGENT_notice_OVERRIDES_the_endpoint_suppression(self):
        notice, outbox = self._notice("urgent", "urgent",
                                      endpoint=URGENT_EP, suppressed=True)
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-q37-u", adapter=adapter)
        self.assertEqual(adapter.sent, [URGENT_EP],
                         "an urgent notice was suppressed by an endpoint "
                         "opt-out — the emergency carve-out must override it")
        self.assertEqual(self._state(notice)[0], "gateway_accepted")

    def test_the_CONTROL_with_no_suppression_SENDS(self):
        """Proof the suppression is what stopped the routine notice: same
        path, no endpoint suppression, opted_out=false → it sends."""
        notice, outbox = self._notice("control", "routine",
                                      endpoint=CLEAN_EP, suppressed=False)
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-q37-c", adapter=adapter)
        self.assertEqual(adapter.sent, [CLEAN_EP],
                         "a routine notice to a clean endpoint was wrongly "
                         "suppressed — the guard is over-refusing")
        self.assertEqual(self._state(notice)[0], "gateway_accepted")

    def test_fictional_login_can_record_stop_and_send_with_the_reduced_reader_grant(self):
        clean_endpoint, stopped_endpoint = "+15550116", "+15550117"
        sent_notice, send = self._notice("login-clean", "routine", endpoint=clean_endpoint, suppressed=False)
        held_notice, hold = self._notice("login-stopped", "routine", endpoint=stopped_endpoint, suppressed=False)

        def restore_role():
            with self.conn.transaction():
                self.conn.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
                self.conn.execute("REVOKE spine_console_reader FROM spine_app")
                self.conn.execute("GRANT spine_console_reader TO CURRENT_USER")

        self.addCleanup(restore_role)
        database = self.conn.execute("SELECT current_database()").fetchone()[0]
        enable_fictional_role(self.conn, database=database)
        enable_fictional_role(self.conn, database=database)
        password = secrets.token_urlsafe(32)
        try:
            verifier = self.conn.pgconn.encrypt_password(password.encode(), b"spine_app", b"scram-sha-256")
            self.conn.execute(sql.SQL("ALTER ROLE spine_app PASSWORD {}").format(sql.Literal(verifier.decode())))
        except psycopg.Error:
            raise AssertionError("could not seat the ephemeral fictional login") from None
        dsn = make_conninfo(db_util.DSN, user="spine_app", password=password)
        try:
            runtime = psycopg.connect(dsn, autocommit=True)
        except psycopg.Error:
            raise AssertionError("the fictional connection could not authenticate as spine_app") from None
        with runtime, patch.dict(os.environ, {"SPINE_DATABASE_URL": dsn}):
            self.assertEqual(runtime.execute("SELECT session_user, current_user").fetchone(), ("spine_app", "spine_app"))
            self.assertEqual(runtime.execute("""
                SELECT rolsuper, rolbypassrls, rolcreaterole FROM pg_roles WHERE rolname = session_user
            """).fetchone(), (False, False, False))
            self.assertEqual(runtime.execute("""
                SELECT member::regrole::text, set_option, inherit_option, admin_option
                FROM pg_auth_members WHERE roleid = 'spine_console_reader'::regrole
            """).fetchall(), [("spine_app", True, False, False)])
            read_queue(runtime, tenant_id=T1)
            self.assertEqual(runtime.execute("SELECT current_user").fetchone()[0], "spine_app")

            try:
                app._sms_consent(T1, stopped_endpoint, opted_out=True)
            except psycopg.OperationalError:
                raise AssertionError("the STOP handler could not use the fictional login") from None
            adapter = Adapter()
            run_send(runtime, tenant_id=T1, outbox_id=send, claimant="w-fictional-send", adapter=adapter)
            run_send(runtime, tenant_id=T1, outbox_id=hold, claimant="w-fictional-hold", adapter=adapter)
            self.assertEqual(adapter.sent, [clean_endpoint])
            self.assertEqual(self._state(sent_notice)[0], "gateway_accepted")
            self.assertEqual(self._state(held_notice), ("endpoint_suppressed", "opted_out"))
            runtime.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaisesRegex(psycopg.errors.RaiseException, "changes by SUPERSESSION"):
                runtime.execute("UPDATE spine.channel_suppressions SET suppressed = false "
                                "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL",
                                (T1, stopped_endpoint))
            self.assertTrue(runtime.execute("SELECT suppressed FROM spine.channel_suppressions "
                                            "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL",
                                            (T1, stopped_endpoint)).fetchone()[0])


class SuppressionConsent(unittest.TestCase):
    """`_sms_consent` records the endpoint's opt-out even with NO member."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _live(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT suppressed FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s "
                        "AND superseded_at IS NULL", (T1, endpoint))
            rows = cur.fetchall()
            return rows

    def test_an_UNMATCHED_stop_is_recorded(self):
        ep = "+15550101"
        app._sms_consent(T1, ep, opted_out=True)     # no member owns this
        self.assertEqual(self._live(ep), [(True,)],
                         "an unmatched STOP recorded no endpoint suppression "
                         "— the Q-37 hole is still open")

    def test_start_supersedes_and_stop_is_idempotent(self):
        ep = "+15550102"
        app._sms_consent(T1, ep, opted_out=True)
        app._sms_consent(T1, ep, opted_out=True)     # repeat — idempotent
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND endpoint=%s", (T1, ep))
            self.assertEqual(cur.fetchone()[0], 1,
                             "a repeated STOP grew unbounded churn")
        app._sms_consent(T1, ep, opted_out=False)    # START supersedes
        self.assertEqual(self._live(ep), [(False,)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND endpoint=%s AND "
                        "superseded_at IS NULL", (T1, ep))
            self.assertEqual(cur.fetchone()[0], 1, "more than one live row")


class SuppressionLaws(unittest.TestCase):
    """The five immutability laws mirror member_contacts, and they FIRE."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _insert(self, ep, *, suppressed=True, as_of=None, superseded_at=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of, superseded_at) VALUES "
                "(%s,'sms',%s,%s,'sms_stop',%s,%s) RETURNING suppression_id",
                (T1, ep, suppressed, as_of or "2026-08-06T00:00:00Z",
                 superseded_at))
            return cur.fetchone()[0]

    def test_a_suppression_is_not_deletable(self):
        sid = self._insert("+15550110")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("DELETE FROM spine.channel_suppressions WHERE "
                        "suppression_id=%s", (sid,))

    def test_it_changes_by_supersession_only(self):
        sid = self._insert("+15550111")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET suppressed=false "
                        "WHERE suppression_id=%s", (sid,))
        # but setting superseded_at is allowed.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=now() WHERE suppression_id=%s", (sid,))

    def test_it_cannot_be_born_as_of_the_future(self):
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms','+15550112',true,'sms_stop','2999-01-01')", (T1,))

    def test_only_one_live_row_per_endpoint(self):
        self._insert("+15550113")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            self._insert("+15550113")     # second LIVE row for same endpoint

    def test_a_supersession_cannot_be_POST_DATED(self):
        """THE TEETH (a door's P2): a future superseded_at reads as
        not-live to the mint NOW and claims the STOP lifted later — a
        schema-level un-say of a live STOP. 0071's guard, ported."""
        sid = self._insert("+15550114")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET superseded_at "
                        "= now() + interval '1 hour' WHERE suppression_id=%s",
                        (sid,))

    def test_a_superseded_suppression_cannot_be_resurrected(self):
        sid = self._insert("+15550115")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=now() WHERE suppression_id=%s", (sid,))
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=NULL WHERE suppression_id=%s", (sid,))

    def test_it_cannot_be_truncated(self):
        self._insert("+15550116")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("TRUNCATE spine.channel_suppressions")

    def test_the_PK_cannot_be_rewritten_in_place(self):
        # a re-door's P3: the PK guard is present but member_contacts never
        # witnessed its own; on the table whose job is holding a STOP, the
        # self-defense clause earns a witness of its own.
        sid = self._insert("+15550117")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "suppression_id = gen_random_uuid() WHERE "
                        "suppression_id = %s", (sid,))


if __name__ == "__main__":
    unittest.main()
