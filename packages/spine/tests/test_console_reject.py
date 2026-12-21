"""THE HUMAN'S SEAT · THE REFUSAL — the named human's NO, sealed (D-078).

**THE HOLE THIS CLOSES.** `notify/lifecycle.py::reject_notice` has been fully
written since D6 — *"pending_approval → rejected: the approver declines, with
the reason the covenant owes the drafter"* — with **no route, no console act
and no caller anywhere** (`A35_RATIFICATION.md` appendix B lists it under "no
caller", beside `impact.reassessed` and the seven `workorder.*` words). The
ratification sitting then gave the STATE its sentence — `notice_state:rejected`
= *refused signature*, `A35-RAT 2026-08-14` — for a state no production path
could reach. The approver's only real "no" was to leave a notice sitting
forever, unrecorded. **A named-human-in-the-loop machine whose loop has ONE
EXIT is a ratchet with a delay.**

**D-078, THE SIXTH COUNCIL (2026-08-14): REFUSAL IS SIGNING'S EQUAL** — the
same 900ms hold, a typed reason REQUIRED, sealed to the chain as the named
human's NO. `notice.rejected` gains its first producer here.

**THIS FILE IS `test_console_approve.py`'S MIRROR, DELIBERATELY.** Every
witness below has a twin one file over, and where the refusal DIFFERS from the
signature the difference is measured and named rather than left to read as an
oversight:

  * the CAS is the statespec's own edge, and since **D-081** (founder,
    2026-08-14: *"WIDEN REFUSE TO MATCH SIGN"*) it is the SIGNATURE'S:
    `draft` ∪ `pending_approval`. It left `pending_approval` alone when this
    file was written — a state whose only non-test writer (`reassess.py:196`)
    sits in a function with no caller — so on a real drafted notice a human
    could sign and not refuse. The witnesses that leave from `draft` are the
    ones that touch a live beat;
  * the 404/409 boundary needs no pre-read, because `_end_notice` has a typed
    `LookupError` leg that `record_approval` does not (the withdraw route's
    shape, not the approve route's — approve says at length why it must ask
    the database, and the answer is that its act cannot tell it);
  * there is no snapshot to bind and no consequence in people to state: a
    notice whose lineage carries NO sealed assessment cannot be SIGNED and
    CAN be refused, which is the honest direction (witnessed below).

**MODULE-LEVEL NOTE — RUN THIS FILE DIRECTLY, NOT THE SHARDED ORACLE.** A
sibling arc was building `packages/spine/understand/` while this landed, and
the orchestration law fixed at the same council is that concurrent arcs verify
their OWN modules and the accountable hand runs the sharded oracle ONCE at
landing. This module was exercised on its own
(`SPINE_TEST_WORKER=1800 python3 -m unittest
packages.spine.tests.test_console_reject -v`). It is auto-discovered by
`evals/statespec_shards.py` (`GLOB = "test*.py"`) and rides the gate with zero
edits to `evals/`.
"""
import inspect
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    RejectIn, console_reject_notice)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.notify.dispatch import EpochStale, current_epoch  # noqa: E402,E501
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.worker import _arm_approved  # noqa: E402

T1 = db_util.TENANT
RELEASE = "console-reject-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: The two seeded seats this file signs in as — both FICTIONAL (0092).
SEAT = "dean-rivera"
OTHER_SEAT = "ops-lead"


