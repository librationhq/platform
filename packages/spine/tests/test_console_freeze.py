"""R2 · THE FREEZE SWITCH — the gravest control gets its named human.

**WHAT THIS ARC IS.** Founder ruling R2 (frontier council 2026-08-12):
*"A7 BLESSED — §5.8's READING IS THE DRAWING. I build the freeze switch from
the locked candidate's own motion: hold-to-throw … + typed reason → sealed
send_freeze_episodes row → the standing strip flips FROZEN with
owner/reason/time; unfreeze is the same ceremony reversed; both sealed."*

**WHY THE WITNESS BELOW THAT DRIVES A SEND IS THE ONE TO PROTECT.** Every
other test here can pass against a route that writes a beautiful, named,
reasoned, sealed episode over a switch THE DISPATCH FENCE DOES NOT READ — a
console that reports a campus stopped while every byte still moves, which is
the worst failure this product can have. `test_the_FENCE_REFUSES_A_SEND_
under_a_route_thrown_freeze` closes that: it throws through the ROUTE and then
drives `notify/send.py::_move`'s `queued → sending` transition, which is the
fence itself (the freeze legs ride that UPDATE — `send.py:171-181`, the D1
door's F2: *"the kill switch fences AUTHORIZATION at the outbox — but the
worker writes to the DB between every two wire calls, and that is exactly
where an emergency stop must bite"*). The private `_move` is imported
deliberately rather than reconstructing an outbox+approval+snapshot graph
around `run_send`: the fence is what is under test, and the shortest path to
the real fence is the honest one. `test_console_posture.py` guards the OTHER
half of the same seam — that the DISPLAY reproduces the fence's predicate —
by reading `send.py`'s SQL out of its source.

**THE ATTRIBUTION WITNESS IS THE 0093 LESSON, ONE LAYER UP.** 0093 had just
cured tied-throw attribution in the READ; a route that answered a second throw
by quietly re-writing `thrown_by` would re-create the same defect in the
WRITE. `test_a_DOUBLE_THROW_is_409_naming_the_STANDING_owner` holds it: the
first thrower's name and reason survive a second operator's throw, and the
second operator is TOLD who already stopped the campus.

**MODULE-LEVEL NOTE — RUN THIS FILE DIRECTLY.** Built and exercised with
`SPINE_TEST_WORKER=401 python3 -m unittest packages.spine.tests.
test_console_freeze -v`. It is auto-discovered by `evals/statespec_shards.py`
(`GLOB = "test*.py"`) and rides the sharded gate with zero edits to `evals/`.
"""
import inspect
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    FreezeIn, FreezeReasonIn, LiftIn, console_lift_freeze,
    console_review_freeze_reason, console_throw_freeze)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.freeze import (  # noqa: E402
    StaleFreezeLift, review_freeze_reason, set_freeze)
from packages.spine.notify.send import _move  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: The two seeded seats this file signs in as — both FICTIONAL (0092).
SEAT = "dean-rivera"
OTHER_SEAT = "ops-lead"
#: The console component's own clock, read out of the TSX. §5.8's drawn throw
#: is a 3000ms press, and `test_console_design.py` holds the constant to the
#: `--dur-freeze-throw` token; this file holds the SURFACE to the constant.
WEB = (pathlib.Path(__file__).resolve().parents[3] / "web" / "src" / "console")


class FreezeRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        # A FIXED signing secret so sign-in is deterministic (test_session.py's
        # reason: unset, the module signs with an ephemeral per-run key).
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        # SEAT THE WORLD OPEN, THE LAWFUL WAY. The episode log is INSERT-only
        # (0083) and there is no way to clear it — nor should there be — so
        # each test normalizes the SWITCH and reads the log by DELTA below.
        # `freeze.py:41-50` prescribes exactly this protocol for a fixture:
        # read the state first, call only on a real move.
        if self._switch() and self._switch()[0]:
            set_freeze(self.conn, actor_ref="fixture",
                       reason="seating the world open for a test",
                       frozen=False, tenant_id=T1)

    # ── fixtures + readers ──────────────────────────────────────────────────
    def _sign_in(self, handle=SEAT, password=PW):
        self.client.cookies.clear()
        return self.client.post("/api/console/session/login",
                                json={"handle": handle, "password": password})

    def _throw(self, **body):
        return self.client.post("/api/console/send-posture/freeze", json=body)

    def _lift(self, **body):
        return self.client.post("/api/console/send-posture/freeze/lift",
                                json=body)

    def _review_reason(self, **body):
        return self.client.post("/api/console/send-posture/freeze/reason",
                                json=body)

    def _switch(self):
        """The campus switch's OWN row — the standing state and the human it
        names. `None` when this campus has never thrown it."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT frozen, thrown_by, reason FROM "
                        "spine.tenant_send_freeze WHERE tenant_id = %s", (T1,))
            return cur.fetchone()

    def _frozen(self) -> bool:
        """**THE STANDING STATE, READ THE WAY THE FENCE READS IT** — a campus
        with no row is NOT FROZEN (`send.py`'s COALESCE). The invariant these
        tests hold is the STATE, never the row's existence: `setUp` lifts a
        freeze the lawful way, which leaves an unfrozen row behind, and 0083
        forbids deleting it. A test that asserted "no row" would pass first in
        the class and fail second for a reason that is not about the act."""
        row = self._switch()
        return bool(row[0]) if row else False

    def _episodes(self):
        """This campus's episode log, oldest first — 0093's monotonic key is
        what makes 'oldest first' a fact rather than a coin toss."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT action, actor_ref, reason FROM "
                        "spine.send_freeze_episodes WHERE scope = 'tenant' "
                        "AND tenant_id = %s ORDER BY at, episode_seq", (T1,))
            return cur.fetchall()

    def _queued_delivery(self):
        """One card, one notice, one QUEUED delivery row — the least fixture
        the fence can be driven against. Endpoint is the fictional register's
        own 555-01xx (`test_fictional_register.py`)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, card))
            cur.execute("INSERT INTO spine.notices (tenant_id, card_id, "
                        "audience_idx, owner_ref) VALUES (%s,%s,0,'ops-lead') "
                        "RETURNING notice_id", (T1, card))
            notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state, endpoint) VALUES "
                "(%s,%s,'freeze-witness-1','sms','queued','+12125550143') "
                "RETURNING delivery_id", (T1, notice))
            return card, str(cur.fetchone()[0])

    def _drive_one_send(self, card, delivery):
        """THE FENCE ITSELF — `queued → sending`, the move the freeze legs
        ride. Raises `EpochStale` under a live freeze; moves the row
        otherwise."""
        _move(self.conn, tenant_id=T1, card_id=card, delivery_id=delivery,
              expect="queued", to="sending")

    def _state_of(self, delivery):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND delivery_id = %s",
                        (T1, delivery))
            return cur.fetchone()[0]

    # ── 1 · the act this arc exists for ─────────────────────────────────────
    def test_the_route_THROWS_and_the_EPISODE_NAMES_THE_SESSION_OPERATOR(self):
        """**A NAMED HUMAN STOPS EVERY SEND ON THIS CAMPUS WITH THEIR OWN
        HAND** — and the permanent record names the human the SYSTEM
        witnessed, never a string a caller supplied. RED before the route
        existed (404, no such path)."""
        before = len(self._episodes())
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._throw(reason="a burst main in Cadwell Commons")
        self.assertEqual(r.status_code, 200, r.text)

        frozen, thrown_by, reason = self._switch()
        self.assertTrue(frozen, "the campus switch did not move")
        self.assertEqual(thrown_by, SEAT,
                         "the switch names a caller's string, not the "
                         "SESSION operator — the gravest control is signed "
                         "by whoever the system witnessed or by nobody")
        self.assertIn("Cadwell Commons", reason)

        episodes = self._episodes()
        self.assertEqual(len(episodes) - before, 1,
                         "one act is one episode (0083)")
        self.assertEqual(episodes[-1][0], "frozen")
        self.assertEqual(episodes[-1][1], SEAT)
        self.assertIn("Cadwell Commons", episodes[-1][2])

    def test_the_ANSWER_IS_THE_POSTURE_READ_the_strip_already_makes(self):
        """**THE THROW LANDS VISIBLE IN THE SAME READ THE RAIL ASKS.** The
        route's answer is not a second statement of the truth — it IS
        `read_send_posture`, so there is no place for the act's report and the
        strip's row to disagree. R2's blessed sentence, held field by field:
        *"the standing strip flips FROZEN with owner/reason/time."*"""
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._throw(reason="the fire panel is in alarm")
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()

        self.assertFalse(body["sends_open"])
        self.assertTrue(body["frozen_for_campus"],
                        "the strip cannot tell which switch to offer without "
                        "this field")
        self.assertEqual(body["thrown_by"], SEAT)          # owner
        self.assertEqual(body["reason"], "the fire panel is in alarm")
        self.assertIsNotNone(body["at"], "the strip has no time to show")
        self.assertEqual(body["scope"], "tenant")

        # the SAME read, asked independently — byte for byte.
        posture = read_send_posture(self.conn, tenant_id=T1)
        self.assertEqual(body, posture.model_dump(mode="json"),
                         "the act's answer and the rail's read disagree")

    def test_the_thrower_is_the_SESSION_seat_not_the_first_seat(self):
        """A DIFFERENT seat throws and the episode follows the session — proof
        the name tracks the cookie rather than a constant that happens to
        match. A stuck-`dean-rivera` route passes the test above and fails
        this one."""
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        self.assertEqual(self._throw(reason="second seat").status_code, 200)
        self.assertEqual(self._switch()[1], OTHER_SEAT)
        self.assertEqual(self._episodes()[-1][1], OTHER_SEAT)

    def test_the_LIFT_is_a_NEW_EPISODE_never_an_erasure(self):
        """§5.8: *"Lifting a freeze is the same ceremony as throwing one — it
        is a new episode, never an erasure"* (`freeze.py:26-27`). Both stand
        in the log afterwards, in order, each with its own human and reason."""
        before = len(self._episodes())
        self.assertEqual(self._sign_in().status_code, 200)
        thrown = self._throw(reason="water main, west quad")
        self.assertEqual(thrown.status_code, 200)
        r = self._lift(reason="the main is capped and the crews are clear",
                       freeze_episode=thrown.json()["campus_episode"])
        self.assertEqual(r.status_code, 200, r.text)

        self.assertFalse(self._switch()[0], "the switch did not lift")
        episodes = self._episodes()[before:]
        self.assertEqual([e[0] for e in episodes], ["frozen", "unfrozen"],
                         "the lift erased the throw instead of following it")
        self.assertEqual([e[1] for e in episodes], [SEAT, SEAT])
        self.assertIn("capped", episodes[1][2])
        # AND THE OPEN SWITCH SHOWS NO NAME (posture.py's own law): a lifted
        # freeze is history, and showing its name beside an open switch reads
        # as a live one.
        self.assertTrue(r.json()["sends_open"])
        self.assertIsNone(r.json()["thrown_by"])

    # ── 2 · THE POINT OF THE SWITCH — the fence actually refuses ────────────
    def test_the_FENCE_REFUSES_A_SEND_under_a_route_thrown_freeze(self):
        """**THE WITNESS THIS WHOLE ARC IS FOR.** A freeze thrown through the
        ROUTE stops a real send at the real fence, and a lift through the
        ROUTE lets the same row proceed. Without this, every other green test
        here is a report about a switch nothing reads."""
        card, delivery = self._queued_delivery()
        self.assertEqual(self._sign_in().status_code, 200)
        thrown = self._throw(reason="stop everything now")
        self.assertEqual(thrown.status_code, 200)

        with self.assertRaises(EpochStale) as caught:
            self._drive_one_send(card, delivery)
        self.assertIn("FREEZE", str(caught.exception))
        self.assertEqual(self._state_of(delivery), "queued",
                         "the fence let the row move under a live freeze")

        self.assertEqual(
            self._lift(reason="the hazard is cleared",
                       freeze_episode=thrown.json()["campus_episode"])
            .status_code, 200)
        self._drive_one_send(card, delivery)
        self.assertEqual(self._state_of(delivery), "sending",
                         "the lift did not re-open the fence — the switch "
                         "the console throws is not the one that governs "
                         "sends")

    # ── 3 · the refusals, each its own honest answer ────────────────────────
    def test_NO_SESSION_refuses_401_and_NAMES_NOBODY(self):
        """No cookie → the acting-plane guard's flat 401, before the switch is
        touched, and the sentence names no operator handle: an unwitnessed
        caller may not learn who sits at this campus's seat. **There is no
        machine path to a freeze** — asserted STRUCTURALLY on BOTH routes,
        because a route that merely happens to 401 today could be un-guarded
        by an edit no behavioural test would catch."""
        before = len(self._episodes())
        for post, body in (
            (self._throw, {"reason": "no session"}),
            (self._lift, {"reason": "no session",
                          "freeze_episode": str(uuid.uuid4())}),
            (self._review_reason, {"freeze_episode": str(uuid.uuid4()),
                                   "decision": "confirmed"}),
        ):
            r = post(**body)
            self.assertEqual(r.status_code, 401, r.text)
            self.assertNotIn(SEAT, r.text)
            self.assertNotIn(OTHER_SEAT, r.text)
        self.assertFalse(self._frozen(),
                         "an unwitnessed caller moved the gravest switch")
        self.assertEqual(len(self._episodes()), before,
                         "a refused, unwitnessed throw wrote an episode")

        for handler in (console_throw_freeze, console_lift_freeze,
                        console_review_freeze_reason):
            sig = inspect.signature(handler)
            self.assertIs(sig.parameters["operator"].default.dependency,
                          require_operator,
                          f"{handler.__name__} is not behind the acting-plane "
                          f"guard — ONLY a named human throws this switch")
            self.assertEqual(
                [p for p in sig.parameters if "actor" in p or "thrower" in p],
                [], "the handler has a parameter a caller could bind an "
                    "actor to")
        for model in (FreezeIn, LiftIn, FreezeReasonIn):
            self.assertEqual(
                model.model_config.get("extra"), "forbid",
                f"{model.__name__} does not FORBID extras — a smuggled "
                "actor would be silently dropped")

    def test_a_body_that_NAMES_A_THROWER_is_REFUSED_not_reinterpreted(self):
        """The house posture on every act whose whole point is WHO did it
        (`WithdrawIn`, `ApproveIn`, `ResolveIn`, `session.py::LoginIn`): a
        body smuggling an actor is REFUSED (extra=forbid → 422), never
        silently dropped and re-attributed to the session operator."""
        self.assertEqual(self._sign_in().status_code, 200)
        before = len(self._episodes())
        r = self._throw(reason="stop", actor_ref="ghost-in-the-body")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertFalse(self._frozen(), "a refused throw moved the switch")
        self.assertEqual(len(self._episodes()), before,
                         "a refused throw wrote an episode")

    def test_a_BLANK_reason_refuses_422_in_BOTH_directions(self):
        """0083 refuses an empty reason AT THE SCHEMA; `Field(min_length=1)`
        refuses `""` at the model; this refuses the whitespace-only reason,
        which is the same false record one space over. Both directions,
        because a lift nobody can explain un-silences a campus on no account
        at all."""
        self.assertEqual(self._sign_in().status_code, 200)
        before = len(self._episodes())
        for reason in ("", "   ", "\t\n "):
            self.assertEqual(self._throw(reason=reason).status_code, 422)
        self.assertFalse(self._frozen())
        self.assertEqual(len(self._episodes()), before,
                         "a refused throw wrote an episode")

        thrown = self._throw(reason="a real reason")
        self.assertEqual(thrown.status_code, 200)
        ep = thrown.json()["campus_episode"]
        for reason in ("", "   "):
            self.assertEqual(
                self._lift(reason=reason, freeze_episode=ep).status_code, 422)
        self.assertTrue(self._switch()[0], "a refused lift moved the switch")

    def test_a_reason_the_SCHEMA_would_refuse_is_refused_AT_THE_EDGE(self):
        """0083's CHECK caps the reason at 512 and forbids control characters.
        Reaching the database with either would be a 500 out of an acting
        route — the schema's refusal is right and it is the WRONG place for a
        typed reason to die. The edge refuses first, kindly, and writes
        nothing (`freeze.py:37-40`'s own posture: *"this check is the
        earlier, kinder error, never the only one"*)."""
        self.assertEqual(self._sign_in().status_code, 200)
        before = len(self._episodes())
        self.assertEqual(self._throw(reason="x" * 513).status_code, 422)
        self.assertEqual(self._throw(reason="two\nlines").status_code, 422)
        self.assertFalse(self._frozen())
        self.assertEqual(len(self._episodes()), before,
                         "a reason the schema would refuse reached the "
                         "database and wrote an episode")
        # and the boundary itself is admitted, so the cap is a cap and not an
        # off-by-one refusal of a lawful reason.
        self.assertEqual(self._throw(reason="x" * 512).status_code, 200)

    # ── 4 · the CAS — 0093's attribution lesson, one layer up ───────────────
    def test_a_DOUBLE_THROW_is_409_naming_the_STANDING_owner(self):
        """**A SECOND THROW NEVER RE-WRITES THE FIRST THROWER'S NAME.** The
        campus is already stopped; the second operator learns WHO stopped it,
        WHY, and WHEN, instead of silently taking credit for a state they did
        not create. 0093 had just cured tied-throw attribution in the READ —
        a route that re-threw would re-create it in the WRITE."""
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._throw(reason="the west quad is flooding")
                         .status_code, 200)
        before = len(self._episodes())

        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        r = self._throw(reason="I also think we should stop")
        self.assertEqual(r.status_code, 409, r.text)
        body = r.json()
        detail = body["detail"]
        self.assertIn(SEAT, detail, "the 409 does not name the human who "
                                    "already stopped this campus")
        self.assertIn("flooding", detail, "the 409 does not carry the "
                                          "standing reason")
        self.assertFalse(body["posture"]["sends_open"])
        self.assertTrue(body["posture"]["frozen_for_campus"])
        self.assertEqual(body["posture"]["thrown_by"], SEAT)

        frozen, thrown_by, reason = self._switch()
        self.assertTrue(frozen)
        self.assertEqual(thrown_by, SEAT, "a second throw RE-ATTRIBUTED the "
                                          "standing freeze")
        self.assertIn("flooding", reason)
        self.assertEqual(len(self._episodes()), before,
                         "a refused re-throw wrote an episode")

    def test_the_RACE_arm_names_the_class_POSTGRES_ACTUALLY_RAISES(self):
        """**THE `except` CLAUSE IS PINNED TO A REAL EXCEPTION.** The route's
        CAS reads the switch first, so between that read and the write a
        second operator can move it — and 0083 is the layer that cannot be
        raced. The route turns that refusal into the same 409, but only if it
        names the class postgres actually raises: an `except` on the wrong
        class is dead code that turns a race into a 500 on the gravest control
        in the product.

        Driven DIRECTLY, because a route cannot interleave with itself. If
        0083's refusal ever changes its SQLSTATE, this goes RED here rather
        than in production."""
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._throw(reason="a real stop").status_code, 200)
        with self.assertRaises(psycopg.errors.RaiseException) as caught:
            set_freeze(self.conn, actor_ref=SEAT, reason="the racing throw",
                       frozen=True, tenant_id=T1)
        self.assertIn("already where you are putting it",
                      str(caught.exception))
        # and the first thrower's attribution survived the race, which is the
        # property the whole layer exists for.
        self.assertEqual(self._switch()[1], SEAT)
        self.assertIn("a real stop", self._switch()[2])

    def test_the_RACE_ARM_IS_REACHED_THROUGH_THE_ROUTE_and_answers_409(self):
        """**THE SIX-LINE MOCK TEST THE R2 DOOR OWED** (the 2026-08-21
        re-door's F3).

        The witness above drives `set_freeze` DIRECTLY, so it proves what
        postgres raises and NOTHING about the route that must catch it:
        re-pointing `_move_switch`'s `except psycopg.errors.RaiseException` to
        `CheckViolation` left that test fully GREEN while the real race turned
        the gravest control in the product into a 500 — a wordless server
        error on the act that stops every send on a campus.

        A route cannot interleave with itself, so the race is REPRODUCED at
        its own seam: `_campus_switch` is the read the CAS decides on, and a
        patched one that answers "not frozen" for a campus that IS frozen is
        exactly the state the route lands in when a colleague moves the switch
        between its read and its write. The CAS then passes, `set_freeze`
        meets 0083, and this asserts what the OPERATOR gets — 409, in the
        schema's own words, not a 500.

        **AND THE STANDING OWNER SURVIVES IT**, which is the property the
        whole layer exists for: the refused write never landed, so `thrown_by`
        and the reason still name the human who really stopped this campus.
        (The raced 409 carries 0083's sentence, which names no human — only
        the CAS refusal one layer up can, and
        `test_a_DOUBLE_THROW_is_409_naming_the_STANDING_owner` holds that.)"""
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._throw(reason="a real stop").status_code, 200)
        before = len(self._episodes())

        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        real_set_freeze = set_freeze
        with mock.patch(
                "packages.spine.api.console_api.set_freeze",
                side_effect=lambda *a, **kw: real_set_freeze(
                    *a, **{**kw, "report_already_at_state": False})):
            r = self._throw(reason="the racing throw")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("already where you are putting it", r.json()["detail"],
                      "the raced write did not come back as the SCHEMA's own "
                      "refusal — an `except` on the wrong class turns this "
                      "into a 500 on the gravest control in the product")
        self.assertNotIn("CONTEXT:", r.json()["detail"],
                         "the 409 leaks postgres's CONTEXT block at the "
                         "operator")

        frozen, thrown_by, reason = self._switch()
        self.assertTrue(frozen)
        self.assertEqual(thrown_by, SEAT, "the raced throw RE-ATTRIBUTED the "
                                          "standing freeze")
        self.assertIn("a real stop", reason)
        self.assertEqual(len(self._episodes()), before,
                         "a refused raced throw wrote an episode")

    def test_LIFTING_an_unfrozen_campus_is_409_and_NAMES_NOBODY(self):
        """The other half of the CAS. There is no standing freeze, so there is
        no owner to name — and naming the last human to LIFT one would read as
        a live freeze thrown by them (`posture.py`'s own law). It says the
        true thing and stops."""
        before = len(self._episodes())
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._lift(reason="lifting a switch nobody threw",
                       freeze_episode=str(uuid.uuid4()))
        self.assertEqual(r.status_code, 409, r.text)
        self.assertNotIn(SEAT, r.json()["detail"])
        self.assertTrue(r.json()["posture"]["sends_open"])
        self.assertFalse(r.json()["posture"]["frozen_for_campus"])
        self.assertFalse(self._frozen())
        self.assertEqual(len(self._episodes()), before,
                         "a refused lift wrote an episode")

        # and after a real throw+lift the SECOND lift is refused the same way,
        # naming nobody — the lifted freeze is history.
        thrown = self._throw(reason="a real stop")
        self.assertEqual(thrown.status_code, 200)
        ep = thrown.json()["campus_episode"]
        self.assertEqual(
            self._lift(reason="a real thaw", freeze_episode=ep).status_code,
            200)
        again = self._lift(reason="thawing what is already thawed",
                           freeze_episode=ep)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertNotIn(SEAT, again.json()["detail"])

    def test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands(self):
        """The campus switch is this seat's; the platform switch is not. A
        campus lift under a live GLOBAL freeze succeeds on its own switch and
        the answer STILL reads frozen — because the fence still refuses, and
        the route's answer is the fence's own reading, not a report about the
        one row it touched."""
        self.assertEqual(self._sign_in().status_code, 200)
        thrown = self._throw(reason="campus stop")
        self.assertEqual(thrown.status_code, 200)
        ep = thrown.json()["campus_episode"]
        set_freeze(self.conn, actor_ref="platform-ops",
                   reason="a platform-wide incident", frozen=True,
                   tenant_id=None)
        try:
            r = self._lift(reason="our own hazard is cleared",
                           freeze_episode=ep)
            self.assertEqual(r.status_code, 200, r.text)
            body = r.json()
            self.assertFalse(body["frozen_for_campus"],
                             "the campus switch did not lift")
            self.assertFalse(body["sends_open"],
                             "the console claimed sends were open while the "
                             "PLATFORM freeze still stops every byte")
            self.assertEqual(body["scope"], "global")
            self.assertEqual(body["thrown_by"], "platform-ops")
        finally:
            set_freeze(self.conn, actor_ref="fixture",
                       reason="seating the platform open for a test",
                       frozen=False, tenant_id=None)

    # ── 6 · issue #1180 — "Refuse the lift, never the stop" ────────────────
    def test_LIFT_requires_valid_freeze_episode_uuid_at_the_edge(self):
        self.assertEqual(self._sign_in().status_code, 200)
        thrown = self._throw(reason="stop for edge test")
        self.assertEqual(thrown.status_code, 200)
        before = len(self._episodes())
        self.assertEqual(self._lift(reason="missing episode").status_code, 422)
        self.assertEqual(
            self._lift(reason="bad uuid", freeze_episode="not-a-uuid")
            .status_code, 422)
        self.assertEqual(
            self._lift(reason="smuggled actor",
                       freeze_episode=thrown.json()["campus_episode"],
                       actor_ref="ghost").status_code, 422)
        self.assertTrue(self._frozen(), "a 422 lift moved the switch")
        self.assertEqual(len(self._episodes()), before)

    def test_STALE_LIFT_is_409_naming_newer_freeze_and_leaves_sending_stopped(self):
        """Issue #1180 lift half: operator types lift for freeze 1; colleague
        lifts freeze 1 and throws freeze 2; her lift naming freeze 1 is refused
        with 409 naming freeze 2 (thrown_by, at, reason, episode_id), writes
        nothing, and leaves the fence stopped."""
        card, delivery = self._queued_delivery()
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        freeze1 = self._throw(reason="freeze one: water main").json()
        ep1 = freeze1["campus_episode"]

        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        self.assertEqual(
            self._lift(reason="water main capped", freeze_episode=ep1)
            .status_code, 200)
        freeze2 = self._throw(reason="freeze two: smoke in north stair").json()
        ep2 = freeze2["campus_episode"]
        self.assertNotEqual(ep1, ep2)
        before = len(self._episodes())

        # Operator 1 submits her stale lift typed for freeze 1
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        r = self._lift(reason="water main cleared", freeze_episode=ep1)
        self.assertEqual(r.status_code, 409, r.text)
        body = r.json()
        self.assertIn(OTHER_SEAT, body["detail"])
        self.assertIn("smoke in north stair", body["detail"])
        self.assertEqual(body["standing_freeze"]["episode_id"], ep2)
        self.assertEqual(body["standing_freeze"]["thrown_by"], OTHER_SEAT)
        self.assertEqual(body["standing_freeze"]["reason"],
                         "freeze two: smoke in north stair")
        self.assertIsNotNone(body["standing_freeze"]["at"])
        self.assertEqual(body["posture"]["campus_episode"], ep2)
        self.assertFalse(body["posture"]["sends_open"])
        # Zero new episodes written, and the REAL fence still refuses sends!
        self.assertEqual(len(self._episodes()), before)
        self.assertTrue(self._frozen())
        with self.assertRaises(EpochStale):
            self._drive_one_send(card, delivery)
        self.assertEqual(self._state_of(delivery), "queued")

    def test_CROSS_TENANT_and_wrong_UUID_lift_refused_409_with_zero_leak(self):
        other_tenant = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (other_tenant, f"other-{other_tenant[:8]}", "Other Campus"))
        set_freeze(self.conn, actor_ref="other-seat",
                   reason="SECRET-OTHER-CAMPUS-REASON", frozen=True,
                   tenant_id=other_tenant)
        other_ep = read_send_posture(self.conn,
                                     tenant_id=other_tenant).campus_episode
        self.assertIsNotNone(other_ep)

        self.assertEqual(self._sign_in().status_code, 200)
        mine = self._throw(reason="local campus hazard").json()
        before = len(self._episodes())

        for wrong_ep in (other_ep, str(uuid.uuid4())):
            r = self._lift(reason="trying wrong episode",
                           freeze_episode=wrong_ep)
            self.assertEqual(r.status_code, 409, r.text)
            self.assertNotIn("SECRET-OTHER-CAMPUS-REASON", r.text)
            self.assertNotIn("other-seat", r.text)
            self.assertEqual(r.json()["standing_freeze"]["episode_id"],
                             mine["campus_episode"])
        self.assertTrue(self._frozen())
        self.assertEqual(len(self._episodes()), before)

    def test_STALE_STOP_always_freezes_and_marks_situation_changed(self):
        """Issue #1180 stop half: NEVER refuse a stale stop. Even after a
        colleague froze and lifted since her screen mounted, her stop freezes
        at once, blocks the fence, and durably marks situation_changed=true."""
        card, delivery = self._queued_delivery()
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        mounted = self.client.get("/api/console/send-posture").json()
        mounted_ep = mounted["campus_episode"]

        # Colleague freezes and lifts meanwhile
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        colleague_freeze = self._throw(reason="colleague drill").json()
        self.assertEqual(
            self._lift(reason="colleague drill over",
                       freeze_episode=colleague_freeze["campus_episode"])
            .status_code, 200)

        # Original operator still throws with her screen's earlier seen_episode
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        r = self._throw(reason="new hazard seen before colleague drill",
                        seen_episode=mounted_ep)
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertFalse(body["sends_open"])
        self.assertTrue(body["frozen_for_campus"])
        self.assertTrue(body["situation_changed"])
        self.assertTrue(body["reason_confirmation_pending"])
        self.assertIsNotNone(body["situation_notice"])
        # Real fence immediately stops sends
        with self.assertRaises(EpochStale):
            self._drive_one_send(card, delivery)
        # Durably recorded in spine.send_freeze_episodes
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT situation_changed, reason FROM "
                "spine.send_freeze_episodes WHERE episode_id = %s",
                (body["campus_episode"],))
            row = cur.fetchone()
        self.assertEqual(row, (True, "new hazard seen before colleague drill"))

    def test_FRESH_STOP_with_matching_seen_episode_has_no_situation_change(self):
        self.assertEqual(self._sign_in().status_code, 200)
        mounted = self.client.get("/api/console/send-posture").json()
        r = self._throw(reason="fresh stop in current open period",
                        seen_episode=mounted["campus_episode"])
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertFalse(body["situation_changed"])
        self.assertFalse(body["reason_confirmation_pending"])
        self.assertIsNone(body["situation_notice"])

    def test_CONFIRM_and_REPLACE_reason_keep_freeze_standing_and_are_immutable(self):
        """Confirming or replacing a stale-stop reason appends one immutable
        row to spine.send_freeze_reason_reviews, clears pending confirmation,
        NEVER unfreezes, and preserves the original episode untouched."""
        self.assertEqual(self._sign_in().status_code, 200)
        # Trigger stale stop #1 -> confirm
        stale1 = self._throw(reason="original stale reason one",
                             seen_episode=str(uuid.uuid4())).json()
        ep1 = stale1["campus_episode"]
        self.assertTrue(stale1["situation_changed"])
        self.assertTrue(stale1["reason_confirmation_pending"])

        # Confirming with an extra reason string is 422
        self.assertEqual(
            self._review_reason(freeze_episode=ep1, decision="confirmed",
                                reason="should not be here").status_code, 422)
        # Lawful confirm
        conf = self._review_reason(freeze_episode=ep1, decision="confirmed")
        self.assertEqual(conf.status_code, 200, conf.text)
        cbody = conf.json()
        self.assertFalse(cbody["sends_open"])
        self.assertTrue(cbody["frozen_for_campus"])
        self.assertTrue(cbody["situation_changed"])
        self.assertFalse(cbody["reason_confirmation_pending"])
        self.assertIsNone(cbody["situation_notice"])
        self.assertEqual(cbody["reason"], "original stale reason one")
        # Second confirm/replace is refused 409 AND carries refreshed posture
        dup_conf = self._review_reason(freeze_episode=ep1, decision="confirmed")
        self.assertEqual(dup_conf.status_code, 409)
        self.assertFalse(dup_conf.json()["posture"]["reason_confirmation_pending"])
        # Immutability triggers refuse UPDATE, DELETE, TRUNCATE on review table
        for sql in (
            "UPDATE spine.send_freeze_reason_reviews SET reason = 'edited'",
            "DELETE FROM spine.send_freeze_reason_reviews",
            "TRUNCATE spine.send_freeze_reason_reviews",
        ):
            with self.assertRaisesRegex(psycopg.errors.RaiseException,
                                        "freeze reason review is history"):
                with self.conn.cursor() as cur:
                    cur.execute(sql)

        # Lift freeze #1 -> reviewing an already-lifted freeze returns 409 WITH posture
        self.assertEqual(
            self._lift(reason="clearing stop one", freeze_episode=ep1)
            .status_code, 200)
        lifted_review = self._review_reason(freeze_episode=ep1,
                                            decision="confirmed")
        self.assertEqual(lifted_review.status_code, 409)
        self.assertTrue(lifted_review.json()["posture"]["sends_open"])
        self.assertFalse(
            lifted_review.json()["posture"]["reason_confirmation_pending"])
        stale2 = self._throw(reason="original stale reason two",
                             seen_episode=str(uuid.uuid4())).json()
        ep2 = stale2["campus_episode"]
        self.assertTrue(stale2["reason_confirmation_pending"])
        # Blank, control-char, zero-width, or bidi-override replacement is 422
        for bad in ("   ", "line1\nline2", "\u200B", "safe\u202eoverride"):
            self.assertEqual(
                self._review_reason(freeze_episode=ep2, decision="replaced",
                                    reason=bad).status_code, 422, bad)
            with self.assertRaises(ValueError):
                review_freeze_reason(self.conn, tenant_id=T1, actor_ref=SEAT,
                                     episode_id=ep2, decision="replaced",
                                     reason=bad)
        # DB CHECK (spine.is_visible_text) rejects zero-width & bidi directly
        for bad in ("\u200B", "safe\u202eoverride"):
            with self.assertRaises(psycopg.errors.CheckViolation):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.send_freeze_reason_reviews "
                        "(tenant_id, episode_id, decision, actor_ref, reason) "
                        "VALUES (%s, %s, 'replaced', %s, %s)",
                        (T1, ep2, SEAT, bad))
        # Lawful replace
        rep = self._review_reason(
            freeze_episode=ep2, decision="replaced",
            reason="confirmed new outage after earlier thaw")
        self.assertEqual(rep.status_code, 200, rep.text)
        rbody = rep.json()
        self.assertFalse(rbody["sends_open"])
        self.assertTrue(rbody["frozen_for_campus"])
        self.assertTrue(rbody["situation_changed"])
        self.assertFalse(rbody["reason_confirmation_pending"])
        self.assertIsNone(rbody["situation_notice"])
        self.assertEqual(rbody["reason"],
                         "confirmed new outage after earlier thaw")
        # Original episode row in spine.send_freeze_episodes is UNTOUCHED!
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason, situation_changed FROM "
                        "spine.send_freeze_episodes WHERE episode_id = %s",
                        (ep2,))
            self.assertEqual(cur.fetchone(),
                             ("original stale reason two", True))
        # Stale lift against ep1 now shows the replaced reason on ep2!
        stale_lift = self._lift(reason="old lift", freeze_episode=ep1)
        self.assertEqual(stale_lift.status_code, 409)
        self.assertIn("confirmed new outage after earlier thaw",
                      stale_lift.json()["detail"])
        # Double-throw 409 ALSO quotes the effective replaced reason!
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        dbl = self._throw(reason="second throw after replace")
        self.assertEqual(dbl.status_code, 409)
        self.assertIn("confirmed new outage after earlier thaw",
                      dbl.json()["detail"])
        self.assertNotIn("original stale reason two", dbl.json()["detail"])

    def test_DB_trigger_refuses_review_targeting_non_stale_or_unfrozen_episode(self):
        self.assertEqual(self._sign_in().status_code, 200)
        mounted = self.client.get("/api/console/send-posture").json()
        fresh = self._throw(reason="fresh non-stale stop",
                            seen_episode=mounted["campus_episode"]).json()
        fresh_ep = fresh["campus_episode"]
        self.assertFalse(fresh["situation_changed"])
        lifted = self._lift(reason="lift fresh stop",
                            freeze_episode=fresh_ep).json()
        unfrozen_ep = lifted["campus_episode"]
        for target_ep in (fresh_ep, unfrozen_ep):
            with self.assertRaisesRegex(
                    psycopg.errors.CheckViolation,
                    "situation_changed = true"):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.send_freeze_reason_reviews "
                        "(tenant_id, episode_id, decision, actor_ref, reason) "
                        "VALUES (%s, %s, 'replaced', %s, 'forged review')",
                        (T1, target_ep, SEAT))

    def test_CONCURRENT_lift_race_serialized_under_row_lock(self):
        """Real two-connection PostgreSQL concurrency test: conn1 holds FOR
        UPDATE while lifting freeze 1 and throwing freeze 2; conn2's concurrent
        lift for freeze 1 blocks on the row lock and then raises StaleFreezeLift
        instead of lifting freeze 2."""
        self.assertEqual(self._sign_in().status_code, 200)
        ep1 = self._throw(reason="concurrent freeze one").json()["campus_episode"]

        locked = threading.Event()
        proceed = threading.Event()
        errors: list[Exception] = []

        def colleague_replace():
            with psycopg.connect(db_util.DSN, autocommit=False) as c1:
                with c1.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                    cur.execute(
                        "SELECT frozen FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s FOR UPDATE", (T1,))
                locked.set()
                proceed.wait(timeout=5)
                set_freeze(c1, actor_ref=OTHER_SEAT, reason="colleague lift",
                           frozen=False, tenant_id=T1,
                           expected_episode_id=ep1)
                set_freeze(c1, actor_ref=OTHER_SEAT,
                           reason="colleague freeze two",
                           frozen=True, tenant_id=T1)
                c1.commit()

        t = threading.Thread(target=colleague_replace)
        t.start()
        self.assertTrue(locked.wait(timeout=5))

        def stale_operator_lift():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as c2:
                    with c2.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                    set_freeze(c2, actor_ref=SEAT, reason="my stale lift",
                               frozen=False, tenant_id=T1,
                               expected_episode_id=ep1)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        t2 = threading.Thread(target=stale_operator_lift)
        t2.start()
        time.sleep(0.15)
        proceed.set()
        t.join(timeout=10)
        t2.join(timeout=10)

        self.assertEqual(len(errors), 1, f"expected StaleFreezeLift, got {errors}")
        self.assertIsInstance(errors[0], StaleFreezeLift)
        self.assertEqual(errors[0].reason, "colleague freeze two")
        self.assertTrue(self._frozen(), "concurrent stale lift opened sending!")

    def test_D2_CONCURRENT_stop_during_lift_blocks_on_row_lock_and_SUCCEEDS_200(self):
        """Issue #1180 D2 life-safety concurrency witness: Thread 1 holds FOR
        UPDATE lifting freeze 1; Thread 2 POST /api/console/send-posture/freeze
        MUST block on FOR UPDATE until Thread 1 commits and then SUCCEED 200
        with sends_open=False — NEVER returning 409 while sends open!"""
        card, delivery = self._queued_delivery()
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        ep1 = self._throw(reason="d2 initial freeze").json()["campus_episode"]

        locked = threading.Event()
        proceed = threading.Event()
        responses: list = []

        def colleague_lift():
            with psycopg.connect(db_util.DSN, autocommit=False) as c1:
                with c1.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                    cur.execute(
                        "SELECT frozen FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s FOR UPDATE", (T1,))
                locked.set()
                proceed.wait(timeout=5)
                set_freeze(c1, actor_ref=OTHER_SEAT,
                           reason="colleague lifting freeze 1",
                           frozen=False, tenant_id=T1,
                           expected_episode_id=ep1)
                c1.commit()

        t1 = threading.Thread(target=colleague_lift)
        t1.start()
        self.assertTrue(locked.wait(timeout=5))

        def emergency_stop():
            responses.append(
                self._throw(reason="emergency stop during concurrent lift"))

        t2 = threading.Thread(target=emergency_stop)
        t2.start()
        time.sleep(0.15)
        self.assertTrue(
            t2.is_alive(),
            "emergency STOP returned prematurely (TOCTOU 409) instead of "
            "blocking on FOR UPDATE while concurrent lift held the row lock")
        proceed.set()
        t1.join(timeout=10)
        t2.join(timeout=10)

        self.assertEqual(len(responses), 1)
        r = responses[0]
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertFalse(body["sends_open"])
        self.assertTrue(body["frozen_for_campus"])
        self.assertEqual(body["thrown_by"], SEAT)
        self.assertEqual(body["reason"],
                         "emergency stop during concurrent lift")
        self.assertTrue(self._frozen())
        with self.assertRaises(EpochStale):
            self._drive_one_send(card, delivery)

    def test_D3_OTHER_OPERATOR_cannot_review_or_replace_throwers_stale_stop(self):
        """Issue #1180 D3: only the operator who threw a stale stop may
        confirm or replace its reason. Another campus seat (ops-lead) is
        refused 403, writes nothing to spine.send_freeze_reason_reviews,
        cannot lock out dean-rivera, and dean-rivera can still confirm or
        replace her own reason cleanly."""
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        stale = self._throw(reason="dean stale stop reason",
                            seen_episode=str(uuid.uuid4())).json()
        ep = stale["campus_episode"]
        self.assertTrue(stale["reason_confirmation_pending"])

        # Another campus operator attempts to replace AND confirm dean's stop
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        for payload in (
            {"freeze_episode": ep, "decision": "replaced",
             "reason": "ops-lead forged replacement"},
            {"freeze_episode": ep, "decision": "confirmed"},
        ):
            r = self._review_reason(**payload)
            self.assertEqual(r.status_code, 403, r.text)
            self.assertIn(SEAT, r.json()["detail"])
            self.assertTrue(r.json()["posture"]["reason_confirmation_pending"])
            self.assertEqual(r.json()["posture"]["reason"],
                             "dean stale stop reason")
        # Nothing written to spine.send_freeze_reason_reviews
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.send_freeze_reason_reviews "
                "WHERE tenant_id = %s AND episode_id = %s", (T1, ep))
            self.assertEqual(cur.fetchone()[0], 0)
        # DB trigger ALSO refuses cross-actor direct INSERT
        with self.assertRaisesRegex(
                psycopg.errors.CheckViolation, "same actor"):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.send_freeze_reason_reviews "
                    "(tenant_id, episode_id, decision, actor_ref, reason) "
                    "VALUES (%s, %s, 'replaced', %s, 'direct forged insert')",
                    (T1, ep, OTHER_SEAT))

        # Original thrower (dean-rivera) is NOT locked out and replaces cleanly
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        ok = self._review_reason(
            freeze_episode=ep, decision="replaced",
            reason="dean confirmed updated hazard")
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertFalse(ok.json()["sends_open"])
        self.assertFalse(ok.json()["reason_confirmation_pending"])
        self.assertEqual(ok.json()["reason"], "dean confirmed updated hazard")

    def test_D4_read_send_posture_never_tears_between_replaced_reason_and_pending(self):
        """Issue #1180 D4: injecting a concurrent `review_freeze_reason(...,
        decision='replaced')` between EVERY two statements of
        `read_send_posture` must NEVER produce a torn snapshot with
        `reason == <replaced>` AND `reason_confirmation_pending == True`."""
        from packages.spine.tests.test_console_posture_attack_995 import (
            _Between)

        def make_stale_campus():
            campus = str(uuid.uuid4())
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s, %s, %s, true)",
                    (campus, f"d4-{campus[:8]}", "D4 Torn Read Campus"))
            set_freeze(self.conn, actor_ref=SEAT, reason="original stale text",
                       frozen=True, tenant_id=campus,
                       seen_episode_id=str(uuid.uuid4()),
                       check_seen_episode=True)
            ep = read_send_posture(self.conn, tenant_id=campus).campus_episode
            return campus, ep

        probe_campus, _ = make_stale_campus()
        probe = _Between(self.conn, after=0, act=lambda: None)
        read_send_posture(probe, tenant_id=probe_campus)
        self.assertEqual(
            probe.statements, 1,
            "autocommit=True read_send_posture must execute one atomic CTE "
            "statement (zero inter-statement tear window)")

        with (
            psycopg.connect(db_util.DSN, autocommit=False) as idle_conn,
            psycopg.connect(db_util.DSN, autocommit=True) as writer,
        ):
            idle_probe = _Between(idle_conn, after=0, act=lambda: None)
            read_send_posture(idle_probe, tenant_id=probe_campus)
            self.assertEqual(
                idle_probe.statements, 2,
                "autocommit=False IDLE read_send_posture must execute "
                "SET TRANSACTION + 1 atomic CTE statement")
            for after in range(1, idle_probe.statements):
                campus, ep = make_stale_campus()
                with writer.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (campus,))

                def replace_now(c=campus, e=ep):
                    review_freeze_reason(
                        writer, tenant_id=c, actor_ref=SEAT, episode_id=e,
                        decision="replaced", reason="replaced after review")

                between = _Between(idle_conn, after=after, act=replace_now)
                p = read_send_posture(between, tenant_id=campus)
                self.assertEqual(between.statements, idle_probe.statements)
                # Must be consistently EITHER pre-review OR post-review —
                # never replaced text paired with pending=True!
                if p.reason == "replaced after review":
                    self.assertFalse(
                        p.reason_confirmation_pending,
                        f"after statement {after}: torn read showed replaced "
                        "reason with reason_confirmation_pending=True")
                    self.assertIsNone(p.situation_notice)
                else:
                    self.assertEqual(p.reason, "original stale text")
                    self.assertTrue(p.reason_confirmation_pending)
                    self.assertIsNotNone(p.situation_notice)

    def test_D4_read_send_posture_survives_clock_step_back_without_pairing_freeze_1_and_2(self):
        """Issue #1180 D4: if the database clock steps back (`step_clock(-600)`)
        between Freeze 1 and Freeze 2, `read_send_posture` MUST pair Freeze 2's
        `campus_episode` with Freeze 2's `thrown_by`/`reason` — never Freeze 1's."""
        campus = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (campus, f"clk-{campus[:8]}", "D4 Clock Step Campus"))
        try:
            set_freeze(self.conn, actor_ref=SEAT, reason="freeze one before skew",
                       frozen=True, tenant_id=campus)
            ep1 = read_send_posture(self.conn, tenant_id=campus).campus_episode
            set_freeze(self.conn, actor_ref=SEAT, reason="lift one before skew",
                       frozen=False, tenant_id=campus, expected_episode_id=ep1)
            db_util.step_clock(-600, self.conn)
            set_freeze(self.conn, actor_ref=OTHER_SEAT,
                       reason="freeze two after clock step-back",
                       frozen=True, tenant_id=campus)
            p = read_send_posture(self.conn, tenant_id=campus)
            self.assertFalse(p.sends_open)
            self.assertNotEqual(p.campus_episode, ep1)
            self.assertEqual(p.thrown_by, OTHER_SEAT)
            self.assertEqual(p.reason, "freeze two after clock step-back")
            # Confirm DB timestamps really went backwards so the test isn't vacuous
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT episode_id::text, at FROM spine.send_freeze_episodes "
                    "WHERE tenant_id = %s AND action = 'frozen'", (campus,))
                ats = dict(cur.fetchall())
            self.assertLess(ats[p.campus_episode], ats[ep1])
        finally:
            db_util.reset_clock(self.conn)

    def test_D6_FIRST_FREEZE_advisory_lock_serializes_all_campus_throws(self):
        """Issue #1180 D6: ALL `frozen=True` campus writes (including
        `check_seen_episode=False`) acquire the per-tenant advisory lock when
        no switch row exists yet so concurrent first freezes serialize cleanly."""
        fresh_campus = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (fresh_campus, f"adv-{fresh_campus[:8]}", "D6 First Freeze"))

        locked = threading.Event()
        proceed = threading.Event()
        errors: list[Exception] = []

        def first_holder():
            with psycopg.connect(db_util.DSN, autocommit=False) as c1:
                with c1.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (fresh_campus,))
                    cur.execute(
                        "SELECT pg_advisory_xact_lock("
                        "hashtextextended('send_freeze:' || %s, 0))",
                        (fresh_campus,))
                locked.set()
                proceed.wait(timeout=5)
                set_freeze(c1, actor_ref=OTHER_SEAT,
                           reason="winner first freeze",
                           frozen=True, tenant_id=fresh_campus)
                c1.commit()

        t1 = threading.Thread(target=first_holder)
        t1.start()
        self.assertTrue(locked.wait(timeout=5))

        def second_caller():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as c2:
                    with c2.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (fresh_campus,))
                    set_freeze(c2, actor_ref=SEAT,
                               reason="second concurrent first freeze",
                               frozen=True, tenant_id=fresh_campus,
                               check_seen_episode=False,
                               report_already_at_state=True)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        t2 = threading.Thread(target=second_caller)
        t2.start()
        time.sleep(0.15)
        self.assertTrue(
            t2.is_alive(),
            "set_freeze(frozen=True, check_seen_episode=False) on a rowless "
            "campus did NOT acquire the first-freeze advisory lock")
        proceed.set()
        t1.join(timeout=10)
        t2.join(timeout=10)

        from packages.spine.notify.freeze import FreezeAlreadyAtState
        self.assertEqual(len(errors), 1, f"expected FreezeAlreadyAtState, got {errors}")
        self.assertIsInstance(errors[0], FreezeAlreadyAtState)
        self.assertEqual(errors[0].actor_ref, OTHER_SEAT)
        self.assertEqual(errors[0].reason, "winner first freeze")

    def test_D6_MALFORMED_seen_episode_on_STOP_never_422s_and_marks_situation_changed(self):
        """Issue #1180 D6: emergency STOP must NEVER return 422 on a malformed
        or empty `seen_episode`. Both `""` and `"not-a-uuid"` freeze at once
        (200 OK, sends_open=False, real fence stops sends) and mark
        `situation_changed=True`."""
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        for bad_seen in ("", "not-a-uuid"):
            with self.subTest(seen_episode=bad_seen):
                card, delivery = self._queued_delivery()
                r = self._throw(
                    reason=f"emergency stop with seen={bad_seen!r}",
                    seen_episode=bad_seen)
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                self.assertFalse(body["sends_open"])
                self.assertTrue(body["frozen_for_campus"])
                self.assertTrue(body["situation_changed"])
                self.assertTrue(body["reason_confirmation_pending"])
                self.assertIsNotNone(body["situation_notice"])
                with self.assertRaises(EpochStale):
                    self._drive_one_send(card, delivery)
                # Lift cleanly before next subtest
                self.assertEqual(
                    self._lift(reason="reset after malformed seen test",
                               freeze_episode=body["campus_episode"])
                    .status_code, 200)

    def test_R3_P1_1_campus_thrown_by_under_active_platform_freeze_and_cleared_on_lift(self):
        """Issue #1180 R3 [P1-1]: under an active platform freeze by ops-lead,
        a stale campus STOP by dean-rivera returns scope='global',
        thrown_by='ops-lead', AND campus_thrown_by='dean-rivera' with
        situation_changed=True and reason_confirmation_pending=True.
        dean-rivera succeeds on Confirm and Replace (200), ops-lead gets 403,
        and after campus lift campus_thrown_by returns to None even while the
        platform freeze remains active."""
        self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
        mounted_ep = self.client.get("/api/console/send-posture").json()["campus_episode"]

        set_freeze(self.conn, actor_ref=OTHER_SEAT,
                   reason="platform-wide freeze by ops-lead",
                   frozen=True, tenant_id=None)
        try:
            # Colleague freezes and lifts campus while platform freeze stands
            self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
            colleague_ep = self._throw(
                reason="colleague campus stop").json()["campus_episode"]
            self.assertEqual(
                self._lift(reason="colleague campus lift",
                           freeze_episode=colleague_ep).status_code, 200)

            # dean-rivera submits stale campus STOP using mounted_ep
            self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
            r = self._throw(reason="dean stale stop under platform freeze",
                            seen_episode=mounted_ep)
            self.assertEqual(r.status_code, 200, r.text)
            body = r.json()
            ep1 = body["campus_episode"]
            self.assertFalse(body["sends_open"])
            self.assertTrue(body["frozen_globally"])
            self.assertTrue(body["frozen_for_campus"])
            self.assertEqual(body["scope"], "global")
            self.assertEqual(body["thrown_by"], OTHER_SEAT)
            self.assertEqual(body["reason"], "platform-wide freeze by ops-lead")
            self.assertEqual(body["campus_thrown_by"], SEAT)
            self.assertEqual(body["campus_reason"],
                             "dean stale stop under platform freeze")
            self.assertTrue(body["situation_changed"])
            self.assertTrue(body["reason_confirmation_pending"])
            self.assertIsNotNone(body["situation_notice"])

            # GET /send-posture matches byte-for-byte
            polled = self.client.get("/api/console/send-posture").json()
            self.assertEqual(polled, body)

            # ops-lead (platform thrower, NOT campus thrower) gets 403
            self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
            self.assertEqual(
                self._review_reason(freeze_episode=ep1,
                                    decision="confirmed").status_code, 403)
            self.assertEqual(
                self._review_reason(freeze_episode=ep1, decision="replaced",
                                    reason="ops-lead cannot replace").status_code,
                403)

            # dean-rivera succeeds on Confirm (200)
            self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
            conf = self._review_reason(freeze_episode=ep1, decision="confirmed")
            self.assertEqual(conf.status_code, 200, conf.text)
            cbody = conf.json()
            self.assertEqual(cbody["scope"], "global")
            self.assertEqual(cbody["thrown_by"], OTHER_SEAT)
            self.assertEqual(cbody["reason"], "platform-wide freeze by ops-lead")
            self.assertEqual(cbody["campus_thrown_by"], SEAT)
            self.assertEqual(cbody["campus_reason"],
                             "dean stale stop under platform freeze")
            self.assertTrue(cbody["situation_changed"])
            self.assertFalse(cbody["reason_confirmation_pending"])
            self.assertIsNone(cbody["situation_notice"])

            # After campus lift, campus_thrown_by is None even while platform
            # freeze stays active!
            lifted = self._lift(reason="dean clears campus hazard",
                                freeze_episode=ep1)
            self.assertEqual(lifted.status_code, 200, lifted.text)
            lbody = lifted.json()
            self.assertFalse(lbody["sends_open"])
            self.assertTrue(lbody["frozen_globally"])
            self.assertFalse(lbody["frozen_for_campus"])
            self.assertEqual(lbody["scope"], "global")
            self.assertEqual(lbody["thrown_by"], OTHER_SEAT)
            self.assertEqual(lbody["reason"], "platform-wide freeze by ops-lead")
            self.assertIsNone(lbody["campus_thrown_by"])
            self.assertIsNone(lbody["campus_reason"])

            # Second stale stop under active platform freeze -> Replace (200)
            stale2 = self._throw(reason="dean stale stop two",
                                 seen_episode=str(uuid.uuid4())).json()
            ep2 = stale2["campus_episode"]
            self.assertEqual(stale2["scope"], "global")
            self.assertEqual(stale2["thrown_by"], OTHER_SEAT)
            self.assertEqual(stale2["reason"], "platform-wide freeze by ops-lead")
            self.assertEqual(stale2["campus_thrown_by"], SEAT)
            self.assertEqual(stale2["campus_reason"], "dean stale stop two")
            self.assertTrue(stale2["reason_confirmation_pending"])

            self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
            self.assertEqual(
                self._review_reason(freeze_episode=ep2, decision="replaced",
                                    reason="ops-lead refused").status_code, 403)

            self.assertEqual(self._sign_in(handle=SEAT).status_code, 200)
            rep = self._review_reason(
                freeze_episode=ep2, decision="replaced",
                reason="dean replaced reason under platform freeze")
            self.assertEqual(rep.status_code, 200, rep.text)
            rbody = rep.json()
            self.assertEqual(rbody["scope"], "global")
            self.assertEqual(rbody["thrown_by"], OTHER_SEAT)
            self.assertEqual(rbody["reason"], "platform-wide freeze by ops-lead")
            self.assertEqual(rbody["campus_thrown_by"], SEAT)
            self.assertEqual(rbody["campus_reason"],
                             "dean replaced reason under platform freeze")
            self.assertFalse(rbody["reason_confirmation_pending"])
            self.assertIsNone(rbody["situation_notice"])

            # Lift again and confirm campus_thrown_by & campus_reason return to
            # None while platform freeze remains active
            lifted2 = self._lift(reason="dean lifts stop two",
                                 freeze_episode=ep2)
            self.assertEqual(lifted2.status_code, 200, lifted2.text)
            self.assertIsNone(lifted2.json()["campus_thrown_by"])
            self.assertIsNone(lifted2.json()["campus_reason"])
            self.assertTrue(lifted2.json()["frozen_globally"])
            self.assertEqual(lifted2.json()["thrown_by"], OTHER_SEAT)
        finally:
            set_freeze(self.conn, actor_ref="fixture",
                       reason="seating the platform open after R3 P1-1 test",
                       frozen=False, tenant_id=None)

    def test_R3_P2_1_in_tx_read_committed_executes_one_atomic_statement(self):
        """Issue #1180 R3 [P2-1]: calling `read_send_posture()` on an
        `autocommit=False` `in_tx` `READ COMMITTED` connection executes ONE
        single SQL CTE statement so there is zero inter-statement window where
        `fence`, `campus_ep`, and `effective_ep` can tear across concurrent
        `review_freeze_reason` or freeze/lift commits."""
        from packages.spine.tests.test_console_posture_attack_995 import (
            _Between)

        campus = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (campus, f"r3p2-{campus[:8]}", "R3 P2-1 Atomic CTE Campus"))
        set_freeze(self.conn, actor_ref=SEAT, reason="in-tx original stale",
                   frozen=True, tenant_id=campus,
                   seen_episode_id=str(uuid.uuid4()), check_seen_episode=True)
        ep1 = read_send_posture(self.conn, tenant_id=campus).campus_episode

        with psycopg.connect(db_util.DSN, autocommit=False) as reader:
            with reader.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (campus,))
                cur.execute("SHOW transaction_isolation")
                self.assertEqual(cur.fetchone()[0], "read committed")
            self.assertNotEqual(reader.info.transaction_status, 0,
                                "precondition: reader must be in_tx")

            probe1 = _Between(reader, after=0, act=lambda: None)
            p1 = read_send_posture(probe1, tenant_id=campus)
            self.assertEqual(
                probe1.statements, 1,
                "in_tx read_send_posture must execute ONE single SQL statement "
                "so READ COMMITTED callers can never observe a torn read")
            self.assertFalse(p1.sends_open)
            self.assertTrue(p1.frozen_for_campus)
            self.assertEqual(p1.thrown_by, SEAT)
            self.assertEqual(p1.campus_thrown_by, SEAT)
            self.assertEqual(p1.reason, "in-tx original stale")
            self.assertTrue(p1.situation_changed)
            self.assertTrue(p1.reason_confirmation_pending)
            self.assertIsNotNone(p1.situation_notice)

            # Concurrent replacement commits on another connection
            with psycopg.connect(db_util.DSN, autocommit=True) as writer:
                with writer.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)",
                        (campus,))
                review_freeze_reason(
                    writer, tenant_id=campus, actor_ref=SEAT, episode_id=ep1,
                    decision="replaced", reason="in-tx replaced reason")

                probe2 = _Between(reader, after=0, act=lambda: None)
                p2 = read_send_posture(probe2, tenant_id=campus)
                self.assertEqual(probe2.statements, 1)
                self.assertEqual(p2.reason, "in-tx replaced reason")
                self.assertFalse(p2.reason_confirmation_pending)
                self.assertIsNone(p2.situation_notice)
                self.assertEqual(p2.campus_thrown_by, SEAT)

                # Concurrent lift + new freeze by colleague commits
                set_freeze(writer, actor_ref=OTHER_SEAT,
                           reason="in-tx colleague lift", frozen=False,
                           tenant_id=campus, expected_episode_id=ep1)
                set_freeze(writer, actor_ref=OTHER_SEAT,
                           reason="in-tx colleague freeze two", frozen=True,
                           tenant_id=campus)

                probe3 = _Between(reader, after=0, act=lambda: None)
                p3 = read_send_posture(probe3, tenant_id=campus)
                self.assertEqual(probe3.statements, 1)
                self.assertNotEqual(p3.campus_episode, ep1)
                self.assertEqual(p3.thrown_by, OTHER_SEAT)
                self.assertEqual(p3.campus_thrown_by, OTHER_SEAT)
                self.assertEqual(p3.reason, "in-tx colleague freeze two")
                self.assertFalse(p3.situation_changed)
                self.assertFalse(p3.reason_confirmation_pending)
            reader.rollback()

    def test_spine_app_RLS_isolates_freeze_reason_reviews(self):
        self.assertEqual(self._sign_in().status_code, 200)
        stale = self._throw(reason="rls probe stop",
                            seen_episode=str(uuid.uuid4())).json()
        ep = stale["campus_episode"]
        self.assertEqual(
            self._review_reason(freeze_episode=ep, decision="confirmed")
            .status_code, 200)
        other = str(uuid.uuid4())
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T1,))
                cur.execute("SELECT count(*) FROM spine.send_freeze_reason_reviews "
                            "WHERE episode_id = %s", (ep,))
                self.assertEqual(cur.fetchone()[0], 1)
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (other,))
                cur.execute("SELECT count(*) FROM spine.send_freeze_reason_reviews")
                self.assertEqual(cur.fetchone()[0], 0)
            c.rollback()
        # spine_app cannot DELETE from send_freeze_reason_reviews (0116 law)
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T1,))
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    cur.execute("DELETE FROM spine.send_freeze_reason_reviews")
            c.rollback()

    # ── 5 · the surface's clock is §5.8's drawn clock ───────────────────────
    def test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms(self):
        """§5.8's motion (L504-507) draws a **3000ms** press for THIS act —
        not the 900ms sign-hold, which is a different act's ceremony. The
        token is pinned by `test_console_design.py` (`--dur-freeze-throw`);
        this holds the COMPONENT that must not be gated outside the python
        gate — `web/` has no gate of its own, so a hold cut to 1ms in the TSX
        would ship a switch with no deliberation at all.

        `test_console_design.py::test_the_CLOCK_THAT_COMMITS_matches_the_ring_
        it_draws` binds this constant to the token; this asserts it EXISTS,
        because a guard that finds nothing to check passes exactly like one
        that checked."""
        declared = {}
        for path in sorted(WEB.rglob("*.tsx")):
            for value in re.findall(r"\bconst\s+FREEZE_HOLD_MS\s*=\s*(\d+)\b",
                                    path.read_text(encoding="utf-8")):
                declared[path.name] = int(value)
        self.assertTrue(declared,
                        "no FREEZE_HOLD_MS in any console component — the "
                        "freeze face declares the clock that throws it")
        for where, value in declared.items():
            self.assertEqual(value, 3000,
                             f"{where} throws after {value}ms; §5.8 draws a "
                             f"3000ms press for the gravest control")


if __name__ == "__main__":
    unittest.main()
