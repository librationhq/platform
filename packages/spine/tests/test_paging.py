"""THE PAGE LANE's witnesses — after hours, a breach is to reach one on-call
human (the "Prep + on-call page" ruling, 2026-08-28; channel: THE SEAM).
Nothing reaches anyone yet: `paging.py` has no sender, so a page is a row, a
seal and an ack clock (the capability ledger's I-10 and J-2.unavailable).

**THE HOLE THESE WITNESS:** floor 4's engine opens escalation tasks and
the fold quarantines broken seals — but at 2 AM nothing carried either
to a human. The ruling's own words: after hours the machine does ALL the
work and holds NONE of the authority; urgent breaches page the on-call
human. These witness that lane as built: the trigger, the row, the
seal, the ack clock, the window-blind stale arm, and the fold accepting
all three ratified words.

AN ISOLATED CAMPUS (the house law): this file sweeps, pages, folds and
beats.
"""
import json
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.escalation import (  # noqa: E402
    resolve_stale_task, sweep_stale)
from packages.spine.paging import acknowledge_page, sweep_pages  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.worker import beat  # noqa: E402

# …f7 — minted HERE, claimed nowhere else (the tenant-squatting door).
TENANT = "00000000-0000-4000-8000-0000000000f7"
ONCALL = "night-warden-imani"

AFTER_HOURS = lambda now: "after_hours"        # noqa: E731 — the seam's
BUSINESS_HOURS = lambda now: "business_hours"  # noqa: E731 — two answers


