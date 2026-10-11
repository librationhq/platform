"""PR79: stored report compatibility at the incumbent web-render callback.

The owner fixture drives real SMS/web producers; other channel and old-seal
states are explicit direct fixtures. Callback responses and committed staging
are observed, never human perception, handset delivery, folded or external proof.
The app-role case qualifies only rendering existing owner-created fixture rows.
"""
import importlib
import hashlib
import json
import os
import secrets
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util

NONWEB = ("member_sms", "operator_console", "coordinator_relay", "campus_email",
          "outage_page", "perception_self_report")
FACTS = ("redirect.deflection_sealed", "redirect.contact_attempted")
REFUSAL = {"detail": "This endpoint cannot confirm a web deflection for this report."}


def suffix():
    return uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))


class DeflectionChannel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.tenant = self._tenant()
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                         SPINE_TENANT_ID=self.tenant)
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(self.api.app)
        self.addCleanup(self.client.close)
        # J2: each web report's one-time render token, as its page holds it.
        self.tokens = {}

    def _tenant(self):
        tenant = str(uuid4())
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
            "VALUES (%s,%s,'Fictional Channel Campus',true)",
            (tenant, "channel-" + suffix()))
        return tenant

    def _fixture(self, channel, *, card=None, overlay="engaged", tenant=None):
        """Valid direct rows; this is not evidence for an intake producer."""
        tenant = tenant or self.tenant
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        if card is None:
            card = str(self.conn.execute(
                "INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,%s) "
                "RETURNING card_id", (tenant, overlay)).fetchone()[0])
        # J2: a web row is born holding a render token's digest, as the
        # report route now writes one; the token is kept as its page would.
        token = secrets.token_urlsafe(32) if channel == "member_web" else None
        report = str(self.conn.execute(
            "INSERT INTO spine.reports (tenant_id,card_id,source_channel,"
            "verification_tier,content_text,provenance,intake_priority,"
            "render_token_digest) "
            "VALUES (%s,%s,%s,'unverified','Fictional channel fixture',"
            "'{}','tripwire_lexicon',%s) RETURNING report_id",
            (tenant, card, channel,
             token and hashlib.sha256(token.encode()).digest())).fetchone()[0])
        if token:
            self.tokens[report] = token
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        return report, card

    def _sms(self):
        words = "There is a fire near the fictional stairwell " + suffix()
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": "+15550142", "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {
            "reply": self.api.SMS_EMERGENCY_REDIRECT + " Your report was received.",
            "disposition": "admitted", "emergency_redirect": True})
        rows = self.conn.execute(
            "SELECT report_id::text,card_id::text,source_channel "
            "FROM spine.reports WHERE tenant_id=%s AND content_text=%s",
            (self.tenant, words)).fetchall()
        self.assertEqual(len(rows), 1, "organic SMS fixture was not uniquely admitted")
        self.assertEqual(rows[0][2], "member_sms")
        return rows[0][:2]

    def _web(self, emergency=True):
        words = ("There is a fire near the fictional library " if emergency else
                 "A fictional study lamp needs a replacement shade ") + suffix()
        response = self.client.post("/api/reports", json={
            "reporter_ref": "member-" + suffix() + "@example.edu",
            "content_text": words})
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["disposition"], "admitted")
        self.assertIs(body["emergency_redirect"], emergency)
        if body["render_token"]:  # J2
            self.tokens[body["report_id"]] = body["render_token"]
        return body["report_id"], body["card_id"]

    def _snapshot(self, report, tenant=None):
        tenant = tenant or self.tenant
        row = self.conn.execute(
            "SELECT to_jsonb(r),to_jsonb(c) FROM spine.reports r "
            "JOIN spine.cards c ON c.tenant_id=r.tenant_id AND c.card_id=r.card_id "
            "WHERE r.tenant_id=%s AND r.report_id=%s", (tenant, report)).fetchone()
        self.assertIsNotNone(row)
        events = self.conn.execute(
            "SELECT staging_id::text,literal,payload,created_at::text,folded "
            "FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "ORDER BY staging_id", (tenant, row[0]["card_id"])).fetchall()
        return {"report": row[0], "card": row[1], "events": events}

    def _call(self, report, client=None):
        token = self.tokens.get(report)  # J2: what the page holds, if any
        return (client or self.client).post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": token} if token else None)

    def _refuse(self, report):
        before = self._snapshot(report)
        response = self._call(report)
        after = self._snapshot(report)
        # Capture the actual committed state before the first assertion can fail.
        print("DEFLECTION_CHANNEL_OBSERVATION", json.dumps({
            "report": report, "status": response.status_code,
            "body": response.json(), "before": before, "after": after}), flush=True)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json(), REFUSAL)
        self.assertEqual(after, before, "refused callback changed stored state")

    def _web_success(self, report, *, already=False, expected_seal_ref=None):
        before = self._snapshot(report)
        response = self._call(report)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"sealed": True, "already_sealed": already})
        after = self._snapshot(report)
        self.assertEqual(after["report"], before["report"])
        self.assertEqual(after["card"]["overlay"], "contact_attempted")
        for literal in FACTS:
            events = [e for e in after["events"] if e[1] == literal]
            self.assertEqual(len(events), 1, (literal, after))
            expected = expected_seal_ref if literal == FACTS[0] else report
            self.assertEqual(events[0][2], {
                "surface": "member_web", "report_ref": expected or report,
                "_actor": {"type": "system_job", "ref": "member_web_surface"}})
        return after

    def _parallel(self, reports):
        barrier = threading.Barrier(len(reports))

        def post(report):
            with TestClient(self.api.app) as client:
                barrier.wait(timeout=10)
                return self._call(report, client)

        with ThreadPoolExecutor(max_workers=len(reports)) as pool:
            futures = [pool.submit(post, report) for report in reports]
            return [future.result(timeout=30) for future in futures]

    def _old_seal(self, report, card):
        self.conn.execute(
            "INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
            "VALUES (%s,%s,'redirect.deflection_sealed',%s)",
            (self.tenant, card, json.dumps({
                "surface": "member_web", "report_ref": report,
                "_actor": {"type": "system_job", "ref": "member_web_surface"}})))

    def test_real_sms_report_refuses_without_changing_state(self):
        report, _ = self._sms()
        self.assertEqual(self._snapshot(report)["card"]["overlay"], "engaged")
        self._refuse(report)
        self._refuse(report)

    def test_real_web_after_sms_keeps_render_and_repeat_contract(self):
        sms, _ = self._sms()
        report, _ = self._web()
        self.assertEqual(self._snapshot(report)["report"]["source_channel"], "member_web")
        first = self._web_success(report)
        self.assertEqual(self._web_success(report, already=True), first)
        self.assertEqual(self._snapshot(sms)["card"]["overlay"], "engaged")

    def test_concurrent_real_sms_callbacks_refuse_without_writes(self):
        report, _ = self._sms()
        before = self._snapshot(report)
        responses = self._parallel([report, report])
        after = self._snapshot(report)
        print("CONCURRENT_SMS", json.dumps({"statuses": [r.status_code for r in responses],
              "before": before, "after": after}), flush=True)
        self.assertEqual([r.status_code for r in responses], [409, 409])
        self.assertEqual([r.json() for r in responses], [REFUSAL, REFUSAL])
        self.assertEqual(after, before)

    def test_concurrent_real_web_callbacks_preserve_both_fact_counts(self):
        report, _ = self._web()
        before = self._snapshot(report)
        responses = self._parallel([report, report])
        self.assertEqual([r.status_code for r in responses], [200, 200])
        self.assertEqual(sorted(r.json()["already_sealed"] for r in responses), [False, True])
        after = self._web_success(report, already=True)
        self.assertEqual(after["report"], before["report"])
        self.assertEqual(len(after["events"]) - len(before["events"]), 2)

    def test_every_other_enumerated_source_refuses_as_a_direct_fixture(self):
        for channel in NONWEB:
            with self.subTest(channel=channel):
                report, _ = self._fixture(channel)
                self._refuse(report)

    def test_mixed_card_checks_requested_report_before_and_after_web_seal(self):
        sms, card = self._fixture("member_sms")
        web, _ = self._fixture("member_web", card=card)
        self._refuse(sms)
        before = self._web_success(web)
        self._refuse(sms)
        self.assertEqual(self._web_success(web, already=True), before)

    def test_old_web_seal_engaged_refuses_sms_sibling_and_web_recovers(self):
        web, card = self._fixture("member_web")
        sms, _ = self._fixture("member_sms", card=card)
        self._old_seal(web, card)
        self._refuse(sms)
        before = self._snapshot(web)
        after = self._web_success(web, already=True)
        self.assertEqual([e for e in after["events"] if e[1] == FACTS[0]],
                         [e for e in before["events"] if e[1] == FACTS[0]])

    def test_legacy_false_sms_seals_remain_untouched(self):
        for overlay in ("engaged", "contact_attempted"):
            with self.subTest(overlay=overlay):
                report, card = self._fixture("member_sms", overlay=overlay)
                self._old_seal(report, card)  # Synthetic legacy false fact, not new truth.
                self._refuse(report)

    def test_foreign_unknown_and_malformed_ids_preserve_refusal_classes(self):
        foreign = self._tenant()
        report, _ = self._fixture("member_sms", tenant=foreign)
        before = self._snapshot(report, foreign)
        missing = self._call(str(uuid4()))
        other = self._call(report)
        self.assertEqual((missing.status_code, other.status_code), (404, 404))
        self.assertEqual(missing.json(), other.json())
        self.assertEqual(self._snapshot(report, foreign), before)
        self.assertEqual(self._call("not-a-report").status_code, 422)

    def test_nonemergency_web_keeps_existing_conflict_and_no_mutation(self):
        report, _ = self._web(emergency=False)
        before = self._snapshot(report)
        response = self._call(report)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"detail":
            "no live deflection on this card — sealing it would be a false event"})
        self.assertEqual(self._snapshot(report), before)

    def test_nonweb_successful_reentry_readback_remains_channel_neutral(self):
        report, card = self._fixture("member_sms", overlay="none")
        self.assertEqual(self.client.get(f"/api/reports/{report}").status_code, 404)
        # Eligible projection fixture. The unchanged journey separately drives its producer.
        self.conn.execute("UPDATE spine.cards SET base='triaged' WHERE tenant_id=%s "
                          "AND card_id=%s", (self.tenant, card))
        self.conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                          "VALUES (%s,%s,'card.reterminalized',%s)",
                          (self.tenant, card, json.dumps({"verdict_error": True})))
        before = self._snapshot(report)
        response = self.client.get(f"/api/reports/{report}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"state": "reentered_triage",
                                          "words": self.api.REENTERED_TRIAGE})
        self.assertEqual(self._snapshot(report), before)
        self.assertEqual(self.client.get(f"/api/reports/{uuid4()}").status_code, 404)

    def test_existing_app_role_can_refuse_sms_and_render_web_fixture(self):
        sms, _ = self._fixture("member_sms")
        web, _ = self._fixture("member_web")
        roles = []

        def app_connection():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SET ROLE spine_app")
                roles.append(conn.execute("SELECT current_user").fetchone()[0])
                return conn
            except BaseException:
                conn.close()
                raise

        # Only connection-role selection changes; handler/query/staging remain real.
        with patch.object(self.api, "_conn", app_connection):
            self._refuse(sms)
            self._web_success(web)
        self.assertEqual(roles, ["spine_app", "spine_app"])


    def test_J2_the_render_token_digest_is_WRITTEN_ONCE_even_for_the_app_role(self):
        """Door 4954's A1: write-once held in code alone, and spine_app holds
        table-level UPDATE. As the application role, the report route
        inserts a report and writes its digest once (NULL to a value), and
        the render route confirms it twice without touching the row; then a
        direct change of the digest, and a clear of it, are each refused
        with the trigger's named error, and the digest is unchanged."""
        roles = []

        def app_connection():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SET ROLE spine_app")
                roles.append(conn.execute("SELECT current_user").fetchone()[0])
                return conn
            except BaseException:
                conn.close()
                raise

        with patch.object(self.api, "_conn", app_connection):
            report, _ = self._web()
            first = self._web_success(report)
            self.assertEqual(self._web_success(report, already=True), first)
        self.assertEqual(set(roles), {"spine_app"})
        digest = self._snapshot(report)["report"]["render_token_digest"]
        self.assertIsNotNone(digest)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SET ROLE spine_app")
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            for label, value in (("changed", hashlib.sha256(b"another fictional token").digest()),
                                 ("cleared", None)):
                with self.subTest(label):
                    with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                        conn.execute(
                            "UPDATE spine.reports SET render_token_digest = %s "
                            "WHERE tenant_id = %s AND report_id = %s",
                            (value, self.tenant, report))
                    self.assertEqual(caught.exception.diag.constraint_name,
                                     "reports_render_token_digest_written_once")
        self.assertEqual(self._snapshot(report)["report"]["render_token_digest"], digest)


if __name__ == "__main__":
    unittest.main()
