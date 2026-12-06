"""#512 · THE FOUNDER'S DECISION OF 24 NOVEMBER 2026 ("At once, at the send
(Recommended)"), THE INDEPENDENT REVIEWER'S ATTACK, ROUND ONE.

The change tasks a high-need person whose text leg is `no_endpoint` at the
mint, on a notice that overrides quiet hours and is not a confession, on the
send beat beside her live email, under `endpoint_suppressed`, and the page
lane pages that task once. This module drives the shapes the change's own
witnesses did not: a notice resolved before and after the first sweep, every
overriding class and the routine ones, the people who must not be paged, the
second road to a task after the first (her email bouncing, her email's own
lapse, a human who closed it), two sweeps at once, her email reached before
and after the sweep, and a freeze, a cap and a freeze thrown between the mint
and the wire.

Every act is a public entry where one exists: a signed-in seat approves,
resolves notices and closes tasks through the console's routes and sets the
on-call roster; `worker.beat` dispatches on a passed-in send clock, sweeps,
pages and delivers the page over the SMS seam; the ESP's answers arrive at
`POST /webhooks/email/events`; the escalations read is a signed-in seat's.
Shapes no door can make are seated and say so (the last-inch clock is the
database's). The campus and its helpers are borrowed whole from
`test_withdrawn_fallback`, `test_sms_accept_is_dispatched` and
`test_no_phone_paged_at_the_send` (never inherited, so their tests do not run
here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import json
import os
import pathlib
import sys
import threading
import time
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import restore_reach as rr  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.send import record_endpoint_suppression  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_first_channel_she_has as fc  # noqa: E402
from packages.spine.tests import test_no_phone_paged_at_the_send as npt  # noqa: E402
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


class FreezesAfterTheMint(wf.Phones):
    """The SMS fake, whose `wire` is read by `_declared_wires` at the head of
    every send door, on an idle connection (`_drive_queued`'s first line runs
    after the mint's transaction has committed). The first read after
    `notice`'s rows exist throws the campus freeze, through the one lawful
    writer, on the beat's own connection: the freeze lands between the mint
    and the wire, by construction, before any row moves."""

    def __init__(self, notice, conn):
        super().__init__()
        self.notice, self.conn, self.thrown = notice, conn, False

    @property
    def wire(self):
        if not self.thrown:
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.delivery_projections "
                            "WHERE notice_id = %s", (self.notice,))
                minted = cur.fetchone()[0]
            if minted:
                set_freeze(self.conn, actor_ref=wf.SEAT,
                           reason="the wrong building was named",
                           frozen=True, tenant_id=T1)
                self.thrown = True
        return "fake"


class NoPhoneAttackR1(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _np = npt.NoPhonePagedAtTheSend.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    _fc = fc.FirstChannelSheHas.__dict__
    setUp = _np["setUp"]
    _number, _sign_in, _approve = (_wf["_number"], _wf["_sign_in"],
                                   _wf["_approve"])
    _resolve, _db_now, _quiet_over = (_wf["_resolve"], _wf["_db_now"],
                                      _wf["_quiet_over"])
    _tasks, _escalations = _wf["_tasks"], _wf["_escalations"]
    _beat, _seated = _np["_beat"], _np["_seated"]
    _pages_for, _quiet_away, _rows = (_sa["_pages_for"], _fc["_quiet_away"],
                                      _fc["_rows"])

    @classmethod
    def setUpClass(cls):
        """`test_withdrawn_fallback`'s campus, on a database this class
        builds itself: it opens connections of its own (F9), so it starts
        its own database (`test_suite_integrity`)."""
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (#868)',"
                "'2026-11-24','the withdrawn-fallback campus')",
                (wf.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, wf.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"wf"}'))
        cls._phone = iter(range(100, 200))

    # ── fixture ──────────────────────────────────────────────────────
    def _person(self, cur, ref, space, *, phone=True, email=True,
                high_need=False, sms_opted_out=False, email_opted_out=False,
                stopped=False):
        """A resident of `space` (high-need: a declared dependant on it, R6
        flag 6), the roster's contacts and opt-outs for her, and (`stopped`)
        a STOP her own number sent that the roster never saw (Q-37)."""
        if high_need:
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, ref, space, wf.NOW - timedelta(days=5)))
        else:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, space, wf.NOW - timedelta(days=30),
                 wf.NOW - timedelta(hours=1), wf.NOW))
        number = self._number() if phone else None
        contacts = []
        if phone:
            contacts.append(("sms", number, sms_opted_out))
        if email:
            contacts.append(("email", f"{ref}@example.edu", email_opted_out))
        for channel, endpoint, opted_out in contacts:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, endpoint, opted_out,
                 wf.NOW - timedelta(hours=1), wf.NOW))
        if stopped:
            record_endpoint_suppression(cur, tenant_id=T1, channel="sms",
                                        endpoint=number, suppressed=True,
                                        source="sms_stop")
        return number

    def _drafted(self, urgency, people, *, safety_adjacent=False):
        """`test_withdrawn_fallback._drafted`, with the notice's
        safety-adjacent class passed to the machine's own drafting step."""
        tag = wf._letters()
        space = f"space-wf-{tag}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, wf.RELEASE, self.ontology, space, f"Pager Hall {tag}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            phones = {ref: self._person(cur, ref, space, **how)
                      for ref, how in people.items()}
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref=wf.OWNER,
                                   now=wf.NOW, urgency=urgency,
                                   safety_adjacent=safety_adjacent)
        self.assertEqual(drafted["recipient_count"], len(people), drafted)
        return drafted["notice_id"], phones

    def _people(self, urgency, people, *, safety_adjacent=False):
        refs = {k: f"nr-{k.replace('_', '-')}-{wf._letters()}"
                for k in people}
        notice, phone = self._drafted(
            urgency, {refs[k]: how for k, how in people.items()},
            safety_adjacent=safety_adjacent)
        self._approve(notice)
        return notice, refs, phone

    def _dispatch_only(self, send_clock):
        """The beat's dispatch organ alone (`worker._dispatch`): the mint and
        the wire, and no sweep."""
        return worker._dispatch(self.conn, tenant_id=T1, adapter=wf.Phones(),
                                email_adapter=wf.Mail(), claimant="np-r1",
                                send_clock=send_clock)

    def _receipt(self, notice, ref, channel="email"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "recipient_ref = %s AND channel = %s",
                        (T1, notice, ref, channel))
            return cur.fetchone()[0]

    def _esp(self, notice, ref, event):
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": self._receipt(notice, ref), "event": event})
        self.assertEqual(r.status_code, 200, r.text)

    def _task_id(self, notice, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id FROM spine.restore_reach_tasks WHERE "
                        "tenant_id = %s AND notice_id = %s AND member_ref = %s",
                        (T1, notice, ref))
            [(task,)] = cur.fetchall()
            return str(task)

    def _frozen(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT frozen FROM spine.tenant_send_freeze WHERE "
                        "tenant_id = %s", (T1,))
            row = cur.fetchone()
            return bool(row and row[0])

    def _freeze(self, frozen, why):
        set_freeze(self.conn, actor_ref=wf.SEAT, reason=why, frozen=frozen,
                   tenant_id=T1)

    def _lift_after(self):
        self.addCleanup(lambda: self._freeze(False, "cleanup")
                        if self._frozen() else None)

    def _state(self, notice, p):
        """`{kind: (her task reasons, paged)}` for this notice."""
        tasks, pages = self._tasks(notice), self._pages_for(notice)
        return {k: ([r for r, _, _ in tasks.get(ref, [])], ref in pages)
                for k, ref in p.items()}

    # ── item 1 · the resolved notice ─────────────────────────────────
    def test_F1_RESOLVED_inside_the_stagger_she_was_paged_at_the_send(self):
        """For a high-need person with no phone: an elevated notice resolved
        after the send beat leaves her one open task and one page."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}, "bo": {}})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1)
        self._resolve(notice)
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._state(notice, p), {
            "hana": (["endpoint_suppressed"], True), "bo": ([], False)})
        _, listed = self._escalations(notice)
        self.assertEqual(listed[p["hana"]][0::3],
                         ("endpoint_suppressed", "notice_resolved"))

    def test_F2_RESOLVED_BEFORE_the_first_sweep_she_is_still_paged(self):
        """For her: a notice resolved after the send and BEFORE the first
        sweep still tasks her `endpoint_suppressed` and pages once (N12)."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        s0 = self._db_now()
        self._dispatch_only(s0)
        self.assertEqual(self._rows(notice)[(p["hana"], "email")][0],
                         "dispatched")
        self._resolve(notice)
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 1)
        self.assertEqual(self._beat(s0 + timedelta(minutes=2)), 0)
        self.assertEqual(self._state(notice, p),
                         {"hana": (["endpoint_suppressed"], True)})

    # ── item 2 · who is paged at the send, and who must not be ─────────
    def test_F3_EVERY_OVERRIDING_class_pages_her_at_night_ROUTINE_does_not(
            self):
        """For her, at night: elevated, urgent, critical and safety-adjacent
        routine page at the send; a plain routine notice is held, no page."""
        s0 = self._db_now()
        self._quiet_over(s0)
        hana = {"hana": {"phone": False, "high_need": True}}
        notices = {
            "elevated": self._people("elevated", hana),
            "urgent": self._people("urgent", hana),
            "critical": self._people("critical", hana),
            "safety_routine": self._people("routine", hana,
                                           safety_adjacent=True),
            "routine": self._people("routine", hana)}
        self._beat(s0)
        got = {k: self._state(n, p)["hana"]
               for k, (n, p, _) in notices.items()}
        self.assertEqual(got, {
            "elevated": (["endpoint_suppressed"], True),
            "urgent": (["endpoint_suppressed"], True),
            "critical": (["endpoint_suppressed"], True),
            "safety_routine": (["endpoint_suppressed"], True),
            "routine": ([], False)})
        n, p, _ = notices["routine"]
        self.assertEqual(self._rows(n)[(p["hana"], "email")][0], "queued")

    def test_F4_ROUTINE_in_the_DAYTIME_pages_nobody_at_the_send(self):
        """For her: a routine notice in the daytime mails her at the send
        and tasks and pages nobody (not in the founder's answer)."""
        s0 = self._db_now()
        self._quiet_away(s0)
        notice, p, _ = self._people("routine", {
            "hana": {"phone": False, "high_need": True}})
        self._beat(s0)
        self.assertEqual(self._rows(notice)[(p["hana"], "email")][0],
                         "dispatched")
        self.assertEqual(self._state(notice, p), {"hana": ([], False)})

    def test_F5_who_is_paged_at_the_send_and_who_must_not_be(self):
        """For every kind of person on one elevated notice, over two beats:
        only a high-need person with no phone (or no channel) is paged, once."""
        kinds = {
            "hn_no_phone": {"phone": False, "high_need": True},
            "hn_both": {"high_need": True},
            "hn_phone_no_email": {"email": False, "high_need": True},
            "hn_text_out": {"sms_opted_out": True, "high_need": True},
            "hn_stopped": {"stopped": True, "high_need": True},
            "hn_mail_out": {"email_opted_out": True, "high_need": True},
            "hn_neither": {"phone": False, "email_opted_out": True,
                           "high_need": True},
            "no_phone": {"phone": False},
            "neither": {"phone": False, "email_opted_out": True},
        }
        notice, p, _ = self._people("elevated", kinds)
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 2)
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        expected = {k: ([], False) for k in kinds}
        expected.update({"hn_no_phone": (["endpoint_suppressed"], True),
                         "hn_neither": (["endpoint_suppressed"], True),
                         "neither": (["endpoint_suppressed"], False)})
        self.assertEqual(self._state(notice, p), expected)

    # ── item 3 · once, and only once ─────────────────────────────────
    def test_F6_her_EMAIL_BOUNCES_after_the_send_task_one_task_one_page(
            self):
        """For her: her email bouncing after the send-beat task opens a
        second road (`channel_failed`), and still one task and one page."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1)
        self._esp(notice, p["hana"], "Bounce")
        self.assertEqual(self._rows(notice)[(p["hana"], "email")][0],
                         "failed")
        self.assertEqual(
            [u["reason"] for u in rr.derive_unreached(
                self.conn, tenant_id=T1, notice_id=notice)],
            ["channel_failed"], "the second road did not open")
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._state(notice, p),
                         {"hana": (["endpoint_suppressed"], True)})

    def test_F7_a_task_a_HUMAN_CLOSED_is_never_reopened_by_her_later_lapse(
            self):
        """For her: a task a named human closed is never reopened by her
        email's later failure: no second task, no second page."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1)
        self._sign_in()
        r = self.client.post(
            f"/api/console/escalations/{self._task_id(notice, p['hana'])}"
            "/resolve", json={"reason": "her neighbour told her in person"})
        self.assertEqual(r.status_code, 200, r.text)
        self._esp(notice, p["hana"], "Bounce")
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._pages_for(notice), [p["hana"]])
        self.assertEqual(self._tasks(notice), {
            p["hana"]: [("endpoint_suppressed", True, False)]})

    def test_F8_her_email_s_own_LAPSE_after_the_send_task(self):
        """For her: her email's own 60-minute lapse after the send-beat task
        adds no second task and no second page.

        SEATED, and why: the last-inch clock is the database's `now()` and no
        seam moves it, and an accept moment fills once (0089). So her email
        is seated `dispatched` with no accept moment, and after the send-beat
        task its first accept stamp is set 61 minutes back: the lapse."""
        hana = f"nr-hana-{wf._letters()}"
        notice = self._seated([
            (hana, "sms", "endpoint_suppressed", "no_endpoint", None),
            (hana, "email", "dispatched", None, None)], high={hana})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1)
        self.assertEqual(self._tasks(notice),
                         {hana: [("endpoint_suppressed", True, True)]})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET accepted_at = "
                        "now() - interval '61 minutes' WHERE tenant_id = %s "
                        "AND notice_id = %s AND channel = 'email'",
                        (T1, notice))
        self.assertEqual(
            [u["reason"] for u in rr.derive_unreached(
                self.conn, tenant_id=T1, notice_id=notice)],
            ["unreached_timeout"], "her email's lapse was not derived")
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._tasks(notice),
                         {hana: [("endpoint_suppressed", True, True)]})
        self.assertEqual(self._pages_for(notice), [hana])

    def test_F9_TWO_SWEEPS_at_once_open_ONE_task(self):
        """For her, with a second worker: two sweeps at once open one task.
        They are held together on the notice's row lock by construction."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        self._dispatch_only(self._db_now())
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        with holder.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s FOR UPDATE", (T1, notice))
        results, errors = [], []

        def sweep():
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                try:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id',%s,"
                                    "false)", (T1,))
                    results.extend(rr.open_restore_reach_tasks(
                        c, tenant_id=T1, notice_id=notice))
                except Exception as exc:  # noqa: BLE001 — reported below
                    errors.append(exc)

        threads = [threading.Thread(target=sweep) for _ in range(2)]
        for t in threads:
            t.start()
        # a bound on a STATE the database shows, never a guess at speed:
        # both sweeps waiting on the row lock the third connection holds
        deadline = time.monotonic() + 300
        waiting = 0
        while time.monotonic() < deadline and not errors:
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                            "wait_event_type = 'Lock' AND query ILIKE "
                            "'%%FOR NO KEY UPDATE%%'")
                waiting = cur.fetchone()[0]
            if waiting >= 2:
                break
            with self.conn.cursor() as cur:
                cur.execute("SELECT pg_sleep(0.2)")
        holder.commit()
        for t in threads:
            t.join(300)
        self.assertEqual([t.is_alive() for t in threads], [False, False],
                         "a sweep did not finish after the lock was released")
        self.assertEqual(errors, [], "a sweep raised")
        self.assertEqual(waiting, 2, f"{waiting} sweep(s) were seen waiting "
                         "on the notice's row lock, not 2")
        self.assertEqual(sorted(r["opened"] for r in results), [False, True],
                         "the two sweeps did not open exactly one task")
        self.assertEqual(self._tasks(notice), {
            p["hana"]: [("endpoint_suppressed", True, True)]})
        self.assertEqual(self._beat(self._db_now()), 1)
        self.assertEqual(self._beat(self._db_now()), 0)

    # ── item 4 · her follow-up's life ────────────────────────────────
    def test_F10_her_email_DELIVERED_after_the_send_the_task_stays_open(
            self):
        """For her: her email delivered after the task leaves it open for a
        named human (the decision on #512), with no second page."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1)
        self._esp(notice, p["hana"], "Delivery")
        self.assertEqual(self._rows(notice)[(p["hana"], "email")][0],
                         "gateway_accepted")
        self.assertEqual(rr.derive_unreached(self.conn, tenant_id=T1,
                                             notice_id=notice), [])
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._tasks(notice), {
            p["hana"]: [("endpoint_suppressed", True, True)]})
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        [mine] = [e for e in r.json()["escalations"]
                  if e["notice_id"] == notice]
        self.assertEqual(sorted(mine), sorted([
            "task_id", "member_ref", "notice_id", "reason", "high_need",
            "opened_at", "notice_owner_ref", "notice_urgency",
            "notice_harm_correction", "notice_state",
            # issues #1041/#560 (DD-001): the seat that holds the follow-up
            # and its holding's ids and instants; still no contact
            "holding_id", "held_by", "holder_basis", "held_since",
            "ack_due"]))
        self.assertEqual((mine["reason"], mine["high_need"],
                          mine["notice_owner_ref"], mine["notice_state"]),
                         ("endpoint_suppressed", True, wf.OWNER,
                          "notice_active"))

    def test_F11_REACHED_BEFORE_the_first_sweep_she_is_never_paged(self):
        """For her: an email delivered before the first sweep means she is
        reached, and nobody is tasked or paged."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        s0 = self._db_now()
        self._dispatch_only(s0)
        self._esp(notice, p["hana"], "Delivery")
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._state(notice, p), {"hana": ([], False)})

    # ── item 5 · a hold, a freeze, the cap ───────────────────────────
    def test_F12_a_FREEZE_standing_at_the_send_pages_nobody_until_it_lifts(
            self):
        """For her: under a standing freeze nothing is minted and nobody is
        paged; lifted, she is mailed and paged at that send."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        self._freeze(True, "the campus is checking the wording")
        self._lift_after()
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 0)
        self.assertEqual(self._rows(notice), {})
        self.assertEqual(self._state(notice, p), {"hana": ([], False)})
        self._freeze(False, "the wording is right")
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 1)
        self.assertEqual(self._rows(notice)[(p["hana"], "email")][0],
                         "dispatched")

    def test_F13_the_CAP_refusing_the_send_pages_nobody(self):
        """For her: a send the cap refuses mints nothing and pages nobody;
        with the cap restored, she is paged at the send."""
        notice, p, _ = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'blast_radius_cap'")
            old = cur.fetchone()[0]
            cur.execute("UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (json.dumps({"cap": 0}),))

        def restore():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = %s::jsonb "
                            "WHERE policy_key = 'blast_radius_cap'",
                            (json.dumps(old),))
        self.addCleanup(restore)
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 0)
        self.assertEqual(self._rows(notice), {})
        self.assertEqual(self._state(notice, p), {"hana": ([], False)})
        restore()
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 1)

    def test_F14_a_FREEZE_between_the_MINT_and_the_WIRE(self):
        """For her: a freeze between the mint and the wire sends nothing, and
        no page reaches the on-call until the lift; then her email and page go.

        Her task and page row ARE written under the freeze, as they already
        were for Nora (no channel at all): pinned as the product is today."""
        notice, p, _ = self._people("elevated", {
            "abo": {}, "hana": {"phone": False, "high_need": True},
            "nora": {"phone": False, "email": False, "high_need": True}})
        self._lift_after()
        wire = FreezesAfterTheMint(notice, self.conn)
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          email_adapter=wf.Mail(), now=wf.NOW,
                          send_clock=self._db_now(), window_at=sa._DAYTIME)
        self.assertTrue(wire.thrown, "no send door read the SMS seam after "
                        "the rows were minted")
        for organ in ("last_inch", "page"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        rows = self._rows(notice)
        self.assertEqual(
            {k: rows[(p[k], "email")][0] for k in ("abo", "hana")},
            {"abo": "queued", "hana": "queued"}, "a message left under the "
            "freeze")
        self.assertEqual(rows[(p["abo"], "sms")][0], "queued")
        state = self._state(notice, p)
        frozen_beat = wire.sent.count(npt.ONCALL_PHONE)
        # lifted, and one beat, so nothing of this test is left for the next
        self._freeze(False, "the building is right")
        lifted_beat = self._beat(self._db_now() + timedelta(minutes=1))
        rows = self._rows(notice)
        self.assertEqual((state, frozen_beat, lifted_beat,
                          rows[(p["hana"], "email")][0]), ({
            "abo": ([], False), "hana": (["endpoint_suppressed"], True),
            "nora": (["endpoint_suppressed"], True)}, 0, 2, "dispatched"))


if __name__ == "__main__":
    unittest.main()
