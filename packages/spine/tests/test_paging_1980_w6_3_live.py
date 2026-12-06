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
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731

DESK = "w63-desk-lead"
PRIMARY = "w63-oncall-primary"
BACKUP = "w63-oncall-backup"
OTHER = "w63-unrelated-seat"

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
        for handle in (DESK, PRIMARY, BACKUP, OTHER):
            self.owner.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))",
                (t, handle, f"Seat {handle}", PW))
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
