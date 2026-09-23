"""Prospective ASGI/PostgreSQL tests; no allocator, migration application or run.

Root must compose the named candidate modules, provide MEMBER_RECORD_ADMIN_DSN
and MEMBER_RECORD_APP_DSN, and apply the reviewed fixture SQL. Notice rows below
are explicitly synthetic read fixtures, not a qualification of SIS or send.
"""
import json
import os
import unittest
from contextlib import contextmanager
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import app as api, member_record, member_session
from packages.spine.notify.compose import artifact_hash
from packages.spine.store.fold import fold_staging


PASSWORD = "fictional-record-password"


class MemberRecord(unittest.TestCase):
    def setUp(self):
        self.tenant, self.member, self.other = [str(uuid4()) for _ in range(3)]
        self.env = patch.dict(os.environ, {
            "SPINE_TENANT_ID": self.tenant,
            "SPINE_DATABASE_URL": os.environ["MEMBER_RECORD_APP_DSN"],
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        with self.admin() as conn:
            self.add_tenant(conn, self.tenant)
            self.add_member(conn, self.tenant, self.member)
            self.add_member(conn, self.tenant, self.other)
        if not any(getattr(r, "path", None) == "/api/member/record" for r in api.app.routes):
            api.app.include_router(member_record.router)
        self.client = TestClient(api.app, base_url="https://member.example.edu")
        self.addCleanup(self.client.close)
        seam = patch.object(api, "_conn", self.connection)
        seam.start()
        self.addCleanup(seam.stop)
        safety = patch.object(api, "_safety_line_elevated", return_value=False)
        safety.start()
        self.addCleanup(safety.stop)

    @contextmanager
    def admin(self):
        with psycopg.connect(os.environ["MEMBER_RECORD_ADMIN_DSN"], autocommit=True) as conn:
            yield conn

    @contextmanager
    def connection(self):
        with psycopg.connect(os.environ["MEMBER_RECORD_APP_DSN"], autocommit=True) as conn:
            self.assertEqual(conn.execute("SELECT rolsuper,rolbypassrls FROM pg_roles "
                                          "WHERE rolname=current_user").fetchone(), (False, False))
            yield conn

    def add_tenant(self, conn, tenant):
        conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                     "VALUES(%s,%s,'Fictional record campus',true)", (tenant, "record-" + tenant))

    def add_member(self, conn, tenant, member):
        conn.execute("INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,"
                     "handle,display_name,password_hash) VALUES(%s,%s,'synthetic-local',%s,%s,"
                     "'Fictional member',crypt(%s,gen_salt('bf')))",
                     (tenant, member, member, member, PASSWORD))

    def login(self, member=None):
        response = self.client.post("/api/member/session/login", json={
            "handle": member or self.member, "password": PASSWORD})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def submit(self, identity=None, contact=None):
        body = {"request_id": str(uuid4()), "content_text": "The fictional access ramp needs repair."}
        if contact is not None:
            body["reporter_ref"] = contact
        headers = ({"X-Libration-Report-Scope": identity["tenant_id"] + "/" + identity["session_id"]}
                   if identity else {})
        response = self.client.post("/api/reports", json=body, headers=headers)
        self.assertEqual(response.status_code, 200, response.text)
        receipt = response.json()["receipt_id"]
        with self.admin() as conn:
            row = conn.execute("SELECT report_id,original_card_id,comparison_available FROM "
                               "spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s",
                               (os.environ["SPINE_TENANT_ID"], receipt)).fetchone()
        self.assertIsNotNone(row[0], "This fixture needs actual admitted reports, not only receipts.")
        self.assertTrue(row[2], "The accepted source was unexpectedly retired.")
        return {"receipt": receipt, "report": str(row[0]), "card": str(row[1])}

    def read(self, kind="reports", cursor=None):
        params = {"kind": kind}
        if cursor is not None:
            params["cursor"] = cursor
        return self.client.get("/api/member/record", params=params)

    def audit(self):
        with self.admin() as conn:
            return conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
                                "AND literal='access.member_view' ORDER BY created_at,staging_id",
                                (self.tenant,)).fetchall()

    def assert_page(self, response, kind="reports"):
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.headers.get("cache-control"), "no-store")
        body = response.json()
        self.assertEqual(set(body), {"version", "scope", "pagination_cutoff", "read_started_at", "coverage", "kind", "items", "next_cursor"})
        self.assertEqual(body["version"], "member-record/v1")
        self.assertEqual(body["coverage"], "retained_authorized_records")
        self.assertEqual(body["kind"], kind)
        return body

    def stage_disposition(self, card, reason="Another person's private detail.", code="not_campus"):
        with self.admin() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                         "VALUES(%s,%s,'report.dispositioned',%s)",
                         (self.tenant, card, json.dumps({"disposition": code, "disposition_reason": reason,
                                                       "_actor": {"type": "human", "ref": "fictional-reviewer"}})))
            fold_staging(conn, tenant_id=self.tenant)

    def notice_fixture(self, members, *, body="Use the other fictional entrance.", corrupt_hash=False):
        """Synthetic approved read fixture; does not impersonate a send run."""
        with self.admin() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            card = conn.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') "
                                "RETURNING card_id", (self.tenant,)).fetchone()[0]
            conn.execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,0)",
                         (self.tenant, card))
            notice = conn.execute("INSERT INTO spine.notices(tenant_id,card_id,audience_idx,owner_ref) "
                                  "VALUES(%s,%s,0,'fictional-owner') RETURNING notice_id",
                                  (self.tenant, card)).fetchone()[0]
            traces = []
            for member in members:
                ref = conn.execute("INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,"
                                   "valid_from,source,as_of,mirrored_at) VALUES(%s,%s,%s,'residence',"
                                   "now()-interval '1 day','fictional.canonical',now(),now()) RETURNING membership_id",
                                   (self.tenant, member, "space-" + str(notice))).fetchone()[0]
                traces.append({"reason_refs": [str(ref)]})
            release = conn.execute("SELECT release_id FROM spine.releases WHERE kind='graph' "
                                   "ORDER BY release_id LIMIT 1").fetchone()[0]
            snap = conn.execute("INSERT INTO spine.impact_snapshots(tenant_id,card_id,criteria_version,"
                                "graph_release_ref,memberships_digest,threshold_versions,recipient_count,inclusion_traces) "
                                "VALUES(%s,%s,'fictional-member-record/v1',%s,%s,'{}',%s,%s) RETURNING snapshot_id",
                                (self.tenant, card, release, bytes(32), len(members), json.dumps(traces))).fetchone()[0]
            own = conn.execute("SELECT template_release,template_id,template_slots,instruction FROM spine.notices "
                               "WHERE tenant_id=%s AND notice_id=%s", (self.tenant, notice)).fetchone()
            artifact = {"snapshot_id": str(snap), "recipient_count": len(members),
                        "criteria_version": "fictional-member-record/v1", "criteria_trace": [],
                        "sample": [], "sample_suppressed": True, "k_threshold": 3,
                        "template_release": own[0], "template_id": own[1], "template_slots": own[2],
                        "instruction": own[3], "rendered_body": body, "link_rule": "fictional-read-fixture"}
            digest = bytes(32) if corrupt_hash else artifact_hash(artifact)
            approval = conn.execute("INSERT INTO spine.approvals(tenant_id,card_id,approver_ref,reason,"
                                    "rendering_hash,artifact) VALUES(%s,%s,'fictional-approver','fixture only',%s,%s) "
                                    "RETURNING approval_id", (self.tenant, card, digest, json.dumps(artifact))).fetchone()[0]
            conn.execute("UPDATE spine.notices SET approval_id=%s,state='dispatching',expiry=now()+interval '1 day' "
                         "WHERE tenant_id=%s AND notice_id=%s", (approval, self.tenant, notice))
            for member in members:
                conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state,endpoint) "
                             "VALUES(%s,%s,%s,'sms','endpoint_suppressed','+15550100001')",
                             (self.tenant, notice, member))
        return str(notice)

    def test_empty_view_commits_exact_member_audit(self):
        identity = self.login()
        body = self.assert_page(self.read())
        self.assertEqual(body["items"], [])
        self.assertEqual(body["scope"], {k: identity[k] for k in ("tenant_id", "member_id", "session_id")})
        logs = self.audit()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0][0]["_actor"], {"type": "human", "ref": self.member})
        self.assertEqual(logs[0][0]["object_refs"], [])

    def test_actual_acceptance_cross_person_and_foreign_tenant(self):
        mine = self.submit(self.login())
        other = self.submit(self.login(self.other))
        foreign_tenant, foreign_member = str(uuid4()), str(uuid4())
        with self.admin() as conn:
            self.add_tenant(conn, foreign_tenant)
            self.add_member(conn, foreign_tenant, foreign_member)
        with patch.dict(os.environ, {"SPINE_TENANT_ID": foreign_tenant}):
            foreign = self.submit(self.login(foreign_member))
        self.login()
        body = self.assert_page(self.read())
        self.assertEqual([i["report_id"] for i in body["items"]], [mine["report"]])
        self.assertNotIn(other["report"], json.dumps(body))
        self.assertNotIn(foreign["report"], json.dumps(body))
        self.assertEqual(self.audit()[-1][0]["object_refs"], ["report:" + mine["report"]])

    def test_old_logout_does_not_remove_owned_report(self):
        first = self.login()
        mine = self.submit(first)
        self.assertEqual(self.client.post("/api/member/session/logout").status_code, 200)
        second = self.login()
        self.assertNotEqual(first["session_id"], second["session_id"])
        body = self.assert_page(self.read())
        self.assertEqual(body["items"][0]["report_id"], mine["report"])

    def test_unverified_uuid_text_and_mutated_source_are_excluded(self):
        unverified = self.submit(contact=self.member)
        mine = self.submit(self.login())
        with self.admin() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            conn.execute("UPDATE spine.reports SET provenance=provenance || '{\"fixture_change\":true}' "
                         "WHERE tenant_id=%s AND report_id=%s", (self.tenant, mine["report"]))
            self.assertFalse(conn.execute("SELECT comparison_available FROM spine.intake_receipts "
                                          "WHERE tenant_id=%s AND receipt_id=%s", (self.tenant, mine["receipt"])).fetchone()[0])
        self.assertEqual(self.assert_page(self.read())["items"], [])
        self.assertNotEqual(unverified["report"], mine["report"])

    def test_merged_origin_does_not_borrow_destination_disposition(self):
        mine = self.submit(self.login())
        other = self.submit(self.login(self.other))
        self.stage_disposition(other["card"])
        with self.admin() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            conn.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                         (other["card"], self.tenant, mine["report"]))
        self.login()
        row = self.assert_page(self.read())["items"][0]
        self.assertEqual(row["report_id"], mine["report"])
        self.assertEqual(row["disposition"]["state"], "not_recorded")
        self.stage_disposition(mine["card"])
        row = self.assert_page(self.read())["items"][0]
        self.assertEqual(row["disposition"]["code"], "not_campus")
        self.assertEqual(row["disposition"]["reason"], {"availability": "withheld", "text": None})
        self.assertNotIn("private detail", json.dumps(row))

    def test_unknown_disposition_is_unavailable_not_invented(self):
        mine = self.submit(self.login())
        self.stage_disposition(mine["card"], code="fixture_unknown")
        disposition = self.assert_page(self.read())["items"][0]["disposition"]
        self.assertEqual(disposition["state"], "unavailable")
        self.assertIsNone(disposition["code"])

    def test_bounded_pages_and_cursor_scope(self):
        identity = self.login()
        submissions = [self.submit(identity) for _ in range(21)]
        submitted = {item["report"] for item in submissions}
        first = self.assert_page(self.read())
        self.assertEqual(len(first["items"]), 20)
        cursor = first["next_cursor"]
        self.assertIsInstance(cursor, str)
        self.stage_disposition(submissions[0]["card"])
        second = self.assert_page(self.read(cursor=cursor))
        self.assertEqual(len(second["items"]), 1)
        self.assertEqual(second["items"][0]["disposition"]["code"], "not_campus")
        self.assertIsNone(second["next_cursor"])
        self.assertEqual({i["report_id"] for i in first["items"] + second["items"]}, submitted)
        self.assertEqual(self.read("notices", cursor).status_code, 409)
        self.login(self.other)
        self.assertEqual(self.read(cursor=cursor).status_code, 409)
        self.login()
        for bad in ("!", "a" * 2000, cursor):
            self.assertIn(self.read(cursor=bad).status_code, (409, 422))

    def test_missing_invalid_session_and_authority_query_are_refused(self):
        self.assertEqual(self.read().status_code, 401)
        self.client.cookies.set(member_session.SESSION_COOKIE, "invalid")
        self.assertEqual(self.read().status_code, 401)
        self.client.cookies.clear()
        self.login()
        for params in ({"kind": "reports", "member_id": self.other},
                       [("kind", "reports"), ("kind", "notices")],
                       {"kind": "reports", "tenant_id": str(uuid4())}):
            result = self.client.get("/api/member/record", params=params)
            self.assertEqual(result.status_code, 422)
            self.assertEqual(result.headers.get("cache-control"), "no-store")
        self.assertEqual(self.audit(), [])

    def test_notice_real_source_is_not_claimed_qualified(self):
        self.login()
        with self.admin() as conn:
            conn.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s", (self.tenant,))
        response = self.read("notices")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.audit(), [])

    def test_own_notice_words_and_delivery_exclude_other_recipients(self):
        notice = self.notice_fixture([self.member, self.other])
        self.login()
        body = self.assert_page(self.read("notices"), "notices")
        self.assertEqual(len(body["items"]), 1)
        item = body["items"][0]
        self.assertEqual(item["notice_id"], notice)
        self.assertEqual(item["guidance"], {"availability": "available", "text": "Use the other fictional entrance."})
        self.assertEqual(item["deliveries"], [{"channel": "sms", "state": "endpoint_suppressed"}])
        for excluded in (self.other, "+15550100001", "fictional-approver", "reason_refs", "criteria_trace"):
            self.assertNotIn(excluded, json.dumps(body))
        self.assertEqual(self.audit()[-1][0]["object_refs"], ["notice:" + notice])

    def test_later_page_names_cutoff_separately_from_live_notice_state(self):
        oldest = self.notice_fixture([self.member])
        for _ in range(20):
            self.notice_fixture([self.member])
        self.login()
        first = self.assert_page(self.read("notices"), "notices")
        self.assertEqual(len(first["items"]), 20)
        self.assertNotIn(oldest, [i["notice_id"] for i in first["items"]])
        with self.admin() as conn:
            conn.execute("UPDATE spine.notices SET state='expired' WHERE tenant_id=%s AND notice_id=%s",
                         (self.tenant, oldest))
        second = self.assert_page(self.read("notices", first["next_cursor"]), "notices")
        self.assertEqual(second["pagination_cutoff"], first["pagination_cutoff"])
        self.assertGreaterEqual(second["read_started_at"], first["read_started_at"])
        self.assertEqual([(i["notice_id"], i["lifecycle"]) for i in second["items"]], [(oldest, "expired")])

    def test_corrupt_approval_and_unsigned_recipient_do_not_release_guidance(self):
        self.notice_fixture([self.member], body="Must remain unavailable.", corrupt_hash=True)
        other_notice = self.notice_fixture([self.other])
        with self.admin() as conn:
            conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state) "
                         "VALUES(%s,%s,%s,'sms','endpoint_suppressed')", (self.tenant, other_notice, self.member))
        self.login()
        body = self.assert_page(self.read("notices"), "notices")
        self.assertNotIn("Must remain unavailable.", json.dumps(body))
        self.assertTrue(all(i["guidance"] == {"availability": "unavailable", "text": None} for i in body["items"]))

    def test_audit_write_and_commit_failure_release_no_successful_body(self):
        mine = self.submit(self.login())
        original = member_record.tenant_connection
        for phase in ("insert", "commit"):
            @contextmanager
            def failing(tenant):
                with original(tenant) as conn:
                    conn.execute("SELECT set_config('member_record_test.fail_phase',%s,true)", (phase,))
                    yield conn
            before = len(self.audit())
            with patch.object(member_record, "tenant_connection", failing):
                response = self.read()
            self.assertEqual(response.status_code, 503, response.text)
            self.assertEqual(response.headers.get("cache-control"), "no-store")
            self.assertNotIn(mine["report"], response.text)
            self.assertNotIn("items", response.json())
            self.assertEqual(len(self.audit()), before)
