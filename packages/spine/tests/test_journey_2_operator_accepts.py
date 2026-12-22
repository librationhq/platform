"""M-4 · ESSENTIAL JOURNEY 2 — AN OPERATOR ACCEPTS RESPONSIBILITY, walked as
one story.

**THE UNIT (M-4, journey rehearsal 2 of 5).** Essential journey 2 from the
operator's side (the capability ledger's J-2). A report the machine routed
to the hall's duty seat, its work order drafted once the route was sealed,
waits at 07:00 with nobody on the desk. The clock notices and the page lane
pages the on-call. A named dispatcher signs in, answers the page, and hands
the card to a seat that never answers; the dispatcher redirects it with a
reason, and the named human who takes it acknowledges it in their own name.
The operator's sentence and signature go on the notice, the work is closed
and vouched for, and harm found afterwards is corrected and confessed.
Three more cards carry the rest of the console acts that no screen offers.
ONE fictional morning on the living loop's campus (Loop Hall), ONE method,
and the whole of it ends in the route's export verified by the published
verifier IN ITS OWN PROCESS with the CA and the head pinned. The same
verifier refuses the acceptance once it is re-attributed to someone else.

**ONE METHOD, ON PURPOSE** (the full-loop rehearsal's reason): every beat is
campus-wide, so a leg split into its own test would be walked by another
test's beat, and the stranger's export at the end must carry every leg.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (the living loop's rule, kept):
every seat's act is an HTTP route with a session cookie behind it (the
members' reports go through the intake route, which takes no session), and
every machine act is `worker.beat`, whose calendar seam is the REAL campus window
(`window.assemble_window` over 0119's ratified row). Three things are
neither, and each is named. The fixture is the living loop's campus, lifted
(its hall, annex and desk, its four residents with their SMS numbers, the
hall's timezone), plus one on-call contact and one extra seat. Mid-story
the directory marks that seat as left, an HR act no organ performs. An aged session token is minted
with `session.mint_token`'s `now`, the function the login itself mints
with. Everything else is a read.

**THE LEGS — each asserts the property and the refusal that proves it:**

| leg | property | refusal |
|---|---|---|
| ① the routed card (J-2) | BEAT 1 routes it to the desk, `(active, owner_assigned)`, the route naming the desk; the draft notice is the desk's; the same beat drafts ONE work order, `linked` in our own store | the next beat drafts no second order, opens no second clock and sends no second page |
| ② unavailable staff (J-2.unavailable) | at 07:00, before the desk opens, the routed clock opens a `card_waiting_owner_assigned` task and the page lane pages the on-call ONCE, on the `seam` channel; the page's seal names no member; a named seat answers the page | a second answer is 409; the answer closes nothing: the task stays open until a named human resolves it, once (a second resolve is 409) |
| ③ the interrupted session (J-2.interrupted) | sign-in sets a 12-hour HttpOnly, SameSite=strict cookie; signing in again restores the refused act | no cookie, a 12-hour-old token, this seat's own live payload under a changed signature, and a live payload signed with another key get the SAME 401, and the refused act writes nothing (each forged payload is asserted to parse and name a live seat, so only the signature refuses it); a seat the directory marks as left stops resolving on its next request. A token copied before logout is refused once logout answers (issue #602's first slice: logout records the session's end on the server) |
| ④ acceptance (J-2) | a named dispatcher assigns; the dispatcher redirects the unanswered hand-off with a typed reason; the assignee acknowledges and the resolve track moves to `acknowledged` | a body naming the dispatcher (422); a seat the directory never had, and one that has left (409); a second assignment (409); an acknowledgment by anyone but the assignee (403); a blank redirect reason (422); acting on the redirected-away row (409) |
| ⑤ the ten acts with no screen (J-all.inaccessible; J-1.ambiguity) | ratify · route · not-campus · attest-verification · corrections · confessions · reopen · work-order close · withdraw · instruction: each is driven through its route and moves what it exists to move; each seal it makes is in ⑥'s list under the session's name, except the confession's approval, which carries the human who named the harm (C1b) although a second seat posted it | at least one refusal per act (below); and per act, no non-test `.ts`/`.tsx` under `web/src` names its route segment, while the same scan finds the dispatcher lane's routes, which do have a screen |
| ⑥ the stranger (J-2, J-all.privacy) | GREEN with the head pinned; card A's story in order; every SEALED human act on the campus as one exact list (card, word, actor type, actor). The list takes every event under a human actor and every event whose word the product classes as human (`store.fold.HUMAN_ACT_LITERALS`) or as one either may seal (`test_human_act_actor.MIXED_ACTOR_LITERALS`, held complete against the production sites by that module's tooth two), so the machine's routing and linking stand beside the humans' acts: no act missing, none extra, no human word under the machine's name or another seat's. Two human acts seal no word and are asserted at their rows instead: answering the clock (`resolved_by`) and posting the confession (`authorized_by`) | the dispatcher lane, the escalations, the ledger and the export refuse a caller with no session, in one flat sentence; the acceptance re-attributed in a copy of the bundle is RED [canonical] |

⑤'s refusals: ratify with no session (401) and with a body naming the human
(422); a manual route for a card not in `routing_exception` (409);
not-campus with no session (401); attest before the work is done (409); a
correction naming an event that is sealed on another card of this campus,
card B's report (404, the id not echoed); a
confession whose expiry has passed (422) and a second confession of one
correction (409); reopen of a card that is not closed (409); a close cause
outside the typed set (422) and a second close (409); withdraw of a notice
nobody signed (409); a new instruction once the words are signed (409, and
the signed line stands).

**LEGS NOT WALKED — left out, each with its reason; none is stubbed.**
Some the tree cannot walk; two are walkable and left out by choice, and
say so (rows of `exchange/CAPABILITY_LEDGER.md`):
  * **J-2.unavailable, the assignment's own ack clock** (`assign.
    stale_escalated`): the assign route sets the deadline from the wall
    clock plus at least one minute (`AssignIn.ack_minutes > 0`), and the
    sweep reads the database's `now()`, so a breach needs a real minute to
    pass. This rehearsal does not sleep. The page's own ack clock
    (`page.stale_escalated`, 30 minutes on the database clock) is left out
    for the same reason.
  * **J-2.unavailable, the missing half:** the page is recorded, never
    delivered (0120's CHECK admits only `channel = 'seam'`; no pager wire);
    *(Corrected 2026-10-25, PG-1: a pager wire now exists for a fictional
    campus that set an on-call roster, fakes only, and each attempt is
    sealed; this journey sets no roster, so its page is still recorded and
    never delivered. The delivered leg is walked in
    `test_page_delivery_journeys.py`.)*
    nothing assigns or pages the backups `route.resolved` seals; the shield
    officer's backup seat does not exist (G-A16-b).
  * **J-2.interrupted's cure, in part:** since issue #602's first slice
    logout records the session's end on the server, and ③ witnesses a
    copied token refused after it. No screen offers sign-out yet (the
    console's control is a later slice), so the capability ledger's row is
    not moved here.
  * **J-all.inaccessible's cure:** screens for the ten acts, and any
    assistive-technology run (AC-7). ⑤ pins the absence of the screens.
  * **J-1.ambiguity's other half:** a U3 step that ABSTAINS is walkable and
    not walked; card B walks only the ambiguity gap.
  * **The CMMS:** the stub vendor refuses every create; card A's work order
    lives in our own store and is closed by a person, not polled.
  * **The return of card D:** `reopen_verdict_error`'s performer is the
    terminal organ (J-1.outsider, ruling 117), and these beats pin no
    authority, so that organ is unconfigured and the not-campus card
    reopened in ⑤ stays reopened here; journey 1's ⑥b walks the return.
  * **Card A's terminal:** D-7's walk to `resolved` is the living loop's;
    card A stops at `(active, verified_resolved)`.

**WHAT THIS CANNOT DO.** The model is a stub (the living loop's
`_confident`, and three answers derived from it), so every `ai_run` sealed
here is a seal of a stub. The SMS wire is the living loop's fake (ruling
71); nothing left this machine. The anchoring authority is the local
test-TSA; doors 4506 and 4510 could not verify the verifier's OpenSSL path
on CI's OpenSSL 3.0.x, and this file drives that same path. The story's
clock is passed to every beat: it starts at the living loop's `NOW` (07:00
in the hall's timezone, after hours by the real window), routing seals the
routed clock's deadline from it, and the story then moves its own clock one
microsecond past that sealed deadline (read from the seal) and keeps it
there for every later beat, so the breach is the story's own and not a
gap between two clocks (issue 1055). The routes run on the real clock.
The work order's packet is not in the bundle, only its hash, so the
stranger cannot re-derive that it
came from the route. Privacy is claimed only as far as it is asserted: the
dispatcher lane, the escalations, the ledger and the export are gated, and
the page's seal carries no member. The queue, the evidence and the notices stay open by
declared posture (Q-13; R3 and C2-3 gated the reads that name people), and
the export is the WHOLE tenant chain, every card's people in it.

**RED-FIRST — MEASURED on this module at `d96e4277`: 30 one-hunk sabotages
(27 of the maker's, and door 4552's m01, m07 and m11b, which the first cut
of this module survived), each applied to the tree, the module run, and the
file restored; all 30 RED, none survived:**

  * ① the draft's owner not the route's (`worker._understand`); organ 9
    drafting nothing (`_draft_work_orders`' LIMIT);
  * ② the routed clock never breaching (`escalation.py`'s fourth arm); the
    page window gate inverted (`paging.py`); a reporter in the page's seal;
    the page's answer closing the task; a page answered twice; the clock
    answered twice (`resolve_stale_task`);
  * ③ an expired token accepted; an expired token refused in other words;
    the signature comparison dropped (door 4552's m01); the directory's
    `active` ignored; a 24-hour TTL; logout leaving the cookie (all
    `api/session.py`); and one more, added 2026-11-26 and measured RED on
    issue #602's branch, not at `d96e4277`: the guard not reading the
    session's recorded end (`session.py::_session_is_open`);
  * ④ VALIDATE-AT-ASSIGN off (`assign/store.py`); any seat acknowledging
    (`console_api.py`); the acceptance sealed under the dispatcher's name;
  * ⑤ the instruction's typist not the session; a `done` close walking
    nothing (`workorder/store.py`); the apology's approver bound to another
    seat (`confession.py`); the correction's 404 echoing the id; the
    card predicate dropped from the correction's event check (door 4552's
    m11b, `correction.py`); ratify
    ignoring a named actor (`extra="ignore"`); the statespec's reopen guard
    open (RED as an ERROR: 0003's `cards_prior_terminal_check` raised
    through the route, where the lawful answer is a 409);
  * ⑥ every approval sealed as the machine, and an extra approval by a
    second seat sealed before the real one (`compose.py`); a human-act word
    this story never speaks (`assign.acknowledged_on_behalf`) sealed under
    the machine's name beside the real acknowledgment (door 4552's m07,
    `assign/store.py`); the export and the dispatcher lane ungated; the
    CLI's CANONICAL layer skipped.

**Not sabotaged, so not measured here:** the refusals of the manual route
and of attest before the work is done (each, as read, a guard beside the
engine's compare-and-swap), withdraw of a draft (its layers not read), the
instruction's 409 (0106's trigger, a migration), the one page per subject
(0120's unique constraint) and the one work order per card (0040's lease).
"""
import base64
import copy
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from packages.spine.tests import stranger_capture as capture
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    SESSION_COOKIE, SESSION_TTL_SECONDS, mint_token)
from packages.spine.store.fold import HUMAN_ACT_LITERALS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_human_act_actor as actors  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests.test_third_party_verifier import (  # noqa: E402
    VERIFIER)
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.window import assemble_window  # noqa: E402

