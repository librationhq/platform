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
the mark. A step that fails with no owning issue is not marked. Four marks cannot
flip on their issue's landing alone (R4 #486, R5 #619, 4c #635, F #461):
each says so in its mark and its row, and names what the change that lands
its issue must update in the step.

**COMPLETE MEANS ALL OF IT.** The last line of the result says `complete:
yes` only when no step says NOT BUILT or FAILED, no screen a person meets
says NOT PROVED, every floor's row is printed by its program, and every
connection the product opened, counted at connect and by the database, was
the application's own login. Keyboard reach is not walked by any step
today: every screen a step names is listed as NOT PROVED with its owner
(#590, under floor #454), no mark flips it, and until a change gives those
screens a step of their own the walk is not complete, whatever its steps
say.

**A MARK OWNS ONLY ITS PROMISE.** Whatever a NOT BUILT step needs first is
walked by a step of its own before it, and fails there, loudly. Inside a
marked step only `promise(...)`, the unbuilt promise's own assertion, may
fail as the mark's: any other failure there (an act refused, a read gone, a
step before it that left nothing) is taken out of the expected failures and
reported FAILED by `run` below, so a mark never hides a broken behaviour.

**WHO CONNECTS AS WHAT** (asked of the database, not assumed): from the
first line of the fixture to the last step, `walk_case.Logins` asks every
new connection who it is (session_user, current_user, superuser, row-
security bypass, row_security, campuses visible with no campus set),
through every entry psycopg offers (`walk_case.ENTRIES`), and the database
itself counts every login to the class's database (`walk_case.AUDIT`, a
login trigger). `test_99` fails if any connection the product opened (the
API's routes, the worker, the intake worker, the second API process, the
worker processes that die) was not the application's own login `spine_app`
(0116), made a login in this class's own database the way
`db/apply_harness.py:972` does, and if the database counted a login that no
observed entry opened.
Until #482 lands the API and the worker share it. Migrations and seeding:
the owner (`db_util.DSN`), on one connection the fixture closes before the
first step; the class cleanup opens one more after the last step only to
undo the two logins it made. The walk's own reads of the database:
`spine_walk_reader`, a read-only login; each one says where it stands in for
a screen the walk does not drive.

