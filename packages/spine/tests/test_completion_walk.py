"""THE COMPLETION WALK (#640): one fictional case through every journey the
product promises, on one commit, each person holding only what she would
really hold, with what stood in for the real thing printed beside it.

**A STANDING CHECK** (the founder's choice of 22 November 2026: "built early
as a standing check that fails until each step exists"). Each step is one
test method, run in order on one class's database. A step the product walks
today is an ordinary test. A step it cannot walk today is the same real test,
marked as a documented expected failure that names the open issue owning it;
when that issue lands the test passes, unittest calls the pass an unexpected
success and fails the run, and the change that built the step must remove
the mark. A step that fails with no owning issue is not marked.

**WHO CONNECTS AS WHAT** (asserted by `test_00`, not assumed):
- the API and the worker: the application's own login, `spine_app`
  (0116), made a login in this class's own database the way the schema
  harness does (`db/apply_harness.py:972`): not the owner, not a
  superuser, row security binding. Until #482 lands the two share it.
- migrations and seeding: the owner (`db_util.DSN`), on one connection the
  fixture closes before the first step; the class cleanup opens one more
  after the last step only to undo the two logins it made.
- the walk's own reads of the database: `spine_walk_reader`, a read-only
  login (SELECT on schemas spine and graph, nothing else).
- the member: her receipt and no session; the person in harm's way: her
  phone at the stand-in carrier; each operator: her own sign-in on her own
  campus, in her own client; the stranger: the export file, the authority's
  certificate and the producer's head, nothing else.

**THE CASE** (the fewest cards the promises allow, each named in the report
by its step): card A, the member's access problem at the Aspen west door
opener (journeys 1, 3, 4, 5 and 7); card B, danger words by web at the same
door (journeys 2 and 6); card C, danger words by text (journey 2); card D,
the card a worker dies on (the recovery); and, last, the burst that step 0
needs (the crowd's reports and the one that queues).

**WHICH SIDE OF THE LINE.** Every act of a person is an HTTP route through
the public entry; every act of the machine is `worker.beat`, or the intake
worker's `drain_tick`, or a real worker process; every assertion is read
from the receiving side: her page as served to her receipt, each phone at
the stand-in carrier, the stand-in pager, the operator's own session's
read, the published verifier in its own process. The walk's own database
reads (the reader login) only find ids a person would have been shown on a
screen the walk does not drive, and are said where they are used.

**ORDER.** The steps run in the order of their method names. The probes
of steps the product has not built run after the proof (steps 8x and 9x):
on main each would change the case if the product let it through (an
approval by a seat with no right to approve, an answer by a seat that does
not hold the appeal), so they act on cards the proof no longer needs.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import json
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

import psycopg
from psycopg.conninfo import conninfo_to_dict

from packages.spine import appeal, ride_back, worker
from packages.spine.api import receipt_door as door
from packages.spine.intake import worker as intake_worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests import walk_case as case
from packages.spine.tests.test_third_party_verifier import VERIFIER
from packages.spine.understand.health_store import DbProviderHealth
from packages.spine.window import assemble_window

T1 = db_util.TENANT
NOW = living.NOW
OPENER_TEXT = ("The Aspen west door opener will not open the door for a "
               "wheelchair.")
WEB_DANGER = ("Smoke is pouring out of the Aspen west door opener's motor "
              "and someone is stuck in the doorway.")
TEXT_DANGER = "Fire at the Aspen west door, someone is trapped, help"


def _dsn(role, password):
    parts = conninfo_to_dict(db_util.DSN)
    return (f"postgresql://{role}:{password}@{parts['host']}:"
            f"{parts['port']}/{parts['dbname']}")


APP_DSN = _dsn(case.APP_ROLE, case.APP_PASSWORD)
READ_DSN = _dsn(case.READ_ROLE, case.READ_PASSWORD)

#: The restarted API: a new interpreter, the app freshly imported, another
#: client; it prints her page as served to her receipt.
_ANOTHER_PROCESS = """
import json, sys
from fastapi.testclient import TestClient
from packages.spine.api.app import app
with TestClient(app) as client:
    r = client.get("/r/" + sys.argv[1])
print(json.dumps({"status": r.status_code, "text": r.text}))
"""

#: A worker process that dies mid-pass on the application's login: the
#: scripted model's first call SIGKILLs its own process, after the pass took
#: the card off `received` and before anything was sealed
#: (`test_journey_4_maintainer_recovers.py`'s witness, on the app's login).
_DIES_MID_PASS = """
import os, signal, sys
import psycopg
from packages.spine import worker
from packages.spine.understand.health_store import DbProviderHealth
dsn, tenant = sys.argv[1:3]
worker.beat(worker._connect(dsn, tenant), tenant_id=tenant,
            understanding=worker.Understanding(
                call=lambda step, prompt, on_progress:
                    os.kill(os.getpid(), signal.SIGKILL),
                prompts_for=lambda *a, **k: "prompt",
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=lambda now: "business_hours",
                health=DbProviderHealth(
                    lambda: psycopg.connect(dsn, autocommit=True))))