T1, NOW, DESK, HALL, ANNEX = (loop.T1, loop.NOW, loop.DESK, loop.HALL,
                              loop.ANNEX)
#: The seats (0092 seeds all three): the dispatcher, the seat that never
#: answers, and the named human who takes the card.
DISPATCHER, ABSENT, ASSIGNEE = loop.SEAT, loop.OTHER_SEAT, "r-okafor"
#: A seat this fixture adds, which the directory marks as left mid-story.
LEFT = "loop-night"
#: A seat the directory has never had.
GHOST = "loop-nobody"
#: The campus's one on-call contact (0120: the page lane's recipient): the
#: dispatcher holds the pager, so the seat that answers was paged (#547).
ONCALL = DISPATCHER
REPORTER = "wren@example.edu"   # the living loop's `_report` files as her
#: The three remaining console acts with an API route and no screen (AC-7;
#: the capability map's list), by the route's last path segment.
#: (`withdraw`, `instruction` now have a screen in `CardNoticeActions.tsx`
#: (#3747 PR B1); `ratify`, `route`, `not-campus`, `attest-verification`, and
#: `close` now have a screen in `CardWorkActions.tsx` (#3748 Group 1).)
NO_SCREEN = ("corrections", "confessions", "reopen")
#: Console routes that DO have a screen (`Dispatch.tsx`, `CardNoticeActions.tsx`,
#: `CardWorkActions.tsx`): the same scan must find them, or its "absent"
#: verdicts measure nothing.
WITH_SCREEN = ("assign", "acknowledge", "reassign", "dispatch",
               "withdraw", "instruction",
               "ratify", "route", "not-campus", "attest-verification",
               "close")