**THE CASE** (the fewest cards the promises allow): card A, the member's
access problem at the Aspen west door opener (journeys 1, 3, 4, 5 and 7);
card B, danger words by web at the same door (journeys 2 and 6, and the
#651 probe); card C, danger words by text (journey 2); card D, the card a
worker dies on twice, in understanding and in dispatch, and whose apology
expires in flight (the recoveries, and 5.2); the report filed just before
the database restarts (8c); card E, a draft for the #493 probe; and, last,
the burst that step 0 needs.

**ORDER.** The steps run in the order of their method names. The probes of
steps the product has not built run after the proof (steps 8x and 9x): on
main each would change the case if the product let it through.

**THE RESULT** is printed at the end of the run and kept as a file when
`WALK_REPORT` names one: on a named main commit, `WALK_REPORT=<folder>
python -m unittest packages.spine.tests.test_completion_walk` from a
checkout of that commit writes `completion-walk-<commit>.md` there. Nothing
on main runs this module for a commit whose own change needed only the fast
checks.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

import psycopg
from psycopg.conninfo import conninfo_to_dict

from packages.spine import appeal, ride_back, worker
from packages.spine.api import receipt_door as door
from packages.spine.console import queue as console_queue
from packages.spine.intake import worker as intake_worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests import walk_case as case
from packages.spine.tests.test_third_party_verifier import VERIFIER
from packages.spine.understand.health_store import DbProviderHealth
from packages.spine.window import assemble_window

T1 = db_util.TENANT
NOW = living.NOW
OWNER = conninfo_to_dict(db_util.DSN)["user"]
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

#: The second API process: a new interpreter, the app freshly imported,
#: another client; every connection it opens is asked who it is.
_ANOTHER_PROCESS = """
import json, sys
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
from fastapi.testclient import TestClient
from packages.spine.api.app import app
with TestClient(app) as client:
    r = client.get("/r/" + sys.argv[1])
print("WALK-PAGE " + json.dumps({"status": r.status_code, "text": r.text}),
      flush=True)
"""

#: A worker process that dies mid-pass on the application's login: the
#: scripted model's first call SIGKILLs its own process, after the pass took
#: the card off `received` and before anything was sealed
#: (`test_journey_4_maintainer_recovers.py`'s witness, on the app's login).
_DIES_IN_UNDERSTANDING = """
import os, signal, sys
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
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
print("WALK-SURVIVED", flush=True)
"""

#: A worker process that dies DURING DISPATCH, with a send in flight: its
#: beat is the walk's own (the same carrier list, the same mail wire, the
#: local authority, the campus window, the fixed clock), and the carrier
#: SIGKILLs it after taking the message for the person in harm's way and
#: before answering, so her row is left `sending` and the rest `queued`.
_DIES_IN_DISPATCH = """
import sys
from datetime import datetime
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
from packages.spine import worker
from packages.spine.window import assemble_window
dsn, tenant, carrier, mail, tsa, now = sys.argv[1:7]
conn = worker._connect(dsn, tenant)
window, _why = assemble_window(conn, tenant_id=tenant)
sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
with open(tsa + "/ca.crt", "rb") as f:
    ca = f.read()
worker.beat(conn, tenant_id=tenant,
            adapter=case.Carrier(carrier, refuse={case.PHONE[case.REFUSED]},
                                 die_on=case.PHONE[case.HARMED]),
            email_adapter=case.Mail(mail), sign=sign, trusted_ca_pem=ca,
            window_at=window, now=datetime.fromisoformat(now))
print("WALK-SURVIVED", flush=True)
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


def _chain(exc):
    """An error, the errors it groups, and their causes, in order."""
    seen, todo = [], [exc]
    while todo:
        e = todo.pop(0)
        if e is None or any(e is s for s in seen):
            continue
        seen.append(e)
        todo += list(getattr(e, "exceptions", ())) + [e.__cause__,
                                                     e.__context__]
    return seen


class Unbuilt(AssertionError):
    """The one failure a NOT BUILT step's mark owns: its promise."""


#: Each step's row: method -> (step, what was driven and where it was read).
#: The state and the logins come from the run itself.
STEPS = {
    "test_00_who_connects_as_what": (
        "0", "who connects as what at the start, asked of the database at "
        "connect: the owner's one seeding connection, closed before step 1; "
        "the worker's and the API's connections; the walk's reader (read "
        "only); the member holds no cookie; each of four seats signs in on "
        "her own campus and whoami names her"),
    "test_01_the_screens_the_result_names_are_the_ones_on_main": (
        "0s", "the screens the result names exist under web/src and call the "
        "routes their steps act through; the API-served pages are routes of "
        "the app; the acts the result calls screenless are called by no "
        "file under web/src"),
    "test_11_the_member_reports_an_access_problem_by_web": (
        "1.1", "report to proof: she reports the opener through "
        "POST /api/reports (card A); the door's answer flags no emergency; "
        "her receipt opens her page, read as served"),
    "test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it": (
        "1.2", "report to proof: one worker beat understands and routes it; "
        "her page, as served, names the place and the role that has it: at "
        "the walk's fixed clock (after hours) that is the doors desk's "
        "backup, the Campus access coordinator"),
    "test_13_the_approver_reads_the_draft_in_her_own_session": (
        "1.3a", "report to proof: the approver's own session reads card A's "
        "notices (GET /api/console/cards/{card}/notices): one draft"),
    "test_14_the_operator_reads_her_queue_in_her_own_session": (
        "1.3", "report to proof: the approver's own session reads her queue "
        "(GET /api/console/queue) and finds card A; #464's gap is only the "
        "server's own refusal to assume the console's reader role, and any "
        "other failure of the read fails the step"),
    "test_15_a_stranger_cannot_reach_her_report": (
        "R1", "refusal: a stranger with no receipt, and with another "
        "campus's receipt over her report, gets the one refused page and "
        "writes no contest; another report's receipt opens that report's "
        "page, never hers"),
    "test_16_no_session_a_forged_session_and_another_campus_are_refused": (
        "R2", "refusal: the approval of card A's draft with no session, a "
        "forged session and a seat of another campus: 401 each, and the "
        "approver's own read still shows the draft"),
    "test_17_the_dispatcher_assigns_and_the_assignee_acknowledges": (
        "1.4", "report to proof: the dispatcher assigns card A in her "
        "session; her lane lists it awaiting acknowledgment; the assignee "
        "acknowledges in her own session; the dispatcher's lane no longer "
        "lists it"),
    "test_18_the_approver_approves_and_each_fate_is_recorded": (
        "1.5 / 5.1", "report to proof and notice: the approver approves; one "
        "beat sends; each phone read at the stand-in carrier (reached once, "
        "refused, STOP honoured); the stand-in mail wire holds nothing yet "
        "and her read shows the three email rows queued (the campus's "
        "cascade holds email behind SMS); each fate in the approver's own "
        "read of the notice's ladder; the per-recipient fates are the walk's "
        "own read"),
    "test_19_a_correction_reaches_the_person_harmed": (
        "5.3", "notice: the approver corrects the approval (read from her "
        "own ledger read), the dispatcher confesses it, and the apology "
        "reaches the person harmed, read at her phone and at her address on "
        "the stand-in mail wire"),
    "test_20_the_work_is_closed_and_verified_and_the_card_resolves": (
        "1.6", "report to proof: the approver ends the notice, the assignee "
        "closes the work order (its id is the walk's own read), the open "
        "clocks are answered, the assignee attests the fix; one beat; card A "
        "resolved and verified (the walk's own read); her page, as served, "
        "says the fix held"),
    "test_21_danger_words_by_web_put_911_first_and_hold_the_card": (
        "2.1", "emergency: danger words by web (card B): the door's answer "
        "flags the emergency (card A's did not), the screen's render is "
        "sealed once, and the approver's own holds read shows the card held "
        "(contact_attempted)"),
    "test_22_danger_words_by_text_put_911_first_and_hold_the_card": (
        "2.2", "emergency: danger words by text (card C) through the stand-in "
        "carrier: the 911 reply read at the texter's phone; the approver's "
        "holds read shows the card engaged and SMS-only (its id is the "
        "walk's own read)"),
    "test_23_the_emergency_page_reaches_the_on_call_person": (
        "2.4", "emergency: the worker pages the on-call for the emergency "
        "handoff itself: the page reaches the stand-in pager and the "
        "on-call's own lane shows it as an emergency_handoff page on card B "
        "or C; she acknowledges each in her own session"),
    "test_24_a_named_human_confirms_each_handoff": (
        "2.3", "emergency: the approver confirms the handoff on B, is refused "
        "on C before any attempt, records the attempt and confirms C; her "
        "holds read shows both handoff_confirmed; one beat carries both "
        "cards on (active: the walk's own read)"),
    "test_30_she_returns_on_another_client_in_a_second_api_process": (
        "3", "return: a second API process (a new interpreter started while "
        "the first serves: the stand-in for a restart) and another client, "
        "her receipt: the same bytes as the first process, carrying exactly "
        "the closed-and-verified sentence step 1.6 walked"),
    "test_40_she_contests_through_her_receipt_page": (
        "4", "appeal: she contests through the form on her receipt page "
        "(POST /r/{receipt}); her page, as served, leads with her contest "
        "and that a named human holds it, and says nothing of an answer; "
        "the dispatcher's own list of open appeals shows it and the seat "
        "the product routed it to"),
    "test_60_the_assignee_never_answers_and_the_work_is_handed_on": (
        "6", "fallback (card B): the dispatcher assigns with a one-minute "
        "clock; nobody answers; one beat opens the task; the page reaches "
        "the stand-in pager and the on-call's lane shows it as an "
        "escalation_task page on B; she acknowledges; the dispatcher hands "
        "the work on with a reason; the new assignee acknowledges"),
    "test_65_a_worker_killed_in_understanding_and_cut_connections_lose_nothing": (
        "8", "recovery: no card is left received by an earlier step (else "
        "the step names it); a worker process killed while it understands "
        "card D, and every connection of the application's login cut "
        "(pg_terminate_backend): the next worker reconnects and carries D "
        "on; no report is left received or understanding (the walk's own "
        "read). No send is in flight here: that is step 8b; the database "
        "itself restarts in 8c"),
    "test_67_a_worker_killed_during_dispatch_sends_nothing_twice": (
        "8b", "recovery: the approver approves D's notice; a worker process "
        "dies during its dispatch with the harmed person's text taken by the "
        "stand-in carrier and unanswered; the approver's read shows it "
        "sending; past PS-5's 60 s the next worker resumes the notice, calls "
        "the send unknown and finds it in the carrier's message list; each "
        "phone holds the notice once, and the approver's read shows every "
        "fate"),
    "test_68_the_database_restarts_and_the_worker_carries_on": (
        "8c", "recovery: a report is filed; the database restarts for real "
        "(the container the test helper started for this worker, through "
        "docker, and no other; the server's own start time read before and "
        "after); the worker's beat on its old connection fails, it "
        "reconnects as run_forever does and its next beat carries the "
        "report on; no report is left received or understanding (the walk's "
        "own read); nothing is sent again: the case's phones and the "
        "stand-in mail wire hold nothing new, a page that reaches the pager "
        "is one the pager never held and opened after the restart (the "
        "walk's own read), and no send's id is twice on the carrier's list. "
        "Nothing was in flight at the restart: an in-flight send is 8b's"),
    "test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one": (
        "7", "proof: the approver fetches card A's export; the stranger, "
        "holding the file, the authority's certificate and the head, runs "
        "the published verifier in its own process: GREEN; one rewritten "
        "actor: RED"),
    "test_80_the_probes_have_what_they_need": (
        "8x", "the probes' preconditions, walked: a second web report (card "
        "E) is understood and drafted, card B holds a draft, and an open "
        "clock waits at the desk, each read in the approver's own session"),
    "test_81_a_carrier_message_delivered_twice_makes_one_report": (
        "R4", "refusal: the stand-in carrier delivers the same text from the "
        "same phone twice to today's webhook; the first delivery makes a "
        "report, and the two make one (the walk's own count). This step "
        "cannot flip on #486's landing alone: the change that lands #486 "
        "must put the carrier's message id into these two deliveries"),
    "test_82_an_operator_act_sent_twice_is_applied_once": (
        "R5a", "refusal: the approver resolves one open clock twice; the "
        "first is taken, the repeat is refused and the clock is gone from "
        "her list: applied once"),
    "test_83_a_repeated_operator_act_answers_its_known_outcome": (
        "R5", "refusal: the repeat of that act answers the act's known "
        "outcome (the same status and body as the first). This step cannot "
        "flip on #619's landing alone: the change that lands #619 must send "
        "R5a's two acts through the command id it adds"),
    "test_84_the_words_change_after_the_approver_reviewed_them": (
        "R3a", "the approver reads card E's draft in her session; the "
        "dispatcher then types an instruction into it; her session's read "
        "of the draft now carries the typed line in the words she would "
        "approve"),
    "test_85_an_approval_made_stale_by_changed_words_is_refused": (
        "R3", "refusal: the approver's approval of words she did not review "
        "is refused and nothing is written (her read still shows the "
        "draft)"),
    "test_86_only_a_seat_with_the_approval_right_approves": (
        "1.5b", "report to proof: the assignee's seat, which has no approval "
        "right, approves card B's draft: refused and nothing written (the "
        "approver's read still shows the draft)"),
    "test_87_the_answer_to_her_contest_is_true_of_what_she_contested": (
        "4c", "appeal: the seat the product routed her contest to answers it "
        "(today's only answers speak of a notice); her page, as served, "
        "shows an answer, and the answer says nothing about a notice she "
        "never contested. This step cannot flip on #635's landing alone: "
        "the change that lands #635 must have it give one of the answers "
        "#635 defines for a contested handling"),
    "test_88_a_second_contest_is_filed_and_listed": (
        "4b.1", "appeal: the witness contests card B's handling through her "
        "receipt page; the dispatcher's list shows it and the seat it was "
        "routed to"),
    "test_89_the_holder_is_not_the_contested_seat_and_only_it_answers": (
        "4b", "appeal: B's contest is held by a seat whose handling she does "
        "not contest, and a seat that does not hold it cannot answer it"),
    "test_90_the_apology_is_in_flight_when_its_expiry_passes": (
        "5.2a", "notice: the approver corrects D's approval, the dispatcher "
        "confesses with a 20 s expiry; the stand-in carrier holds the "
        "apology's text to her phone in flight until the expiry has passed, "
        "and at that moment the approver's read shows a row still sending; "
        "the next beat ends the notice: expired"),
    "test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up": (
        "5.2", "notice: that expiry leaves the follow-up #483 names "
        "(reason dispatch_expired) on the desk's escalations read"),
    "test_93_a_burst_queues_a_report": (
        "0z.1", "step zero: a burst of web reports through POST /api/reports "
        "until the door answers queued"),
    "test_94_step_zero_the_queued_report_drains_under_the_app_login": (
        "0z", "step zero: the intake worker, on the application's login, "
        "drains the queued report and it arrives; #510's gap is only the "
        "refusal of the missing right on spine.intake_overflow, and any "
        "other database error fails the step"),
    "test_95_the_floor_rows_come_from_their_program": (
        "F", "the sixteen acceptance floors' rows, printed by the program "
        "#461 owns. This step cannot flip on #461's landing alone: it runs "
        "a guessed entry (road/floors.py), and the change that lands #461 "
        "must point it at the program it lands"),
    "test_99_every_connection_the_product_opened_was_the_app_login": (
        "0 (end)", "who connects as what, to the end: every connection the "
        "product opened in the whole walk, the processes it started "
        "included, answered as spine_app, no superuser, no row-security "
        "bypass, row security on, no campus visible unset; and every login "
        "the database itself counted was one an observed entry opened"),
}

#: The steps whose passing means the product refused what it must refuse.
REFUSALS = {"test_15_a_stranger_cannot_reach_her_report",
            "test_16_no_session_a_forged_session_and_another_campus_are_refused",
            "test_82_an_operator_act_sent_twice_is_applied_once"}

#: Where a person meets a screen. ("web", name, file, [routes it calls]):
#: a screen under web/src; ("page", name, route): a page the API serves
#: itself; ("none", act, route fragment, owner): an act no screen offers.
RECEIPT_PAGE = ("page", "her receipt page (served by the API)",
                "/r/{receipt}")
CASE_ROOM = "web/src/console/CaseRoom.tsx"
DISPATCH = "web/src/console/Dispatch.tsx"
HOLDS = "web/src/console/Holds.tsx"
SCREENS = {
    "test_11_the_member_reports_an_access_problem_by_web": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["/api/reports"]), RECEIPT_PAGE],
    "test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it":
        [RECEIPT_PAGE],
    "test_13_the_approver_reads_the_draft_in_her_own_session": [
        ("web", "the case room", CASE_ROOM, ["/notices"])],
    "test_14_the_operator_reads_her_queue_in_her_own_session": [
        ("web", "the queue", "web/src/console/Storm.tsx",
         ["/api/console/queue"])],
    "test_15_a_stranger_cannot_reach_her_report": [RECEIPT_PAGE],
    "test_16_no_session_a_forged_session_and_another_campus_are_refused": [
        ("web", "the console sign-in", "web/src/console/ConsoleShell.tsx",
         ["/api/console/session/login"]),
        ("web", "the case room", CASE_ROOM, ["/approve"])],
    "test_17_the_dispatcher_assigns_and_the_assignee_acknowledges": [
        ("web", "the dispatch lane", DISPATCH,
         ["/assign", "/acknowledge", "/api/console/dispatch"])],
    "test_18_the_approver_approves_and_each_fate_is_recorded": [
        ("web", "the case room", CASE_ROOM, ["/approve", "/notices"])],
    "test_19_a_correction_reaches_the_person_harmed": [
        ("web", "the ledger", "web/src/console/Ledger.tsx", ["/ledger"]),
        ("none", "a correction", "/corrections", "#638"),
        ("none", "a confession", "/confessions", "#638")],
    "test_20_the_work_is_closed_and_verified_and_the_card_resolves": [
        ("web", "the holds panel (ending the notice, answering a clock)",
         HOLDS, ["/resolve", "/stale/"]),
        ("none", "closing the work order", "/work-orders/", "#638"),
        ("none", "attesting the fix", "/attest-verification", "#638"),
        RECEIPT_PAGE],
    "test_21_danger_words_by_web_put_911_first_and_hold_the_card": [
        ("web", "the report page and its emergency guidance",
         "web/src/ReportPage.tsx", ["/api/reports", "/deflection-rendered"]),
        ("web", "the holds panel", HOLDS, ["/holds"]), RECEIPT_PAGE],
    "test_22_danger_words_by_text_put_911_first_and_hold_the_card": [
        ("web", "the holds panel", HOLDS, ["/holds"])],
    "test_23_the_emergency_page_reaches_the_on_call_person": [
        ("web", "the dispatch lane", DISPATCH,
         ["/api/console/dispatch", "/pages/"])],
    "test_24_a_named_human_confirms_each_handoff": [
        ("web", "the holds panel", HOLDS,
         ["/contact-attempted", "/handoff-confirmed", "/holds"])],
    "test_30_she_returns_on_another_client_in_a_second_api_process": [
        RECEIPT_PAGE],
    "test_40_she_contests_through_her_receipt_page": [
        RECEIPT_PAGE,
        ("none", "the list of open appeals", "/api/console/appeals",
         "#652")],
    "test_60_the_assignee_never_answers_and_the_work_is_handed_on": [
        ("web", "the dispatch lane", DISPATCH,
         ["/assign", "/reassign", "/acknowledge", "/pages/"])],
    "test_67_a_worker_killed_during_dispatch_sends_nothing_twice": [
        ("web", "the case room", CASE_ROOM, ["/approve", "/notices"])],
    "test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one": [
        ("web", "the ledger's export", "web/src/console/Ledger.tsx",
         ["/export"])],
    "test_80_the_probes_have_what_they_need": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["/api/reports"]),
        ("web", "the case room", CASE_ROOM, ["/notices"])],
    "test_82_an_operator_act_sent_twice_is_applied_once": [
        ("web", "the holds panel", HOLDS, ["/stale/", "/resolve"])],
    "test_84_the_words_change_after_the_approver_reviewed_them": [
        ("web", "the case room", CASE_ROOM, ["/notices"]),
        ("none", "typing the instruction line", "/instruction", "#638")],
    "test_85_an_approval_made_stale_by_changed_words_is_refused": [
        ("web", "the case room", CASE_ROOM, ["/approve"])],
    "test_86_only_a_seat_with_the_approval_right_approves": [
        ("web", "the case room", CASE_ROOM, ["/approve"])],
    "test_87_the_answer_to_her_contest_is_true_of_what_she_contested": [
        ("none", "answering an appeal", "/answer", "#652"), RECEIPT_PAGE],
    "test_88_a_second_contest_is_filed_and_listed": [
        RECEIPT_PAGE,
        ("none", "the list of open appeals", "/api/console/appeals",
         "#652")],
    "test_89_the_holder_is_not_the_contested_seat_and_only_it_answers": [
        ("none", "answering an appeal", "/answer", "#652")],
    "test_90_the_apology_is_in_flight_when_its_expiry_passes": [
        ("none", "a correction", "/corrections", "#638"),
        ("none", "a confession", "/confessions", "#638"),
        ("web", "the case room", CASE_ROOM, ["/notices"])],
    "test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up": [
        ("web", "the escalations", "web/src/console/Escalations.tsx",
         ["/api/console/escalations"])],
    "test_93_a_burst_queues_a_report": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["/api/reports"])],
}
KEYBOARD = "keyboard reach: NOT PROVED (#590; floor #454)"


