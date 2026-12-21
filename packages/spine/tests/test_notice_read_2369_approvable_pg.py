"""Issue #2369 — live PG18 (`spine_app` + `FORCE RLS`) parity witness between
`console/notice_read.py::read_notices`, `GET /api/console/cards/{id}/notices`,
and `POST /api/console/notices/{id}/approve` (`compose.record_approval()`).

Proves all 5 guaranteed-409 notice/card/slot states report `approvable=False`
with exact `unapprovable_reason` on both the Python read (under unprivileged
`spine_app` + FORCE RLS) and the HTTP wire, and that each one is genuinely
refused with HTTP 409 by `POST /api/console/notices/{id}/approve` — while an
approvable draft/pending_approval reports `approvable=True, unapprovable_reason=None`
and succeeds with HTTP 200, and `POST /api/console/notices/{id}/reject` stays
available on unapprovable resting drafts.
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.notify.draft import _assess, assess_and_draft  # noqa: E402
from packages.spine.notify.send import NO_SIGNED_WORDS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002369"
T2 = "00000000-0000-4000-8000-000000002370"
RELEASE = "notice-approvable-2369-graph/v1"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-okonkwo"
PASSWORD = "fictional-2369-password"
APP_LOGIN = "notice_read_2369_app"
APP_PASSWORD = "fictional-2369-app-pw"


class NoticeRead2369ApprovablePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "notice-read-2369-session-secret"

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            for tid, slug in ((T1, "approvable-2369"), (T2, "approvable-2369-cross")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s,%s,%s,true) ON CONFLICT DO NOTHING",
                    (tid, slug, f"{slug} College"),
                )
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','fixture','2026-08-14',"
                "'issue 2369 approvability fixture') ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            for tid in (T1, T2):
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (tid, RELEASE, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"n2369"}'),
                )
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s,%s,%s,"
                    "'space-2369-1','space','Cadwell Commons','asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (tid, RELEASE, cls.ontology),
                )
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s,%s,'Dean Okonkwo',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (T1, APPROVER, PASSWORD),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s,%s,'approver',NULL,'test-fixture') "
                "ON CONFLICT DO NOTHING",
                (T1, APPROVER),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD "
                        f"'{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        r = cls.client.post("/api/console/session/login",
                            json={"handle": APPROVER, "password": PASSWORD})
        if r.status_code != 200:
            raise AssertionError(f"login failed: {r.status_code} {r.text}")

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _app_conn(self, tenant_id: str | None = T1):
        dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tenant_id,))
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                " WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _draft_card(self, *, tenant: str = T1, base: str = "active",
                    protect: str = "impact_estimated",
                    notice_state: str = "draft") -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s,'active','impact_estimated') RETURNING card_id",
                (tenant,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-2369-1','residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, f"m2369-{card_id[:8]}-{i}",
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
        drafted = assess_and_draft(
            self.conn, tenant_id=tenant, card_id=card_id,
            entities=["space-2369-1"], owner_ref="ops-lead", now=NOW,
        )
        notice_id = drafted["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            if notice_state != "draft":
                cur.execute(
                    "UPDATE spine.notices SET state = %s "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (notice_state, tenant, notice_id),
                )
            if base != "active" or protect != "impact_estimated":
                # 0126_stored_terminal_holds: protect_complete and terminals
                # forbid any 'unserved' audience row on the card.
                if (protect == "protect_complete"
                        or base in ("resolved", "resolved_pending_proof",
                                    "closed_not_campus", "closed_unverified",
                                    "merged")):
                    cur.execute(
                        "UPDATE spine.audiences SET status = 'served' "
                        "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                        (tenant, card_id),
                    )
                resolve = ("verified_resolved"
                           if base in ("resolved", "resolved_pending_proof")
                           else ("closed_unverified"
                                 if base == "closed_unverified" else "none"))
                prior_terminal = (
                    "resolved" if base == "reopened_for_correction" else None
                )
                cur.execute(
                    "UPDATE spine.cards SET base = %s, resolve = %s, "
                    "protect = %s, prior_terminal = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (base, resolve, protect, prior_terminal, tenant, card_id),
                )
        return card_id, notice_id

    def _assert_wire_and_rls_unapprovable(
        self, card_id: str, notice_id: str, expected_reason: str,
    ):
        app_conn = self._app_conn(T1)
        read = read_notices(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual(len(read.notices), 1)
        n = read.notices[0]
        self.assertIsNotNone(n.words.body)
        self.assertGreater(n.recipient_count or 0, 0)
        self.assertFalse(n.approvable, f"{expected_reason} reported approvable=True")
        self.assertEqual(n.unapprovable_reason, expected_reason)

        wire = self.client.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(wire.status_code, 200, wire.text)
        wn = wire.json()["notices"][0]
        self.assertIs(wn["approvable"], False)
        self.assertEqual(wn["unapprovable_reason"], expected_reason)

        # Parity with real compose.record_approval() through the public route:
        approved = self.client.post(
            f"/api/console/notices/{notice_id}/approve",
            json={"reason": "attempting approval over unapprovable state"},
        )
        self.assertEqual(approved.status_code, 409,
                         f"{expected_reason}: expected 409, got {approved.status_code} {approved.text}")

    def test_state_1_harm_correction_draft_and_pending_unapprovable_and_409(self):
        for st in ("draft", "pending_approval"):
            with self.subTest(state=st):
                card_id, notice_id = self._draft_card(notice_state=st)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                        "criteria_version, graph_release_ref, memberships_digest, "
                        "threshold_versions, recipient_count, harm_correction) "
                        "VALUES (%s,%s,'criteria/v1',%s,%s,'{}',3,true)",
                        (T1, card_id, RELEASE, b"\x00" * 32),
                    )
                    cur.execute(
                        "UPDATE spine.notices SET harm_correction = true "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice_id),
                    )
                self._assert_wire_and_rls_unapprovable(
                    card_id, notice_id, "harm_correction")

    def test_state_2_all_off_span_bases_unapprovable_and_409(self):
        cases = (
            ("resolved", "protect_complete"),
            ("resolved_pending_proof", "protect_complete"),
            ("closed_not_campus", "impact_estimated"),
            ("closed_unverified", "impact_estimated"),
            ("merged", "impact_estimated"),
        )
        for base, protect in cases:
            with self.subTest(base=base):
                card_id, notice_id = self._draft_card(base=base, protect=protect)
                self._assert_wire_and_rls_unapprovable(
                    card_id, notice_id, "card_off_span")

    def test_state_3_active_protect_complete_unapprovable_and_409(self):
        card_id, notice_id = self._draft_card(
            base="active", protect="protect_complete")
        self._assert_wire_and_rls_unapprovable(
            card_id, notice_id, "protect_complete")

    def test_state_4_reopened_ordinary_draft_unapprovable_and_409(self):
        card_id, notice_id = self._draft_card(
            base="reopened_for_correction", protect="protect_complete")
        self._assert_wire_and_rls_unapprovable(
            card_id, notice_id, "reopened_ordinary_draft")

    def test_state_5_discharged_audience_slot_unapprovable_and_409(self):
        card_id, notice_id = self._draft_card(
            base="active", protect="guiding")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.audiences SET status = 'discharged', "
                "discharge_reason = 'building cleared before send', "
                "discharged_by = %s "
                "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                (APPROVER, T1, card_id),
            )
        self._assert_wire_and_rls_unapprovable(
            card_id, notice_id, "audience_discharged")
        # Reject remains cleanly lawful on an unapprovable resting draft.
        rej = self.client.post(
            f"/api/console/notices/{notice_id}/reject",
            json={"reason": "audience already discharged"},
        )
        self.assertEqual(rej.status_code, 200, rej.text)

    def test_approvable_draft_and_pending_succeed_and_flip_to_not_draft(self):
        for st in ("draft", "pending_approval"):
            with self.subTest(state=st):
                card_id, notice_id = self._draft_card(notice_state=st)
                app_conn = self._app_conn(T1)
                before = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
                self.assertTrue(before.approvable)
                self.assertIsNone(before.unapprovable_reason)

                wire_before = self.client.get(f"/api/console/cards/{card_id}/notices")
                self.assertEqual(wire_before.status_code, 200, wire_before.text)
                self.assertIs(wire_before.json()["notices"][0]["approvable"], True)
                self.assertIsNone(wire_before.json()["notices"][0]["unapprovable_reason"])
                digest = wire_before.json()["notices"][0]["rendering_hash"]
                self.assertIsInstance(digest, str)
                self.assertEqual(len(digest), 64)

                ok = self.client.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json={"reason": "Cadwell Commons outage confirmed",
                          "rendering_hash": digest},
                )
                self.assertEqual(ok.status_code, 200, ok.text)

                after = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
                self.assertFalse(after.approvable)
                self.assertEqual(after.unapprovable_reason, "not_draft")
                self.assertIsNone(after.rendering_hash)

    def test_unwordable_draft_is_unapprovable_and_409(self):
        card_id, notice_id = self._draft_card()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET template_release = 'notice-templates/v0' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
        app_conn = self._app_conn(T1)
        n = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
        self.assertIsNone(n.words.body)
        self.assertFalse(n.approvable)
        self.assertEqual(n.unapprovable_reason, "unwordable")
        approved = self.client.post(
            f"/api/console/notices/{notice_id}/approve",
            json={"reason": "should refuse unwordable draft"},
        )
        self.assertEqual(approved.status_code, 409, approved.text)

    def test_zero_recipient_snapshot_is_unapprovable_and_409(self):
        for st in ("draft", "pending_approval"):
            with self.subTest(state=st):
                space = f"space-2369-zero-{st}"
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                        "ontology_release, node_id, node_type, label, "
                        "epistemic_class, provenance) VALUES (%s,%s,%s,%s,"
                        "'space','Cadwell Annex','asserted_fact',"
                        "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                        (T1, RELEASE, self.ontology, space),
                    )
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base, protect) "
                        "VALUES (%s,'active','impact_estimated') RETURNING card_id",
                        (T1,),
                    )
                    card_id = str(cur.fetchone()[0])
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                        "'sis.housing',%s,%s) RETURNING membership_id",
                        (T1, f"m2369-zero-{card_id[:8]}", space,
                         NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                    )
                    mid = cur.fetchone()[0]
                drafted = assess_and_draft(
                    self.conn, tenant_id=T1, card_id=card_id,
                    entities=[space], owner_ref="ops-lead", now=NOW,
                )
                notice_id = drafted["notice_id"]
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    if st != "draft":
                        cur.execute(
                            "UPDATE spine.notices SET state = %s "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (st, T1, notice_id),
                        )
                    cur.execute(
                        "UPDATE spine.memberships SET superseded_at = %s "
                        "WHERE tenant_id = %s AND membership_id = %s",
                        (NOW, T1, mid),
                    )
                empty = _assess(
                    self.conn, tenant_id=T1, card_id=card_id,
                    entities=[space], now=NOW,
                )
                self.assertEqual(empty["recipient_count"], 0)

                app_conn = self._app_conn(T1)
                n = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
                self.assertEqual(n.recipient_count, 0)
                self.assertIsNotNone(n.words.body)
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "no_recipients")

                wire = self.client.get(f"/api/console/cards/{card_id}/notices")
                self.assertEqual(wire.status_code, 200, wire.text)
                wn = wire.json()["notices"][0]
                self.assertEqual(wn["recipient_count"], 0)
                self.assertIs(wn["approvable"], False)
                self.assertEqual(wn["unapprovable_reason"], "no_recipients")

                approved = self.client.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json={"reason": "should refuse zero-recipient snapshot"},
                )
                self.assertEqual(approved.status_code, 409, approved.text)

                rej = self.client.post(
                    f"/api/console/notices/{notice_id}/reject",
                    json={"reason": "audience emptied to zero"},
                )
                self.assertEqual(rej.status_code, 200, rej.text)

    def test_2460_prior_approval_draft_leg_a_stale_artifact_and_leg_b_missing_body_refuse_409(self):
        """Issue #2460 — live PG18 (`spine_app` + FORCE RLS + HTTP wire) witness:
        Leg (a): a draft/pending_approval carrying a prior approval_id with
        stale artifact['rendered_body'] after instruction update keeps D-086
        piece 3 on `words`, reports `approvable=False, unapprovable_reason='prior_approval'`,
        is refused HTTP 409 by `POST /approve` (inserting zero approvals), and
        still permits `POST /reject`.
        Leg (b): a draft/pending_approval carrying a legacy pre-piece-2
        approval_id lacking `rendered_body` preserves `NO_SIGNED_WORDS` on
        `words` (test_console_notices.py FLOOR) AND refuses approval
        consistently (`approvable=False, unapprovable_reason='prior_approval'`,
        HTTP 409), eliminating the CaseRoom/API deadlock."""
        for st in ("draft", "pending_approval"):
            with self.subTest(state=st, leg="a_stale_artifact_after_instruction"):
                card_id, notice_id = self._draft_card(notice_state=st)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.approvals (tenant_id, card_id, "
                        "approver_ref, reason, rendering_hash, artifact) VALUES "
                        "(%s,%s,%s,%s,%s,%s) RETURNING approval_id",
                        (T1, card_id, APPROVER, "prior seal with stale body",
                         b"\x00" * 32,
                         '{"recipient_count": 3, "rendered_body": "OLD STALE SIGNED TEXT."}'),
                    )
                    prior_id = cur.fetchone()[0]
                    cur.execute(
                        "UPDATE spine.notices SET approval_id = %s "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (prior_id, T1, notice_id),
                    )
                # 0106:181 allows instruction updates on draft/pending_approval:
                new_line = "Use the Hargrove Hall entrance until cleared."
                ins = self.client.post(
                    f"/api/console/notices/{notice_id}/instruction",
                    json={"line": new_line},
                )
                self.assertEqual(ins.status_code, 200, ins.text)

                app_conn = self._app_conn(T1)
                n = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
                self.assertEqual(n.words.source, "signed_artifact")
                self.assertEqual(n.words.body, "OLD STALE SIGNED TEXT.")
                self.assertEqual(n.words.instruction, new_line)
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "prior_approval")

                wire = self.client.get(f"/api/console/cards/{card_id}/notices")
                self.assertEqual(wire.status_code, 200, wire.text)
                wn = wire.json()["notices"][0]
                self.assertIs(wn["approvable"], False)
                self.assertEqual(wn["unapprovable_reason"], "prior_approval")

                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute("SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s", (T1, card_id))
                    before_count = cur.fetchone()[0]

                refused = self.client.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json={"reason": "must refuse re-signing over stale prior approval"},
                )
                self.assertEqual(refused.status_code, 409, refused.text)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute("SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s", (T1, card_id))
                    self.assertEqual(cur.fetchone()[0], before_count)

                rej = self.client.post(
                    f"/api/console/notices/{notice_id}/reject",
                    json={"reason": "disposing draft carrying stale prior approval"},
                )
                self.assertEqual(rej.status_code, 200, rej.text)

            with self.subTest(state=st, leg="b_legacy_missing_rendered_body"):
                card_id, notice_id = self._draft_card(notice_state=st)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.approvals (tenant_id, card_id, "
                        "approver_ref, reason, rendering_hash, artifact) VALUES "
                        "(%s,%s,%s,%s,%s,%s) RETURNING approval_id",
                        (T1, card_id, APPROVER, "pre-piece-2 legacy seal",
                         b"\x00" * 32, '{"recipient_count": 3}'),
                    )
                    legacy_id = cur.fetchone()[0]
                    cur.execute(
                        "UPDATE spine.notices SET approval_id = %s "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (legacy_id, T1, notice_id),
                    )
                app_conn = self._app_conn(T1)
                n = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
                # D-086 piece 3 / test_console_notices.py FLOOR invariant preserved:
                self.assertEqual(n.words.source, "signed_artifact")
                self.assertIsNone(n.words.body)
                self.assertEqual(n.words.refusal, f"notice {notice_id!r}{NO_SIGNED_WORDS}")
                # Parity: unapprovable + HTTP 409 (no CaseRoom/API deadlock).
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "prior_approval")

                wire = self.client.get(f"/api/console/cards/{card_id}/notices")
                self.assertEqual(wire.status_code, 200, wire.text)
                wn = wire.json()["notices"][0]
                self.assertIs(wn["approvable"], False)
                self.assertEqual(wn["unapprovable_reason"], "prior_approval")

                refused = self.client.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json={"reason": "must refuse legacy prior approval draft"},
                )
                self.assertEqual(refused.status_code, 409, refused.text)

    def test_rls_and_tenant_guard_under_spine_app(self):
        foreign_card, _ = self._draft_card(tenant=T2)
        app_t1 = self._app_conn(T1)
        with self.assertRaises(LookupError):
            read_notices(app_t1, tenant_id=T1, card_id=foreign_card)

        unset = self._app_conn(tenant_id=None)
        with self.assertRaises(ValueError) as caught:
            read_notices(unset, tenant_id=T1, card_id=foreign_card)
        self.assertIn("app.tenant_id", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
