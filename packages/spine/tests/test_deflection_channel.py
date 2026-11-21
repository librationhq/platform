"""PR79: stored report compatibility at the incumbent web-render callback.

The owner fixture drives real SMS/web producers; other channel and old-seal
states are explicit direct fixtures. Callback responses and committed staging
are observed, never human perception, handset delivery, folded or external proof.
The app-role case qualifies only rendering existing owner-created fixture rows.
"""
import importlib
import json
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import install_app_login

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
        cls.app_dsn = install_app_login(cls)
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.tenant = self._tenant()
        env = patch.dict(os.environ, SPINE_DATABASE_URL=self.app_dsn,
                         SPINE_TENANT_ID=self.tenant)
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(self.api.app)
        self._web_render_tokens = {}
        self._synthetic_render_tokens = {}
        self.addCleanup(self.client.close)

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
        report = str(self.conn.execute(
            "INSERT INTO spine.reports (tenant_id,card_id,source_channel,"
            "verification_tier,content_text,provenance,intake_priority) "
            "VALUES (%s,%s,%s,'unverified','Fictional channel fixture',"
            "'{}','tripwire_lexicon') RETURNING report_id",
            (tenant, card, channel)).fetchone()[0])
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        from packages.spine.api import receipt_door
        # Synthetic capability for a direct database fixture only. A foreign
        # report uses this tenant's token to exercise the DB tenant guard.
        self._synthetic_render_tokens[report] = receipt_door.token(
            self.tenant, report, domain=self.api._RENDER_DOMAIN)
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
        from packages.spine.api import receipt_door
        # SMS has no web intake receipt; mint only for channel refusal.
        self._synthetic_render_tokens[rows[0][0]] = receipt_door.token(
            self.tenant, rows[0][0], domain=self.api._RENDER_DOMAIN)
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
        self._web_render_tokens[body["report_id"]] = body["render_token"]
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
        from packages.spine.api import receipt_door
        # Unknown ids need a well-formed synthetic capability to reach 404.
        render_token = (self._web_render_tokens.get(report)
                        or self._synthetic_render_tokens.get(report)
                        or receipt_door.token(
                            self.tenant, report, domain=self.api._RENDER_DOMAIN))
        return (client or self.client).post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": render_token})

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
        self.assertEqual(self.client.post(
            "/api/reports/not-a-report/deflection-rendered").status_code, 422)

    def test_nonemergency_web_keeps_existing_conflict_and_no_mutation(self):
        report, _ = self._web(emergency=False)
        before = self._snapshot(report)
        response = self._call(report)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"detail":
            "no live deflection on this card — sealing it would be a false event"})
        self.assertEqual(self._snapshot(report), before)

    def test_nonweb_successful_reentry_readback_remains_channel_neutral(self):
        # MB-1 (ruling 144; maker 4766): her status opens at her receipt's
        # door, whatever channel the report came by, and each read is the
        # whole page with the stored state unchanged around it.
        from packages.spine import ride_back
        from packages.spine.tests.test_journey_1_member_reports import (
            _page_headers, _page_html, _page_texts)
        self.assertIn(ride_back.SAFETY, self.client.get("/r/x").text,
                      "there is no receipt's door to read a status at")
        from packages.spine.api import receipt_door as door

        def page(*said):
            return [ride_back.SAFETY, door.TITLE, *said, ride_back.DRAFT_MARK]

        def drafted(words):
            return f"{words} {door.NOT_SEATED}"

        def read(report):
            before = self._snapshot(report)
            response = self.client.get(f"/r/{door.token(self.tenant, report)}")
            self.assertEqual(self._snapshot(report), before)
            # MB-1 round 2 (door 5088's B2): the page is byte for byte the
            # page its words make, with its own headers and no other; with
            # the caller's words compare that is the whole page, as main's
            # whole-answer JSON equality was, so a channel-keyed addition is
            # refused again.
            self.assertEqual(response.text,
                             _page_html(_page_texts(response.text)),
                             "her status page carries bytes beyond its words")
            self.assertEqual(sorted(response.headers.multi_items()),
                             _page_headers(self.api, response.text),
                             "her status page carries a header beyond its own")
            return response.status_code, _page_texts(response.text)

        report, card = self._fixture("member_sms", overlay="none")
        private = drafted(door.ANYONE_WITH_THE_LINK)
        self.assertEqual(read(report), (200, page(
            drafted(door.DRAFTS["received"]),
            drafted(door.NO_NEED_TO_REPORT_AGAIN), private)))
        # Eligible projection fixture. The unchanged journey separately drives its producer.
        self.conn.execute("UPDATE spine.cards SET base='triaged' WHERE tenant_id=%s "
                          "AND card_id=%s", (self.tenant, card))
        self.conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                          "VALUES (%s,%s,'card.reterminalized',%s)",
                          (self.tenant, card, json.dumps({"verdict_error": True})))
        self.assertEqual(read(report),
                         (200, page(door.REENTERED_TRIAGE, private)))
        nowhere = self.client.get(f"/r/{door.token(self.tenant, uuid4())}")
        self.assertEqual((nowhere.status_code, _page_texts(nowhere.text)),
                         (404, page(door.REFUSED)))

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


if __name__ == "__main__":
    unittest.main()