class CompletionWalk(unittest.TestCase):
    #: (method, state, why) as each step ends; the report is rendered from it.
    outcomes: list = []
    #: The logins the database counted that no observed entry opened (step
    #: 0 (end)); None until that step reads the count.
    unseen = None

    # ── the fixture: the owner seeds, then leaves ─────────────────────────
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        # from the owner's seeding connection on, every connection is asked
        # who it is (the container's own start, db_util's, is not)
        cls.logins = case.Logins().install()
        cls.addClassCleanup(cls.logins.uninstall)
        cls.addClassCleanup(cls._undo_logins)
        env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        cls.addClassCleanup(cls._restore, env)
        cls.outcomes, cls.case, cls.drafts = [], {}, {}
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
        cls.wire = TestClient(app)             # the carrier's inbound leg
        cls.addClassCleanup(cls.wire.close)
        cls.sessions = {}
        cls.machine = worker._connect(APP_DSN, T1)
        cls.addClassCleanup(cls._close_machine)
        cls.reader = psycopg.connect(READ_DSN, autocommit=True)
        cls.addClassCleanup(cls.reader.close)
        cls.reader.execute("SELECT set_config('app.tenant_id',%s,false)",
                           (T1,))
        lists = tempfile.mkdtemp(prefix="libration-walk-wires-")
        cls.addClassCleanup(shutil.rmtree, lists, True)
        cls.carrier_list = os.path.join(lists, "carrier.jsonl")
        cls.mail_list = os.path.join(lists, "mail.jsonl")
        cls.carrier = case.Carrier(cls.carrier_list,
                                   refuse={case.PHONE[case.REFUSED]})
        cls.mail = case.Mail(cls.mail_list)
        window, why = assemble_window(cls.machine, tenant_id=T1)
        cls.window = staticmethod(window)   # a function, never a method
        if why is not None:
            raise AssertionError(f"the campus window is unconfigured: {why}")
        cls.release = cls.reader.execute(
            "SELECT release_id FROM graph.releases WHERE tenant_id = %s "
            "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
            (T1,)).fetchone()[0]
        sign, cls.ca, cls.ca_path, cls.tsa = cls.authority()
        cls.sign = staticmethod(sign)       # a function, never a method
        # Before the evening: the resident who texted STOP, by her own act,
        # through the stand-in carrier's inbound leg.
        stop = cls.carrier.text_in(cls.wire,
                                   from_number=case.PHONE[case.STOPPED],
                                   body="STOP")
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
    def _close_machine(cls):
        cls.machine.close()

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
        # the database's own count of every login from here on
        case.count_logins(owner, case.READ_ROLE)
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
        cls.logins.step = "after the walk"
        rows, screens, drafts, floor_state = [], [], [], "NOT RUN"
        for method, state, why in cls.outcomes:
            step, what = STEPS[method]
            logins = cls.logins.column(step)
            if step == "0":
                logins = (f"the fixture: {cls.logins.column('fixture')}; "
                          f"step 0: {logins}")
            rows.append((step, what, state, logins, why))
            for entry in SCREENS.get(method, []):
                if entry[0] == "none":
                    screens.append((step, f"{entry[1]}", "no screen offers "
                                    f"this act ({entry[3]})"))
                else:
                    screens.append((step, f"{entry[1]} ({entry[2]})",
                                    KEYBOARD))
            for said in cls.drafts.get(step, []):
                drafts.append((step, said))
            if method.startswith("test_95"):
                floor_state = state
        arrangement = (
            "the API and the worker connect as the application's own login "
            "(spine_app: no superuser, no row-security bypass, row security "
            "binding), asked of the database at every connect; until #482 "
            "lands they share that one login. The steps print in the order "
            "they ran; step 0z, the burst, runs last but two so its crowd of "
            "cards cannot touch the case, and the NOT BUILT probes run after "
            "the proof. A NOT BUILT step's mark owns only its promise: a "
            "precondition that fails inside one is reported FAILED. Each "
            "NOT BUILT step's whole traceback is in the run's log.")
        text, head = case.render(rows, screens, drafts, arrangement,
                                 cls.logins.wrong(), case.STAND_INS,
                                 floor_state, cls.unseen)
        case.write(text, head)

    # ── the report reads each step's own result ────────────────────────────
    def run(self, result=None):
        mine = self._testMethodName
        step = STEPS.get(mine, (mine,))[0]
        self.logins.step = step
        self._promise_broken = None
        result = super().run(result)
        self.logins.step = "between steps"
        if result is None:
            return result
        mark = case.issue_of(getattr(type(self), mine).__doc__)
        state, tb = "WALKED", None
        expected = [e for e in result.expectedFailures if e[0] is self]
        if expected:
            tb = expected[0][1]
            if self._promise_broken == mark:
                state = f"NOT BUILT {mark}"
            else:
                # A MARK OWNS ONLY ITS PROMISE: anything else that failed
                # inside a marked step is a failure of the walk, said so.
                for e in expected:
                    result.expectedFailures.remove(e)
                tb = (f"inside the step marked {mark}, something other than "
                      "its promise failed; the mark does not own it:\n" + tb)
                result.failures.append((self, tb))
                state = f"FAILED (inside the mark of {mark}, not its promise)"
        elif any(t is self for t in result.unexpectedSuccesses):
            state = ("BUILT, BUT STILL MARKED (unexpected success: remove "
                     f"the mark of {mark})")
        else:
            for t, err in result.failures + result.errors:
                if t is self:
                    tb = err
                    state = "FAILED (no owning issue)"
            if tb is None and mine in REFUSALS:
                state = "REFUSED AS EXPECTED"
        why = ""
        if tb:
            # the whole traceback in the log, so a reader can see that a
            # NOT BUILT step fails for the reason its mark names
            print(f"\n--- {state}: {mine}\n{tb}", file=sys.stderr)
            lines = [ln.strip() for ln in tb.strip().splitlines()
                     if ln.strip()]
            why = lines[-1][:300] if lines else ""
        if mine in STEPS:
            type(self).outcomes.append((mine, state, why))
        return result

    def promise(self, issue, held, words):
        """The unbuilt promise's own assertion: the one failure the mark of
        `issue` owns."""
        mark = case.issue_of(getattr(type(self), self._testMethodName).__doc__)
        if mark != issue:
            raise AssertionError(f"this step's mark names {mark}, not {issue}")
        if not held:
            self._promise_broken = issue
            raise Unbuilt(f"NOT BUILT {issue}: {words}")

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

    def beat(self, *, errors_ok=False):
        """ONE beat of the real worker, on the application's login: the
        scripted model, both stand-in wires, the local authority (signing,
        and pinned for the terminal), the campus's real window, the fixed
        clock."""
        out = worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                          email_adapter=self.mail, understanding=self.mind(),
                          sign=self.sign, trusted_ca_pem=self.ca,
                          window_at=self.window, now=NOW)
        if not errors_ok:
            self.assertEqual(out["errors"], {}, out)
        return out

    def seat(self, handle, tenant=T1, raising=True):
        """Her own client, signed in with her own seat on her own campus."""
        key = (handle, tenant, raising)
        if key not in self.sessions:
            client = self.TestClient(self.app,
                                     raise_server_exceptions=raising)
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
        self.drafted(r.text)
        return page_words(r.text)

    def drafted(self, html):
        """Note the sentences a served page shows under the DRAFT mark, for
        this step's line in the result."""
        step = STEPS[self._testMethodName][0]
        said = self.drafts.setdefault(step, [])
        for text in page_words(html):
            if text.endswith(door.NOT_SEATED):
                line = f'"{text[:-len(door.NOT_SEATED)].strip()}" ' \
                       f"({door.NOT_SEATED})"
                if line not in said:
                    said.append(line)
        if door.NOT_SEATED in html.split("<form", 1)[-1] and "<form" in html:
            line = f'the contest form\'s label ({door.NOT_SEATED})'
            if line not in said:
                said.append(line)
        if ride_back.DRAFT_MARK in html:
            line = f'the whole page ("{ride_back.DRAFT_MARK}")'
            if line not in said:
                said.append(line)

    def read(self, sql, *params):
        """The walk's own read, on the read-only login."""
        return self.reader.execute(sql, params).fetchall()

    def notices(self, card, seat=case.APPROVER):
        """A card's notices as an operator's own session reads them (the
        case room's read)."""
        r = self.seat(seat).get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["notices"]

    @staticmethod
    def ladder(notice, channel="sms"):
        return {d["state"]: d["count"] for d in notice["deliveries"]
                if d["channel"] == channel}

    def holds(self, card):
        r = self.seat(case.APPROVER).get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def base_of(self, card):
        """A card's base (the walk's own read: the queue that would show it
        is step 1.3's, #464)."""
        return self.read("SELECT base, resolve, protect FROM spine.cards "
                         "WHERE tenant_id = %s AND card_id = %s",
                         T1, card)[0]

    def lane(self, seat=case.ONCALL):
        r = self.seat(seat).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    @classmethod
    def authority(cls):
        """The local timestamp authority (openssl): its signer, its CA as
        bytes and as the file the stranger is handed, its folder."""
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-walk-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        with open(ca_path, "rb") as f:
            return sign, f.read(), ca_path, tsa

    def need(self, *keys):
        missing = [k for k in keys if k not in self.case]
        if missing:
            self.fail(f"an earlier step did not leave {missing}: this step "
                      "cannot run")
        return [self.case[k] for k in keys]

    def process(self, script, *argv, label):
        """A process the walk starts on the application's login; what it
        printed of its connections is kept for this step."""
        done = subprocess.run(
            [sys.executable, "-c", script, *argv], cwd=case.REPO,
            capture_output=True, text=True, timeout=300,
            env={"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1",
                 "SPINE_DATABASE_URL": APP_DSN, "SPINE_TENANT_ID": T1,
                 "SPINE_SESSION_SECRET": os.environ["SPINE_SESSION_SECRET"]})
        self.logins.take(STEPS[self._testMethodName][0], label, done.stdout)
        return done

    # ── 0 · WHO CONNECTS AS WHAT ──────────────────────────────────────────
    def test_00_who_connects_as_what(self):
        self.assertTrue(self.owner_closed,
                        "the owner's seeding connection is still open")
        # each seat signs in on her own campus (opens the API's connections)
        for handle in (case.APPROVER, case.DISPATCHER, case.ASSIGNEE,
                       case.ONCALL):
            self.seat(handle)
        seen = self.logins.of("fixture") + self.logins.of("0")
        owners = [w for o, w in seen if w[0] == OWNER]
        self.assertEqual(len(owners), 1, "the owner connected more than once "
                                         f"before step 1: {owners}")
        self.assertTrue(all(not case.Logins.product(o) for o, w in seen
                            if w[0] == OWNER), "the product connected as the "
                        "owner")
        kinds = {case.kind_of(o) for o, _w in seen if case.Logins.product(o)}
        self.assertTrue({"API", "worker"} <= kinds,
                        f"the API and the worker were not both seen: {kinds}")
        for opener, who in seen:
            if case.Logins.product(opener):
                self.assertEqual(who, case.APP_IDENTITY, opener)
        readers = [w for o, w in seen if w[0] == case.READ_ROLE]
        self.assertEqual(readers, [[case.READ_ROLE, case.READ_ROLE, False,
                                    False, "on", 0]])
        owns = self.machine.execute(
            "SELECT count(*) FROM pg_class c JOIN pg_roles r ON "
            "r.oid = c.relowner WHERE r.rolname = current_user").fetchone()[0]
        self.assertEqual(owns, 0, "the application's login owns a relation")
        self.assertEqual(self.machine.execute(
            "SELECT array_agg(tenant_id::text) FROM spine.tenants"
        ).fetchone()[0], [T1], "the worker sees another campus")
        # the walk's reader writes nothing
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.reader.execute("DELETE FROM spine.cards WHERE false")
        # the member holds no session
        self.assertEqual(dict(self.member.cookies), {})

    def test_01_the_screens_the_result_names_are_the_ones_on_main(self):
        src = case.REPO / "web" / "src"
        self.assertTrue(src.is_dir(), f"{src} is not in this tree")
        files = {}
        for path in src.rglob("*.ts*"):
            if ".test." not in path.name and ".fixture." not in path.name:
                files[str(path.relative_to(case.REPO))] = path.read_text(
                    encoding="utf-8")
        routes = {getattr(r, "path", None) for r in self.app.routes}
        for method, entries in SCREENS.items():
            self.assertIn(method, STEPS)
            for entry in entries:
                if entry[0] == "web":
                    _k, name, path, calls = entry
                    self.assertIn(path, files, f"{name}: {path} is gone")
                    for call in calls:
                        self.assertTrue(call in files[path],
                                        f"{name} ({path}) no longer calls "
                                        f"{call}")
                elif entry[0] == "page":
                    self.assertIn(entry[2], routes, entry[1])
                else:
                    _k, act, call, owner = entry
                    callers = [p for p, text in files.items() if call in text]
                    self.assertEqual(callers, [], f"a screen now offers "
                                     f"{act} ({owner}): give its step a "
                                     "keyboard row")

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
                         a_receipt=got["receipt"],
                         a_flag=got["emergency_redirect"])
        said = self.page(got["receipt"])
        self.assertIn(f"{door.DRAFTS['received']} {door.NOT_SEATED}", said)

    def test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it(
            self):
        card, receipt = self.need("a_card", "a_receipt")
        out = self.beat()
        self.assertGreaterEqual(out["understanding"]["understood"], 1, out)
        pattern = re.escape(door.SEATED["routed"]).replace(
            re.escape("{place}"), re.escape(case.PLACE)).replace(
            re.escape("{owner role}"), "(.+)")
        said = [m.group(1) for m in map(re.compile(pattern).fullmatch,
                                       self.page(receipt)) if m]
        self.assertEqual(said, [case.AFTER_HOURS_ROLE],
                         "her page does not say who has her report")

    def test_13_the_approver_reads_the_draft_in_her_own_session(self):
        card, = self.need("a_card")
        [notice] = self.notices(card)
        self.assertEqual(notice["state"], "draft")
        self.case["a_notice"] = notice["notice_id"]

    @unittest.expectedFailure
    def test_14_the_operator_reads_her_queue_in_her_own_session(self):
        """EXPECTED_FAILURE: #464 the console's queue answers under the app login.
        (#464: the app login is made the reduced reader's grantee, by a grant
        in a new migration and the harness's login; the queue assumes that
        reader at console/queue.py _assume_reader.)
        EXPECTED_FAILURE_PATH: db/apply_harness.py
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        """
        card, = self.need("a_card")
        refused = None
        try:
            queue = self.seat(case.APPROVER).get("/api/console/queue")
        except Exception as exc:  # noqa: BLE001 — only #464's is kept
            # the server's own error: #464's gap is the refusal to assume
            # the reader role; any other error is not the mark's
            said = [f"{type(e).__name__}: {e}" for e in _chain(exc)]
            owned = f"cannot assume {console_queue.READER_ROLE!r}"
            if not any(owned in line for line in said):
                raise
            refused = " / ".join(said)
        self.promise("#464", refused is None,
                     f"her queue was refused by the server: {refused}")
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertIn(card, [row["card_id"] for row in queue.json()["rows"]],
                      "her queue does not list card A")

    def test_15_a_stranger_cannot_reach_her_report(self):
        report, receipt = self.need("a_report", "a_receipt")
        stranger = self.TestClient(self.app)
        self.addCleanup(stranger.close)
        nowhere = stranger.get("/r/" + "A" * 43)
        self.assertEqual(nowhere.status_code, 404)
        self.drafted(nowhere.text)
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

    def test_16_no_session_a_forged_session_and_another_campus_are_refused(
            self):
        card, notice = self.need("a_card", "a_notice")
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
        self.assertEqual([n["state"] for n in self.notices(card)], ["draft"],
                         "a refused approval moved the notice")

    def test_17_the_dispatcher_assigns_and_the_assignee_acknowledges(self):
        card, = self.need("a_card")
        assigned = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": case.ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        self.assertEqual(assigned.json().get("assigned_by"), case.DISPATCHER,
                         assigned.text)
        mine = assigned.json()["assignment_id"]
        waiting = {a["assignment_id"]: a["assignee_ref"] for a in
                   self.lane(case.DISPATCHER)["assignments"]}
        self.assertEqual(waiting.get(mine), case.ASSIGNEE, waiting)
        acked = self.seat(case.ASSIGNEE).post(
            f"/api/console/assignments/{mine}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertNotIn(mine, [a["assignment_id"] for a in
                                self.lane(case.DISPATCHER)["assignments"]],
                         "the lane still waits on an acknowledged assignment")

    def test_18_the_approver_approves_and_each_fate_is_recorded(self):
        card, notice = self.need("a_card", "a_notice")
        phones = {ref: len(self.carrier.phone(p))
                  for ref, p in case.PHONE.items()}
        r = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people who use this entrance must be told"})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        # each phone, at the stand-in carrier: what arrived with this send
        # (the STOP resident's phone already holds the campus's reply to
        # her STOP)
        new = {ref: self.carrier.phone(p)[phones[ref]:]
               for ref, p in case.PHONE.items()}
        self.assertEqual(len(new[case.HARMED]), 1,
                         "the person in harm's way was not reached once")
        self.assertEqual(new[case.REFUSED], [])
        self.assertEqual(new[case.STOPPED], [],
                         "the resident who said STOP was texted")
        self.case["a_text"] = new[case.HARMED][0]
        # each address, at the stand-in mail wire
        mail = {ref: len(self.mail.inbox(case.MAIL[ref])) for ref in
                case.PHONE}
        self.assertEqual(mail, dict.fromkeys(case.PHONE, 0), mail)
        # each fate, as the approver's own session reads the notice
        [read] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(self.ladder(read), {"gateway_accepted": 1,
                                             "failed": 1,
                                             "endpoint_suppressed": 1}, read)
        self.assertEqual(self.ladder(read, "email"), {"queued": 3}, read)
        # and per recipient (the walk's own read: no operator read names a
        # recipient, by design)
        fates = {m: (s, d) for m, s, d in self.read(
            "SELECT recipient_ref, state, detail FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.assertEqual(fates.get(case.HARMED), ("gateway_accepted", None),
                         fates)
        self.assertEqual(fates.get(case.REFUSED),
                         ("failed", "the carrier refused this number"), fates)
        self.assertEqual(fates.get(case.STOPPED),
                         ("endpoint_suppressed", "opted_out"), fates)

    def test_19_a_correction_reaches_the_person_harmed(self):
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
        inbox = len(self.mail.inbox(case.MAIL[case.HARMED]))
        self.beat()
        held = self.carrier.phone(case.PHONE[case.HARMED])
        self.assertEqual(len(held), before + 1,
                         "the apology did not reach the person harmed")
        self.assertNotEqual(held[-1], self.case["a_text"])
        self.assertEqual(len(self.mail.inbox(case.MAIL[case.HARMED])),
                         inbox + 1, "the apology did not reach her address")

    def test_20_the_work_is_closed_and_verified_and_the_card_resolves(self):
        card, receipt = self.need("a_card", "a_receipt")
        desk = self.seat(case.APPROVER)
        for live in self.notices(card):
            if live["state"] in ("notice_active", "dispatching"):
                ended = desk.post(
                    f"/api/console/notices/{live['notice_id']}/resolve",
                    json={"reason": "the opener works again; the notice is "
                                    "over"})
                self.assertEqual(ended.status_code, 200, ended.text)
        # the work order's id (the walk's own read: no screen shows it)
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
        self.assertEqual(self.base_of(card),
                         ("resolved", "verified_resolved", "protect_complete"),
                         out)
        closed_words = door.SEATED["closed_verified"].replace(
            "{place}", case.PLACE)
        self.assertIn(closed_words, self.page(receipt))
        self.case["a_closed_words"] = closed_words

    # ── 2 · EMERGENCY ─────────────────────────────────────────────────────
    def test_21_danger_words_by_web_put_911_first_and_hold_the_card(self):
        calm, = self.need("a_flag")
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.WITNESS, "content_text": WEB_DANGER})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        # the flag the report screen renders its 911 guidance from: set for
        # the danger words, and not for card A's words (step 1.1)
        self.assertEqual((got["emergency_redirect"], calm), (True, False),
                         "the door does not tell danger words from others")
        self.case.update(b_card=got["card_id"], b_report=got["report_id"],
                         b_receipt=got["receipt"])
        self.page(got["receipt"])
        # the screen showed her the 911 guidance: its own seal, once
        sealed = self.member.post(
            f"/api/reports/{got['report_id']}/deflection-rendered",
            json={"render_token": got["render_token"]})
        self.assertEqual(sealed.json(), {"sealed": True,
                                         "already_sealed": False})
        self.assertEqual(self.holds(got["card_id"])["overlay"],
                         "contact_attempted", "the card is not held")

    def test_22_danger_words_by_text_put_911_first_and_hold_the_card(self):
        r = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                 body=TEXT_DANGER)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"], r.text)
        held = self.carrier.phone(case.TEXTER)
        self.assertTrue(held and held[-1].startswith(
            self.api().SMS_EMERGENCY_REDIRECT),
            f"her phone does not hold the 911 reply: {held}")
        # the card her text opened (the walk's own read: shown on the holds
        # screen, which the walk does not drive)
        [(card,)] = self.read(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND reporter_ref = %s AND source_channel = 'member_sms'",
            T1, case.TEXTER)
        self.case["c_card"] = card
        holds = self.holds(card)
        self.assertEqual((holds["overlay"], holds["sms_only"]),
                         ("engaged", True), holds)

    def test_23_the_emergency_page_reaches_the_on_call_person(self):
        b, c = self.need("b_card", "c_card")
        before = len(self.carrier.phone(case.PAGER))
        reached = []
        for _ in range(3):
            self.beat()
            held = self.carrier.phone(case.PAGER)[before:]
            pages = [p for p in self.lane()["pages"]
                     if p["subject_kind"] == "emergency_handoff"
                     and p["card_id"] in (b, c)]
            reached = [p for p in pages
                       if any(p["page_id"] in body for body in held)]
            if reached:
                break
        print(f"\n--- step 2.4: emergency pages at the pager: "
              f"{[(p['card_id'] == b and 'B' or 'C') for p in reached]}",
              file=sys.stderr)
        self.assertTrue(reached, "no emergency_handoff page on card B or C "
                                 "reached the on-call person's pager")
        for p in reached:
            acked = self.seat(case.ONCALL).post(
                f"/api/console/pages/{p['page_id']}/acknowledge", json={})
            self.assertEqual(acked.status_code, 200, acked.text)
            self.assertEqual(acked.json()["acknowledged_by"], case.ONCALL)

    def test_24_a_named_human_confirms_each_handoff(self):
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
            self.assertEqual(self.holds(card)["overlay"], "handoff_confirmed")
        self.beat()
        for card in (b, c):
            self.assertEqual(self.base_of(card)[0], "active",
                             "a handed-off card was not carried on")

    # ── 3 · RETURN ────────────────────────────────────────────────────────
    def test_30_she_returns_on_another_client_in_a_second_api_process(self):
        receipt, words = self.need("a_receipt", "a_closed_words")
        here = self.member.get(f"/r/{receipt}")
        done = self.process(_ANOTHER_PROCESS, receipt,
                            label="second API process")
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        [line] = [ln for ln in done.stdout.splitlines()
                  if ln.startswith("WALK-PAGE ")]
        there = json.loads(line[len("WALK-PAGE "):])
        self.assertEqual((there["status"], there["text"]),
                         (200, here.text),
                         "her page in a second process is not the page the "
                         "first serves")
        self.drafted(there["text"])
        self.assertIn(words, page_words(there["text"]),
                      "her page does not say the fix held")

    # ── 4 · APPEAL ────────────────────────────────────────────────────────
    def test_40_she_contests_through_her_receipt_page(self):
        card, receipt = self.need("a_card", "a_receipt")
        filed = self.member.post(
            f"/r/{receipt}", content="why=The+opener+failed+again+the+"
            "next+morning%3B+this+was+closed+too+soon.",
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(filed.status_code, 200, filed.text)
        said = self.page(receipt)
        self.assertEqual(said[2], f"{appeal.HELD} {door.NOT_SEATED}",
                         "her page does not lead with her contest")
        told = " ".join(said)
        self.assertNotIn(appeal.ANSWERED.split("{")[0].strip(), told,
                         "her page speaks of an answer nobody gave")
        listed = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        mine = [a for a in listed.json()["appeals"]
                if a.get("card_id") == card]
        self.assertEqual(len(mine), 1, listed.json())
        self.assertTrue(mine[0].get("held_by"), "no seat holds it")
        print(f"\n--- step 4: her contest is routed to {mine[0]['held_by']}",
              file=sys.stderr)
        self.case.update(a_appeal=mine[0]["appeal_id"],
                         a_holder=mine[0]["held_by"])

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
        kinds = {p["page_id"]: (p["subject_kind"], p["card_id"])
                 for p in self.lane()["pages"]}
        self.assertEqual(kinds.get(page), ("escalation_task", card), kinds)
        acked = self.seat(case.ONCALL).post(
            f"/api/console/pages/{page}/acknowledge", json={})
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
    def left_behind(self):
        """Every card still received or understanding (the walk's own read),
        each named by the step that filed it (read from who reported it)."""
        filed = {case.MEMBER: "1.1", case.WITNESS: "2.1",
                 case.TEXTER: "2.2 or R4",
                 "walk-passerby@example.edu": "R1",
                 case.MAIL[case.HARMED]: "8",
                 "walk-restart@example.edu": "8c",
                 "walk-second@example.edu": "8x"}
        return [f"{card} (filed in step {filed.get(who, 'none named')}) is "
                f"{base}" for card, base, who in self.read(
                    "SELECT c.card_id::text, c.base, min(r.reporter_ref) "
                    "FROM spine.cards c LEFT JOIN spine.reports r ON "
                    "r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
                    "WHERE c.tenant_id = %s AND c.base IN ('received', "
                    "'understanding') GROUP BY c.card_id, c.base, "
                    "c.created_at ORDER BY c.created_at", T1)]

    def test_65_a_worker_killed_in_understanding_and_cut_connections_lose_nothing(
            self):
        # the worker that dies takes the oldest received card: it must be
        # D, so nothing an earlier step filed may still wait
        behind = self.left_behind()
        self.assertEqual(behind, [], "an earlier step left a card behind, so "
                         "the worker that dies would not take card D: this "
                         "is that step's failure, not step 8's")
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.MAIL[case.HARMED],
            "content_text": "The Aspen west door opener is dead again this "
                            "morning."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.case["d_card"] = card
        dying = self.process(_DIES_IN_UNDERSTANDING, APP_DSN, T1,
                             label="the worker that dies")
        self.assertEqual(dying.returncode, -signal.SIGKILL, dying.stderr)
        self.assertEqual(self.base_of(card)[0], "understanding")
        # every connection the application's login holds is cut (the
        # database's own restart is step 8c)
        with psycopg.connect(APP_DSN, autocommit=True) as cutter:
            cutter.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = current_user AND pid <> pg_backend_pid()")
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                        now=NOW)
        # the worker reconnects as `run_forever` does, and carries on
        type(self).machine = worker._connect(APP_DSN, T1)
        for _ in range(100):
            if not self.read("SELECT 1 FROM pg_locks WHERE "
                             "locktype = 'advisory'"):
                break
            time.sleep(0.1)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(self.base_of(card)[0], "active")
        # nothing lost: every report the evening filed has a card the
        # machine has moved past its first state
        stuck = self.read(
            "SELECT c.card_id::text, c.base FROM spine.cards c WHERE "
            "c.tenant_id = %s AND c.base IN ('received', 'understanding')",
            T1)
        self.assertEqual(stuck, [], "a report was left behind")

    def test_67_a_worker_killed_during_dispatch_sends_nothing_twice(self):
        card, = self.need("d_card")
        [draft] = self.notices(card)
        self.assertEqual(draft["state"], "draft")
        notice = draft["notice_id"]
        approved = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people at the west door must know"})
        self.assertEqual(approved.status_code, 200, approved.text)
        phones = {ref: len(self.carrier.phone(p))
                  for ref, p in case.PHONE.items()}
        dying = self.process(
            _DIES_IN_DISPATCH, APP_DSN, T1, self.carrier_list,
            self.mail_list, self.tsa, NOW.isoformat(),
            label="the worker that dies")
        killed = time.monotonic()
        self.assertEqual(dying.returncode, -signal.SIGKILL,
                         dying.stdout[-2000:] + dying.stderr[-2000:])
        # the carrier took her text, and the dead worker never heard back
        self.assertEqual(
            len(self.carrier.phone(case.PHONE[case.HARMED])),
            phones[case.HARMED] + 1, "no send was in flight when it died")
        [read] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(read["state"], "dispatching", read)
        self.assertEqual(self.ladder(read).get("sending"), 1, read)
        # PS-5's provisional 60 s (send.SEND_UNKNOWN_SECONDS) must pass
        # before a worker may call the send unknown: real time, waited
        while time.monotonic() < killed + 62:
            time.sleep(1)
        seen = {"resumed": 0, "swept": 0, "reconciled": 0}
        for _ in range(3):
            out = self.beat()["dispatch"]
            seen["resumed"] += (out.get("resumed") or {}).get("resumed", 0)
            seen["swept"] += out.get("swept") or 0
            seen["reconciled"] += (out.get("reconcile") or {}).get(
                "reconciled", 0)
            [read] = [n for n in self.notices(card)
                      if n["notice_id"] == notice]
            if read["state"] == "notice_active" and not (
                    {"sending", "queued", "outcome_ambiguous"}
                    & set(self.ladder(read))):
                break
        print(f"\n--- step 8b: the recovery beats reported {seen}; "
              f"her read: {read['state']} {read['deliveries']}",
              file=sys.stderr)
        # nothing sent twice: each phone holds the notice once, or not at all
        now = {ref: len(self.carrier.phone(p)) - phones[ref]
               for ref, p in case.PHONE.items()}
        self.assertEqual(now, {case.HARMED: 1, case.REFUSED: 0,
                               case.STOPPED: 0},
                         "a phone holds the notice twice, or not at all")
        self.assertEqual(seen, {"resumed": 1, "swept": 1, "reconciled": 1},
                         "the in-flight send was not recovered by the path "
                         "the product names")
        self.assertEqual(read["state"], "notice_active", read)
        self.assertEqual(self.ladder(read), {"gateway_accepted": 1,
                                             "failed": 1,
                                             "endpoint_suppressed": 1}, read)
        self.case["d_notice"] = notice

    def test_68_the_database_restarts_and_the_worker_carries_on(self):
        self.assertEqual(self.left_behind(), [], "an earlier step left a card "
                         "behind: this is that step's failure, not 8c's")
        r = self.member.post("/api/reports", json={
            "reporter_ref": "walk-restart@example.edu",
            "content_text": "The Aspen west door opener chimes but does not "
                            "move."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.case["f_card"] = card
        self.assertEqual(self.base_of(card)[0], "received")
        carried = len(self.carrier.store.rows())
        mailed = len(self.mail.store.rows())
        [(started,)] = self.read("SELECT pg_postmaster_start_time()::text")
        # the real restart: the walk's own container, and no other
        reader, was, now = case.restart_database(db_util, READ_DSN)
        print(f"\n--- step 8c: the container started at {was}, then at {now}",
              file=sys.stderr)
        self.addClassCleanup(reader.close)
        reader.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        type(self).reader = reader
        [(again,)] = self.read("SELECT pg_postmaster_start_time()::text")
        self.assertNotEqual(again, started, "the server did not restart")
        # the worker's beat on the connection the restart cut fails…
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                        now=NOW)
        # …it reconnects as `run_forever` does, and its next beat carries on
        type(self).machine = worker._connect(APP_DSN, T1)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(self.base_of(card)[0], "active", out)
        self.assertEqual(self.left_behind(), [], "a report was left behind")
        # nothing sent again: nothing new at any phone of the case or on the
        # stand-in mail wire; a page at the pager is a new page, never one
        # the pager held before, opened after the restart (a clock that came
        # due may page); and no send's id twice on the carrier's list
        rows = self.carrier.store.rows()
        held = " ".join(r["body"] for r in rows[:carried]
                        if r["endpoint"] == case.PAGER)
        pages = []
        for row in rows[carried:]:
            self.assertEqual(row["endpoint"], case.PAGER,
                             f"the restart sent to a phone of the case: {row}")
            [page] = re.findall(r"ref ([0-9a-f-]{36})", row["body"])
            self.assertNotIn(page, held, "a page reached the pager again")
            pages.append(page)
        opened = self.read(
            "SELECT page_id::text, subject_kind, sent_at > %s::timestamptz "
            "FROM spine.pages WHERE tenant_id = %s AND page_id::text = "
            "ANY(%s)", again, T1, pages)
        print(f"\n--- step 8c: new pages at the pager: {opened}",
              file=sys.stderr)
        self.assertEqual(sorted((p, True) for p in pages),
                         sorted((p, after) for p, _k, after in opened),
                         "a page at the pager was not opened after the "
                         "restart")
        self.assertEqual(self.mail.store.rows()[mailed:], [],
                         "the restart mailed something")
        refs = [row["client_ref"] for row in self.carrier.store.rows()
                if row.get("wire") == "sms"]
        self.assertEqual(sorted({x for x in refs if refs.count(x) > 1}), [],
                         "a send's id reached the carrier twice")

    # ── 7 · PROOF ─────────────────────────────────────────────────────────
    def test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one(
            self):
        card, = self.need("a_card")
        self.beat()
        served = self.seat(case.APPROVER).get(
            f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        # the producer's head: a stand-in, the walk's own read (no public
        # route publishes it)
        [(seq, head)] = self.read("SELECT head_seq, head_hash FROM "
                                  "spine.chain_state WHERE tenant_id = %s",
                                  T1)
        work = tempfile.mkdtemp(prefix="libration-walk-stranger-")
        self.addCleanup(shutil.rmtree, work, True)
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
    def test_80_the_probes_have_what_they_need(self):
        b, = self.need("b_card")
        r = self.member.post("/api/reports", json={
            "reporter_ref": "walk-second@example.edu",
            "content_text": "The Aspen west door opener stops halfway."})
        self.assertEqual(r.status_code, 200, r.text)
        e = r.json()["card_id"]
        self.beat()
        [draft] = self.notices(e)
        self.assertEqual(draft["state"], "draft")
        drafts = [n["notice_id"] for n in self.notices(b)
                  if n["state"] == "draft"]
        self.assertTrue(drafts, "card B holds no draft")
        tasks = self.seat(case.APPROVER).get("/api/console/stale")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        self.assertTrue(tasks.json()["tasks"], "no open clock at the desk")
        self.case.update(e_card=e, e_notice=draft["notice_id"],
                         b_draft=drafts[0],
                         r5_task=tasks.json()["tasks"][0]["task_id"])

    @unittest.expectedFailure
    def test_81_a_carrier_message_delivered_twice_makes_one_report(self):
        """EXPECTED_FAILURE: #486 one carrier message delivered twice makes one report; this step cannot flip on #486's landing alone: the change that lands #486 must put the carrier's message id into this step's two deliveries and remove this mark.
        (Pins today's webhook: a delivery carries no carrier id, so the same
        message is the same phone and the same words, delivered twice. #486
        keys identity on the carrier's message id, which today's webhook
        does not take, and admits a distinct message with the same words
        separately, so a correct cure leaves this step as it is until its
        change edits it. Before the promise, the first delivery must have
        made a report: a texted report silently lost is not #486's gap.)
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        text = "The Aspen west door opener is jammed half open."
        count = ("SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
                 "AND content_text = %s")
        first = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                     body=text)
        self.assertEqual(first.status_code, 200, first.text)
        # the reports the first delivery made (the walk's own count)
        [(made_first,)] = self.read(count, T1, text)
        self.assertGreaterEqual(made_first, 1, "the first delivery of a "
                                "texted report made no report: it was "
                                f"silently lost ({first.text})")
        again = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                     body=text)
        self.assertEqual(again.status_code, 200, again.text)
        [(made,)] = self.read(count, T1, text)
        self.promise("#486", made == 1, f"one message delivered twice made "
                     f"{made} reports")

    def test_82_an_operator_act_sent_twice_is_applied_once(self):
        task, = self.need("r5_task")
        desk = self.seat(case.APPROVER)
        act = {"reason": "answered at the desk"}
        first = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        again = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertGreaterEqual(again.status_code, 400,
                                "a repeat of one act was applied again")
        listed = desk.get("/api/console/stale")
        self.assertNotIn(task, [t["task_id"] for t in
                                listed.json()["tasks"]])
        print(f"\n--- step R5a: the repeat answered {again.status_code} "
              f"{again.text[:200]}", file=sys.stderr)
        self.case["r5"] = (first.status_code, first.json(),
                           again.status_code, again.json())

    @unittest.expectedFailure
    def test_83_a_repeated_operator_act_answers_its_known_outcome(self):
        """EXPECTED_FAILURE: #619 a repeated triage act answers its known outcome; this step cannot flip on #619's landing alone: the change that lands #619 must send step R5a's two acts through the command id it adds and remove this mark.
        (Pins today's stale-resolve route with no command id: the repeat of
        step R5a must answer what the first answered. #619 keeps today's
        direct actions working as they are, so today's 409 stays until its
        change sends R5a's acts through its command id.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        first_status, first, again_status, again = self.need("r5")[0]
        self.promise("#619", (again_status, again) == (first_status, first),
                     f"the first answered {first_status}, the repeat "
                     f"{again_status}: {again}")

    def test_84_the_words_change_after_the_approver_reviewed_them(self):
        card, notice = self.need("e_card", "e_notice")
        line = "Use the east entrance until the opener is fixed."
        reviewed = self.notices(card)
        self.assertEqual([(n["notice_id"], n["state"]) for n in reviewed],
                         [(notice, "draft")])
        self.assertNotIn(line, reviewed[0]["words"]["body"])
        typed = self.seat(case.DISPATCHER).post(
            f"/api/console/notices/{notice}/instruction", json={"line": line})
        self.assertEqual(typed.status_code, 200, typed.text)
        # the words she would now approve, in her own session's read
        [now] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(now["state"], "draft", now)
        self.assertIn(line, now["words"]["body"],
                      "the typed line is not in the words she would approve")
        self.case["e_changed"] = now["words"]["body"]

    @unittest.expectedFailure
    def test_85_an_approval_made_stale_by_changed_words_is_refused(self):
        """EXPECTED_FAILURE: #493 an approval of words not reviewed is refused.
        (Pins: refused means any 4xx and nothing written; no status code.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/compose.py
        """
        card, notice, _changed = self.need("e_card", "e_notice", "e_changed")
        signed = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "reviewed and approved"})
        state = [n["state"] for n in self.notices(card)
                 if n["notice_id"] == notice]
        self.promise("#493", 400 <= signed.status_code < 500
                     and state == ["draft"],
                     f"the approval answered {signed.status_code} and the "
                     f"notice is {state}")

    @unittest.expectedFailure
    def test_86_only_a_seat_with_the_approval_right_approves(self):
        """EXPECTED_FAILURE: #636 only a seat with the approval right approves.
        (Pins: refused means any 4xx and nothing written; no status code.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card, draft = self.need("b_card", "b_draft")
        signed = self.seat(case.ASSIGNEE).post(
            f"/api/console/notices/{draft}/approve",
            json={"reason": "approving from the assignee's seat"})
        state = [n["state"] for n in self.notices(card)
                 if n["notice_id"] == draft]
        self.promise("#636", 400 <= signed.status_code < 500
                     and state == ["draft"],
                     f"a seat with no approval right approved: "
                     f"{signed.status_code}, the notice is {state}")

    @unittest.expectedFailure
    def test_87_the_answer_to_her_contest_is_true_of_what_she_contested(self):
        """EXPECTED_FAILURE: #635 the answer to a contested handling is true of it; this step cannot flip on #635's landing alone: the change that lands #635 must have this step give one of the answers #635 defines for a contested handling and remove this mark.
        (Pins today's answer route and today's word `covered`, given by the
        seat the product routed her contest to; #635 names the answers a
        seat may give to a contested handling, and its change gives one of
        them here. Before the promise, her page must show that an answer was
        given: that is checked loudly, outside the mark.)
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        receipt, appeal_id, holder = self.need("a_receipt", "a_appeal",
                                               "a_holder")
        answer = self.seat(holder).post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "covered",
                  "reason": "the desk reopened the work at the west door"})
        self.assertEqual(answer.status_code, 200, answer.text)
        said = self.page(receipt)
        [contest] = [p for p in said if p.startswith(appeal.HELD)]
        self.assertIn(appeal.ANSWERED.split("{")[0].strip(), contest,
                      "her page does not show the answer given")
        about_a_notice = [s for s in (appeal.WHY_NOT["covered"],
                                      appeal.WHY_NOT["should_have_been"],
                                      appeal.WHY_NOT["correctly_not_covered"])
                          if s in contest] + (
            ["the word 'notice'"] if "notice" in contest.lower() else [])
        self.promise("#635", not about_a_notice,
                     f"her contest was of the close of her report; the "
                     f"answer on her page speaks of a notice: {contest!r}")

    def test_88_a_second_contest_is_filed_and_listed(self):
        card, receipt = self.need("b_card", "b_receipt")
        filed = self.member.post(
            f"/r/{receipt}", content="why=Nobody+came+to+the+west+door+for+"
            "an+hour.",
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(filed.status_code, 200, filed.text)
        self.assertIn(f"{appeal.HELD} {door.NOT_SEATED}", self.page(receipt))
        listed = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        [held] = [a for a in listed.json()["appeals"]
                  if a.get("card_id") == card]
        self.assertTrue(held.get("held_by"), "no seat holds it")
        self.case.update(b_appeal=held["appeal_id"],
                         b_holder=held["held_by"])

    @unittest.expectedFailure
    def test_89_the_holder_is_not_the_contested_seat_and_only_it_answers(
            self):
        """EXPECTED_FAILURE: #651 the holder is not the contested seat and only it answers.
        (Both halves are asked before the promise: who holds it, and what a
        seat that does not hold it gets when it answers.)
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        appeal_id, held = self.need("b_appeal", "b_holder")
        # her contest is of the handling of B's work: the seats it was
        # assigned to in step 6
        contested = {case.ASSIGNEE, case.APPROVER}
        other = next(s for s in (case.DISPATCHER, case.ONCALL, case.ASSIGNEE,
                                 case.APPROVER) if s != held)
        answered = self.seat(other).post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "covered",
                  "reason": "answered by a seat that does not hold it"})
        self.promise("#651", held not in contested
                     and 400 <= answered.status_code < 500,
                     f"held by {held} (contested: {sorted(contested)}); "
                     f"{other}, which does not hold it, answered "
                     f"{answered.status_code}")

    def test_90_the_apology_is_in_flight_when_its_expiry_passes(self):
        card, notice = self.need("d_card", "d_notice")
        desk = self.seat(case.APPROVER)
        ledger = desk.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        [approved] = [e["event_id"] for e in ledger.json()["entries"]
                      if e["literal"] == "notice.approved"]
        r = desk.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice named the wrong door",
            "corrects_event_id": approved, "corrects_notice_id": notice,
            "harmed_recipients": [case.HARMED]})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        [sealed] = [e["event_id"] for e in desk.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"]
        expiry = datetime.now(timezone.utc) + timedelta(seconds=20)
        r = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": sealed,
                  "expiry": expiry.isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        at_expiry = {}

        def in_flight():
            # the carrier holds her text until the expiry has passed, then
            # the approver reads the notices at that moment
            while datetime.now(timezone.utc) <= expiry + timedelta(seconds=1):
                time.sleep(0.5)
            for n in self.notices(card):
                if n["harm_correction"]:
                    at_expiry[n["notice_id"]] = (n["state"],
                                                 self.ladder(n),
                                                 self.ladder(n, "email"))

        self.carrier.hold[case.PHONE[case.HARMED]] = in_flight
        out = self.beat(errors_ok=True)
        self.assertNotIn(case.PHONE[case.HARMED], self.carrier.hold,
                         f"the apology was not sent on this beat: {out}")
        print(f"\n--- step 5.2a: at the expiry, her read: {at_expiry}; "
              f"the beat's errors: {out['errors']}", file=sys.stderr)
        [(confession, (state, sms, email))] = at_expiry.items()
        self.assertTrue({"queued", "sending"} & (set(sms) | set(email)),
                        f"no row was still in flight at the expiry: {sms} "
                        f"{email}")
        self.beat()
        [read] = [n for n in self.notices(card)
                  if n["notice_id"] == confession]
        self.assertEqual(read["state"], "expired", read)
        self.case["d_confession"] = confession

    @unittest.expectedFailure
    def test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up(self):
        """EXPECTED_FAILURE: #483 an expired dispatch leaves a follow-up.
        (Pins #483's own reason word, `dispatch_expired`, on the desk's
        escalations read, for the notice step 5.2a expired in flight.)
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        """
        confession, = self.need("d_confession")
        tasks = self.seat(case.APPROVER).get("/api/console/escalations")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        reasons = [t["reason"] for t in tasks.json()["escalations"]
                   if t["notice_id"] == confession]
        self.promise("#483", "dispatch_expired" in reasons,
                     f"the expired apology's follow-ups: {reasons}")

    # ── 0 · STEP ZERO, LAST: THE BURST ────────────────────────────────────
    def test_93_a_burst_queues_a_report(self):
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
        self.case["queued"] = (words if n == 39 else
                               f"Crowd report {n}: the west door is slow.")

    @unittest.expectedFailure
    def test_94_step_zero_the_queued_report_drains_under_the_app_login(self):
        """EXPECTED_FAILURE: #510 the drain runs under the app login.
        (#510: it finishes a row without a delete that login lacks.)
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        queued, = self.need("queued")
        drainer = intake_worker._connect(APP_DSN, T1)
        self.addCleanup(drainer.close)
        deadline = time.monotonic() + 150
        refused, arrived = None, False
        while time.monotonic() < deadline:
            try:
                intake_worker.drain_tick(drainer, tenant_id=T1)
            except psycopg.errors.InsufficientPrivilege as exc:
                # #510's gap is the missing right on the queue table; any
                # other database error is not the mark's
                if "intake_overflow" not in str(exc):
                    raise
                refused = f"{type(exc).__name__}: {exc}"
                break
            # whether her report arrived (the walk's own read)
            arrived = bool(self.read(
                "SELECT 1 FROM spine.reports WHERE tenant_id = %s AND "
                "content_text = %s", T1, queued))
            if arrived:
                break
            time.sleep(3)
        self.promise("#510", refused is None,
                     f"the drain was refused: {refused}")
        self.assertTrue(arrived, "her queued report never arrived")

    @unittest.expectedFailure
    def test_95_the_floor_rows_come_from_their_program(self):
        """EXPECTED_FAILURE: #461 a program prints the sixteen floors' rows; this step cannot flip on #461's landing alone: the change that lands #461 must point this step at the program it lands and remove this mark.
        (Pins a guessed entry, road/floors.py: no program on main prints
        them. #461's change points this step at the program it lands; the
        floors are read from exchange/MERGED_FLOORS_PROPOSAL.md.)
        EXPECTED_FAILURE_PATH: road/floors.py
        """
        gates = [g for g, _line in case.floors()]
        self.assertEqual(len(gates), 16, f"the floors' file names {gates}")
        program = case.REPO / "road" / "floors.py"
        printed = ""
        if program.exists():
            done = subprocess.run([sys.executable, str(program)],
                                  cwd=case.REPO, capture_output=True,
                                  text=True, timeout=300)
            printed = done.stdout
        missing = [g for g in gates if not re.search(
            rf"\b{re.escape(g)}\b", printed)]
        self.promise("#461", not missing, f"no program printed a row for "
                     f"{len(missing)} of the {len(gates)} floors")

    def test_99_every_connection_the_product_opened_was_the_app_login(self):
        kinds = {case.kind_of(case.Logins.split(o)[1]) for _s, o, _w, _k in
                 self.logins.seen if case.Logins.product(o)}
        self.assertTrue({"API", "worker", "intake worker"} <= kinds, kinds)
        processes = {case.Logins.split(o)[0] for _s, o, _w, _k in
                     self.logins.seen} - {None}
        self.assertEqual(processes, {"second API process",
                                     "the worker that dies"}, processes)
        # the database's own count of logins, against what was observed
        unseen = self.logins.unseen(self.read(case.LOGINS_READ))
        type(self).unseen = unseen
        wrong = self.logins.wrong()
        self.assertFalse(wrong, f"{len(wrong)} connections the product "
                         "opened were not the application's own login; the "
                         f"first: {wrong[:2]}")
        self.assertFalse(unseen, f"the database counted {len(unseen)} logins "
                         "that no observed entry opened; the first: "
                         f"{unseen[:2]}")

    def api(self):
        from packages.spine.api import app as api
        return api


if __name__ == "__main__":
    unittest.main()
