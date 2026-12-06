"""Live-PostgreSQL end-to-end witnesses for Floor-2 P0 #1980 (W6-3 reporter
shield across `paging.py`, `page_delivery.py`, `POST /api/console/pages/{id}/acknowledge`,
`GET /api/console/dispatch`, `GET /api/console/pages/manual-required`, and
`POST /api/console/pages/{id}/manual-fallback`).

Drives the real database schema, real RLS (`spine_app`), bypassing-role
tenant belts, real sweeps, real delivery organ, real fold, and real FastAPI
routes through signed-in operator sessions.

Fictional data only: dialable fictional SMS numbers in the 555-01xx range and
fictional seat handles.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.console_api import (  # noqa: E402
    PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT,
    PAGE_NOT_ADDRESSED_TO_THIS_SEAT,
    _FLAT_MISS_PAGE,
)
from packages.spine.escalation import APPEAL_KIND, sweep_stale  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731

DESK = "w63-desk-lead"
PRIMARY = "w63-oncall-primary"
BACKUP = "w63-oncall-backup"
OTHER = "w63-unrelated-seat"
THIRD = "w63-third-seat"
SHIELD = "w63-shield-seat"

EP_PRIMARY = "+12025550131"
EP_BACKUP = "+12025550132"


class _FakeWire:
    wire = "w63livefake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class LivePgPagingW63(unittest.TestCase):
    """End-to-end W6-3 witnesses on live PostgreSQL as `spine_app`."""

    ROUTE_DSN = APP_DSN

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)

    def _campus(self) -> tuple[str, psycopg.Connection, TestClient]:
        t = str(uuid.uuid4())
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional W6-3 College', true)",
            (t, "w63-" + t[:8]))
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (t,))
        for handle in (DESK, PRIMARY, BACKUP, OTHER, THIRD, SHIELD):
            self.owner.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))",
                (t, handle, f"Seat {handle}", PW))
        self.owner.execute(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
            "zone, granted_by) VALUES (%s, %s, 'shield_officer', NULL, %s)",
            (t, SHIELD, DESK))
        machine = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(machine.close)
        machine.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        client = TestClient(app)
        self.addCleanup(client.close)
        return t, machine, client

    def _at(self, tenant: str):
        return mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self.ROUTE_DSN,
            "SPINE_TENANT_ID": tenant,
            "SPINE_SESSION_SECRET": "fictional-w63-secret",
        })

    def _sign_in(self, client: TestClient, handle: str):
        client.cookies.clear()
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _set_roster(self, tenant: str, client: TestClient, *,
                    primary: tuple[str, str], backup: tuple[str, str] | None):
        body = {"primary_ref": primary[0], "primary_endpoint": primary[1]}
        if backup is not None:
            body["backup_ref"] = backup[0]
            body["backup_endpoint"] = backup[1]
        with self._at(tenant):
            self._sign_in(client, DESK)
            r = client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["revision"]

    def _aged_card(self, tenant: str, *, implicated_refs=None,
                   elevated: bool = True) -> str:
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (tenant,))
        card = str(self.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
            "VALUES (%s, 'received', %s) RETURNING card_id",
            (tenant, implicated_refs)).fetchone()[0])
        self.owner.execute(
            "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
            "WHERE tenant_id = %s AND card_id = %s",
            (tenant, card))
        if elevated:
            self.owner.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, shield_level, content_text, provenance, "
                "intake_priority) VALUES (%s, %s, 'member_web', 'unverified', "
                "'elevated', 'fictional elevated report', '{}'::jsonb, 'normal')",
                (tenant, card))
        return card

    def _assert_folds_clean(self, tenant: str):
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (tenant,))
        fold_staging(self.owner, tenant_id=tenant)
        quarantined = self.owner.execute(
            "SELECT reason FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND reconciled_at IS NULL",
            (tenant,)).fetchall()
        self.assertEqual(quarantined, [], f"unexpected quarantine: {quarantined}")

    def test_paging_skips_implicated_primary_delivers_backup_and_enforces_flat_404(self):
        t, machine, client = self._campus()
        self._set_roster(t, client,
                         primary=(PRIMARY, EP_PRIMARY),
                         backup=(BACKUP, EP_BACKUP))
        # Case-skewed + padded implicated handle for primary
        card = self._aged_card(t, implicated_refs=[f"  {PRIMARY.upper()}  "])

        sweep_stale(machine, tenant_id=t)
        p_out = paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
        self.assertEqual(p_out["pages_sent"], 1, p_out)

        [(page_id, contact_ref)] = self.owner.execute(
            "SELECT page_id::text, contact_ref FROM spine.pages "
            "WHERE tenant_id = %s AND card_id = %s",
            (t, card)).fetchall()
        self.assertEqual(contact_ref, BACKUP,
                         "implicated primary must NEVER be named in contact_ref")

        wire = _FakeWire()
        d_out = page_delivery.beat(machine, tenant_id=t, wire=wire)
        self.assertEqual(d_out["escalated"], 1, d_out)
        self.assertEqual(d_out["sent"], 1, d_out)
        self.assertEqual(d_out["accepted"], 1, d_out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_BACKUP])

        # Implicated primary sees nothing on /dispatch and gets flat 404 on ack
        with self._at(t):
            self._sign_in(client, PRIMARY)
            disp = client.get("/api/console/dispatch")
            self.assertEqual(disp.status_code, 200, disp.text)
            self.assertNotIn(page_id, [p["page_id"] for p in disp.json()["pages"]])

            r_pending = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
            r_missing = client.post(
                f"/api/console/pages/{uuid.uuid4()}/acknowledge", json={})
        self.assertEqual((r_pending.status_code, r_pending.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))
        self.assertEqual((r_missing.status_code, r_missing.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))

        # Non-implicated backup acknowledges cleanly -> 200, repeat -> 409
        with self._at(t):
            self._sign_in(client, BACKUP)
            r_ok = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
            r_rep = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual((r_ok.status_code, r_ok.json()),
                         (200, {"page_id": page_id, "acknowledged_by": BACKUP}))
        self.assertEqual((r_rep.status_code, r_rep.json()),
                         (409, {"detail": PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT}))

        # Even AFTER ack, implicated primary STILL gets flat 404 (no 409 oracle!)
        with self._at(t):
            self._sign_in(client, PRIMARY)
            r_acked = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual((r_acked.status_code, r_acked.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))

        self._assert_folds_clean(t)

    def test_all_seats_implicated_surfaces_manual_required_and_preexisting_page_reaches_manual(self):
        t, machine, client = self._campus()
        self._set_roster(t, client,
                         primary=(PRIMARY, EP_PRIMARY),
                         backup=(BACKUP, EP_BACKUP))

        # 1. All seats implicated BEFORE sweep_pages -> NEVER drops the
        #    obligation and NEVER names an implicated seat; lands directly in
        #    `manual_required` with `MANUAL_REQUIRED_CONTACT`, zero SMS dialed,
        #    hidden from implicated seats, visible to non-implicated operators.
        card_exhausted = self._aged_card(
            t, implicated_refs=[PRIMARY, f" {BACKUP.upper()} "])
        sweep_stale(machine, tenant_id=t)
        p_out = paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
        self.assertEqual(p_out["pages_sent"], 1, p_out)
        self.assertEqual(p_out.get("manual_required_pages"), 1, p_out)
        [(ex_page_id, ex_contact)] = self.owner.execute(
            "SELECT page_id::text, contact_ref FROM spine.pages "
            "WHERE tenant_id = %s AND card_id = %s",
            (t, card_exhausted)).fetchall()
        self.assertEqual(ex_contact, paging.MANUAL_REQUIRED_CONTACT)
        self.assertNotIn(ex_contact, (PRIMARY, BACKUP))
        [(ex_phase, ex_rev, ex_cascade)] = self.owner.execute(
            "SELECT phase, roster_revision, sealed_cascade "
            "FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (t, ex_page_id)).fetchall()
        self.assertEqual((ex_phase, ex_rev, ex_cascade),
                         ("manual_required", None, "none_configured"))

        wire_ex = _FakeWire()
        d_ex = page_delivery.beat(machine, tenant_id=t, wire=wire_ex)
        self.assertEqual(d_ex["sent"], 0, d_ex)
        self.assertEqual(wire_ex.sent, [])

        # Hidden from implicated seats, surfaced on /manual-required & /dispatch to desk
        with self._at(t):
            self._sign_in(client, PRIMARY)
            self.assertNotIn(
                ex_page_id,
                [p["page_id"] for p in client.get("/api/console/pages/manual-required").json()["pages"]])
            self.assertNotIn(
                ex_page_id,
                [p["page_id"] for p in client.get("/api/console/dispatch").json()["pages"]])
            r_ex_ack = client.post(
                f"/api/console/pages/{ex_page_id}/acknowledge", json={})
            self.assertEqual((r_ex_ack.status_code, r_ex_ack.json()),
                             (404, {"detail": _FLAT_MISS_PAGE}))

            self._sign_in(client, DESK)
            self.assertIn(
                ex_page_id,
                [p["page_id"] for p in client.get("/api/console/pages/manual-required").json()["pages"]])
            self.assertIn(
                ex_page_id,
                [p["page_id"] for p in client.get("/api/console/dispatch").json()["pages"]])
            r_ex_fb = client.post(
                f"/api/console/pages/{ex_page_id}/manual-fallback",
                json={"outcome": "reached", "reached_ref": OTHER})
            self.assertEqual(r_ex_fb.status_code, 200, r_ex_fb.text)

        # 2. Pre-existing page queued BEFORE implicated_refs recorded
        card_pre = self._aged_card(t, implicated_refs=None)
        sweep_stale(machine, tenant_id=t)
        p_out2 = paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
        self.assertEqual(p_out2["pages_sent"], 1, p_out2)
        [(page_id,)] = self.owner.execute(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND card_id = %s",
            (t, card_pre)).fetchall()

        # Now implicate BOTH primary and backup before delivery runs
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([PRIMARY, BACKUP], t, card_pre))

        wire = _FakeWire()
        d_out = page_delivery.beat(machine, tenant_id=t, wire=wire)
        self.assertEqual(d_out["manual"], 1, d_out)
        self.assertEqual(d_out["sent"], 0, d_out)
        self.assertEqual(wire.sent, [])
        [(phase, rev)] = self.owner.execute(
            "SELECT phase, roster_revision FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (t, page_id)).fetchall()
        self.assertEqual((phase, rev), ("manual_required", None))

        # Implicated primary cannot see /manual-required or post /manual-fallback or /acknowledge
        with self._at(t):
            self._sign_in(client, PRIMARY)
            r_man = client.get("/api/console/pages/manual-required")
            self.assertEqual(r_man.status_code, 200, r_man.text)
            self.assertNotIn(page_id, [p["page_id"] for p in r_man.json()["pages"]])

            r_fb = client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "attempted"})
            r_ack = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual((r_fb.status_code, r_fb.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))
        self.assertEqual((r_ack.status_code, r_ack.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))

        # Non-implicated desk seat sees /manual-required and records manual fallback
        with self._at(t):
            self._sign_in(client, DESK)
            r_man2 = client.get("/api/console/pages/manual-required")
            self.assertIn(page_id, [p["page_id"] for p in r_man2.json()["pages"]])
            r_fb2 = client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "reached", "reached_ref": OTHER})
        self.assertEqual(r_fb2.status_code, 200, r_fb2.text)

        self._assert_folds_clean(t)

    def test_negative_control_non_implicated_card_behaves_unchanged(self):
        t, machine, client = self._campus()
        self._set_roster(t, client,
                         primary=(PRIMARY, EP_PRIMARY),
                         backup=(BACKUP, EP_BACKUP))
        card = self._aged_card(t, implicated_refs=[OTHER], elevated=True)
        sweep_stale(machine, tenant_id=t)
        p_out = paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
        self.assertEqual(p_out["pages_sent"], 1, p_out)
        self.assertNotIn("manual_required_pages", p_out)

        wire = _FakeWire()
        d_out = page_delivery.beat(machine, tenant_id=t, wire=wire)
        self.assertEqual(d_out["sent"], 1, d_out)
        self.assertEqual(d_out["accepted"], 1, d_out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_PRIMARY])

        [(page_id,)] = self.owner.execute(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND card_id = %s",
            (t, card)).fetchall()

        with self._at(t):
            self._sign_in(client, DESK)
            r403 = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
            self._sign_in(client, PRIMARY)
            r200 = client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual((r403.status_code, r403.json()),
                         (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))
        self.assertEqual((r200.status_code, r200.json()),
                         (200, {"page_id": page_id, "acknowledged_by": PRIMARY}))

        self._assert_folds_clean(t)

    def _seed_appeal_page(self, tenant: str, *, contact_ref: str,
                          implicated_refs=None, contested_seats=(),
                          manual_required: bool = False) -> tuple[str, str, str]:
        """Create a card, optional contesting human acts strictly before the
        appeal, an anchored appeal (`concerns ? 'report_id'`), and an
        `appeal_unanswered` page row."""
        card = self._aged_card(tenant, implicated_refs=implicated_refs,
                               elevated=False)
        for seat in contested_seats:
            self.owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'notice.approved', %s, now() - interval '10 minutes')",
                (tenant, card, json.dumps({
                    "notice_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": seat},
                })))
        aid = str(self.owner.execute(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, routed_to) VALUES (%s, %s, 'member', %s, "
            "'opened', NULL) RETURNING appeal_id",
            (tenant, card, json.dumps({
                "report_id": str(uuid.uuid4()),
                "words": "Fictional W6-3 appeal contest",
            }))).fetchone()[0])
        pid = str(self.owner.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "card_id, contact_ref, channel, ack_deadline) VALUES (%s, %s, %s, "
            "%s, %s, 'seam', now() + interval '30 minutes') RETURNING page_id",
            (tenant, APPEAL_KIND, aid, card, contact_ref)).fetchone()[0])
        if manual_required:
            self.owner.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, phase, escalated_at, manual_required_at) "
                "VALUES (%s, %s, 'none_configured', 'manual_required', "
                "now(), now())",
                (tenant, pid))
        return card, aid, pid

    def test_p1_1_manual_fallback_reached_enables_ack_for_desk_and_reached_ref(self):
        t, machine, client = self._campus()
        self._set_roster(t, client,
                         primary=(PRIMARY, EP_PRIMARY),
                         backup=(BACKUP, EP_BACKUP))

        def _make_all_imp_page() -> str:
            c = self._aged_card(t, implicated_refs=[PRIMARY, BACKUP])
            sweep_stale(machine, tenant_id=t)
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            return str(self.owner.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (t, c)).fetchone()[0])

        # Page 1: before fallback -> 403 for DESK/OTHER, 404 for PRIMARY;
        # after outcome='reached' -> 403 THIRD, 404 PRIMARY, 200 OTHER.
        p1 = _make_all_imp_page()
        with self._at(t):
            for seat, code in ((DESK, 403), (OTHER, 403), (PRIMARY, 404)):
                self._sign_in(client, seat)
                r = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
                self.assertEqual(r.status_code, code, (seat, r.text))

            self._sign_in(client, DESK)
            r_fb = client.post(
                f"/api/console/pages/{p1}/manual-fallback",
                json={"outcome": "reached", "reached_ref": OTHER})
            self.assertEqual(r_fb.status_code, 200, r_fb.text)

            self._sign_in(client, THIRD)
            r_third = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
            self.assertEqual((r_third.status_code, r_third.json()),
                             (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))

            self._sign_in(client, PRIMARY)
            r_imp = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
            self.assertEqual((r_imp.status_code, r_imp.json()),
                             (404, {"detail": _FLAT_MISS_PAGE}))

            self._sign_in(client, OTHER)
            r_other = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
            self.assertEqual((r_other.status_code, r_other.json()),
                             (200, {"page_id": p1, "acknowledged_by": OTHER}))

        # Page 2: actor_ref DESK acknowledges -> 200 OK
        p2 = _make_all_imp_page()
        with self._at(t):
            self._sign_in(client, DESK)
            self.assertEqual(
                client.post(
                    f"/api/console/pages/{p2}/manual-fallback",
                    json={"outcome": "reached", "reached_ref": OTHER},
                ).status_code, 200)
            r_desk = client.post(f"/api/console/pages/{p2}/acknowledge", json={})
            self.assertEqual((r_desk.status_code, r_desk.json()),
                             (200, {"page_id": p2, "acknowledged_by": DESK}))

        # Pages 3 & 4: non-reached outcomes ('attempted', 'unreachable') -> 403
        for outcome in ("attempted", "unreachable"):
            px = _make_all_imp_page()
            with self._at(t):
                self._sign_in(client, DESK)
                self.assertEqual(
                    client.post(
                        f"/api/console/pages/{px}/manual-fallback",
                        json={"outcome": outcome},
                    ).status_code, 200)
                r_non = client.post(f"/api/console/pages/{px}/acknowledge", json={})
                self.assertEqual((r_non.status_code, r_non.json()),
                                 (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}),
                                 outcome)

        # Page 5: appeal page where reached_ref is contested -> 403; shield -> 403; DESK -> 200
        _c_ap, _aid_ap, p_ap = self._seed_appeal_page(
            t, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            implicated_refs=[PRIMARY, BACKUP],
            contested_seats=(OTHER,), manual_required=True)
        with self._at(t):
            self._sign_in(client, DESK)
            self.assertEqual(
                client.post(
                    f"/api/console/pages/{p_ap}/manual-fallback",
                    json={"outcome": "reached", "reached_ref": OTHER},
                ).status_code, 200)
            self._sign_in(client, OTHER)
            r_con = client.post(f"/api/console/pages/{p_ap}/acknowledge", json={})
            self.assertEqual((r_con.status_code, r_con.json()),
                             (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))
            self._sign_in(client, SHIELD)
            r_sh = client.post(f"/api/console/pages/{p_ap}/acknowledge", json={})
            self.assertEqual((r_sh.status_code, r_sh.json()),
                             (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))
            self._sign_in(client, DESK)
            r_ap_ok = client.post(f"/api/console/pages/{p_ap}/acknowledge", json={})
            self.assertEqual((r_ap_ok.status_code, r_ap_ok.json()),
                             (200, {"page_id": p_ap, "acknowledged_by": DESK}))

        self._assert_folds_clean(t)

    def test_p1_2_appeal_w63_delivery_paths_2a_2b_2c(self):
        # 2a: eligible non-implicated primary + implicated backup + contact_ref == backup
        with self.subTest(case="2a_eligible_primary_implicated_backup"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            _c, _aid, pid = self._seed_appeal_page(
                t, contact_ref=BACKUP, implicated_refs=[BACKUP])
            wire = _FakeWire()
            out = page_delivery.beat(machine, tenant_id=t, wire=wire)
            self.assertEqual((out["sent"], out["accepted"], out["manual"]),
                             (1, 1, 0), out)
            self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_PRIMARY])
            self.assertEqual(
                self.owner.execute(
                    "SELECT phase FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (t, pid)).fetchall(),
                [])
            self._assert_folds_clean(t)

        # 2b: contested primary (not implicated) + implicated backup (not contested)
        with self.subTest(case="2b_contested_primary_implicated_backup"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            _c, _aid, pid = self._seed_appeal_page(
                t, contact_ref=BACKUP,
                implicated_refs=[BACKUP], contested_seats=(PRIMARY,))
            wire = _FakeWire()
            out = page_delivery.beat(machine, tenant_id=t, wire=wire)
            self.assertEqual((out["sent"], out["manual"]), (0, 1), out)
            self.assertEqual(wire.sent, [])
            self.assertEqual(
                self.owner.execute(
                    "SELECT phase, roster_revision FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (t, pid)).fetchall(),
                [("manual_required", None)])
            # Direct UPSERT path (no existing page_deliveries row)
            _c2, _aid2, pid2 = self._seed_appeal_page(
                t, contact_ref=BACKUP,
                implicated_refs=[BACKUP], contested_seats=(PRIMARY,))
            with machine.transaction(), machine.cursor() as cur:
                page_delivery._card_implicated_for_page(
                    cur, t, pid2, lock_share=True)
                page_delivery._lock_page(cur, t, pid2)
                moved = page_delivery._advance_implicated_locked(
                    cur, t, pid2, "backup", (BACKUP,))
                self.assertEqual(moved, "manual")
                moved_again = page_delivery._advance_implicated_locked(
                    cur, t, pid2, "backup", (BACKUP,))
                self.assertIsNone(moved_again)
            self.assertEqual(
                self.owner.execute(
                    "SELECT phase, roster_revision FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (t, pid2)).fetchall(),
                [("manual_required", None)])
            self._assert_folds_clean(t)

        # 2c: implicated primary + contested / shield / inactive backup
        for kind, backup_seat in (("contested", BACKUP),
                                  ("shield", SHIELD),
                                  ("inactive", BACKUP)):
            with self.subTest(case=f"2c_implicated_primary_{kind}_backup"):
                t, machine, client = self._campus()
                self._set_roster(t, client,
                                 primary=(PRIMARY, EP_PRIMARY),
                                 backup=(backup_seat, EP_BACKUP))
                if kind == "inactive":
                    self.owner.execute(
                        "UPDATE spine.operators SET active = false "
                        "WHERE tenant_id = %s AND handle = %s",
                        (t, backup_seat))
                _c, _aid, pid = self._seed_appeal_page(
                    t, contact_ref=DESK,
                    implicated_refs=[PRIMARY],
                    contested_seats=(backup_seat,) if kind == "contested" else ())
                wire = _FakeWire()
                out = page_delivery.beat(machine, tenant_id=t, wire=wire)
                self.assertEqual((out["escalated"], out["manual"], out["sent"]),
                                 (0, 1, 0), (kind, out))
                self.assertEqual(wire.sent, [])
                self.assertEqual(
                    self.owner.execute(
                        "SELECT phase, roster_revision FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, pid)).fetchall(),
                    [("manual_required", None)])
                self._assert_folds_clean(t)

    def test_p1_3_stale_cascade_honesty_and_no_duplicate_backup_escalation(self):
        # 3a-i: all-implicated page already in manual_required -> cascade='none_configured'
        with self.subTest(case="3a_already_manual_required"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            c_all = self._aged_card(t, implicated_refs=[PRIMARY, BACKUP])
            sweep_stale(machine, tenant_id=t)
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(p_all,)] = self.owner.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (t, c_all)).fetchall()
            self.owner.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s", (t, p_all))
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(cascade_all,)] = self.owner.execute(
                "SELECT payload->>'cascade' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s", (t, p_all)).fetchall()
            self.assertEqual(cascade_all, "none_configured")
            self._assert_folds_clean(t)

        # 3a-ii: page already in phase='backup' -> stale sweep seals cascade='none_configured'
        with self.subTest(case="3a_already_backup_phase"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            c_bk = self._aged_card(t, implicated_refs=None)
            sweep_stale(machine, tenant_id=t)
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(p_bk,)] = self.owner.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (t, c_bk)).fetchall()
            self.owner.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s",
                ([PRIMARY], t, c_bk))
            page_delivery.beat(machine, tenant_id=t, wire=_FakeWire())
            self.owner.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s", (t, p_bk))
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(cascade_bk,)] = self.owner.execute(
                "SELECT payload->>'cascade' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s", (t, p_bk)).fetchall()
            self.assertEqual(cascade_bk, "none_configured")
            self._assert_folds_clean(t)

        # 3b: primary-implicated non-appeal page (contact_ref = BACKUP, no deliveries yet)
        # -> stale sweep seals cascade='none_configured'
        with self.subTest(case="3b_contact_ref_already_backup"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            c_skip = self._aged_card(t, implicated_refs=[PRIMARY])
            sweep_stale(machine, tenant_id=t)
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(p_skip, cref_skip)] = self.owner.execute(
                "SELECT page_id::text, contact_ref FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (t, c_skip)).fetchall()
            self.assertEqual(cref_skip, BACKUP)
            self.owner.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s", (t, p_skip))
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(cascade_skip,)] = self.owner.execute(
                "SELECT payload->>'cascade' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s", (t, p_skip)).fetchall()
            self.assertEqual(cascade_skip, "none_configured")
            self._assert_folds_clean(t)

        # 3c: non-appeal page whose contact_ref == BACKUP with a pre-existing
        # stale seal carrying cascade='backup' -> escalate_due moves straight
        # to manual_required (never duplicate backup phase!)
        with self.subTest(case="3c_escalate_one_no_duplicate_backup"):
            t, machine, client = self._campus()
            self._set_roster(t, client,
                             primary=(PRIMARY, EP_PRIMARY),
                             backup=(BACKUP, EP_BACKUP))
            c_dup = self._aged_card(t, implicated_refs=[PRIMARY], elevated=False)
            subj_id = str(uuid.uuid4())
            p_dup = str(self.owner.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "card_id, contact_ref, channel, ack_deadline, stale_sealed_at) "
                "VALUES (%s, 'escalation_task', %s, %s, %s, 'seam', "
                "now() - interval '5 minutes', now() - interval '1 minute') "
                "RETURNING page_id",
                (t, subj_id, c_dup, BACKUP)).fetchone()[0])
            self.owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                "payload) VALUES (%s, %s, 'page.stale_escalated', %s)",
                (t, c_dup, json.dumps({
                    "page_id": p_dup, "subject_kind": "escalation_task",
                    "subject_id": subj_id,
                    "ack_deadline": "2026-12-06T03:00:00+00:00",
                    "cascade": "backup",
                    "_actor": {"type": "system_job", "ref": "paging.sweep"},
                })))
            esc_out = page_delivery.escalate_due(machine, tenant_id=t)
            self.assertEqual((esc_out["escalated"], esc_out["manual"]),
                             (0, 1), esc_out)
            self.assertEqual(
                self.owner.execute(
                    "SELECT phase, roster_revision FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (t, p_dup)).fetchall(),
                [("manual_required", None)])
            self._assert_folds_clean(t)

    def test_p1_4_manual_required_and_fallback_unicode_whitespace_parity(self):
        t, machine, client = self._campus()
        self._set_roster(t, client,
                         primary=(PRIMARY, EP_PRIMARY),
                         backup=(BACKUP, EP_BACKUP))
        wrappers = ("\u3000", "\u2003", "\u202f", "\u2028", "\u0085")
        pids: list[tuple[str, str]] = []
        for ws in wrappers:
            c = self._aged_card(
                t, implicated_refs=[f"{ws}{PRIMARY.upper()}{ws}", BACKUP])
            sweep_stale(machine, tenant_id=t)
            paging.sweep_pages(machine, tenant_id=t, window_at=AFTER_HOURS)
            [(pid,)] = self.owner.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (t, c)).fetchall()
            pids.append((repr(ws), pid))

        with self._at(t):
            self._sign_in(client, PRIMARY)
            r_man = client.get("/api/console/pages/manual-required")
            self.assertEqual(r_man.status_code, 200, r_man.text)
            self.assertEqual(r_man.json()["pages"], [], r_man.json())
            for label, pid in pids:
                r_fb = client.post(
                    f"/api/console/pages/{pid}/manual-fallback",
                    json={"outcome": "attempted"})
                self.assertEqual((r_fb.status_code, r_fb.json()),
                                 (404, {"detail": _FLAT_MISS_PAGE}), label)

            self._sign_in(client, DESK)
            r_desk = client.get("/api/console/pages/manual-required")
            self.assertEqual(r_desk.status_code, 200, r_desk.text)
            pages = r_desk.json()["pages"]
            self.assertEqual(sorted(p["page_id"] for p in pages),
                             sorted(pid for _lbl, pid in pids))
            for item in pages:
                self.assertEqual(
                    set(item),
                    {"page_id", "subject_kind", "escalated_at",
                     "manual_required_at", "cascade"})

        self._assert_folds_clean(t)


class LivePgPagingW63AsOwner(LivePgPagingW63):
    """Same suite with console routes connecting as bypassing owner role."""

    ROUTE_DSN = db_util.DSN

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)


if __name__ == "__main__":
    unittest.main()