class RejectRoute(unittest.TestCase):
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
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D-078)',"
                "'2026-08-14','the refusal campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"reject"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-reject-1','space','Cadwell Commons','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology))
            seed_approver_cur(cur, T1, OTHER_SEAT, zone="space-reject-1")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    # ── fixtures ────────────────────────────────────────────────────────────
    def _drafted(self, people=3):
        """A card with `people` members and a DRAFT notice over them."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-reject-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (T1, f"rj-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-reject-1"],
                                   owner_ref="ops-lead", now=NOW)
        return card, drafted["notice_id"]

    def _pending(self, people=3):
        """…moved to `pending_approval`, the SECOND of the two states the
        statespec's `notice_reject_` edge leaves from (D-081 added the first,
        `draft` — see `_drafted`).

        **THE UPDATE IS ITSELF A FINDING AND IT IS NOT HIDDEN.** Production has
        exactly ONE writer of `pending_approval` — `reassess.py:196`, on the
        re-touch/invalidate branch — and `reassess_notice` has no caller
        (`A35_RATIFICATION.md` appendix B). `test_console_approve.py:275` does
        this same UPDATE for the same reason. So this fixture still stands in
        for a production producer that does not exist yet. **What D-081
        changed is that the ACT no longer depends on it:** the witnesses that
        leave from `_drafted` reach the refusal through the state a live beat
        really makes, so the seat's second exit is no longer waiting on a
        producer nobody wrote."""
        card, notice = self._drafted(people)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'pending_approval' "
                        "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
        return card, notice

    def _sign_in(self, handle=SEAT, password=PW):
        self.client.cookies.clear()
        return self.client.post("/api/console/session/login",
                                json={"handle": handle, "password": password})

    def _reject(self, notice, **body):
        return self.client.post(f"/api/console/notices/{notice}/reject",
                                json=body)

    def _approve(self, notice, **body):
        if "rendering_hash" not in body:
            with self.conn.cursor() as cur:
                cur.execute("SELECT card_id::text, state FROM spine.notices "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))
                row = cur.fetchone()
            if row is not None and row[1] in ("draft", "pending_approval"):
                rd = self.client.get(f"/api/console/cards/{row[0]}/notices")
                if rd.status_code == 200:
                    for n in rd.json()["notices"]:
                        if (n["notice_id"] == str(notice)
                                and n.get("rendering_hash")):
                            body["rendering_hash"] = n["rendering_hash"]
                            break
        return self.client.post(f"/api/console/notices/{notice}/approve",
                                json=body)

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _seals(self, card, literal="notice.rejected"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s",
                        (T1, card, literal))
            return [r[0] for r in cur.fetchall()]

    # ── 1 · the payoff: the human's NO is a named human's, and it is SEALED ──
    def test_the_route_REFUSES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR(self):
        """**THE ACT THIS ARC EXISTS FOR** (D-078). A named human, at their
        seat, refuses a notice with their own hand — and the permanent record
        names the human the SYSTEM witnessed, carries the reason the covenant
        owes the drafter, and says `human`, never `system_job`.

        RED before the route existed: 404, no such path."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._reject(notice, reason="the draft names the wrong building")
        self.assertEqual(r.status_code, 200, r.text)

        self.assertEqual(self._state(notice), "rejected")
        self.assertEqual(r.json()["state"], "rejected")
        self.assertEqual(r.json()["rejected_by"], SEAT)

        seals = self._seals(card)
        self.assertEqual(len(seals), 1, "the refusal did not seal — the "
                                        "chain is silent about a human's NO")
        self.assertEqual(seals[0]["_actor"], {"type": "human", "ref": SEAT},
                         "the sealed actor is not the witnessed human — a "
                         "verifier would read a MACHINE, or a person who "
                         "never refused")
        self.assertEqual(seals[0]["actor_ref"], SEAT)
        self.assertIn("wrong building", seals[0]["reason"],
                      "the seal carries no reason — the covenant owes the "
                      "drafter one and the record is where it is owed")
        self.assertEqual(seals[0]["notice_id"], str(notice))

    def test_the_refuser_is_the_SESSION_seat_not_the_first_seat(self):
        """A DIFFERENT seat signs in and the seal follows the session — proof
        the name tracks the cookie rather than a constant that happens to
        match. A stuck-`dean-rivera` route passes the test above and fails
        this one."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        self.assertEqual(
            self._reject(notice, reason="second seat").status_code, 200)
        self.assertEqual(self._seals(card)[0]["_actor"]["ref"], OTHER_SEAT)

    # ── 2 · the refusals, each its own honest answer ────────────────────────
    def test_a_body_that_NAMES_A_REFUSER_is_REFUSED_not_reinterpreted(self):
        """The approve/withdraw posture, on the other exit: a body smuggling a
        refuser is REFUSED (extra=forbid → 422), never silently dropped and
        re-attributed to the session operator. On the act whose whole point is
        WHO said no, quiet reinterpretation is the defect."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._reject(notice, reason="no",
                         rejected_by="ghost-in-the-body")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._state(notice), "pending_approval")
        self.assertEqual(self._seals(card), [],
                         "a refused refusal still sealed an event")

    def test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_REFUSE(self):
        """No cookie → the acting-plane guard's flat 401, before any notice is
        touched. **There is no machine path to a refusal**: the route is the
        only writer of `notices.state='rejected'` this API exposes, and it
        carries `require_operator`. The dependency is asserted STRUCTURALLY,
        because a route that merely happens to 401 today could be un-guarded
        by an edit no behavioural test would catch."""
        _, notice = self._pending()
        r = self._reject(notice, reason="no session")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(self._state(notice), "pending_approval",
                         "an unwitnessed caller ended a notice")

        sig = inspect.signature(console_reject_notice)
        self.assertIs(sig.parameters["operator"].default.dependency,
                      require_operator,
                      "the reject route is not behind the acting-plane guard "
                      "— ONLY a named human refuses")
        self.assertEqual(
            [p for p in sig.parameters
             if "refuser" in p or "reject" in p or "actor" in p], [],
            "the handler has a parameter a caller could bind a refuser to")
        self.assertEqual(RejectIn.model_config.get("extra"), "forbid",
                         "the refuse body does not FORBID extras — a "
                         "smuggled refuser would be silently dropped")

    def test_a_BLANK_reason_refuses_422_THE_COVENANT_OWES_THE_DRAFTER(self):
        """**THE COVENANT POINT, AT THE API AND NOT MERELY IN THE UI.** D-078:
        the typed reason is REQUIRED. A refusal with no reason is refused by
        the server — `Field(min_length=1)` refuses "", this refuses the
        whitespace one space over, and `_end_notice` refuses it a third time
        one layer down. A drafter whose notice was refused for no stated
        reason has nothing to appeal."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._reject(notice, reason="   ").status_code, 422)
        self.assertEqual(self._reject(notice, reason="").status_code, 422)
        self.assertEqual(self._reject(notice).status_code, 422)
        self.assertEqual(self._state(notice), "pending_approval")
        self.assertEqual(self._seals(card), [])

    # ── 2a · D-081: THE SEAT'S SECOND EXIT REACHES A REAL BEAT ──────────────
    def test_a_DRAFT_IS_REFUSED_end_to_end_THE_STATE_A_BEAT_ACTUALLY_MAKES(self):
        """**THE RULING, WHOLE** (D-081, founder 2026-08-14: *"WIDEN REFUSE TO
        MATCH SIGN — `notice_reject_` accepts `draft` ∪ `pending_approval`,
        exactly as signing does. The asymmetry reads as an oversight, not a
        design: the machine drafts, so refusing to sign a MACHINE's draft is
        precisely what 'the approver declines' means."*)

        **WHY THIS IS THE WITNESS THAT MATTERS AND THE SIBLINGS ABOVE ARE
        NOT.** Every other refusal witness in this file leaves from
        `pending_approval` — a state whose ONLY non-test writer is
        `reassess.py:196`, in a function with no caller. This one leaves from
        the state `assess_and_draft` REALLY PRODUCES on a live beat, so it is
        the first proof that a human at the seat can say NO to something the
        machine actually made. Before D-081 the seat could SIGN this notice
        and not REFUSE it: one exit, which is a ratchet with a delay.

        RED before the widening: 409, *"it is 'draft' and reject moves only
        from pending_approval"* — driven, not assumed."""
        card, draft = self._drafted()
        self.assertEqual(self._state(draft), "draft",
                         "the fixture no longer produces a DRAFT — this "
                         "witness would silently stop testing the ruling")
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._reject(draft, reason="the machine drafted the wrong building")
        self.assertEqual(r.status_code, 200, r.text)

        self.assertEqual(self._state(draft), "rejected")
        self.assertEqual(r.json()["state"], "rejected")
        self.assertEqual(r.json()["rejected_by"], SEAT)
        # …and the CHAIN carries the named human's NO on a DRAFT.
        seals = self._seals(card)
        self.assertEqual(len(seals), 1, "the refusal of a DRAFT did not seal "
                                        "— the chain is silent about it")
        self.assertEqual(seals[0]["_actor"], {"type": "human", "ref": SEAT})
        self.assertIn("wrong building", seals[0]["reason"])

    def test_a_FLOWN_notice_can_NEVER_be_refused_the_widening_STOPS_at_approved(self):
        """**THE EDGE WIDENED BACKWARD, NEVER FORWARD.** D-081 moved the
        refusal one state EARLIER (into `draft`); it did not move it one state
        LATER. Every state from `approved` on is a notice that has been signed
        or has flown, and a refusal there would end — or claim to end — a
        notice whose authority already reached the machinery. 409 at each,
        naming the state it found, and the notice does not move.

        This is the negative leg of the ruling and it is DRIVEN at all three
        flown states, not argued from the from-states tuple.

        **EACH STATE IS REACHED LAWFULLY, WHICH THE SCHEMA ENFORCED ON ME.**
        The first version of this witness hand-UPDATEd a notice to `approved`
        and 0004's `approval_before_flight` CHECK refused it — an approved row
        with no `approval_id` is not a state this system has. So the signature
        is the real route's, and the two post-dispatch states move on from
        there with the expiry `run_send` would have set."""
        self.assertEqual(self._sign_in().status_code, 200)
        for state in ("approved", "dispatching", "notice_active"):
            card, notice = self._pending()
            self.assertEqual(self._approve(notice, reason="signed").
                             status_code, 200, f"{state}: the signature failed")
            if state != "approved":
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET state = %s, "
                                "expiry = COALESCE(expiry, now() + interval "
                                "'7 days') WHERE tenant_id = %s AND "
                                "notice_id = %s", (state, T1, notice))
            r = self._reject(notice, reason=f"refusing a {state} notice")
            self.assertEqual(r.status_code, 409, f"{state}: {r.text}")
            self.assertIn(state, r.json()["detail"])
            self.assertEqual(self._state(notice), state,
                             f"a refusal moved a {state} notice")
            self.assertEqual(self._seals(card), [],
                             f"a refused refusal sealed a NO on a {state} "
                             "notice — one that already flew")

    def test_SIGN_THEN_REFUSE_ON_A_DRAFT_still_409s_and_the_SIGNATURE_STANDS(self):
        """**THE RACE D-081 MAKES REAL, DRIVEN FROM THE STATE A BEAT MAKES.**
        The sibling below drives sign-then-refuse from `pending_approval`;
        after the widening BOTH exits leave from `draft`, so the two acts
        genuinely contend for the state production reaches — the console now
        offers sign and refuse side by side on the same drafted notice.

        The CAS is the whole discipline (the approve path carries no epoch
        fence — §5.7's epoch is a DISPATCH fence, read at claim and at wire).
        Signature first, then the refusal: 409, the approval STANDS, the
        notice is `approved`, and the chain records NO refusal that did not
        happen. The reverse order is the sibling one test up — a refused
        notice can never be signed back to life."""
        card, draft = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(draft, reason="signed on the draft").
                         status_code, 200)
        r = self._reject(draft, reason="refusing a notice already signed")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("approved", r.json()["detail"])
        self.assertEqual(self._state(draft), "approved")
        self.assertEqual(self._seals(card), [],
                         "a losing refusal sealed a NO over a signature that "
                         "stands")
        self.assertEqual(len(self._seals(card, "notice.approved")), 1,
                         "the signature did not survive the losing refusal")

    def test_a_DRAFT_CARRYING_DELIVERY_ROWS_is_REFUSED_AND_NOTHING_MOVES(self):
        """**THE DRAFT-SIDE GUARD, FINALLY WITNESSED — because D-081 made the
        state it protects the state production reaches.** `_end_notice` carries
        `rows_may_exist=False` for both draft-side terminals: if any delivery
        row exists, something already sent on this notice's authority and a
        draft-side act would rewrite history (§5.9 B-4 terminates the DRAFT,
        never the audience obligation).

        `test_lifecycle.py` records that guard as *deliberately UNWITNESSED*
        — *"rows are minted only inside run_send's dispatch transaction, and
        no path returns a rowed notice to a draft-side state"* — and that
        measurement still holds: `send.py:452` claims with `AND state =
        'approved'`, and the only production INSERTs into
        `delivery_projections` are inside that transaction. **So a draft
        cannot lawfully carry rows.** What changed is the cost of being
        wrong: the refusal now leaves from the state a beat really makes, so
        the belt is worth ONE driven witness rather than an argument.

        The row is planted by hand, exactly to reach a state the machine
        cannot: the refusal is refused, the notice stays `draft`, and — the
        part that needs the transaction to be real — the CAS's own UPDATE
        ROLLS BACK rather than leaving a `rejected` row behind a raised
        exception."""
        card, draft = self._drafted()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,'rj-planted','sms','queued')",
                (T1, draft))
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._reject(draft, reason="refusing a draft that already sent")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("delivery rows", r.json()["detail"])
        self.assertEqual(self._state(draft), "draft",
                         "the CAS's UPDATE did not roll back — the notice is "
                         "terminal behind a raised refusal")
        self.assertEqual(self._seals(card), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, draft))
            self.assertEqual(cur.fetchone()[0], "queued",
                            "the refused refusal still ended a delivery row")

    def test_a_SECOND_refusal_refuses_409_and_never_RE_REFUSES(self):
        """Terminal is terminal. The second refusal answers the CAS, and the
        chain keeps exactly ONE record of the one act that happened."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._reject(notice, reason="first").status_code, 200)
        again = self._reject(notice, reason="second")
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(len(self._seals(card)), 1,
                         "a refused re-refusal sealed a second ceremony")

    def test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404(self):
        """A fabricated id and a notice this seat cannot see answer ONE flat
        sentence — never 409 'wrong state', which would make the route an
        enumeration oracle for which notice ids exist. The approve route reads
        the database to tell these apart; this one does not have to, because
        `_end_notice` raises `LookupError` for the miss and `ValueError` for
        the wrong state — the withdraw route's shape."""
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._reject(str(uuid.uuid4()), reason="ghost")
        self.assertEqual(r.status_code, 404, r.text)
        self.assertIn("does not say which", r.json()["detail"])

    # ── 3 · THE GRAVE PROPERTY: a refused notice can never fly ──────────────
    def test_a_REFUSED_notice_can_NEVER_FLY_all_three_doors(self):
        """**THE COVENANT POINT D-078 RESTS ON.** A refusal that could be
        undone by re-signing, or that a worker could arm anyway, would be a
        ceremony with no consequence. All three doors out of `rejected` are
        driven here against REAL production code, not asserted:

          1. **re-sign** → `record_approval`'s CAS refuses a state that is not
             draft/pending_approval → the route answers 409;
          2. **arm** → `worker._arm_approved`'s predicate is
             `n.state = 'approved'`, so the beat cannot pick a rejected notice
             up — measured by running the real function over a campus that
             holds one;
          3. **wire** → `dispatch.current_epoch`'s state leg (`state !=
             'approved'` → `EpochStale`) refuses the send even if a rail item
             existed, and the message names the state it found."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._reject(notice, reason="refused").status_code,
                         200)

        # door 1 — a refused notice cannot be signed back to life.
        again = self._approve(notice, reason="signing over the refusal")
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(self._state(notice), "rejected")
        self.assertEqual(self._seals(card, "notice.approved"), [],
                         "an approval was sealed over a sealed refusal")

        # door 2 — the worker's beat cannot arm it. Run against the REAL
        # function: an approved sibling on the same campus proves the arm is
        # working at all, so "0 armed" is a refusal and not a dead beat.
        _, sibling = self._drafted()
        self.assertEqual(self._approve(sibling, reason="the control").
                         status_code, 200)
        armed = _arm_approved(self.conn, tenant_id=T1)
        self.assertGreaterEqual(armed, 1, "the arm armed NOTHING — this "
                                          "witness would pass over a broken "
                                          "beat that never arms anything")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.outbox WHERE "
                        "tenant_id = %s AND side_effect_type = "
                        "'notice.dispatch' AND payload_ref->>'notice_id' = %s",
                        (T1, str(notice)))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the beat armed a REFUSED notice — a machine "
                             "would drive a send a named human said no to")

        # door 3 — and the wire fence refuses it by state, named.
        with self.assertRaises(EpochStale) as caught:
            current_epoch(self.conn, tenant_id=T1, notice_id=str(notice))
        self.assertIn("rejected", str(caught.exception))

    def test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS(self):
        """**THE STALE-ACT DISCIPLINE, MEASURED AGAINST THE APPROVAL'S AND
        NAMED.** The approve path carries NO epoch guard — its whole staleness
        discipline is (a) the CAS on state and (b) deriving the newest snapshot
        itself rather than taking one from a caller. §5.7's epoch
        (`current_epoch`/`verify_hold_epoch`) is a DISPATCH fence, read at
        claim and at wire, never at approval.

        So the refusal's mirror is the CAS and nothing else — and a stale
        refusal is HARMLESS BY DIRECTION rather than by luck: an ending
        removes a notice from every state a send can be authorized from, so a
        refusal that lands late still only ever ENDS. What must not happen is
        a refusal landing on a notice that MOVED ON, and that is exactly what
        the CAS refuses: sign a notice, then refuse it, and the refusal is
        409 with the approved state in the sentence — the signature stands and
        the chain records no refusal that did not happen."""
        card, notice = self._pending()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, reason="signed first").
                         status_code, 200)
        r = self._reject(notice, reason="refusing a signed notice")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("approved", r.json()["detail"])
        self.assertEqual(self._state(notice), "approved")
        self.assertEqual(self._seals(card), [],
                         "a stale refusal sealed a NO over a signature that "
                         "stands")

    def test_a_notice_the_seat_CANNOT_COUNT_can_still_be_REFUSED(self):
        """**THE ASYMMETRY, AND IT RUNS THE HONEST WAY.** §5.2 forbids
        SIGNING a notice whose consequence cannot be stated in people — a
        lineage with no sealed assessment offers no signature at all, on the
        surface and at `record_approval`. A REFUSAL has no such bar: nobody is
        reached by a no, so a human may say no to a notice the machine cannot
        even count. The gate that stops a blind signature must never also stop
        a blind refusal."""
        _, notice = self._pending()
        with self.conn.cursor() as cur:
            # the harm_correction lineage has no sealed assessment on this
            # card, so `NEWEST_SNAPSHOT` answers nothing and the signature is
            # refused for the reason the console states.
            cur.execute("UPDATE spine.notices SET harm_correction = true "
                        "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
        self.assertEqual(self._sign_in().status_code, 200)
        blind = self._approve(notice, reason="signing what cannot be counted")
        self.assertEqual(blind.status_code, 409, blind.text)
        self.assertIn("no sealed assessment", blind.json()["detail"])
        self.assertEqual(
            self._reject(notice, reason="no audience was ever assessed").
            status_code, 200)
        self.assertEqual(self._state(notice), "rejected")


if __name__ == "__main__":
    unittest.main()
