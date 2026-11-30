"""SWEEP OF MAIN 4fd1705d: A NOTICE EXPIRES DURING DISPATCH. Can the operator
tell an attempted send from confirmed reach, and see who owes each follow-up?

One fictional incident, one notice, the same people from the report to the
follow-up, each actor with only the permissions that actor has:

  * a member reports a broken door opener through the public report door;
  * the worker's beat (the application's own login, `spine_app`) understands
    and routes it with a scripted model and drafts a notice for the people who
    use the opener;
  * an approver signs in through the real sign-in door with a fictional seat
    (0092's `dean-rivera`) and approves through the console's own route;
  * the beat dispatches through the tree's stand-in carrier and mail wire
    (`walk_case.Carrier`, `walk_case.Mail`: every phone, the pagers and every
    inbox, read from the receiving side), on a send clock passed in;
  * inside the carrier's call for one text, the carrier reports another text
    delivered, the notice's own clock ends, and the worker dies before the
    carrier's answer comes back; a new worker starts and carries on;
  * the operator's screens (the case room's notices read, the escalations,
    the dispatch lane, the ledger, the export), the on-call's pager and the
    named humans' acts are read and driven through the console's routes.

The audience, at the moment the notice's clock ends (the wire drives the refs
in this order):

  a-nophone    no phone; her email is her first channel and our mail wire took
               it (attempted, no delivery report);
  b-confirmed  the carrier took her text and reported it delivered;
  c-accepted   the carrier took her text; no delivery report;
  d-flight     the carrier took her text in the call during which the clock
               ended and the worker died;
  e-never      her text was still queued: never attempted;
  f-highneed   a declared dependency on the opener (high need); her text was
               still queued: never attempted;
  g-stop       she texted STOP before the notice; her only channel is held.

SEATED BY A DIRECT WRITE, BECAUSE NO PRODUCT DOOR MAKES IT, EACH SAID WHERE IT
IS DONE: the campus's people and their contacts (a mirror of the student
system, seeded as the completion walk seeds them), the second campus and its
seat, the two on-call seats, the on-call contact, the campus clock and the one
declared dependency (no door writes a declaration); the notice's own expiry
brought to the database's clock (an ordinary notice's expiry is seated at the
send as send clock plus seven days, `send.py` `run_send`, and the expiry
sweep reads the database's clock, `worker._expire`; no door sets it sooner);
a page's acknowledgement deadline aged past (the stale arm reads the
database's clock, `paging.sweep_pages`). The carrier's delivery reports enter
at the store (`send.record_dlr`, channel "sms"): there is no carrier door on
this main (BREAK, below). Nothing sleeps; the send clock is passed in.

Steps run in the order of their method names and share the class's case.
Every name, number and address is fictional (`example.edu`, 201-555-01xx).
"""
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import conninfo_to_dict  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import walk_case as case  # noqa: E402
from packages.spine.tests.test_proof_export import _generate_local_tsa  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.window import assemble_window  # noqa: E402

T1 = db_util.TENANT
OTHER = "00000000-0000-4000-8000-0000000000c7"
#: The campus's domain clock: 07:00 on the campus (after hours), the walk's.
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
APP_PASSWORD = "sweep-fictional-app-login"
PASSWORD = "meridian-sandbox"            # 0092's seeded fictional seats
APPROVER, COLLEAGUE = "dean-rivera", "r-okafor"
ONCALL, BACKUP = "sweep-oncall", "sweep-backup"
ELSEWHERE = "sweep-elsewhere"
OPENER, PLACE = case.OPENER, case.PLACE
REPORT = "The Aspen west door opener will not open the door for a wheelchair."

A, B, C, D, E, F, G = ("sweep-a-nophone", "sweep-b-confirmed",
                       "sweep-c-accepted", "sweep-d-flight", "sweep-e-never",
                       "sweep-f-highneed", "sweep-g-stop")
PEOPLE = (A, B, C, D, E, F, G)
UNREACHED = (A, C, D, E, F, G)
PHONE = {B: "+12015550181", C: "+12015550182", D: "+12015550183",
         E: "+12015550184", F: "+12015550185", G: "+12015550186"}
MAIL = {A: f"{A}@example.edu"}
PAGER, BACKUP_PAGER = "+12015550187", "+12015550188"
REASON = "dispatch_expired"
#: The words the operator reads for that reason (`lexicon.ts`, issue 483's
#: approved sentence), the walk's own copy, never the product's constant.
EXPIRED_WORDS = ("The notice expired before dispatch finished. The record "
                 "does not confirm reach for this person. A human must check "
                 "the last inch.")
#: The words the case room gives every withheld fate (`lexicon.ts`).
STOP_WORDS = "they texted STOP — honored ahead of the roster"


def _dsn(role, password):
    parts = conninfo_to_dict(db_util.DSN)
    return (f"postgresql://{role}:{password}@{parts['host']}:"
            f"{parts['port']}/{parts['dbname']}")


class _WorkerDied(BaseException):
    """The worker process dying with a send in the carrier's hands: not an
    `Exception`, so no organ's catch takes it, and it leaves the beat as a
    SIGKILL leaves the process (its connection is then closed)."""