def _answers(**u):
    """The living loop's confident answers with some steps replaced."""
    return lambda step: u.get(step) or loop._confident(step)


_BASE = {"rationale": "because", "confidence": 0.9}
#: U3 cannot tell the hall from the annex: a top-1/top-2 gap under §5.1's
#: floor, so the card waits for a person.
AMBIGUOUS = _answers(u3={**_BASE, "graph_release_ref": loop.RELEASE,
                         "candidates": [
                             {"entity_ref": HALL, "rank": 1, "score": 0.55},
                             {"entity_ref": ANNEX, "rank": 2, "score": 0.50}]})
#: U3 is sure it is the annex, which routes to nobody in this graph.
ANNEX_ONLY = _answers(u3={**_BASE, "graph_release_ref": loop.RELEASE,
                          "candidates": [
                              {"entity_ref": ANNEX, "rank": 1, "score": 0.95},
                              {"entity_ref": HALL, "rank": 2, "score": 0.20}]})
#: U1 reads the report as not the campus's.
NOT_OURS = _answers(u1={**_BASE, "campus_relevant": False,
                        "emergency_like": False, "person_implicating": False})


class OperatorAccepts(unittest.TestCase):
    # Reused whole from the living loop: its sign-in, its report, its
    # notice and work-order reads, its local authority (a real RFC-3161
    # signer and the CA a stranger pins), its skeptic (the route's export,
    # verified by the CLI in another process) and its teardown.
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _work_orders_of = loop.LivingLoop._work_orders_of
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        # The routes and the worker read the same database; a fixed signing
        # secret makes sign-in deterministic (the living loop's protocol).
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # THE CAMPUS — lifted from `test_living_loop.py`'s setUpClass, only
        # what this story needs: its release, hall, annex and desk, its four
        # residents with their SMS numbers, and the hall's timezone (the
        # real window reads it). Then the institution's own configuration,
        # which no organ writes: the on-call contact and one more seat.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
                "'2026-08-13','the living-loop campus')", (loop.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, loop.RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"m4-j2"}'))
            for node, kind, label in ((HALL, "space", "Loop Hall"),
                                      (ANNEX, "space", "Loop Annex"),
                                      (DESK, "duty_seat", "Loop Facilities")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, loop.RELEASE, ontology, node, kind, label))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, loop.RELEASE, ontology, HALL, DESK))
            for ref, endpoint in loop.EP.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, HALL, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", ("America/Los_Angeles", T1))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, ONCALL))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, "
                "'Loop Night Desk', crypt(%s, gen_salt('bf')))",
                (T1, LEFT, loop.PW))

    # ── the worker's clock, and the reads a witness is allowed ──────────
    def _beat(self, answers=None, wire=None, now=NOW):
        """ONE beat of the real worker: the stub model (when the story has
        a card to understand), the fake wire, the local authority, and the
        campus's REAL window, on the story's clock `now` (`NOW` until the
        story moves it past the deadline routing sealed)."""
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire or loop.FakeWire(), understanding=mind,
                          sign=self.sign, window_at=self.window, now=now)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _card(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card_id))
            return cur.fetchone()

    def _assignments(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT assignee_ref, state FROM "
                        "spine.assignment_states WHERE tenant_id = %s AND "
                        "card_id = %s ORDER BY assigned_at", (T1, card_id))
            return cur.fetchall()

    def _sealed(self, card_id, literal):
        """The folded events of one word on one card, by the operator's own
        (gated) ledger read."""
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card_id}/ledger").json()["entries"]
            if e["literal"] == literal]

    def _post_as(self, cookie, path, body):
        """One act under exactly this cookie, or under none."""
        self.client.cookies.clear()
        if cookie:
            self.client.cookies.set(SESSION_COOKIE, cookie)
        return self.client.post(path, json=body)

    # ── THE MORNING ─────────────────────────────────────────────────────
    # ponytail: one method, so the first red leg hides every leg after it;
    # split per leg-group, each on its own tenant with its own final export,
    # if a red ever needs the later legs measured in the same run.
    def test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT(
            self):
        self.sign, _, ca_path = self._authority()
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(NOW), "after_hours",
                         "the story's 07:00 is not before the desk opens")

        # ── ① THE ROUTED CARD. BEAT 1 understands the report, routes it
        # to the hall's desk, drafts the desk's notice and the work order.
        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        b1 = self._beat(loop._confident)
        self.assertEqual((b1["understanding"]["understood"],
                          b1["understanding"]["drafted"],
                          b1["workorder"]["drafted"]), (1, 1, 1), b1)
        self.assertEqual(self._card(card), ("active", "owner_assigned"))
        notice, state = self._notice_of(card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT owner_ref FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            self.assertEqual((state, cur.fetchone()[0]), ("draft", DESK),
                             "the draft is not the desk's, or it signed "
                             "itself")
        [(wo_id, wo_state, their_ref)] = self._work_orders_of(card)
        self.assertEqual((wo_state, their_ref), ("linked", wo_id))

        # ── ② NOBODY IS ON THE DESK AT 07:00. The story's clock passes the
        # acknowledgement deadline routing sealed (read from the seal), and
        # stays past it for every later beat. By that beat a clock has opened
        # ONE task and the same beat's page lane has paged the on-call ONCE,
        # on the seam channel: routing's own beat when the sweep compares the
        # deadline with the database's `now()`, the beat past it when the
        # sweep compares it with the beat's clock (issue 1055).
        later = loop.past_the_sealed_ack_deadline(self.conn, card)
        past = self._beat(now=later)
        self.assertEqual(
            sorted(b["stale"]["routed_tasks"] for b in (b1, past)), [0, 1],
            f"the routed clock was not opened ONCE, by routing's beat or by "
            f"the beat past the sealed deadline: {b1['stale']} "
            f"{past['stale']}")
        [opened] = [b for b in (b1, past) if b["stale"]["routed_tasks"]]
        self.assertEqual(opened["stale"]["routed_tasks"], 1, opened["stale"])
        self.assertEqual(opened["page"]["pages_sent"], 1, opened["page"])
        self.assertEqual(sum(b["page"]["pages_sent"] for b in (b1, past)), 1,
                         f"the on-call was not paged ONCE: {b1['page']} "
                         f"{past['page']}")
        again = self._beat(now=later)
        self.assertEqual((again["workorder"]["drafted"],
                          again["stale"]["routed_tasks"],
                          again["page"]["pages_sent"]), (0, 0, 0),
                         f"a second beat re-drafted, re-clocked or re-paged "
                         f"the same card: {again}")
        self.assertEqual(len(self._work_orders_of(card)), 1)

        # ── ③ THE OPERATOR ARRIVES — and a session is one shift.
        self.client.cookies.clear()
        flat = self.client.get("/api/console/dispatch")
        self.assertEqual(flat.status_code, 401, flat.text)
        self.client.cookies.clear()
        login = self.client.post("/api/console/session/login",
                                 json={"handle": DISPATCHER,
                                       "password": loop.PW})
        self.assertEqual(login.status_code, 200, login.text)
        cookie = login.headers["set-cookie"]
        for attribute in ("Max-Age=43200", "HttpOnly", "SameSite=strict",
                          "Path=/"):
            self.assertIn(attribute, cookie)
        me = login.json()["operator_id"]
        token = self.client.cookies.get(SESSION_COOKIE)
        lane = self.client.get("/api/console/dispatch").json()
        [page] = lane["pages"]
        self.assertEqual((page["card_id"], page["subject_kind"],
                          page["channel"], page["contact_ref"]),
                         (card, "escalation_task", "seam", ONCALL))
        self.assertEqual(lane["assignments"], [])

        # The shift ran past twelve hours: the cookie the browser still
        # holds is refused exactly as no cookie and a forged one are, and
        # the act it carried writes nothing.
        assign = f"/api/console/cards/{card}/assign"
        hand_off = {"assignee_ref": ABSENT, "ack_minutes": 30}
        aged = mint_token(me, T1,
                          now=int(time.time()) - SESSION_TTL_SECONDS - 1)
        # Two forgeries of the SIGNATURE, never of the shape: this seat's
        # own live payload under a changed signature, and a live payload
        # naming this seat, signed with another campus's key. Each payload
        # parses and names a live seat, so only the signature refuses it.
        msg, sig = token.split(".")
        resigned = f"{msg}.{'B' if sig[0] != 'B' else 'C'}{sig[1:]}"
        with mock.patch.dict(os.environ,
                             {"SPINE_SESSION_SECRET": "another-campus-key"}):
            foreign = mint_token(me, T1)
        for forged in (resigned, foreign):
            body = forged.split(".")[0]
            claims = json.loads(base64.urlsafe_b64decode(
                body + "=" * (-len(body) % 4)))
            self.assertEqual((claims["op"], claims["tid"]), (me, T1))
            self.assertGreater(claims["exp"], time.time())
        self.assertNotEqual(foreign.split(".")[1], sig)
        refused = [self._post_as(c, assign, hand_off)
                   for c in (None, aged, resigned, foreign)]
        self.assertEqual({(r.status_code, r.text) for r in refused},
                         {(401, flat.text)},
                         "an absent, an expired and a forged session are "
                         "told apart — or one of them acted")
        self.assertEqual(self._assignments(card), [])

        # The one revocation that IS built is the directory's: a seat the
        # institution marks as left stops resolving on its next request.
        self._sign_in(LEFT)
        night = self.client.cookies.get(SESSION_COOKIE)
        self.assertEqual(self.client.get(
            "/api/console/session/whoami").status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND handle = %s", (T1, LEFT))
        self.client.cookies.clear()
        self.client.cookies.set(SESSION_COOKIE, night)
        self.assertEqual(self.client.get(
            "/api/console/session/whoami").status_code, 401,
            "a seat that has left still acts on the token it held")

        # Logout records this session's end on the server (issue #602's
        # first slice): a token copied before it is refused afterwards.
        self._sign_in(DISPATCHER)
        copied = self.client.cookies.get(SESSION_COOKIE)
        self.assertEqual(self.client.post(
            "/api/console/session/logout").json(), {"signed_out": True})
        self.assertEqual(self.client.get(
            "/api/console/session/whoami").status_code, 401)
        self.client.cookies.set(SESSION_COOKIE, copied)
        self.assertEqual(self.client.get(
            "/api/console/session/whoami").status_code, 401,
            "a token copied before logout still resolves: the session's "
            "end was not recorded, or the guard does not read it")

        # ── ④ ACCEPTANCE. Signed in again, the dispatcher answers the page,
        # hands the card to a seat, and that seat never answers.
        self._sign_in(DISPATCHER)
        ack_page = f"/api/console/pages/{page['page_id']}/acknowledge"
        self.assertEqual(self.client.post(
            ack_page, json={"by": ABSENT}).status_code, 422)
        answered = self.client.post(ack_page, json={})
        self.assertEqual(answered.json(), {"page_id": page["page_id"],
                                           "acknowledged_by": DISPATCHER})
        self.assertEqual(self.client.post(ack_page, json={}).status_code, 409)
        tasks = [t for t in self.client.get(
            "/api/console/stale").json()["tasks"] if t["card_id"] == card]
        self.assertEqual([t["kind"] for t in tasks],
                         ["card_waiting_owner_assigned"],
                         "answering the page closed the breach under it")
        [task] = tasks

        for body, status in (({**hand_off, "assigned_by": ABSENT}, 422),
                             ({**hand_off, "assignee_ref": GHOST}, 409),
                             ({**hand_off, "assignee_ref": LEFT}, 409)):
            r = self.client.post(assign, json=body)
            self.assertEqual(r.status_code, status, f"{body}: {r.text}")
        self.assertEqual(self._assignments(card), [],
                         "a refused hand-off wrote an assignment")
        first = self.client.post(assign, json=hand_off)
        self.assertEqual(first.json()["assigned_by"], DISPATCHER, first.text)
        self.assertEqual(self.client.post(assign, json={
            **hand_off, "assignee_ref": ASSIGNEE}).status_code, 409,
            "a second assignment quietly won over the first")
        ack = f"/api/console/assignments/{first.json()['assignment_id']}"
        self.assertEqual(self.client.post(f"{ack}/acknowledge",
                                          json={}).status_code, 403,
                         "the dispatcher minted the assignee's acceptance")

        # The seat is unavailable: the dispatcher redirects the hand-off,
        # with a reason, to the named human who takes it.
        redirect = {"assignee_ref": ASSIGNEE, "ack_minutes": 30,
                    "reason": "ops-lead is off shift; the night desk "
                              "hands the corridor to R. Okafor"}
        self.assertEqual(self.client.post(f"{ack}/reassign", json={
            **redirect, "reason": "   "}).status_code, 422)
        moved = self.client.post(f"{ack}/reassign", json=redirect)
        self.assertEqual(moved.json()["reassigned_by"], DISPATCHER,
                         moved.text)
        self.assertEqual(self.client.post(f"{ack}/reassign",
                                          json=redirect).status_code, 409,
                         "the redirected-away row was acted on")
        self._sign_in(ASSIGNEE)
        accepted = self.client.post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            f"/acknowledge", json={})
        self.assertEqual(accepted.status_code, 200, accepted.text)
        self.assertEqual(self._card(card), ("active", "acknowledged"))
        self.assertEqual(self._assignments(card),
                         [(ABSENT, "reassigned"),
                          (ASSIGNEE, "assignee_acknowledged")])
        clock = f"/api/console/stale/{task['task_id']}/resolve"
        why = {"reason": "the corridor is mine; I am walking to the panel"}
        self.assertEqual(self.client.post(clock, json=why).status_code, 200)
        self.assertEqual(self.client.post(clock, json=why).status_code, 409)
        with self.conn.cursor() as cur:
            cur.execute("SELECT resolved_by FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND task_id = %s",
                        (T1, task["task_id"]))
            self.assertEqual(cur.fetchone()[0], ASSIGNEE)

        # ── ⑤ THE ACTS NO SCREEN OFFERS, each through its route.
        # instruction · the operator's one sentence, then the signature
        # that seals it.
        self._sign_in(DISPATCHER)
        line = "Use the west stair; the east corridor signs are dark."
        typed = self.client.post(f"/api/console/notices/{notice}/instruction",
                                 json={"line": line})
        self.assertEqual(typed.json()["typed_by"], DISPATCHER, typed.text)
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        signed = self.client.post(f"/api/console/notices/{notice}/approve",
                                  json={"reason": "the corridor must be told "
                                                  "which stair is lit",
                                        "rendering_hash": digest})
        self.assertEqual(signed.json()["approved_by"], DISPATCHER,
                         signed.text)
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": "Use any stair."}).status_code, 409,
            "the signed words moved")
        with self.conn.cursor() as cur:
            cur.execute("SELECT instruction FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            self.assertEqual(cur.fetchone()[0], line)
        self.assertEqual(self._beat(now=later)["dispatch"]["armed"], 1)

        # close · attest-verification · the work finished and vouched for.
        attest = f"/api/console/cards/{card}/attest-verification"
        vouched = {"reason_code":
                   "effect_requires_instrumented_or_regulated_test",
                   "evidence": "the corridor panel was load-tested; every "
                               "exit sign reads lit on battery and mains",
                   "override_reason": "no sample send exists yet; the fix "
                                      "is proven on the panel"}
        self.assertEqual(self.client.post(attest, json=vouched).status_code,
                         409, "the work was vouched for before it was done")
        close = f"/api/console/work-orders/{wo_id}/close"
        self.assertEqual(self.client.post(
            close, json={"cause": "fixed"}).status_code, 422)
        self.assertEqual(self.client.post(close, json={
            "cause": "done", "note": "panel breaker replaced"}).status_code,
            200)
        self.assertEqual(self.client.post(
            close, json={"cause": "done"}).status_code, 409)
        self.assertEqual(self._card(card), ("active", "work_done"))
        self.assertEqual(self.client.post(attest, json=vouched).status_code,
                         200)
        self.assertEqual(self._card(card), ("active", "verified_resolved"))

        # ratify · withdraw · card B: the machine cannot tell the hall from
        # the annex, so a named human ratifies; the desk's draft is signed,
        # then withdrawn before it flies.
        self._sign_in(DISPATCHER)
        b = self._report("The lights are out in Loop Hall and in the Loop "
                         "Annex next door.")
        self.assertEqual(
            self._beat(AMBIGUOUS, now=later)["understanding"]["to_a_human"], 1)
        self.assertEqual(self._card(b)[0], "triage_review")
        claims = {"issue_class": "utility.electric_power", "entity_ref": HALL,
                  "urgency": "elevated", "safety_adjacent": False,
                  "reason": "the annex has its own feed; this is the hall"}
        ratify = f"/api/console/cards/{b}/ratify"
        self.assertEqual(self._post_as(None, ratify, claims).status_code, 401)
        self._sign_in(DISPATCHER)
        self.assertEqual(self.client.post(ratify, json={
            **claims, "actor_ref": ABSENT}).status_code, 422)
        self.assertEqual(self.client.post(ratify, json=claims).status_code,
                         200)
        self.assertEqual(self._card(b)[0], "triaged")
        self.assertEqual(self._beat(now=later)["ratified"]["routed"], 1)
        self.assertEqual(self._card(b), ("active", "owner_assigned"))
        b_notice, _ = self._notice_of(b)
        withdraw = f"/api/console/notices/{b_notice}/withdraw"
        recall = {"reason": "the annex feed came back; the hall is lit"}
        self.assertEqual(self.client.post(withdraw, json=recall).status_code,
                         409, "a notice nobody signed was withdrawn")
        b_digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{b}/notices").json()["notices"]
            if n["notice_id"] == b_notice
        )
        self.assertEqual(self.client.post(
            f"/api/console/notices/{b_notice}/approve",
            json={"reason": "the hall must be told",
                  "rendering_hash": b_digest}).status_code, 200)
        self.assertEqual(self.client.post(withdraw, json=recall).status_code,
                         200)
        self.assertEqual(self._notice_of(b), (b_notice, "withdrawn"))

        # corrections · confessions · harm found after the work: the notice
        # sent a resident down a stair that was dark too.
        # The miss names an event that IS sealed — card B's report — on
        # another card of this campus, so the 404 is the card predicate's.
        [elsewhere] = self._sealed(b, "report.received")
        correct = f"/api/console/cards/{card}/corrections"
        harm = {"reason": "the west stair was dark as well; a resident was "
                          "sent down it",
                "corrects_event_id": self._sealed(card, "notice.approved")[0],
                "corrects_notice_id": notice,
                "harmed_recipients": [loop.OKAFOR]}
        missed = self.client.post(correct, json={
            **harm, "corrects_event_id": elsewhere})
        self.assertEqual(missed.status_code, 404,
                         f"card A was corrected by card B's event: "
                         f"{missed.text}")
        self.assertNotIn(elsewhere, missed.text, "the miss echoes the id")
        self.assertEqual(self.client.post(correct, json=harm).json()[
            "issued_by"], DISPATCHER)
        self._beat(now=later)
        [correction] = self._sealed(card, "correction.issued")
        confess = f"/api/console/cards/{card}/confessions"
        apology = {"correction_event_id": correction,
                   "expiry": (datetime.now(timezone.utc)
                              + timedelta(days=2)).isoformat()}
        self._sign_in(ABSENT)
        self.assertEqual(self.client.post(confess, json={
            **apology, "expiry": "2026-01-01T00:00:00+00:00"}).status_code,
            422)
        confessed = self.client.post(confess, json=apology)
        self.assertEqual((confessed.json()["approved_by"],
                          confessed.json()["authorized_by"]),
                         (DISPATCHER, ABSENT),
                         f"the apology flies under the seat that posted it, "
                         f"not the human who named the harm: "
                         f"{confessed.text}")
        self.assertEqual(self.client.post(confess, json=apology).status_code,
                         409)
        reaching = loop.FakeWire()
        self._beat(wire=reaching, now=later)
        self.assertEqual(reaching.sent, [loop.EP[loop.OKAFOR]])
        self._sign_in(DISPATCHER)

        # route · card C: the machine is sure it is the annex, which no seat
        # owns in this graph, so a named human routes it.
        c = self._report("The Loop Annex hallway lights are flickering.")
        self._beat(ANNEX_ONLY, now=later)
        self.assertEqual(self._card(c)[0], "routing_exception")
        manual = {"owner_ref": DESK, "reason": "the annex is the hall "
                                               "desk's until it has one"}
        self.assertEqual(self.client.post(f"/api/console/cards/{card}/route",
                                          json=manual).status_code, 409,
                         "a card the machine routed was routed again")
        self.assertEqual(self.client.post(f"/api/console/cards/{c}/route",
                                          json=manual).status_code, 200)
        self.assertEqual(self._card(c), ("active", "owner_assigned"))

        # not-campus · reopen · card D: not the campus's, closed by a name;
        # then the verdict is doubted and the card reopened.
        d = self._report("The bus shelter on the county road has no light.")
        self._beat(NOT_OURS, now=later)
        self.assertEqual(self._card(d)[0], "triage_review")
        reopen = {"reason": "the shelter is on campus land after all"}
        self.assertEqual(self.client.post(f"/api/console/cards/{card}/reopen",
                                          json=reopen).status_code, 409,
                         "a card that never closed was reopened")
        verdict = {"reason": "the county owns the shelter, not the campus"}
        self.assertEqual(self._post_as(
            None, f"/api/console/cards/{d}/not-campus", verdict).status_code,
            401)
        self._sign_in(DISPATCHER)
        self.assertEqual(self.client.post(
            f"/api/console/cards/{d}/not-campus", json=verdict).status_code,
            200)
        self.assertEqual(self._card(d)[0], "closed_not_campus")
        self.assertEqual(self.client.post(f"/api/console/cards/{d}/reopen",
                                          json=reopen).status_code, 200)
        self.assertEqual(self._card(d)[0], "reopened_for_correction")

        # …and the screen, per act: no non-test source under web/src names
        # the act's route segment, while the lane's own acts are found.
        # ponytail: a text scan of web/src, not a census of the built
        # bundle — a screen that spells the path some other way is unseen;
        # read the built bundle's fetch targets if one ever does.
        web = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
        source = [p.read_text(encoding="utf-8") for p in web.rglob("*")
                  if p.suffix in (".ts", ".tsx") and ".test." not in p.name]
        drawn = {seg for seg in NO_SCREEN + WITH_SCREEN
                 if any(re.search(rf"/{seg}\b", s) for s in source)}
        self.assertEqual(drawn, set(WITH_SCREEN),
                         "a screen now calls one of the ten acts (move J-2 "
                         "and AC-7 in the ledger in the same act), or the "
                         "scan no longer finds the screens that exist")

        # ── ⑥ THE STRANGER. The reads that name people refuse a caller
        # with no session; one beat folds and anchors the morning; the
        # route's export of card A is verified in another process.
        self.client.cookies.clear()
        for read in ("/api/console/dispatch", "/api/console/escalations",
                     f"/api/console/cards/{card}/ledger",
                     f"/api/console/cards/{card}/export"):
            self.assertEqual(self.client.get(read).text, flat.text, read)
        self._beat(now=later)
        events = self._skeptic(card, ca_path)
        label = {card: "A", b: "B", c: "C", d: "D"}
        self.assertLessEqual(set(label), {e["card_id"] for e in events})
        story = [e for e in events if e["card_id"] == card]
        rest = [e["literal"] for e in story]
        for literal in ("report.received", "route.resolved",
                        "workorder.drafted", "workorder.linked",
                        "report.stale_escalated", "page.sent",
                        "page.acknowledged", "assign.assigned",
                        "assign.reassigned", "assign.assigned",
                        "assign.acknowledged", "notice.approved",
                        "notice.dispatched", "workorder.closed",
                        "verification.class_selected",
                        "verification.confirmed", "correction.issued",
                        "notice.approved", "notice.dispatched"):
            self.assertIn(literal, rest, f"card A's verified chain does not "
                          f"carry {literal!r} after the acts before it")
            rest = rest[rest.index(literal) + 1:]
        [paged] = [e["payload"] for e in story if e["literal"] == "page.sent"]
        self.assertEqual(sorted(paged), ["ack_deadline", "channel", "contact",
                                         "kind", "page_id", "subject_id",
                                         "subject_kind"],
                         "the page's seal carries more than the breach")
        [routed] = [e["payload"] for e in story
                    if e["literal"] == "route.resolved"]
        self.assertEqual(routed["owner_ref"], DESK)

        # EVERY sealed human act on the campus, as a list, under the name
        # that made it. The vocabulary is the product's, never typed here:
        # the words the fold refuses without a human (`HUMAN_ACT_LITERALS`)
        # and the words a human or the machine may seal
        # (`MIXED_ACTOR_LITERALS`, which that module's tooth two holds
        # complete against every production site sealing a human actor),
        # plus any event under a human actor. None missing, none extra, none
        # under the machine's name or another seat's.
        vocabulary = HUMAN_ACT_LITERALS | actors.MIXED_ACTOR_LITERALS
        acts = sorted((label.get(e["card_id"], "?"), e["literal"],
                       e["actor_type"], e["actor_ref"]) for e in events
                      if e["actor_type"] == "human"
                      or e["literal"] in vocabulary)
        seat = ("human", DISPATCHER)
        member = ("human", REPORTER)
        machine = ("system_job", "route.resolve")
        linked = ("system_job", "workorder.link")   # organ 9, our own store
        self.assertEqual(acts, sorted([
            ("A", "report.received", *member),
            ("A", "route.resolved", *machine),
            ("A", "workorder.linked", *linked),
            ("A", "page.acknowledged", *seat),
            ("A", "assign.assigned", *seat),
            ("A", "assign.reassigned", *seat),
            ("A", "assign.assigned", *seat),
            ("A", "assign.acknowledged", "human", ASSIGNEE),
            ("A", "notice.approved", *seat),
            ("A", "workorder.closed", *seat),
            ("A", "verification.class_selected", *seat),
            ("A", "verification.confirmed", *seat),
            ("A", "correction.issued", *seat),
            ("A", "notice.approved", *seat),
            ("B", "report.received", *member),
            ("B", "claim.ratified", *seat),
            ("B", "route.resolved", *machine),
            ("B", "workorder.linked", *linked),
            ("B", "notice.approved", *seat),
            ("B", "notice.withdrawn", *seat),
            ("C", "report.received", *member),
            ("C", "route.resolved", *seat),
            ("C", "workorder.linked", *linked),
            ("D", "report.received", *member),
            ("D", "report.dispositioned", *seat),
            ("D", "card.reopened", *seat),
            ("?", "access.member_view", *seat),
            ("?", "access.member_view", *seat),
            ("?", "access.member_view", *seat)]),
            "the verified chain does not carry every sealed human act, once, "
            "under the name that made it (or a human word under another)")
        # The three gated ledger reads while preparing and checking the
        # correction are card-free access records. Each names its exact
        # served card, and the multiset above counts its witnessed actor.
        reads = [(e["card_id"], e["payload"]["scope"], e["payload"]["subjects"])
                 for e in events if e["literal"] == "access.member_view"]
        self.assertEqual(reads, [
            (None, "console.card_ledger", {"card": [read_card]})
            for read_card in (b, card, card)
        ])
        [(taken, by)] = [(e["payload"]["to"], e["payload"]["from"])
                         for e in story if e["literal"] == "assign.reassigned"]
        self.assertEqual((taken, by), (ASSIGNEE, ABSENT))

        # …and the same stranger refuses the acceptance re-attributed after
        # the fact: one changed field, the same pins, another process.
        with self.conn.cursor() as cur:
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (T1,))
            head_seq, head_hash = cur.fetchone()
        self._sign_in(DISPATCHER)
        capture_before = capture.before_response(self, T1)
        captured_response = self.client.get(f"/api/console/cards/{card}/export")
        capture.response(self, "secondary", captured_response, ca_path, capture_before)
        bundle = captured_response.json()
        forged_bundle = copy.deepcopy(bundle)
        [mine] = [e for e in forged_bundle["events"] if e["card_id"] == card
                  and e["literal"] == "assign.acknowledged"]
        mine["actor_ref"] = DISPATCHER
        work = tempfile.mkdtemp(prefix="libration-journey-2-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "re-attributed.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(forged_bundle, f)
        capture.before_invocation(self, "rewrite", [sys.executable, VERIFIER, path, '--ca', ca_path, '--head', f'{head_seq}:{bytes(head_hash).hex()}'])
        refused = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        capture.invocation(self, "rewrite", refused)
        self.assertEqual(refused.returncode, 1,
                         refused.stdout + refused.stderr)
        self.assertTrue(refused.stdout.startswith("RED [canonical]"),
                        refused.stdout)


if __name__ == "__main__":
    unittest.main()