"""


class _Texts(HTMLParser):
    """The words a served page shows in its paragraphs and heading."""

    def __init__(self):
        super().__init__()
        self.texts, self._open = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "h1"):
            self._end()
            self._open = []

    def handle_endtag(self, tag):
        if tag in ("p", "h1"):
            self._end()

    def handle_data(self, data):
        if self._open is not None:
            self._open.append(data)

    def _end(self):
        if self._open is not None:
            self.texts.append(" ".join(" ".join(self._open).split()))
            self._open = None


def page_words(html):
    reader = _Texts()
    reader.feed(html)
    reader.close()
    reader._end()
    return reader.texts


#: Each step's line in the report: (step, what, logins, screen). The state
#: comes from the run itself.
MEMBER_LOGINS = "member: receipt, no session; API: spine_app"
SEAT_LOGINS = "operator: own seat on own campus; API: spine_app"
WORKER_LOGIN = "worker: spine_app"
STEPS = {
    "test_00_who_connects_as_what": (
        "0", "who connects as what, asserted",
        "owner (closed before step 1); spine_app; spine_walk_reader",
        "-"),
    "test_11_the_member_reports_an_access_problem_by_web": (
        "1.1", "report to proof: she reports the opener by web; her receipt "
        "opens her page (card A)", MEMBER_LOGINS,
        "screen not exercised"),
    "test_12_the_worker_understands_routes_and_drafts": (
        "1.2", "report to proof: understood, routed to the doors desk, "
        "notice drafted; her page says who has it",
        f"{WORKER_LOGIN}; {MEMBER_LOGINS}", "-"),
    "test_13_the_operator_reads_her_queue_in_her_own_session": (
        "1.3", "report to proof: the operator's queue and the card's notice "
        "as her own session reads them", SEAT_LOGINS,
        "screen not exercised"),
    "test_14_a_stranger_cannot_reach_her_report": (
        "R1", "refusal: a stranger with no receipt, with another campus's "
        "receipt over her report, and with another report's receipt",
        "stranger: no receipt; API: spine_app", "screen not exercised"),
    "test_15_no_session_a_forged_session_and_another_campus_are_refused": (
        "R2", "refusal: no session, a forged session and a seat of another "
        "campus, each on the approval", "none / forged / other campus's "
        "seat; API: spine_app", "screen not exercised"),
    "test_16_the_dispatcher_assigns_and_the_assignee_acknowledges": (
        "1.4", "report to proof: the dispatcher assigns, the assignee "
        "acknowledges in her own session", SEAT_LOGINS,
        "screen not exercised (web/src/console/Dispatch.tsx)"),
    "test_17_the_approver_approves_and_each_fate_is_recorded": (
        "1.5 / 5.1", "report to proof and notice: approved and sent; each "
        "recipient's fate, read at each phone and in the operator's read",
        f"{SEAT_LOGINS}; {WORKER_LOGIN}",
        "screen not exercised (web/src/console/CaseRoom.tsx)"),
    "test_18_a_correction_reaches_the_person_harmed": (
        "5.3", "notice: a named human corrects the notice and the apology "
        "reaches the person harmed, at her phone",
        f"{SEAT_LOGINS}; {WORKER_LOGIN}",
        "no screen: API route only (#638)"),
    "test_19_the_work_is_closed_and_verified_and_the_card_resolves": (
        "1.6", "report to proof: notice ended, work closed, clocks answered, "
        "verified; the card resolves; her page says the fix held",
        f"{SEAT_LOGINS}; {WORKER_LOGIN}; {MEMBER_LOGINS}",
        "work-order close and attestation: no screen, API route only (#638)"),
    "test_21_danger_words_by_web_put_911_first_and_hold_the_card": (
        "2.1", "emergency: danger words by web put 911 first and hold the "
        "card (card B)", MEMBER_LOGINS, "screen not exercised"),
    "test_22_danger_words_by_text_put_911_first_and_hold_the_card": (
        "2.2", "emergency: danger words by text put 911 first and hold the "
        "card (card C)", "texter: her phone; API: spine_app", "-"),
    "test_23_a_named_human_confirms_each_handoff": (
        "2.3", "emergency: a named human confirms the handoff on both cards",
        SEAT_LOGINS, "screen not exercised (web/src/console/Holds.tsx)"),
    "test_24_the_page_reaches_the_on_call_person": (
        "2.4", "emergency: the page reaches the on-call person at the "
        "stand-in pager; she acknowledges in her own session",
        f"{WORKER_LOGIN}; {SEAT_LOGINS}",
        "screen not exercised (web/src/console/Dispatch.tsx)"),
    "test_30_she_returns_on_another_client_after_the_process_restarts": (
        "3", "return: a new API process, another client, her receipt: her "
        "true status", "member: receipt, no session; restarted API "
        "process: spine_app", "screen not exercised"),
    "test_40_she_appeals_and_the_holder_answers_on_her_page": (
        "4", "appeal: she contests through her receipt page; the seat that "
        "holds it answers; her page shows the answer",
        f"{MEMBER_LOGINS}; {SEAT_LOGINS}",
        "contest: screen not exercised; answer: no screen (#652)"),
    "test_60_the_assignee_never_answers_and_the_work_is_handed_on": (
        "6", "fallback: the assignee never answers, the clock runs out, the "
        "on-call is paged, the dispatcher hands it on with a reason "
        "(card B)", f"{SEAT_LOGINS}; {WORKER_LOGIN}",
        "screen not exercised (web/src/console/Dispatch.tsx)"),
    "test_65_a_worker_killed_mid_pass_and_a_lost_database_lose_nothing": (
        "8", "recovery: a worker process killed mid-pass (card D) and every "
        "connection cut; nothing lost, nothing sent twice",
        "worker processes: spine_app", "-"),
    "test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one": (
        "7", "proof: the stranger verifies the export in its own process; a "
        "rewritten export is refused", "operator fetches the export; "
        "stranger: the file, the CA, the head", "screen not exercised "
        "(web/src/console/Ledger.tsx)"),
    "test_81_a_carrier_message_delivered_twice_is_applied_once": (
        "R4", "refusal: one carrier message delivered twice is applied once",
        "carrier: the texter's message; API: spine_app", "-"),
    "test_82_an_operator_act_sent_twice_is_applied_once": (
        "R5", "refusal: one operator act sent twice is applied once, with "
        "its known outcome", SEAT_LOGINS, "screen not exercised"),
    "test_83_an_approval_made_stale_by_changed_words_is_refused": (
        "R3", "refusal: an approval of words the approver did not review is "
        "refused", SEAT_LOGINS, "screen not exercised"),
    "test_84_only_a_seat_with_the_approval_right_approves": (
        "1.5b", "report to proof: a seat with no approval right cannot "
        "approve", SEAT_LOGINS, "screen not exercised"),
    "test_85_only_the_holder_answers_an_appeal": (
        "4b", "appeal: the appeal is held by a seat other than the contested "
        "one, and a seat that does not hold it cannot answer it",
        SEAT_LOGINS, "no screen (#652)"),
    "test_86_a_notice_expiring_during_dispatch_leaves_a_follow_up": (
        "5.2", "notice: a notice that expires during dispatch leaves a "
        "follow-up with its reason for a human",
        f"{SEAT_LOGINS}; {WORKER_LOGIN}", "screen not exercised"),
    "test_90_step_zero_a_queued_report_drains_under_the_app_login": (
        "0z", "step zero: a report queued in a burst is drained by the intake "
        "worker under the application's login", "member: no session; API "
        "and intake worker: spine_app", "screen not exercised"),
}


#: The steps whose passing means the product refused what it must refuse.
REFUSALS = {"test_14_a_stranger_cannot_reach_her_report",
            "test_15_no_session_a_forged_session_and_another_campus_are_refused"}


class CompletionWalk(unittest.TestCase):
    #: (method, state) as each step ends; the report is rendered from it.
    outcomes: list = []

    # ── the fixture: the owner seeds, then leaves ─────────────────────────
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(cls._undo_logins)
        env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        cls.addClassCleanup(cls._restore, env)
        cls.outcomes = []
        cls.case = {}
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            cls._seed(owner)
        cls.owner_closed = owner.closed
        # From here on the owner's connection is gone; the product runs as
        # the application's own login.
        os.environ["SPINE_DATABASE_URL"] = APP_DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "walk-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app = app
        cls.TestClient = TestClient
        cls.member = TestClient(app)           # her browser: no cookie, ever
        cls.addClassCleanup(cls.member.close)
        cls.sessions = {}
        cls.machine = worker._connect(APP_DSN, T1)
        cls.addClassCleanup(cls.machine.close)
        cls.reader = psycopg.connect(READ_DSN, autocommit=True)
        cls.addClassCleanup(cls.reader.close)
        cls.reader.execute("SELECT set_config('app.tenant_id',%s,false)",
                           (T1,))
        cls.carrier = case.Carrier(refuse={case.PHONE[case.REFUSED]})
        cls.mail = case.Mail()
        window, why = assemble_window(cls.machine, tenant_id=T1)
        cls.window = staticmethod(window)   # a function, never a method
        if why is not None:
            raise AssertionError(f"the campus window is unconfigured: {why}")
        cls.release = cls.reader.execute(
            "SELECT release_id FROM graph.releases WHERE tenant_id = %s "
            "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
            (T1,)).fetchone()[0]
        sign, cls.ca, cls.ca_path = cls.authority()
        cls.sign = staticmethod(sign)       # a function, never a method
        # Before the evening: the resident who texted STOP, by her own act.
        stop = cls.member.post("/webhooks/sms/inbound", json={
            "from_number": case.PHONE[case.STOPPED], "body": "STOP"})
        if stop.status_code != 200 or stop.json()["disposition"] != "consent":
            raise AssertionError(f"her STOP was not taken: {stop.text}")
        # …and the campus's on-call roster, set by the on-call herself, in
        # her own session: the pager is her phone.
        with TestClient(app) as oncall:
            r = oncall.post("/api/console/session/login", json={
                "handle": case.ONCALL, "password": case.PASSWORD})
            r = r.status_code == 200 and oncall.put(
                "/api/console/oncall/roster",
                json={"primary_ref": case.ONCALL,
                      "primary_endpoint": case.PAGER})
            if not r or r.status_code != 200:
                raise AssertionError(f"the roster was not set: {r and r.text}")

    @classmethod
    def _seed(cls, owner):
        """The owner's one connection: the two logins, the second campus
        and its seat, the on-call seat, the people who use the opener."""
        owner.execute(f"ALTER ROLE {case.APP_ROLE} LOGIN PASSWORD "
                      f"'{case.APP_PASSWORD}'")
        owner.execute(f"CREATE ROLE {case.READ_ROLE} LOGIN PASSWORD "
                      f"'{case.READ_PASSWORD}' NOSUPERUSER NOBYPASSRLS "
                      "NOCREATEDB NOCREATEROLE NOREPLICATION")
        owner.execute(f"GRANT USAGE ON SCHEMA spine, graph TO {case.READ_ROLE}")
        owner.execute("GRANT SELECT ON ALL TABLES IN SCHEMA spine, graph TO "
                      f"{case.READ_ROLE}")
        story = NOW
        with owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (case.OTHER_TENANT,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'walk-elsewhere',"
                        " 'Another Campus (synthetic)', true)",
                        (case.OTHER_TENANT,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Elsewhere Desk', crypt(%s, gen_salt('bf')))",
                        (case.OTHER_TENANT, case.ELSEWHERE, case.PASSWORD))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Walk On-Call', crypt(%s, gen_salt('bf')))",
                        (T1, case.ONCALL, case.PASSWORD))
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE "
                        "tenant_id = %s", (living.CAMPUS_TZ, T1))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, case.ONCALL))
            for ref, phone in case.PHONE.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                    "%s,%s)", (T1, ref, case.OPENER,
                               story - timedelta(days=30),
                               story - timedelta(hours=1), story))
                for channel, endpoint in (("sms", phone),
                                          ("email", case.MAIL[ref])):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)", (T1, ref, channel, endpoint,
                                   story - timedelta(hours=1), story))

    @classmethod
    def _undo_logins(cls):
        """After the last step: the two logins the fixture made are undone,
        so the cluster is as the template left it (db_util's fingerprint)."""
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename IN (%s, %s)",
                    (case.APP_ROLE, case.READ_ROLE))
                owner.execute(f"DROP OWNED BY {case.READ_ROLE}")
                owner.execute(f"DROP ROLE {case.READ_ROLE}")
                owner.execute(f"ALTER ROLE {case.APP_ROLE} NOLOGIN "
                              "PASSWORD NULL")
        except psycopg.Error as exc:
            print(f"completion walk: the logins were not undone ({exc!r}); "
                  "the next class rebuilds the container", file=sys.stderr)

    @staticmethod
    def _restore(env):
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def tearDownClass(cls):
        rows = []
        for method, state, why in cls.outcomes:
            step, what, logins, screen = STEPS[method]
            rows.append((step, what, state, logins, screen, why))
        arrangement = (
            "the API and the worker connect as the application's own login "
            "(spine_app: no superuser, no row-security bypass, row security "
            "binding); until #482 lands they share that one login. Steps "
            "1.3 and 0z record what refuses under it. The steps print in the "
            "order they ran; step 0z, the burst, runs last so its crowd of "
            "cards cannot touch the case, and the NOT BUILT probes run after "
            "the proof. Each NOT BUILT step's whole traceback is in the run's "
            "log.")
        case.write(case.render(rows, arrangement))

    # ── the report reads each step's own result ────────────────────────────
    def run(self, result=None):
        result = super().run(result)
        if result is None:
            return result
        mine = self._testMethodName
        method = getattr(type(self), mine)
        state = "WALKED"
        if any(t is self for t, _ in result.expectedFailures):
            state = f"NOT BUILT {case.issue_of(method.__doc__)}"
        elif any(t is self for t in result.unexpectedSuccesses):
            state = ("BUILT, BUT STILL MARKED (unexpected success: remove "
                     f"the mark of {case.issue_of(method.__doc__)})")
        elif any(t is self for t, _ in result.failures + result.errors):
            state = "FAILED (no owning issue)"
        elif mine in REFUSALS:
            state = "REFUSED AS EXPECTED"
        why = ""
        for t, tb in result.expectedFailures + result.failures + \
                result.errors:
            if t is self:
                # the whole traceback in the log, so a reader can see that
                # a NOT BUILT step fails for the reason its mark names
                print(f"\n--- {state}: {mine}\n{tb}", file=sys.stderr)
                lines = [ln.strip() for ln in tb.strip().splitlines()
                         if ln.strip()]
                why = lines[-1][:240] if lines else ""
        if mine in STEPS:
            type(self).outcomes.append((mine, state, why))
        return result

    # ── seams ─────────────────────────────────────────────────────────────
    def mind(self):
        """The scripted model: every card is the opener's access problem."""
        release = self.release

        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": case.OPENER, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, so_far, **_kw:
                f"prompt for {step}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(APP_DSN, autocommit=True)))

    def beat(self, *, wire=None, errors_ok=False):
        """ONE beat of the real worker, on the application's login: the
        scripted model, both stand-in wires, the local authority (signing,
        and pinned for the terminal), the campus's real window, the fixed
        clock."""
        out = worker.beat(self.machine, tenant_id=T1,
                          adapter=wire or self.carrier,
                          email_adapter=self.mail, understanding=self.mind(),
                          sign=self.sign, trusted_ca_pem=self.ca,
                          window_at=self.window, now=NOW)
        if not errors_ok:
            self.assertEqual(out["errors"], {}, out)
        return out

    def seat(self, handle, tenant=T1):
        """Her own client, signed in with her own seat on her own campus."""
        key = (handle, tenant)
        if key not in self.sessions:
            client = self.TestClient(self.app)
            self.addClassCleanup(client.close)
            before = os.environ["SPINE_TENANT_ID"]
            os.environ["SPINE_TENANT_ID"] = tenant
            try:
                r = client.post("/api/console/session/login",
                                json={"handle": handle,
                                      "password": case.PASSWORD})
                self.assertEqual(r.status_code, 200, r.text)
                who = client.get("/api/console/session/whoami")
                self.assertEqual(who.status_code, 200, who.text)
                self.assertEqual((who.json()["handle"],
                                  who.json()["tenant_id"]), (handle, tenant))
            finally:
                os.environ["SPINE_TENANT_ID"] = before
            type(self).sessions[key] = client
        return self.sessions[key]

    def page(self, receipt, client=None):
        """Her page, as served to her receipt."""
        r = (client or self.member).get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn(receipt, r.text, "her page carries her receipt")
        return page_words(r.text)

    def read(self, sql, *params):
        """The walk's own read, on the read-only login."""
        return self.reader.execute(sql, params).fetchall()

    def notice_of(self, card):
        """The draft's id, which the operator's case room shows her (the
        walk's own read: the screen is not driven)."""
        rows = self.read("SELECT notice_id::text, state FROM spine.notices "
                         "WHERE tenant_id = %s AND card_id = %s "
                         "ORDER BY created_at", T1, card)
        return rows

    def tuple_of(self, card):
        return self.read("SELECT base, resolve, protect FROM spine.cards "
                         "WHERE tenant_id = %s AND card_id = %s", T1, card)[0]

    @classmethod
    def authority(cls):
        """The local timestamp authority (openssl): its signer, its CA as
        bytes and as the file the stranger is handed. Kept for the class."""
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-walk-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        with open(ca_path, "rb") as f:
            return sign, f.read(), ca_path

    def api(self):
        from packages.spine.api import app as api
        return api

    def pages_of(self, card):
        """The page ids written for a card (the dispatch list shows them to
        the on-call; the walk's own read ties a page to its card)."""
        return [p for (p,) in self.read(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND card_id = %s ORDER BY sent_at", T1, card)]

    def need(self, *keys):
        missing = [k for k in keys if k not in self.case]
        if missing:
            self.fail(f"an earlier step did not leave {missing}: this step "
                      "cannot run")
        return [self.case[k] for k in keys]

    # ── 0 · WHO CONNECTS AS WHAT ──────────────────────────────────────────
    def test_00_who_connects_as_what(self):
        self.assertTrue(self.owner_closed,
                        "the owner's seeding connection is still open")
        # the API's only database connection is the one its environment
        # names: the application's own login
        api = conninfo_to_dict(os.environ["SPINE_DATABASE_URL"])
        self.assertEqual(api["user"], case.APP_ROLE)
        self.assertNotIn("postgres", (api["user"], api.get("password")))
        for conn, who in ((self.machine, case.APP_ROLE),
                          (self.reader, case.READ_ROLE)):
            user, sup, bypass = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls FROM "
                "pg_roles r WHERE r.rolname = current_user").fetchone()
            self.assertEqual((user, sup, bypass), (who, False, False))
        owns = self.machine.execute(
            "SELECT count(*) FROM pg_class c JOIN pg_roles r ON "
            "r.oid = c.relowner WHERE r.rolname = current_user").fetchone()[0]
        self.assertEqual(owns, 0, "the application's login owns a relation")
        # row security binds it: without the campus's context it sees no
        # campus at all; with it, its own campus only
        with psycopg.connect(APP_DSN, autocommit=True) as bare:
            self.assertEqual(bare.execute(
                "SELECT count(*) FROM spine.tenants").fetchone()[0], 0)
        self.assertEqual(self.machine.execute(
            "SELECT array_agg(tenant_id::text) FROM spine.tenants"
        ).fetchone()[0], [T1])
        # the walk's reader writes nothing
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.reader.execute("DELETE FROM spine.cards WHERE false")
        # the member holds no session
        self.assertEqual(dict(self.member.cookies), {})
        # each operator: her own seat, her own campus
        for handle in (case.APPROVER, case.DISPATCHER, case.ASSIGNEE,
                       case.ONCALL):
            self.seat(handle)

    # ── 1 · REPORT TO PROOF ───────────────────────────────────────────────
    def test_11_the_member_reports_an_access_problem_by_web(self):
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.MEMBER, "content_text": OPENER_TEXT})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        self.assertFalse(got["emergency_redirect"])
        self.assertTrue(got["receipt"], "her receipt carries no key")
        self.case.update(a_card=got["card_id"], a_report=got["report_id"],
                         a_receipt=got["receipt"])
        said = self.page(got["receipt"])
        self.assertIn(f"{door.DRAFTS['received']} {door.NOT_SEATED}", said)

    def test_12_the_worker_understands_routes_and_drafts(self):
        card, receipt = self.need("a_card", "a_receipt")
        out = self.beat()
        self.assertGreaterEqual(out["understanding"]["understood"], 1, out)
        # her page names the place and the role that has it; at the fixed
        # clock the campus window is after hours, so routing hands it on
        # past the doors desk (0032's backup_to edge)
        pattern = re.escape(door.SEATED["routed"]).replace(
            re.escape("{place}"), re.escape(case.PLACE)).replace(
            re.escape("{owner role}"), "(.+)")
        said = [m.group(1) for m in map(re.compile(pattern).fullmatch,
                                       self.page(receipt)) if m]
        self.assertEqual(said, [case.AFTER_HOURS_ROLE],
                         "her page does not say who has her report")
        [(notice, state)] = self.notice_of(card)
        self.assertEqual(state, "draft")
        self.case["a_notice"] = notice

    @unittest.expectedFailure
    def test_13_the_operator_reads_her_queue_in_her_own_session(self):
        """EXPECTED_FAILURE: #464 the application's login is the reduced
        reader's grantee, so the console's reads answer under it.
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        card, notice = self.need("a_card", "a_notice")
        desk = self.seat(case.APPROVER)
        queue = desk.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertIn(card, [row["card_id"] for row in queue.json()["rows"]])
        notices = desk.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(notices.status_code, 200, notices.text)
        self.assertEqual([(n["notice_id"], n["state"]) for n in
                          notices.json()["notices"]], [(notice, "draft")])

    def test_14_a_stranger_cannot_reach_her_report(self):
        report, receipt = self.need("a_report", "a_receipt")
        stranger = self.TestClient(self.app)
        self.addCleanup(stranger.close)
        nowhere = stranger.get("/r/" + "A" * 43)
        self.assertEqual(nowhere.status_code, 404)
        for guess in (report, door.token(case.OTHER_TENANT, report)):
            r = stranger.get(f"/r/{guess}")
            self.assertEqual((r.status_code, r.text),
                             (404, nowhere.text),
                             "a stranger opened her page")
            contest = stranger.post("/api/reports", json={
                "content_text": "this was handled wrongly",
                "appeal": {"receipt": guess}})
            self.assertEqual((contest.status_code, contest.text),
                             (404, nowhere.text),
                             "a stranger contested her report")
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s",
            T1)[0][0], 0, "a refused contest was written")
        # another report's receipt opens that report, never hers
        other = stranger.post("/api/reports", json={
            "reporter_ref": "walk-passerby@example.edu",
            "content_text": "Is the Aspen west entrance open today?"})
        self.assertEqual(other.status_code, 200, other.text)
        theirs = stranger.get(f"/r/{other.json()['receipt']}")
        self.assertEqual(theirs.status_code, 200)
        routed = door.SEATED["routed"].replace("{place}", case.PLACE)
        self.assertNotIn(routed.split(" has been")[0], theirs.text,
                         "another report's receipt opened her report")
        self.case["passerby_card"] = other.json()["card_id"]

    def test_15_no_session_a_forged_session_and_another_campus_are_refused(
            self):
        notice, = self.need("a_notice")
        act = f"/api/console/notices/{notice}/approve"
        body = {"reason": "the people who use this entrance must be told"}
        nobody = self.TestClient(self.app)
        self.addCleanup(nobody.close)
        self.assertEqual(nobody.post(act, json=body).status_code, 401)
        forged = self.TestClient(self.app)
        self.addCleanup(forged.close)
        real = self.seat(case.APPROVER).cookies
        for name, value in real.items():
            forged.cookies.set(name, value[:-4] + (
                "AAAA" if not value.endswith("AAAA") else "BBBB"))
        self.assertEqual(forged.post(act, json=body).status_code, 401)
        elsewhere = self.seat(case.ELSEWHERE, case.OTHER_TENANT)
        self.assertEqual(elsewhere.post(act, json=body).status_code, 401)
        self.assertEqual(self.notice_of(self.case["a_card"])[0][1], "draft",
                         "a refused approval moved the notice")

    def test_16_the_dispatcher_assigns_and_the_assignee_acknowledges(self):
        card, = self.need("a_card")
        assigned = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": case.ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        self.assertEqual(assigned.json().get("assigned_by"), case.DISPATCHER,
                         assigned.text)
        acked = self.seat(case.ASSIGNEE).post(
            f"/api/console/assignments/"
            f"{assigned.json()['assignment_id']}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(self.tuple_of(card)[1], "acknowledged")

    def test_17_the_approver_approves_and_each_fate_is_recorded(self):
        card, notice = self.need("a_card", "a_notice")
        r = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people who use this entrance must be told"})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        # each phone, at the stand-in carrier
        self.assertEqual(len(self.carrier.phone(case.PHONE[case.HARMED])), 1,
                         "the person in harm's way was not reached once")
        self.assertEqual(self.carrier.phone(case.PHONE[case.REFUSED]), [])
        self.assertEqual(self.carrier.phone(case.PHONE[case.STOPPED]), [],
                         "the resident who said STOP was texted")
        self.case["a_text"] = self.carrier.phone(case.PHONE[case.HARMED])[0]
        # each fate as the record holds it
        # each fate as the record holds it (the walk's own read: the
        # operator's read of it is step 1.3's, which #464 holds)
        fates = {m: (s, d) for m, s, d in self.read(
            "SELECT recipient_ref, state, detail FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.case["a_fates"] = fates
        self.assertEqual(fates.get(case.HARMED), ("gateway_accepted", None),
                         fates)
        self.assertEqual(fates.get(case.REFUSED),
                         ("failed", "the carrier refused this number"), fates)
        self.assertEqual(fates.get(case.STOPPED),
                         ("endpoint_suppressed", "opted_out"), fates)

    def test_18_a_correction_reaches_the_person_harmed(self):
        card, notice = self.need("a_card", "a_notice")
        desk = self.seat(case.APPROVER)
        ledger = desk.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        approved = [e["event_id"] for e in ledger.json()["entries"]
                    if e["literal"] == "notice.approved"][0]
        corrected = desk.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice sent people to the west door while its "
                      "opener was still dead",
            "corrects_event_id": approved, "corrects_notice_id": notice,
            "harmed_recipients": [case.HARMED]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        self.beat()
        sealed = [e["event_id"] for e in desk.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"]
        self.assertEqual(len(sealed), 1)
        confessed = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/confessions", json={
                "correction_event_id": sealed[0],
                "expiry": (datetime.now(timezone.utc)
                           + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        before = len(self.carrier.phone(case.PHONE[case.HARMED]))
        self.beat()
        held = self.carrier.phone(case.PHONE[case.HARMED])
        self.assertEqual(len(held), before + 1,
                         "the apology did not reach the person harmed")
        self.assertNotEqual(held[-1], self.case["a_text"])

    def test_19_the_work_is_closed_and_verified_and_the_card_resolves(self):
        card, notice, receipt = self.need("a_card", "a_notice", "a_receipt")
        desk = self.seat(case.APPROVER)
        for live, state in self.notice_of(card):
            if state in ("notice_active", "dispatching"):
                ended = desk.post(f"/api/console/notices/{live}/resolve",
                                  json={"reason": "the opener works again; "
                                                  "the notice is over"})
                self.assertEqual(ended.status_code, 200, ended.text)
        [(wo,)] = self.read("SELECT wo_id::text FROM spine.work_orders WHERE "
                            "tenant_id = %s AND card_id = %s", T1, card)
        closed = self.seat(case.ASSIGNEE).post(
            f"/api/console/work-orders/{wo}/close", json={"cause": "done"})
        self.assertEqual(closed.status_code, 200, closed.text)
        stale = desk.get("/api/console/stale")
        self.assertEqual(stale.status_code, 200, stale.text)
        for task in stale.json()["tasks"]:
            if task["card_id"] == card:
                r = desk.post(f"/api/console/stale/{task['task_id']}/resolve",
                              json={"reason": "assigned and acknowledged"})
                self.assertEqual(r.status_code, 200, r.text)
        attested = self.seat(case.ASSIGNEE).post(
            f"/api/console/cards/{card}/attest-verification", json={
                "reason_code": "affected_people_unreachable",
                "evidence": "the opener opened the Aspen west door five "
                            "times in a row",
                "override_reason": "a web reporter cannot be asked whether "
                                   "the fix held"})
        self.assertEqual(attested.status_code, 200, attested.text)
        out = self.beat()
        self.assertEqual(self.tuple_of(card),
                         ("resolved", "verified_resolved", "protect_complete"),
                         out)
        closed_words = door.SEATED["closed_verified"].replace(
            "{place}", case.PLACE)
        self.assertIn(closed_words, self.page(receipt))

    # ── 2 · EMERGENCY ─────────────────────────────────────────────────────
    def test_21_danger_words_by_web_put_911_first_and_hold_the_card(self):
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.WITNESS, "content_text": WEB_DANGER})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        self.assertTrue(got["emergency_redirect"],
                        "danger words by web did not put 911 first")
        self.case.update(b_card=got["card_id"], b_report=got["report_id"],
                         b_receipt=got["receipt"])
        self.assertEqual(self.tuple_of(got["card_id"])[0], "received")
        said = self.page(got["receipt"])
        self.assertEqual(said[0], ride_back.SAFETY,
                         "her page does not lead with the 911 line")
        # the surface showed her the 911 guidance: its own seal, once
        sealed = self.member.post(
            f"/api/reports/{got['report_id']}/deflection-rendered",
            json={"render_token": got["render_token"]})
        self.assertEqual(sealed.json(), {"sealed": True,
                                         "already_sealed": False})
        self.assertEqual(self.read(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", T1, got["card_id"])[0][0], "contact_attempted",
            "the card is not held for a human")

    def test_22_danger_words_by_text_put_911_first_and_hold_the_card(self):
        r = self.member.post("/webhooks/sms/inbound", json={
            "from_number": case.TEXTER, "body": TEXT_DANGER})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"], r.text)
        self.assertTrue(r.json()["reply"].startswith(
            self.api().SMS_EMERGENCY_REDIRECT), r.json()["reply"])
        # the card her text opened: shown on the holds screen, which the
        # walk does not drive (the walk's own read)
        [(card,)] = self.read(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND reporter_ref = %s AND source_channel = 'member_sms'",
            T1, case.TEXTER)
        self.case["c_card"] = card
        self.assertEqual(self.read(
            "SELECT base, overlay FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", T1, card)[0], ("received", "engaged"),
            "the texted card is not held")

    def test_23_a_named_human_confirms_each_handoff(self):
        b, c = self.need("b_card", "c_card")
        desk = self.seat(case.APPROVER)
        why = {"reason": "called back; she is on the line with 911"}
        confirmed = desk.post(f"/api/console/cards/{b}/handoff-confirmed",
                              json=why)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(confirmed.json()["by"], case.APPROVER)
        early = desk.post(f"/api/console/cards/{c}/handoff-confirmed",
                          json=why)
        self.assertEqual(early.status_code, 409,
                         "a texted card's handoff was confirmed before any "
                         "human attempted contact")
        tried = desk.post(f"/api/console/cards/{c}/contact-attempted",
                          json={"reason": "called the number that texted"})
        self.assertEqual(tried.status_code, 200, tried.text)
        confirmed = desk.post(f"/api/console/cards/{c}/handoff-confirmed",
                              json=why)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        for card in (b, c):
            self.assertEqual(self.read(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND "
                "card_id = %s", T1, card)[0][0], "handoff_confirmed")
        self.beat()
        for card in (b, c):
            self.assertEqual(self.tuple_of(card)[0], "active",
                             "a handed-off card was not carried on")

    def test_24_the_page_reaches_the_on_call_person(self):
        b, c = self.need("b_card", "c_card")
        pages = self.pages_of(b) + self.pages_of(c)
        self.assertTrue(pages, "no page was ever written for either "
                               "emergency card")
        held = self.carrier.phone(case.PAGER)
        reached = [p for p in pages if any(p in body for body in held)]
        self.assertTrue(reached, "no emergency card's page reached the "
                                 "on-call person's pager")
        kinds = self.read("SELECT subject_kind, subject_id::text FROM "
                          "spine.pages WHERE tenant_id = %s AND page_id = %s",
                          T1, reached[0])
        print(f"\n--- step 2.4: the page that reached the pager: {kinds}",
              file=sys.stderr)
        oncall = self.seat(case.ONCALL)
        lane = oncall.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        self.assertIn(reached[0], [p["page_id"] for p in lane.json()["pages"]])
        acked = oncall.post(f"/api/console/pages/{reached[0]}/acknowledge",
                            json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(acked.json()["acknowledged_by"], case.ONCALL)

    # ── 3 · RETURN ────────────────────────────────────────────────────────
    def test_30_she_returns_on_another_client_after_the_process_restarts(
            self):
        card, receipt = self.need("a_card", "a_receipt")
        here = self.member.get(f"/r/{receipt}")
        process = subprocess.run(
            [sys.executable, "-c", _ANOTHER_PROCESS, receipt],
            cwd=case.REPO, capture_output=True, text=True, timeout=300,
            env={"PATH": os.environ["PATH"],
                 "PYTHONDONTWRITEBYTECODE": "1",
                 "SPINE_DATABASE_URL": APP_DSN, "SPINE_TENANT_ID": T1,
                 "SPINE_SESSION_SECRET": os.environ["SPINE_SESSION_SECRET"]})
        self.assertEqual(process.returncode, 0, process.stderr[-2000:])
        there = json.loads(process.stdout.strip().splitlines()[-1])
        self.assertEqual((there["status"], there["text"]),
                         (200, here.text),
                         "her page in a restarted process is not the page "
                         "her report's record gives")
        base = self.tuple_of(card)[0]
        key = door.BASE_KEY.get(base) or "routed"
        sentence = door.SEATED.get(key, "").replace("{place}", case.PLACE)
        self.assertIn(sentence.split("{")[0].strip(),
                      " ".join(page_words(there["text"])),
                      f"her page does not say what the record holds ({base})")

    # ── 4 · APPEAL ────────────────────────────────────────────────────────
    def test_40_she_appeals_and_the_holder_answers_on_her_page(self):
        card, receipt = self.need("a_card", "a_receipt")
        filed = self.member.post(
            f"/r/{receipt}", content="why=The+opener+failed+again+the+"
            "next+morning%3B+this+was+closed+too+soon.",
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(filed.status_code, 200, filed.text)
        said = self.page(receipt)
        self.assertEqual(said[2], f"{appeal.HELD} {door.NOT_SEATED}",
                         "her page does not lead with her contest")
        # the desk's list of open appeals names the seat that holds hers;
        # that seat answers in her own session. (Which seat the product
        # names is step 4b's question, #651: today it is the card's live
        # assignee, the seat whose handling she contests.)
        open_ = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(open_.status_code, 200, open_.text)
        mine = [a for a in open_.json()["appeals"]
                if a.get("card_id") == card]
        self.assertEqual(len(mine), 1, open_.json())
        self.assertIn(mine[0].get("held_by"),
                      (case.APPROVER, case.DISPATCHER, case.ASSIGNEE,
                       case.ONCALL), "no seat of this campus holds it")
        self.case["a_holder"] = mine[0]["held_by"]
        holder = self.seat(mine[0]["held_by"])
        answer = holder.post(
            f"/api/console/appeals/{mine[0]['appeal_id']}/answer",
            json={"outcome": "covered",
                  "reason": "the desk reopened the work at the west door"})
        self.assertEqual(answer.status_code, 200, answer.text)
        told = " ".join(self.page(receipt))
        self.assertIn(appeal.HELD + " " + appeal.ANSWERED.format(
            outcome="").split(":")[0], told,
            "her page does not show the holder's answer")
        self.case["a_appeal"] = mine[0]["appeal_id"]

    # ── 6 · FALLBACK ──────────────────────────────────────────────────────
    def test_60_the_assignee_never_answers_and_the_work_is_handed_on(self):
        card, = self.need("b_card")
        dispatcher = self.seat(case.DISPATCHER)
        handed = dispatcher.post(f"/api/console/cards/{card}/assign", json={
            "assignee_ref": case.ASSIGNEE, "ack_minutes": 1})
        self.assertEqual(handed.status_code, 200, handed.text)
        first = handed.json()["assignment_id"]
        # nobody answers; the walk waits on the database's own clock
        deadline = time.monotonic() + 150
        while True:
            [(past,)] = self.read(
                "SELECT now() > ack_deadline FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s", T1, first)
            if past or time.monotonic() > deadline:
                break
            time.sleep(2)
        self.assertTrue(past, "the assignment's clock never ran out")
        held = len(self.carrier.phone(case.PAGER))
        out = self.beat()
        self.assertEqual(out["stale"]["ack_tasks"], 1, out["stale"])
        new = self.carrier.phone(case.PAGER)[held:]
        self.assertEqual(len(new), 1, "the on-call was not paged once")
        [page] = re.findall(r"ref ([0-9a-f-]{36})", new[0])
        oncall = self.seat(case.ONCALL)
        acked = oncall.post(f"/api/console/pages/{page}/acknowledge",
                            json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        moved = dispatcher.post(
            f"/api/console/assignments/{first}/reassign",
            json={"assignee_ref": case.APPROVER, "ack_minutes": 30,
                  "reason": "no answer from the assigned seat in its minute"})
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json()["reassigned_by"], case.DISPATCHER)
        took = self.seat(case.APPROVER).post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(took.status_code, 200, took.text)

    # ── RECOVERY ──────────────────────────────────────────────────────────
    def test_65_a_worker_killed_mid_pass_and_a_lost_database_lose_nothing(
            self):
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.MAIL[case.HARMED],
            "content_text": "The Aspen west door opener is dead again this "
                            "morning."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.case["d_card"] = card
        before = list(self.carrier.sent)
        dying = subprocess.run(
            [sys.executable, "-c", _DIES_MID_PASS, APP_DSN, T1],
            cwd=case.REPO, capture_output=True, text=True, timeout=300,
            env={"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(dying.returncode, -signal.SIGKILL, dying.stderr)
        self.assertEqual(self.tuple_of(card)[0], "understanding")
        # every connection the application's login holds is cut, the way a
        # database restart cuts them (the stand-in the report names)
        with psycopg.connect(APP_DSN, autocommit=True) as cutter:
            cutter.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = current_user AND pid <> pg_backend_pid()")
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                        now=NOW)
        # the worker reconnects as `run_forever` does, and carries on
        type(self).machine = worker._connect(APP_DSN, T1)
        self.addClassCleanup(self.machine.close)
        for _ in range(100):
            if not self.read("SELECT 1 FROM pg_locks WHERE "
                             "locktype = 'advisory'"):
                break
            time.sleep(0.1)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(self.tuple_of(card)[0], "active")
        self.assertEqual(len(self.notice_of(card)), 1)
        # nothing lost: every report the evening filed has a card the
        # machine has moved past its first state
        stuck = self.read(
            "SELECT c.card_id::text, c.base FROM spine.cards c WHERE "
            "c.tenant_id = %s AND c.base IN ('received', 'understanding')",
            T1)
        self.assertEqual(stuck, [], "a report was left behind")
        # nothing sent twice: no phone holds one message twice
        sent = [(e, b) for e, b, _ in self.carrier.sent]
        self.assertEqual(len(sent), len(set(sent)),
                         "a phone received the same message twice")
        self.assertEqual(self.carrier.sent[:len(before)], before)

    # ── 7 · PROOF ─────────────────────────────────────────────────────────
    def test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one(
            self):
        card, = self.need("a_card")
        self.beat()
        served = self.seat(case.APPROVER).get(
            f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        [(seq, head)] = self.read("SELECT head_seq, head_hash FROM "
                                  "spine.chain_state WHERE tenant_id = %s",
                                  T1)
        work = tempfile.mkdtemp(prefix="libration-walk-stranger-")
        self.addCleanup(shutil.rmtree, work, True)
        # the stranger holds exactly three things: the file, the CA, the head
        held = os.path.join(work, "export.json")
        with open(held, "wb") as f:
            f.write(served.content)
        argv = [sys.executable, VERIFIER, held, "--ca", self.ca_path,
                "--head", f"{seq}:{bytes(head).hex()}"]
        green = subprocess.run(argv, capture_output=True, text=True,
                               timeout=600, env={"PATH": os.environ["PATH"]})
        self.assertEqual(green.returncode, 0, green.stdout + green.stderr)
        self.assertTrue(green.stdout.startswith("GREEN:"), green.stdout)
        bundle = json.loads(served.content)
        [first] = [e for e in bundle["events"] if e["card_id"] == card
                   and e["literal"] == "report.received"]
        self.assertEqual(first["actor_ref"], case.MEMBER)
        first["actor_ref"] = case.WITNESS
        with open(held, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        red = subprocess.run(argv, capture_output=True, text=True,
                             timeout=600, env={"PATH": os.environ["PATH"]})
        self.assertEqual(red.returncode, 1, red.stdout + red.stderr)
        self.assertTrue(red.stdout.startswith("RED [canonical]"), red.stdout)

    # ── WHAT THE PRODUCT HAS NOT BUILT (run after the proof) ──────────────
    @unittest.expectedFailure
    def test_81_a_carrier_message_delivered_twice_is_applied_once(self):
        """EXPECTED_FAILURE: #486 inbound SMS is deduplicated by the
        carrier's message identity.
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        text = "The Aspen west door opener is jammed half open."
        message = {"from_number": case.TEXTER, "body": text,
                   "message_sid": "SM0000000000000000000000000walk01"}
        first = self.member.post("/webhooks/sms/inbound", json=message)
        again = self.member.post("/webhooks/sms/inbound", json=message)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual((again.status_code, again.json()),
                         (200, first.json()))
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND "
            "content_text = %s", T1, text)[0][0], 1)

    @unittest.expectedFailure
    def test_82_an_operator_act_sent_twice_is_applied_once(self):
        """EXPECTED_FAILURE: #619 six triage acts carry a command id and
        answer a repeat with the recorded outcome.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        desk = self.seat(case.APPROVER)
        tasks = desk.get("/api/console/stale")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        self.assertTrue(tasks.json()["tasks"], "no open clock to answer")
        task = tasks.json()["tasks"][0]["task_id"]
        act = {"reason": "answered at the desk",
               "command_id": "6f1c2d3e-0000-4000-8000-00000000a001"}
        first = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        again = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual((again.status_code, again.json()),
                         (200, first.json()),
                         "a repeat of one act did not answer its outcome")

    @unittest.expectedFailure
    def test_83_an_approval_made_stale_by_changed_words_is_refused(self):
        """EXPECTED_FAILURE: #493 approval binds the exact artifact the
        approver reviewed.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/compose.py
        """
        card, = self.need("d_card")
        [(notice, state)] = self.notice_of(card)
        self.assertEqual(state, "draft")
        approver = self.seat(case.APPROVER)
        reviewed = approver.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(reviewed.status_code, 200, reviewed.text)
        typed = self.seat(case.DISPATCHER).post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": "Use the east entrance until the opener is fixed."})
        self.assertEqual(typed.status_code, 200, typed.text)
        signed = approver.post(f"/api/console/notices/{notice}/approve",
                               json={"reason": "reviewed and approved"})
        self.assertEqual(signed.status_code, 409,
                         "an approval was taken over words its approver "
                         "never reviewed")

    @unittest.expectedFailure
    def test_84_only_a_seat_with_the_approval_right_approves(self):
        """EXPECTED_FAILURE: #636 only a seat holding the approval right
        approves a notice.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card, = self.need("b_card")
        drafts = [n for n, s in self.notice_of(card) if s == "draft"]
        self.assertTrue(drafts, "no draft on card B to approve")
        signed = self.seat(case.ASSIGNEE).post(
            f"/api/console/notices/{drafts[0]}/approve",
            json={"reason": "approving from the assignee's seat"})
        self.assertEqual(signed.status_code, 403,
                         "a seat with no approval right approved a notice")

    @unittest.expectedFailure
    def test_85_only_the_holder_answers_an_appeal(self):
        """EXPECTED_FAILURE: #651 only the seat that holds an appeal
        answers it.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        card, receipt = self.need("b_card", "b_receipt")
        filed = self.member.post("/api/reports", json={
            "content_text": "Nobody came to the west door for an hour.",
            "appeal": {"receipt": receipt}})
        self.assertEqual(filed.status_code, 200, filed.text)
        # B's work was handed on to the approver's seat (step 6), so the
        # contest is of that seat's handling: it must not hold it
        listed = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        [held] = [a["held_by"] for a in listed.json()["appeals"]
                  if a["appeal_id"] == filed.json()["appeal_id"]]
        self.assertNotEqual(held, case.APPROVER,
                            "the contested seat holds the contest of its "
                            "own handling")
        answered = self.seat(case.DISPATCHER).post(
            f"/api/console/appeals/{filed.json()['appeal_id']}/answer",
            json={"outcome": "covered", "reason": "answered by the dispatcher"})
        self.assertIn(answered.status_code, (403, 409),
                      "a seat that does not hold the appeal answered it")

    @unittest.expectedFailure
    def test_86_a_notice_expiring_during_dispatch_leaves_a_follow_up(self):
        """EXPECTED_FAILURE: #483 an expired dispatch leaves a human
        follow-up with reason dispatch_expired.
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        """
        card, = self.need("d_card")
        desk = self.seat(case.APPROVER)
        [(notice, state)] = self.notice_of(card)[:1]
        if state == "draft":
            r = desk.post(f"/api/console/notices/{notice}/approve",
                          json={"reason": "the people at the door must know"})
            self.assertEqual(r.status_code, 200, r.text)
        self.beat()      # sends it, and seals its approval into the chain
        ledger = desk.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        approved = [e["event_id"] for e in ledger.json()["entries"]
                    if e["literal"] == "notice.approved"]
        self.assertTrue(approved, "card D's approval is not in its ledger")
        approved = approved[0]
        r = desk.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice named the wrong door",
            "corrects_event_id": approved, "corrects_notice_id": notice,
            "harmed_recipients": [case.HARMED]})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        sealed = [e["event_id"] for e in desk.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"]
        self.assertTrue(sealed, "card D's correction was never sealed")
        sealed = sealed[-1]
        expiry = datetime.now(timezone.utc) + timedelta(seconds=20)
        r = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": sealed,
                  "expiry": expiry.isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        # her phone's carrier lingers past the expiry while it sends
        slow = case.Carrier(refuse={case.PHONE[case.REFUSED]},
                            slow=(case.PHONE[case.HARMED], 30))
        self.beat(wire=slow, errors_ok=True)
        while datetime.now(timezone.utc) <= expiry:
            time.sleep(1)
        self.beat()
        # the precondition, so this step can fail only for its promise:
        # the apology's notice did end by its expiry
        states = [st for _n, st in self.notice_of(card)]
        self.assertIn("expired", states, f"no notice on D expired: {states}")
        tasks = desk.get("/api/console/escalations")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        self.assertIn("dispatch_expired", tasks.text,
                      "no follow-up names the expired dispatch")

    # ── 0 · STEP ZERO, LAST: THE BURST ────────────────────────────────────
    @unittest.expectedFailure
    def test_90_step_zero_a_queued_report_drains_under_the_app_login(self):
        """EXPECTED_FAILURE: #510 the drain finishes an overflow row without
        a delete the application's login is not granted.
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        words = "A queued report: the Aspen west door opener beeps and stops."
        for n in range(40):
            r = self.member.post("/api/reports", json={
                "reporter_ref": f"walk-crowd-{n}@example.edu",
                "content_text": (words if n == 39 else
                                 f"Crowd report {n}: the west door is slow.")})
            self.assertEqual(r.status_code, 200, r.text)
            if r.json()["disposition"] == "queued":
                break
        self.assertEqual(r.json()["disposition"], "queued",
                         "the burst never queued a report")
        if n != 39:
            queued = f"Crowd report {n}: the west door is slow."
        else:
            queued = words
        self.case["burst"] = n + 1
        drainer = intake_worker._connect(APP_DSN, T1)
        self.addCleanup(drainer.close)
        deadline = time.monotonic() + 150
        refused = None
        while time.monotonic() < deadline:
            try:
                intake_worker.drain_tick(drainer, tenant_id=T1)
            except psycopg.Error as exc:
                refused = f"{type(exc).__name__}: {exc}"
                break
            if self.read("SELECT 1 FROM spine.reports WHERE tenant_id = %s "
                         "AND content_text = %s", T1, queued):
                break
            time.sleep(3)
        self.assertIsNone(refused, f"the drain was refused: {refused}")
        self.assertTrue(self.read(
            "SELECT 1 FROM spine.reports WHERE tenant_id = %s AND "
            "content_text = %s", T1, queued), "her queued report never "
            "arrived")

if __name__ == "__main__":
    unittest.main()