class PageLane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'page-lane','Page Lane College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, "
                "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                (TENANT, ONCALL))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixtures ──────────────────────────────────────────────────────
    def _card(self, base="received", age_minutes=300):
        """A pre-track card old enough for the waiting-card clock (240)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s,%s) "
                "RETURNING card_id", (TENANT, base))
            card = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - "
                "make_interval(mins => %s) WHERE tenant_id = %s AND "
                "card_id = %s", (age_minutes, TENANT, card))
        return card

    def _breach(self):
        """One fresh breach: a stuck card, swept into an open task."""
        card = self._card()
        sweep_stale(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id FROM spine.escalation_tasks WHERE "
                "tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
                (TENANT, card))
            return card, str(cur.fetchone()[0])

    def _pages(self, subject_id):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id, contact_ref, channel, acked_by, "
                "stale_sealed_at FROM spine.pages WHERE tenant_id = %s "
                "AND subject_id = %s", (TENANT, subject_id))
            return cur.fetchall()

    def _staged(self, literal):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE "
                "tenant_id = %s AND literal = %s AND folded = false",
                (TENANT, literal))
            return [r[0] for r in cur.fetchall()]

    # ── the lane, fired for the first time ────────────────────────────
    def test_a_after_hours_a_breach_pages_the_oncall(self):
        """The 2:14 AM gas leak, carried the last inch: the floor's task
        opens, and THIS lane is what tells a human it did."""
        card, task = self._breach()
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=AFTER_HOURS)
        self.assertGreaterEqual(out["pages_sent"], 1, out)
        rows = self._pages(task)
        self.assertEqual(len(rows), 1, rows)
        _, contact, channel, acked_by, stale = rows[0]
        self.assertEqual(contact, ONCALL)
        self.assertEqual(channel, "seam")  # the ruled channel, honest
        self.assertIsNone(acked_by)
        self.assertIsNone(stale)
        sent = [p for p in self._staged("page.sent")
                if p["subject_id"] == task]
        self.assertEqual(len(sent), 1, sent)
        self.assertEqual(sent[0]["_actor"]["type"], "system_job")
        self.assertIn("ack_deadline", sent[0])

    def test_b_one_page_per_subject_never_a_second(self):
        """Re-sweeping an already-paged breach sends nothing: telling the
        on-call again every beat buries the page that mattered."""
        card, task = self._breach()
        first = sweep_pages(self.conn, tenant_id=TENANT,
                            window_at=AFTER_HOURS)
        self.assertGreaterEqual(first["pages_sent"], 1)
        again = sweep_pages(self.conn, tenant_id=TENANT,
                            window_at=AFTER_HOURS)
        self.assertEqual(again["pages_sent"], 0, again)
        self.assertEqual(len(self._pages(task)), 1)

    def test_c_business_hours_send_nothing_and_say_why(self):
        """During the window the campus watches itself — the sending arms
        rest, and the return SAYS the window is why."""
        card, task = self._breach()
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=BUSINESS_HOURS)
        self.assertEqual(out.get("reason"), "window_open", out)
        self.assertEqual(self._pages(task), [])

    def test_d_unconfigured_oncall_reports_itself(self):
        """A campus with no on-call row gets an honest gap in every beat
        log — never a raise, never a silent zero."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.oncall_contacts WHERE "
                        "tenant_id = %s", (TENANT,))
        try:
            out = sweep_pages(self.conn, tenant_id=TENANT,
                              window_at=AFTER_HOURS)
            self.assertEqual(out.get("unconfigured"), "oncall_contact", out)
        finally:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.oncall_contacts (tenant_id, "
                    "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                    (TENANT, ONCALL))

    def test_e_acknowledgment_is_a_named_humans_act(self):
        """The on-call answers BY NAME; an unnamed or doubled answer is
        refused loudly."""
        card, task = self._breach()
        sweep_pages(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        page_id = str(self._pages(task)[0][0])
        with self.assertRaises(ValueError):
            acknowledge_page(self.conn, tenant_id=TENANT,
                             page_id=page_id, actor_ref="\u200b")
        acknowledge_page(self.conn, tenant_id=TENANT, page_id=page_id,
                         actor_ref=ONCALL)
        self.assertEqual(self._pages(task)[0][3], ONCALL)
        acked = [p for p in self._staged("page.acknowledged")
                 if p["page_id"] == page_id]
        self.assertEqual(len(acked), 1)
        self.assertEqual(acked[0]["_actor"], {"type": "human",
                                              "ref": ONCALL})
        with self.assertRaises(ValueError):
            acknowledge_page(self.conn, tenant_id=TENANT,
                             page_id=page_id, actor_ref=ONCALL)

    def test_f_the_stale_arm_is_window_blind_and_seals_once(self):
        """A page unanswered past its clock seals `page.stale_escalated`
        even in daylight — and exactly once. The payload says no cascade
        exists, because none does (§8.4: never a pretended NOC)."""
        card, task = self._breach()
        sweep_pages(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        page_id = str(self._pages(task)[0][0])
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '1 minute' WHERE tenant_id = %s AND "
                "page_id = %s", (TENANT, page_id))
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=BUSINESS_HOURS)
        self.assertEqual(out["stale_pages"], 1, out)
        stale = [p for p in self._staged("page.stale_escalated")
                 if p["page_id"] == page_id]
        self.assertEqual(len(stale), 1)
        self.assertEqual(stale[0]["cascade"], "none_configured")
        again = sweep_pages(self.conn, tenant_id=TENANT,
                            window_at=BUSINESS_HOURS)
        self.assertEqual(again["stale_pages"], 0, again)

    def test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam(self):
        """The F5 owed pager: a quarantined seal pages the on-call and
        sets 0002's reserved `paged_at` — once."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s, %s, 'witness: a seal "
                "the fold refused') RETURNING quarantine_id",
                (TENANT, json.dumps({"literal": "claim.ratified"})))
            qid = str(cur.fetchone()[0])
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=AFTER_HOURS)
        self.assertGreaterEqual(out["quarantine_pages"], 1, out)
        self.assertEqual(len(self._pages(qid)), 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT paged_at FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s AND quarantine_id = %s",
                        (TENANT, qid))
            self.assertIsNotNone(cur.fetchone()[0])
        again = sweep_pages(self.conn, tenant_id=TENANT,
                            window_at=AFTER_HOURS)
        self.assertEqual(again["quarantine_pages"], 0, again)

    def test_h_the_fold_accepts_all_three_ratified_words(self):
        """End to end into the chain: the three words fold — the human
        act with its named actor, the system acts as system acts. A
        quarantine here would mean the vocabulary was minted but not
        seated."""
        card, task = self._breach()
        sweep_pages(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        page_id = str(self._pages(task)[0][0])
        acknowledge_page(self.conn, tenant_id=TENANT, page_id=page_id,
                         actor_ref=ONCALL)
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, count(*) FROM spine.events WHERE "
                "tenant_id = %s AND literal LIKE 'page.%%' "
                "GROUP BY literal", (TENANT,))
            folded = dict(cur.fetchall())
        self.assertGreaterEqual(folded.get("page.sent", 0), 1, folded)
        self.assertGreaterEqual(folded.get("page.acknowledged", 0), 1,
                                folded)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine WHERE "
                "tenant_id = %s AND staging_row->>'literal' LIKE "
                "'page.%%'", (TENANT,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a page word was quarantined at the fold")

    def test_i_a_rebreached_subject_pages_anew(self):
        """Resolve the task, let the same card breach again: a NEW task
        id, a NEW page — the answered page never mutes the next breach."""
        card, task = self._breach()
        sweep_pages(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                           actor_ref=ONCALL,
                           reason="answered; witnessing the re-breach")
        sweep_stale(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id FROM spine.escalation_tasks WHERE "
                "tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
                (TENANT, card))
            new_task = str(cur.fetchone()[0])
        self.assertNotEqual(new_task, task)
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=AFTER_HOURS)
        self.assertGreaterEqual(out["pages_sent"], 1, out)
        self.assertEqual(len(self._pages(new_task)), 1)

    def _high_need_task(self, high_need=True):
        """An unreached restore-reach task riding a minimal notice."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s,'active') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s,%s,0) ON CONFLICT DO NOTHING",
                (TENANT, card))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, owner_ref) VALUES (%s,%s,0,'ops-lead') "
                "RETURNING notice_id", (TENANT, card))
            notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, "
                "member_ref, notice_id, reason, high_need) VALUES "
                "(%s,'member-under-test',%s,'unreached_timeout',%s) "
                "RETURNING task_id", (TENANT, notice, high_need))
            return card, notice, str(cur.fetchone()[0])

    def test_k_an_unreached_high_need_member_pages_the_oncall(self):
        """His 'Both, staged' ruling (2026-08-28), the on-call leg: the
        gravest class finally pages someone — once, content-minimal
        (task and notice ids travel; `member_ref` NEVER does)."""
        card, notice, task = self._high_need_task()
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=AFTER_HOURS)
        self.assertGreaterEqual(out["high_need_pages"], 1, out)
        rows = self._pages(task)
        self.assertEqual(len(rows), 1, rows)
        sent = [p for p in self._staged("page.sent")
                if p["subject_id"] == task]
        self.assertEqual(len(sent), 1, sent)
        self.assertEqual(sent[0]["class"], "high_need_unreached")
        self.assertEqual(sent[0]["notice_id"], notice)
        self.assertNotIn("member_ref", sent[0])
        self.assertNotIn("member-under-test", json.dumps(sent[0]))
        again = sweep_pages(self.conn, tenant_id=TENANT,
                            window_at=AFTER_HOURS)
        self.assertEqual(again["high_need_pages"], 0, again)

    def test_l_only_the_open_high_need_class_pages(self):
        """A resolved task and a non-high-need task page nothing — and
        DAYLIGHT pages the open high-need class anyway: the arm is
        ANY-HOUR by his 4AM-council ruling ("Lift — page at any hour",
        2026-08-29), his 0091 "immediately" honored literally."""
        _, _, resolved = self._high_need_task()
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.restore_reach_tasks SET resolved_at = now(), "
                "resolved_by = 'ops-lead', resolved_reason = 'reached by "
                "phone (witness fixture)' "
                "WHERE tenant_id = %s AND task_id = %s", (TENANT, resolved))
        _, _, ordinary = self._high_need_task(high_need=False)
        _, _, daylight = self._high_need_task()
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=BUSINESS_HOURS)
        self.assertEqual(out.get("reason"), "window_open", out)
        self.assertEqual(self._pages(resolved), [])
        self.assertEqual(self._pages(ordinary), [])
        self.assertEqual(len(self._pages(daylight)), 1,
                         "daylight did NOT page the gravest class — the "
                         "any-hour ruling is unwired")
        self.assertEqual(out["high_need_pages"], 1, out)
        out = sweep_pages(self.conn, tenant_id=TENANT,
                          window_at=AFTER_HOURS)
        self.assertEqual(self._pages(resolved), [])
        self.assertEqual(self._pages(ordinary), [])
        self.assertEqual(len(self._pages(daylight)), 1,
                         "the after-hours pass re-paged or dropped it")

    def test_j_the_beat_carries_the_page_organ(self):
        """The worker's beat runs the lane behind the window seam, and an
        unconfigured window skips it whole — a campus that cannot say
        'after hours' cannot lawfully page on it."""
        out = beat(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        self.assertIn("page", out)
        self.assertNotIn("page", out.get("errors", {}), out.get("errors"))
        bare = beat(self.conn, tenant_id=TENANT)
        self.assertEqual(bare["page"], {"unconfigured":
                                        "calendar_window (the page fires "
                                        "after hours)"})

    # ── J5 · the seat sees what the beat sees (witness 4936, P2-c) ────
    def _console_health(self):
        """`GET /api/console/health` over HTTP, signed in as a seat of THIS
        campus (setUpClass already binds `SPINE_TENANT_ID` and the session
        secret to it). The seat is minted 0092's way; the password is a
        fixture, like every sandbox seat's."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        seat, pw = "page-lane-desk", "page-lane-sandbox"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Night Desk',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (TENANT, seat, pw))
        client = TestClient(app)
        r = client.post("/api/console/session/login",
                        json={"handle": seat, "password": pw})
        self.assertEqual(r.status_code, 200, r.text)
        r = client.get("/api/console/health")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def test_m_no_oncall_row_the_seat_reads_what_the_beat_refused_on(self):
        """With no on-call row every sending arm refuses, the any-hour
        high-need arm included, and the operator's health read had no field
        that said so. The beat's `unconfigured` names the gap; the health
        field of that SAME name must read `unconfigured`. A NEIGHBOUR campus
        carries a contact on purpose: a health read that stopped asking
        about THIS campus would find it, say `configured`, and the agreement
        below goes red."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.oncall_contacts WHERE "
                        "tenant_id = %s", (TENANT,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, "
                "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                (db_util.TENANT, "neighbour-warden"))
        try:
            out = beat(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
            self.assertNotIn("page", out["errors"], out["errors"])
            page = out["page"]
            health = self._console_health()
            # THE AGREEMENT, first: the gap the beat names IS the field.
            self.assertEqual(
                health.get(page.get("unconfigured")), "unconfigured",
                f"the beat reported {page!r} and the seat's health read "
                f"{health!r} - they disagree about this campus's on-call")
            self.assertEqual(page["unconfigured"], "oncall_contact", page)
            self.assertEqual(page["pages_sent"], 0, page)
            self.assertEqual(health["oncall_contact"], "unconfigured")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.oncall_contacts WHERE "
                            "tenant_id = %s", (db_util.TENANT,))
                cur.execute(
                    "INSERT INTO spine.oncall_contacts (tenant_id, "
                    "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                    (TENANT, ONCALL))

    def test_n_with_the_campus_contact_the_seat_reads_configured_and_pages(
            self):
        """The other half: the campus contact seated (the
        `test_governed_handoff` way: insert, then read it back), the seat
        reads `configured`, the beat names no gap, and an after-hours beat
        pages this breach exactly once."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, "
                "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                (TENANT, ONCALL))
            cur.execute("SELECT contact_ref FROM spine.oncall_contacts "
                        "WHERE tenant_id = %s", (TENANT,))
            self.assertEqual(cur.fetchone()[0], ONCALL)
        # Page whatever an earlier test left open, so the count below is
        # this test's one breach and nothing an ordering change brings in.
        sweep_pages(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        card, task = self._breach()
        out = beat(self.conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        self.assertNotIn("page", out["errors"], out["errors"])
        page = out["page"]
        health = self._console_health()
        self.assertNotIn("unconfigured", page, page)
        self.assertEqual(health.get("oncall_contact"), "configured", health)
        self.assertEqual(page["pages_sent"], 1, page)
        self.assertEqual(len(self._pages(task)), 1)


if __name__ == "__main__":
    unittest.main()