class SweepNoticeExpiresInDispatch(unittest.TestCase):
    case: dict = {}

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        cls.addClassCleanup(cls._restore, env)
        cls.case = {}
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True,
                                    application_name="sweep-owner")
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls._seed(cls.owner)
        cls.app_dsn = _dsn("spine_app", APP_PASSWORD)
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "sweep-fictional-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.member = TestClient(app)        # the reporter's browser
        cls.addClassCleanup(cls.member.close)
        cls.wire = TestClient(app)          # the carrier's inbound leg
        cls.addClassCleanup(cls.wire.close)
        cls.sessions = {}
        cls.machine = worker._connect(cls.app_dsn, T1)
        cls.addClassCleanup(lambda: cls.machine.close())
        lists = tempfile.mkdtemp(prefix="sweep-notice-wires-")
        cls.addClassCleanup(shutil.rmtree, lists, True)
        cls.carrier = case.Carrier(os.path.join(lists, "carrier.jsonl"))
        cls.mail = case.Mail(os.path.join(lists, "mail.jsonl"))
        tsa = os.path.join(lists, "tsa")
        os.mkdir(tsa)
        _generate_local_tsa(tsa)
        cls.sign = staticmethod(
            worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0])
        window, why = assemble_window(cls.machine, tenant_id=T1)
        if why is not None:
            raise AssertionError(f"the campus window is unconfigured: {why}")
        cls.window = staticmethod(window)
        cls.release = cls.owner.execute(
            "SELECT release_id FROM graph.releases WHERE tenant_id = %s "
            "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
            (T1,)).fetchone()[0]
        # Before the evening: the resident who said STOP, by her own text,
        # through the carrier's inbound leg (the public webhook).
        stop = cls.carrier.text_in(cls.wire, from_number=PHONE[G], body="STOP")
        if stop.status_code != 200 or stop.json()["disposition"] != "consent":
            raise AssertionError(f"her STOP was not taken: {stop.text}")
        # …and the campus's on-call roster, set by the on-call herself in her
        # own session: her pager, and the backup seat's.
        with TestClient(app) as oncall:
            r = oncall.post("/api/console/session/login", json={
                "handle": ONCALL, "password": PASSWORD})
            r = r.status_code == 200 and oncall.put(
                "/api/console/oncall/roster",
                json={"primary_ref": ONCALL, "primary_endpoint": PAGER,
                      "backup_ref": BACKUP, "backup_endpoint": BACKUP_PAGER})
            if not r or r.status_code != 200:
                raise AssertionError(f"the roster was not set: {r and r.text}")

    @classmethod
    def _seed(cls, owner):
        """SEATED (no product door makes these): the app login, the second
        campus and its seat, the two on-call seats, the campus clock, the
        on-call contact, the people who use the opener and their contacts
        (the student system's mirror), and one declared dependency."""
        owner.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PASSWORD}'")
        cls.addClassCleanup(cls._undo_login)
        story = NOW
        with owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (OTHER,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'sweep-elsewhere',"
                        " 'Another Campus (synthetic)', true)", (OTHER,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Elsewhere Desk', crypt(%s, gen_salt('bf')))",
                        (OTHER, ELSEWHERE, PASSWORD))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            for handle, name in ((ONCALL, "Sweep On-Call"),
                                 (BACKUP, "Sweep Backup")):
                cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                            "display_name, password_hash) VALUES (%s, %s, %s, "
                            "crypt(%s, gen_salt('bf')))",
                            (T1, handle, name, PASSWORD))
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE "
                        "tenant_id = %s", (CAMPUS_TZ, T1))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, ONCALL))
            for ref in PEOPLE:
                if ref == F:
                    cur.execute(
                        "INSERT INTO spine.declared_dependencies (tenant_id, "
                        "member_ref, target_ref, target_kind, relation, "
                        "placed_at) VALUES (%s,%s,%s,'asset','depends on it',"
                        "%s)", (T1, ref, OPENER, story - timedelta(days=5)))
                else:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref,"
                        " entity_ref, relation, valid_from, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                        "%s,%s)", (T1, ref, OPENER, story - timedelta(days=30),
                                   story - timedelta(hours=1), story))
                for channel, endpoint in (("sms", PHONE.get(ref)),
                                          ("email", MAIL.get(ref))):
                    if endpoint is None:
                        continue
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)", (T1, ref, channel, endpoint,
                                   story - timedelta(hours=1), story))

    @classmethod
    def _undo_login(cls):
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("SELECT pg_terminate_backend(pid) FROM "
                              "pg_stat_activity WHERE usename = 'spine_app'")
                owner.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except psycopg.Error:
            pass

    @staticmethod
    def _restore(env):
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # ── the actors' doors ───────────────────────────────────────────────
    def need(self, *keys):
        missing = [k for k in keys if k not in self.case]
        if missing:
            self.fail(f"an earlier step did not leave {missing}")
        return [self.case[k] for k in keys]

    def mind(self):
        """The scripted model: the report is the opener's access problem."""
        release = self.release

        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": OPENER, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        app_dsn = self.app_dsn
        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, so_far, **_kw:
                f"prompt for {step}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(app_dsn, autocommit=True)))

    def beat(self, *, send_clock, understanding=False):
        """ONE beat of the real worker on the application's login, with the
        stand-in wires, the local signing authority, the campus window, the
        domain clock and the send clock passed in."""
        return worker.beat(self.machine, tenant_id=T1,
                           adapter=self.carrier, email_adapter=self.mail,
                           understanding=self.mind() if understanding else None,
                           sign=self.sign, window_at=self.window, now=NOW,
                           send_clock=send_clock)

    def clean(self, out):
        for organ in ("lifecycle", "dispatch", "last_inch", "page",
                      "page_delivery", "chain"):
            self.assertNotIn(organ, out["errors"], out["errors"])

    def seat(self, handle, tenant=T1):
        """Her own browser, signed in through the sign-in door."""
        key = (handle, tenant)
        if key not in self.sessions:
            client = self.TestClient(self.app)
            self.addClassCleanup(client.close)
            before = os.environ["SPINE_TENANT_ID"]
            os.environ["SPINE_TENANT_ID"] = tenant
            try:
                r = client.post("/api/console/session/login",
                                json={"handle": handle, "password": PASSWORD})
                self.assertEqual(r.status_code, 200, r.text)
            finally:
                os.environ["SPINE_TENANT_ID"] = before
            type(self).sessions[key] = client
        return self.sessions[key]

    def get(self, path, handle=APPROVER):
        r = self.seat(handle).get(path)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def notice_read(self, handle=APPROVER):
        card, notice = self.need("card", "notice")
        [n] = [n for n in self.get(f"/api/console/cards/{card}/notices",
                                   handle)["notices"]
               if n["notice_id"] == notice]
        return n

    def rungs(self):
        """The case room's delivery ladder: `{(channel, state): (count,
        honesty, claims_read)}`."""
        return {(d["channel"], d["state"]): (d["count"], d["honesty"],
                                             d["claims_read"])
                for d in self.notice_read()["deliveries"]}

    def owed(self, handle=APPROVER):
        """The open follow-ups on this notice, as a signed-in seat reads the
        escalations: `{member: row}`."""
        notice, = self.need("notice")
        return {e["member_ref"]: e
                for e in self.get("/api/console/escalations", handle)
                ["escalations"] if e["notice_id"] == notice}

    def lane(self, handle=APPROVER):
        return {p["page_id"]: p
                for p in self.get("/api/console/dispatch", handle)["pages"]}

    def ledger(self):
        card, = self.need("card")
        return self.get(f"/api/console/cards/{card}/ledger")["entries"]

    def sealed(self, literal):
        """The sealed record's events of `literal` on this card, read through
        the console's export (payloads included; the ledger read withholds
        them)."""
        card, = self.need("card")
        bundle = self.get(f"/api/console/cards/{card}/export")
        return [e for e in bundle["events"] if e["literal"] == literal]

    def received(self):
        """What each person holds, from the receiving side: the carrier's
        ledger per phone and the mail wire's inbox per address."""
        out = {}
        for ref in PEOPLE:
            got = []
            if ref in PHONE:
                got += [("sms", b) for b in self.carrier.phone(PHONE[ref])]
            if ref in MAIL:
                got += [("email", b) for b in self.mail.inbox(MAIL[ref])]
            out[ref] = got
        return out

    def notices_held(self):
        """How many copies of THIS notice each person holds."""
        return {ref: len([m for m in got if PLACE in m[1]])
                for ref, got in self.received().items()}

    def rows(self):
        """The record's delivery rows for this notice (a table read, beside
        the screens, never instead of them)."""
        notice, = self.need("notice")
        return {(m, c): (s, d or "") for m, c, s, d in self.owner.execute(
            "SELECT recipient_ref, channel, state, detail FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s", (T1, notice)).fetchall()}

    def carrier_reports(self, ref, status="delivered"):
        """The carrier's delivery report for `ref`'s text, entered at the
        store on the application's login: no carrier door exists on this main
        (BREAK, `test_80`)."""
        notice, = self.need("notice")
        with psycopg.connect(self.app_dsn, autocommit=True,
                             application_name="sweep-carrier-report") as door:
            door.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            (receipt,) = door.execute(
                "SELECT receipt_ref FROM spine.delivery_projections WHERE "
                "tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
                "AND channel = 'sms'", (T1, notice, ref)).fetchone()
            record_dlr(door, tenant_id=T1, provider_ref=receipt,
                       status=status, channel="sms")

    def _db_now(self):
        return self.owner.execute("SELECT now()").fetchone()[0]

    def pages_for(self, member):
        """The pages written for `member`'s follow-up on this notice."""
        notice, = self.need("notice")
        return [str(p) for (p,) in self.owner.execute(
            "SELECT p.page_id FROM spine.pages p JOIN "
            "spine.restore_reach_tasks r ON r.tenant_id = p.tenant_id AND "
            "r.task_id = p.subject_id WHERE p.tenant_id = %s AND "
            "r.notice_id = %s AND r.member_ref = %s", (T1, notice, member))]

    # ── 1 · the report, the route, the draft, the approval ──────────────
    def test_10_a_member_reports_the_opener_through_the_public_door(self):
        r = self.member.post("/api/reports", json={
            "reporter_ref": "sweep-reporter@example.edu",
            "content_text": REPORT})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        self.assertFalse(got["emergency_redirect"])
        self.case.update(card=got["card_id"], receipt=got["receipt"])
        page = self.member.get(f"/r/{got['receipt']}")
        self.assertEqual(page.status_code, 200, page.text)

    def test_11_the_beat_routes_it_and_drafts_a_notice_for_the_people_at_the_opener(
            self):
        card, = self.need("card")
        out = self.beat(send_clock=self._db_now(), understanding=True)
        self.assertGreaterEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(out["understanding"]["drafted"], 1, out)
        [n] = self.get(f"/api/console/cards/{card}/notices")["notices"]
        self.assertEqual(n["state"], "draft")
        self.assertIn(PLACE, (n.get("words") or {}).get("body") or "")
        self.assertEqual(n["recipient_count"], len(PEOPLE),
                         "the draft is not addressed to the people who use "
                         "the opener")
        self.case.update(notice=n["notice_id"], owner=n["owner_ref"])

    def test_12_the_approver_signs_in_and_approves_through_the_console(self):
        notice, = self.need("notice")
        act = f"/api/console/notices/{notice}/approve"
        body = {"reason": "the people who use this entrance must be told"}
        nobody = self.TestClient(self.app)
        self.addCleanup(nobody.close)
        self.assertEqual(nobody.post(act, json=body).status_code, 401)
        elsewhere = self.seat(ELSEWHERE, OTHER)
        self.assertEqual(elsewhere.post(act, json=body).status_code, 401)
        who = self.seat(APPROVER).get("/api/console/session/whoami").json()
        self.assertEqual((who["handle"], who["tenant_id"]), (APPROVER, T1))
        r = self.seat(APPROVER).post(act, json=body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["approved_by"], APPROVER)
        read = self.notice_read()
        self.assertEqual((read["state"], read["approval"]["approver_ref"]),
                         ("approved", APPROVER))

    # ── 2-3 · the dispatch, the clock's end, the worker's death ─────────
    def test_20_the_clock_ends_while_the_carrier_holds_a_text_and_the_worker_dies(
            self):
        """The send pass drives A's mail, B's and C's texts; inside the
        carrier's call for D's text (the carrier has taken the bytes, its
        answer has not come back): the carrier's report that B's text was
        delivered lands; the notice's own clock reaches its end (SEATED: its
        expiry brought to the database's clock); the worker dies. E's and
        F's texts are still queued; G's was held at the mint for her STOP.
        While the dispatch stands abandoned, a named human cannot end it."""
        notice, = self.need("notice")
        s0 = self._db_now()
        self.case["s0"] = s0

        def in_the_carriers_hands():
            self.carrier_reports(B)
            self.owner.execute(
                "UPDATE spine.notices SET expiry = clock_timestamp() WHERE "
                "tenant_id = %s AND notice_id = %s", (T1, notice))
            self.case["at_end"] = self.notices_held()
            raise _WorkerDied("the worker process dies here")

        self.carrier.hold[PHONE[D]] = in_the_carriers_hands
        with self.assertRaises(_WorkerDied):
            self.beat(send_clock=s0)
        type(self).machine.close()           # the process is gone
        self.assertEqual(self.case["at_end"],
                         {A: 1, B: 1, C: 1, D: 1, E: 0, F: 0, G: 0},
                         "at the clock's end the carrier and the mail wire "
                         "do not hold what the send pass handed them")
        rows = self.rows()
        self.assertEqual(
            {k: v for k, v in rows.items()
             if v != ("endpoint_suppressed", "no_endpoint")},
            {(A, "email"): ("dispatched", ""),
             (B, "sms"): ("gateway_accepted", "dlr:delivered"),
             (C, "sms"): ("dispatched", ""), (D, "sms"): ("sending", ""),
             (E, "sms"): ("queued", ""), (F, "sms"): ("queued", ""),
             (G, "sms"): ("endpoint_suppressed", "opted_out")}, rows)
        self.assertEqual(self.notice_read()["state"], "dispatching")
        r = self.seat(APPROVER).post(f"/api/console/notices/{notice}/resolve",
                                     json={"reason": "the door opener works"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("resolve moves only from notice_active", r.text)
        self.assertEqual(self.notice_read()["state"], "dispatching")

    def test_21_the_restarted_worker_ends_it_and_nobody_gets_the_words_after(
            self):
        """A new worker, three beats on later send clocks: the first ends the
        dispatch (`dispatch_expired`), finds D's text in the carrier's list
        and records it without sending it again, withdraws E's and F's queued
        texts, opens the follow-ups and pages the on-call for F. The later
        beats send nothing, open nothing and page nobody again."""
        s0, = self.need("s0")
        type(self).machine = worker._connect(self.app_dsn, T1)
        outs = []
        for minutes in (2, 20, 40):
            out = self.beat(send_clock=s0 + timedelta(minutes=minutes))
            self.clean(out)
            outs.append(out)
        first, *later = outs
        self.assertEqual(first["lifecycle"].get("dispatch_expired"), 1, first)
        self.assertEqual((first["dispatch"].get("swept"),
                          first["dispatch"]["reconcile"]["reconciled"],
                          first["dispatch"]["reconcile"]["resent"]),
                         (1, 1, 0), first["dispatch"])
        self.assertEqual(first["last_inch"]["opened"], len(UNREACHED), first)
        self.assertEqual(first["page"]["high_need_pages"], 1, first)
        # …and the page reached the on-call's pager on that same beat
        self.assertEqual(first["page_delivery"]["accepted"], 1, first)
        for out in later:
            self.assertEqual((out["last_inch"]["opened"],
                              out["page"]["high_need_pages"],
                              out["dispatch"]["dispatched"],
                              out["dispatch"].get("reconcile")),
                             (0, 0, [], None), out)
        self.assertEqual(self.notice_read()["state"], "dispatch_expired")
        self.assertEqual(self.notices_held(),
                         {A: 1, B: 1, C: 1, D: 1, E: 0, F: 0, G: 0},
                         "a person received the notice after its clock "
                         "ended, or twice")
        rows = self.rows()
        self.assertEqual(rows[(D, "sms")],
                         ("dispatched", "reconciled: the provider's message "
                                        "list holds this send"))
        for who in (E, F):
            self.assertEqual(rows[(who, "sms")][0], "endpoint_suppressed")
            self.assertIn("never sent", rows[(who, "sms")][1])
        # the carrier's list was asked about D's text once, and holds it once
        self.assertEqual(len([s for s in self.carrier.sends()
                              if s["endpoint"] == PHONE[D]]), 1)

    def test_22_the_record_seals_only_B_as_reached_at_the_end_and_her_page_says_expired(
            self):
        """The sealed record, read through the console's export: the end
        (`notice.expired`, by the expiry sweeper, a machine) names B's text,
        and only hers, as reached at the end. A's own page, opened from the
        link in the email she holds, says the notice has expired."""
        [end] = self.sealed("notice.expired")
        self.assertEqual((end["payload"]["from_state"],
                          end["payload"]["to_state"], end["actor_ref"]),
                         ("dispatching", REASON, "notify.expiry_sweeper"))
        delivery = {m: d for m, d in self.owner.execute(
            "SELECT recipient_ref, delivery_id::text FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'",
            (T1, self.case["notice"])).fetchall()}
        self.assertEqual(end["payload"]["reached_at_end"], [delivery[B]])
        [mail] = self.mail.inbox(MAIL[A])
        link = [w for w in mail.split() if "/n/" in w][0]
        page = self.member.get("/n/" + link.split("/n/", 1)[1])
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)

    # ── 4 · the operator's screens ──────────────────────────────────────
    def test_30_the_case_room_tells_the_attempted_rungs_and_claims_no_read(
            self):
        """The case room's notices read: the notice `dispatch_expired`, its
        approver named, and the ladder. Nothing claims a read; B's carrier
        report is its own rung (`gateway_accepted`), apart from the rungs our
        wires only handed over (`dispatched`: A's mail, C's and D's texts).
        The case room renders a presumed rung as `<n> on SMS` beside "the wire
        proves <state>, no more — never a read"."""
        read = self.notice_read()
        self.assertEqual((read["state"], read["owner_ref"],
                          read["approval"]["approver_ref"]),
                         (REASON, self.case["owner"], APPROVER))
        rungs = self.rungs()
        self.assertEqual(rungs[("sms", "gateway_accepted")],
                         (1, "presumed", False))
        self.assertEqual(rungs[("sms", "dispatched")], (2, "presumed", False))
        self.assertEqual(rungs[("email", "dispatched")],
                         (1, "presumed", False))
        self.assertFalse(any(c for _, _, c in rungs.values()),
                         "a rung claims a read")
        self.assertNotIn(("sms", "sending"), rungs)
        self.assertNotIn(("sms", "queued"), rungs)
        self.case["rungs_at_end"] = rungs

    def test_31_the_escalations_list_every_unreached_person_and_not_the_reached(
            self):
        """The escalations, as a signed-in seat reads them: A, C and D (our
        wires handed their messages over, nothing confirmed them), E and F
        (never attempted) and G (held for her STOP) are each owed one
        follow-up under `dispatch_expired`, whose words say the record does
        not confirm reach; F is high need; B, the one person the carrier
        confirmed, is not on the list. Nobody attempted-only is shown as
        reached."""
        owed = self.owed()
        self.assertEqual({m: (e["reason"], e["high_need"], e["notice_state"])
                          for m, e in owed.items()},
                         {m: (REASON, m == F, REASON) for m in UNREACHED})
        self.assertNotIn(B, owed)
        self.case["tasks"] = {m: e["task_id"] for m, e in owed.items()}
        self.case["owed_at_end"] = owed

    def test_32_the_ledger_records_the_machine_opening_each_follow_up(self):
        """The ledger (payloads withheld, as the read promises): the end is
        the sweeper's act and each follow-up's opening is the machine's; no
        human act claims anything yet."""
        entries = self.ledger()
        opened = [e for e in entries if e["literal"] == "restore_reach.opened"]
        self.assertEqual(len(opened), len(UNREACHED))
        self.assertEqual({(e["actor_kind"], e["actor_ref"]) for e in opened},
                         {("machine", "notify.restore_reach")})
        [end] = [e for e in entries if e["literal"] == "notice.expired"]
        self.assertEqual((end["actor_kind"], end["actor_ref"]),
                         ("machine", "notify.expiry_sweeper"))
        self.assertFalse([e for e in entries
                          if e["literal"] == "restore_reach.resolved"])

    # ── 5 · who owes the follow-up, the page, the human's act ───────────
    def test_40_the_high_need_person_is_paged_once_and_nobody_else_is(self):
        """F (high need, never attempted) is paged to the on-call once, on the
        beat that ended the dispatch; the page names no person. A (no phone,
        ordinary) is never paged; nor is anybody else on this notice. The
        dispatch lane lists the page with the seat the roster texted."""
        [page] = self.pages_for(F)
        for who in (A, C, D, E, G):
            self.assertEqual(self.pages_for(who), [], who)
        texts = [t for t in self.carrier.phone(PAGER) if page in t]
        self.assertEqual(len(texts), 1, self.carrier.phone(PAGER))
        for ref in PEOPLE:
            self.assertNotIn(ref, texts[0], "the page carries a person")
        self.assertIn("No details are sent by text.", texts[0])
        lane = self.lane()
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in lane[page]["attempts"]],
            [("primary", 1, "accepted", ONCALL)])
        self.assertEqual(lane[page]["subject_id"], self.case["tasks"][F])
        self.assertEqual(self.get("/api/console/dispatch")["assignments"], [],
                         "the lane holds an assignment")
        self.case["page"] = page

    def test_41_the_on_call_does_not_answer_and_the_backup_is_told(self):
        """The on-call does not answer: her page's acknowledgement deadline
        passes (SEATED: aged on the database's clock). The next beat seals
        the page stale and texts the backup seat, once; the lane lists both
        seats, each on its own attempt."""
        page, s0 = self.need("page", "s0")
        self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - "
                           "interval '1 minute' WHERE tenant_id = %s AND "
                           "page_id = %s", (T1, page))
        for minutes in (60, 70):
            out = self.beat(send_clock=s0 + timedelta(minutes=minutes))
            self.clean(out)
        texts = [t for t in self.carrier.phone(BACKUP_PAGER) if page in t]
        self.assertEqual(len(texts), 1, self.carrier.phone(BACKUP_PAGER))
        self.assertEqual(
            [(a["slot"], a["seat_ref"]) for a in self.lane()[page]["attempts"]],
            [("primary", ONCALL), ("backup", BACKUP)])
        stale = [e for e in self.sealed("page.stale_escalated")
                 if e["payload"]["page_id"] == page]
        self.assertEqual([e["payload"]["cascade"] for e in stale], ["backup"])

    def test_42_the_backup_answers_walks_F_and_the_record_names_her_apart_from_reach(
            self):
        """The backup signs in, reads F on the escalations (high need),
        acknowledges the page and closes F's follow-up with her reason. F
        leaves the list; the card's disposition names the backup as the human
        who closed it, as a human's claim; the ledger records her act as a
        seat's; the delivery ladder is unchanged (the walk is not a reach);
        a second close of the same follow-up is refused, naming the backup."""
        page, tasks = self.need("page", "tasks")
        task = tasks[F]
        self.assertTrue(self.owed(BACKUP)[F]["high_need"])
        r = self.seat(BACKUP).post(f"/api/console/pages/{page}/acknowledge",
                                   json={})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.seat(BACKUP).post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "called her desk line and read her the notice"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn(F, self.owed())
        # the next beat folds her act into the sealed record, and sends,
        # opens and pages nothing for anyone
        before = self.notices_held()
        out = self.beat(send_clock=self.case["s0"] + timedelta(minutes=75))
        self.clean(out)
        self.assertEqual((out["last_inch"]["opened"],
                          out["page"]["high_need_pages"]), (0, 0), out)
        self.assertEqual(self.notices_held(), before)
        self.assertNotIn(F, self.owed())
        card, = self.need("card")
        walked = [t for t in self.get(f"/api/console/cards/{card}/"
                                      "late-disposition")["last_inch"]
                  if t["task_id"] == task]
        self.assertEqual([(t["resolved_by"], t["evidence"]) for t in walked],
                         [(BACKUP, "human_claim")])
        resolved = [e for e in self.ledger()
                    if e["literal"] == "restore_reach.resolved"]
        self.assertEqual([(e["actor_kind"], e["actor_ref"]) for e in resolved],
                         [("seat", BACKUP)])
        self.assertEqual(self.rungs(), self.case["rungs_at_end"],
                         "a human's walk changed the delivery ladder")
        again = self.seat(APPROVER).post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "I reached her too"})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn(BACKUP, again.text)

    # ── 6 · the failures that matter ────────────────────────────────────
    def test_50_the_carriers_report_after_the_end_is_recorded_and_C_stays_owed(
            self):
        """After the end, the carrier reports C's text delivered. It is
        recorded (`gateway_accepted`, the ladder counts two), the end's own
        seal is unchanged, and C stays owed under `dispatch_expired` (issue
        483's acceptance: a late callback cannot establish confirmed reach).
        Later beats send her nothing."""
        s0, = self.need("s0")
        self.carrier_reports(C)
        out = self.beat(send_clock=s0 + timedelta(minutes=80))
        self.clean(out)
        self.assertEqual(self.rows()[(C, "sms")][0], "gateway_accepted")
        self.assertEqual(self.rungs()[("sms", "gateway_accepted")],
                         (2, "presumed", False))
        self.assertEqual(self.owed()[C]["reason"], REASON)
        [end] = self.sealed("notice.expired")
        self.assertEqual(len(end["payload"]["reached_at_end"]), 1)
        self.assertEqual(self.notices_held()[C], 1)

    def test_51_another_campus_seat_cannot_read_the_audience_or_act(self):
        notice, tasks = self.need("notice", "tasks")
        elsewhere = self.seat(ELSEWHERE, OTHER)
        self.assertEqual(elsewhere.get("/api/console/escalations").status_code,
                         401)
        r = elsewhere.post(f"/api/console/escalations/{tasks[C]}/resolve",
                           json={"reason": "a stranger's claim"})
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn(C, self.owed())
        nobody = self.TestClient(self.app)
        self.addCleanup(nobody.close)
        self.assertEqual(nobody.get("/api/console/escalations").status_code,
                         401)

    # ── the breaks, each its own test ───────────────────────────────────
    @unittest.expectedFailure
    def test_80_BREAK_the_carriers_delivery_report_has_a_public_door(self):
        """The carrier's "delivered" is what separates B (reached) from C
        (attempted); on this main it can enter only by a call into the store.
        The property: the application serves a door, beside the inbound
        texts' webhook, through which a carrier's delivery report for an SMS
        reaches `record_dlr(channel="sms")`.
        EXPECTED_FAILURE: #512 (its next slice, with #561's authentication): an SMS carrier delivery-report door on the application, as the record_dlr docstring names it
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        """
        posts = {r.path for r in self.app.routes
                 if "POST" in (getattr(r, "methods", None) or ())
                 and r.path.startswith("/webhooks/sms/")}
        self.assertIn("/webhooks/sms/inbound", posts)
        self.assertTrue(posts - {"/webhooks/sms/inbound"},
                        "no carrier delivery-report door: the SMS webhooks "
                        f"are {sorted(posts)}")

    @unittest.expectedFailure
    def test_81_BREAK_each_follow_up_names_a_human_who_can_act_on_it(self):
        """Who owes the follow-up? Through the real road (report, routing,
        draft), the notice's accountable owner is the routed duty seat, a
        rota (0032: "SEATS, NOT PEOPLE"), and the escalations name that rota
        id as the owner of every follow-up ("notice owned by
        seat-access-coordinator"). No console seat holds it, so no human can
        sign in as the owner, and for the five ordinary unreached people
        nobody is told: no page was written for any of them on any beat this
        journey ran, and the dispatch lane holds no assignment (`test_40`);
        by reading, neither the page lane nor the stale sweep reads an
        ordinary restore-reach task. The property: each
        open follow-up on this notice names, as its owner, a seat of this
        campus that can sign in and act.
        EXPECTED_FAILURE: #1041: a named human leg for the last inch (the operator-contacts lane paging.py names as staged), so each follow-up on a routed notice names a console seat that owes it
        EXPECTED_FAILURE_PATH: packages/spine/console/escalation_read.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/paging.py
        """
        seats = {h for (h,) in self.owner.execute(
            "SELECT handle FROM spine.operators WHERE tenant_id = %s AND "
            "active", (T1,))}
        owners = {m: e["notice_owner_ref"] for m, e in self.owed().items()}
        self.assertTrue(owners, "no follow-up is open")
        self.assertEqual({m: o for m, o in owners.items() if o not in seats},
                         {}, f"the follow-ups name owners no seat holds; the "
                         f"campus's seats are {sorted(seats)}")

    @unittest.expectedFailure
    def test_82_BREAK_a_signed_out_seats_copied_token_cannot_read_the_audience_or_act(
            self):
        """A colleague signs in, her session token is copied, she signs out.
        The copy still reads the escalations, which name every unreached
        person, and can close a follow-up under her name. The property: once
        a seat signs out, its token reads nothing and acts on nothing.
        Pull request 1039 is the cure: its maker removes this mark when it
        lands, whole (the decorator and both documented lines below).
        EXPECTED_FAILURE: #602 (pull request 1039 is its cure): server-side session revocation, so a signed-out seat's copied token is refused
        EXPECTED_FAILURE_PATH: packages/spine/api/session.py
        """
        tasks, = self.need("tasks")
        browser = self.TestClient(self.app)
        self.addCleanup(browser.close)
        r = browser.post("/api/console/session/login",
                         json={"handle": COLLEAGUE, "password": PASSWORD})
        self.assertEqual(r.status_code, 200, r.text)
        copy = self.TestClient(self.app)
        self.addCleanup(copy.close)
        for name, value in browser.cookies.items():
            copy.cookies.set(name, value)
        self.assertEqual(browser.post("/api/console/session/logout")
                         .status_code, 200)
        read = copy.get("/api/console/escalations")
        act = copy.post(f"/api/console/escalations/{tasks[E]}/resolve",
                        json={"reason": "a copied token's claim"})
        self.assertEqual(
            (read.status_code, act.status_code), (401, 401),
            "a signed-out seat's copied token read the escalations "
            f"({len(read.text)} bytes naming unreached people) and closed a "
            f"follow-up ({act.status_code}, closed by "
            f"{(act.json() if act.status_code == 200 else {}).get('resolved_by')})")

    @unittest.expectedFailure
    def test_83_BREAK_the_end_does_not_seal_that_a_human_set_a_clock_the_machine_set(
            self):
        """The end's sealed reason, and every withdrawn row's detail, say
        "a human set this clock at dispatch". No human set it: the approval
        route takes no expiry, and the send seats an ordinary notice's expiry
        itself (send clock plus seven days, sealed in `notice.dispatched` by
        the machine). The property: the sealed record's account of the
        clock that ended this notice does not name an act no human did.
        EXPECTED_FAILURE: #1042: the expiry sweeper's sealed reason tells a clock the dispatch seated from one a named human chose
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        """
        [dispatched] = self.sealed("notice.dispatched")
        self.assertEqual(dispatched["actor_type"], "system_job")
        self.assertFalse([e for e in self.ledger()
                          if e["actor_kind"] == "seat"
                          and "expiry" in e.get("payload_keys", [])],
                         "a seat's act on this card carries an expiry")
        [end] = self.sealed("notice.expired")
        self.assertNotIn("a human set this clock", end["payload"]["reason"])

    @unittest.expectedFailure
    def test_84_BREAK_a_card_is_not_overdue_the_moment_it_is_routed(self):
        """The on-call's pager took a page the moment the card was routed
        ("Libration page: an urgent item is waiting for you…"), for a
        `card_waiting_owner_assigned` task opened on the routing beat itself.
        Routing seals the acknowledgement deadline as the beat's domain clock
        plus the seat's acknowledgement minutes (`route/resolve.py`, `now +
        ack`), and the stale sweep enforces it against the database's clock
        (`escalation.py`, `r.ack_deadline < now()`). On a beat whose domain
        clock is not the database's (this journey's 07:00 on 12 August, a
        replay, a rehearsal) the deadline is already past when it is sealed,
        so the on-call is paged at once, before any clock has run. With the
        run loop's own clock (`now` left to the wall clock) the two agree.
        The property: the deadline routing seals is after the moment the
        routing is recorded.
        EXPECTED_FAILURE: no issue found: routing seals its acknowledgement deadline on the clock the stale sweep enforces it on, so a card routed on a beat whose domain clock is not the database's is not overdue the moment it is routed
        EXPECTED_FAILURE_PATH: packages/spine/route/resolve.py
        EXPECTED_FAILURE_PATH: packages/spine/escalation.py
        """
        [routed] = [e for e in self.ledger() if e["literal"] == "route.resolved"]
        [sealed] = [e for e in self.sealed("route.resolved")
                    if e["event_id"] == routed["event_id"]]
        deadline = datetime.fromisoformat(sealed["payload"]["ack_deadline"])
        recorded = datetime.fromisoformat(routed["recorded_at"])
        self.assertGreater(deadline, recorded,
                           "the acknowledgement deadline routing sealed was "
                           "already past when the routing was recorded")

    @unittest.expectedFailure
    def test_85_BREAK_the_follow_up_of_the_person_who_said_STOP_tells_the_human_so(
            self):
        """G texted STOP before the notice. Her follow-up row says only the
        expiry's sentence ("The record does not confirm reach for this
        person…"): no field and no words on it tell the human who will reach
        her that she asked not to be texted. And which reason her row carries
        depends on when the worker died: here it died before the send beat's
        last-inch organ ran, so the end's `dispatch_expired` took her. A
        second report about the opener, through the same doors, makes a
        second notice to the same people, sent by a worker that does not
        die: there her row opens on the send beat under another reason. The
        property: on both notices her row tells the human she said STOP, and
        under the same reason.
        EXPECTED_FAILURE: #1044: the follow-up of a person who said STOP tells the human so, whatever ended the notice, under a reason that does not depend on when the worker died
        EXPECTED_FAILURE_PATH: packages/spine/console/escalation_read.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: web/src/console/Escalations.tsx
        """
        s0, = self.need("s0")
        died = self.owed()[G]
        r = self.member.post("/api/reports", json={
            "reporter_ref": "sweep-second-reporter@example.edu",
            "content_text": "The Aspen west door opener is stuck again and "
                            "the door will not open from the ramp."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.assertNotEqual(card, self.case["card"])
        self.clean(self.beat(send_clock=s0 + timedelta(minutes=90),
                             understanding=True))
        [second] = self.get(f"/api/console/cards/{card}/notices")["notices"]
        self.assertEqual(second["recipient_count"], len(PEOPLE))
        approve = self.seat(APPROVER).post(
            f"/api/console/notices/{second['notice_id']}/approve",
            json={"reason": "the people who use this entrance must be told"})
        self.assertEqual(approve.status_code, 200, approve.text)
        self.clean(self.beat(send_clock=s0 + timedelta(minutes=91)))
        [lived] = [e for e in self.get("/api/console/escalations")
                   ["escalations"]
                   if e["notice_id"] == second["notice_id"]
                   and e["member_ref"] == G]
        lexicon = "\n".join(
            line.split("//", 1)[0] for line in
            (pathlib.Path(__file__).resolve().parents[3] / "web" / "src" /
             "console" / "lexicon.ts").read_text(encoding="utf-8")
            .splitlines())

        def sentence(reason):
            """The screen's words for a reason (`lexicon.ts`, read as the
            escalations row renders it: the sentence, or the raw word)."""
            key = f"'reason:{reason}':"
            at = lexicon.find(key)
            if at < 0:
                return reason
            entry = re.split(r"\n  '|\n}", lexicon[at + len(key):], 1)[0]
            return "".join(re.findall(r"'([^']*)'", entry)) or reason

        def shown(row):
            """What the operator reads on her row: every field, and the
            screen's sentence for its reason."""
            return " ".join([str(v) for v in row.values()]
                            + [sentence(row["reason"])])

        def tells_stop(row):
            text = shown(row)
            return any(w in text for w in ("STOP", "opted_out", "opted out",
                                           "asked not to be"))

        self.assertEqual(
            {"died": (died["reason"], tells_stop(died)),
             "lived": (lived["reason"], tells_stop(lived))},
            {"died": (lived["reason"], True), "lived": (died["reason"], True)},
            "her follow-up does not tell the human she said STOP, or its "
            "reason depends on when the worker died")


if __name__ == "__main__":
    unittest.main()
