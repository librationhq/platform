"""Issue #546: a named operator moves unacknowledged work to the right desk.

A report the worker routed confidently to the wrong desk sat there until
the stale sweep found it: `POST /cards/{id}/route` answers 409 on any card
outside `routing_exception`, and the person-level `/assign` moves a seat,
not the desk on record. This module drives the desk change through the
console's own route, `POST /api/console/cards/{id}/reroute`, on cards the
worker's beat really routed, and reads the outcome back through the
console's reads and the sealed chain.

THE WAYS IT CAN FAIL, named before the code (each has a test below):

  F1  the act does not exist: the card stays on the wrong desk;
  F2  the record does not name the operator, the reason and the new desk;
  F3  the new seal drops the sealed `ack_deadline`: the stale arm falls back
      to the card's birth age and an overdue card leaves the stale list;
  F4  the new seal drops `reached` / `unknown_entities` / `graph_release`:
      the work-order packet composed after it loses its locations;
  F5  the unsent notice keeps the old desk (a draft, or one sent back for
      a fresh signature);
  F6  a signed notice is moved, or a sent one, changing the page people
      have already received;
  F7  work a person acknowledged is moved (ruling 245 keeps that refusal),
      including the card a manual route opened above an acknowledgment;
  F8  a triaged, a routing-exception or a closed card is moved;
  F9  a refusal writes something (a seal without a move, a notice without
      a seal): every table's digest must be the same after it;
  F10 the new desk is not checked: a name no release holds, a desk only a
      superseded release holds, the same desk, another campus's desk, a
      conjectured seat or a place is accepted;
  F11 a reason with nothing visible in it is accepted;
  F12 a live person assignment of the old desk is left under the new desk
      (decided here: refused; the person-level reassign is that act);
  F13 the move reads or writes ANOTHER card: it carries another card's
      clock and places, or moves another card's unsent notice;
  F14 a notice state the reroute's rule does not name moves, or one it
      names does not, and the page a person received then names a desk it
      was never sent under; or a state the model gains later is moved or
      kept by default, with nobody having decided it;
  F15 the answer the operator reads (`notices_moved` and every other
      field) says something other than what the database shows changed:
      that nothing moved when a notice did, or that one moved when none did;
  F16 a refusal tells the operator another refusal's reason (the two
      live-assignment sentences swapped, or any other), or writes something.

F14, F15 and F16 are each closed by ONE table (the three `test_EVERY_...`
tests): every notice state the statespec names, the answer read whole in
three shapes, and every refusal the route can give, each by its own
condition. The routes run as the application's `spine_app` role; the worker
beats and the witnesses' reads use the test database's owner. Fictional
data only; every clock is passed in.
"""
import os
import pathlib
import sys
import unittest
import uuid
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api import session as console_session  # noqa: E402
from packages.spine.assign.store import assign_card  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.resolve import _release_in_force  # noqa: E402
from packages.spine.statespec.model import Notice  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.workorder.store import (  # noqa: E402
    compose_packet, packet_sha256)

T1, NOW, RELEASE = loop.T1, loop.NOW, loop.RELEASE
HALL, ANNEX, DESK = loop.HALL, loop.ANNEX, loop.DESK
PW = loop.PW
#: The seats (0092 seeds them): the dispatcher who moves the card, and the
#: duty seat a card's work is handed to.
DISPATCHER, ASSIGNEE = loop.SEAT, "r-okafor"
#: The right desk: a duty seat of the release in force.
DESK_B = "seat-loop-grounds"
#: A conjectured seat: a node of the same release the routing views never
#: show (`epistemic_class = hypothesis`, 0031's class gate).
CONJECTURED = "seat-loop-conjectured"
#: Another campus, holding a desk in a release of the SAME id.
T2 = "00000000-0000-4000-8000-000000000546"
ELSEWHERE = "seat-elsewhere-desk"
#: A duty seat of the release a card was routed under, which the newer
#: release the campus ratifies no longer holds.
RETIRED = "seat-loop-retired-desk"
REASON = "The grounds desk owns the outdoor lighting on this side of the hall."
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")

#: The sentences a refused desk change says, each typed whole here (never
#: imported from the code it witnesses, so a sentence moved to another
#: condition turns a test red).
ACKED = ("this card's work was acknowledged by a person, so its desk stays "
         "where it is. Nothing was written.")
UNANSWERED = ("this card's work is assigned to a person who has not answered "
              "yet; move that assignment with the person-level reassign, not "
              "the desk. Nothing was written.")
NO_SEAL = ("this card carries no route seal to move from. Nothing was "
           "written.")
SAME_DESK = "the card is already on that desk. Nothing was written."
NOT_A_SEAT = ("the desk named is not a duty seat of this campus's graph "
              "release in force. Nothing was written.")
BLANK_DESK = ("a desk change places the card on a named desk, and a blank "
              "one names nobody. Nothing was written.")
BLANK_REASON = ("a desk change needs a recorded reason, and a reason with "
                "nothing visible in it is not one. Nothing was written.")
NO_HUMAN = ("a desk change needs a named human: the record must say who "
            "moved the card. Nothing was written.")
INVISIBLE_REASON = ("a desk change needs a reason with something visible in "
                    "it. Nothing was written.")


def moved_elsewhere(found):
    """The engine's compare-and-swap refusal for a card found at `found`
    (base, resolve), as the reroute's caller reads it."""
    return ("'reroute' expected the card in ('active', 'owner_assigned') and "
            f"found {found!r}: something else has moved it, and routing must "
            "not write over whatever that was")


#: The reroute's rule, as the change decides it: the notice states that
#: take the new desk. Every other state the model names keeps its desk.
MOVES = frozenset({Notice.DRAFT, Notice.PENDING_APPROVAL})


class RerouteUnacknowledgedWork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = APP_DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
                "'2026-08-13','the living-loop campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'reroute-elsewhere',"
                "'Elsewhere College',true)", (T2,))
            for tenant in (T1, T2):
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                    (tenant, RELEASE, ontology,
                     '{"source":"synthetic fixture","ingestion_run":"r546"}'))
            for tenant, node, kind, label, klass in (
                    (T1, HALL, "space", "Loop Hall", "asserted_fact"),
                    (T1, loop.ANNEX, "space", "Loop Annex", "asserted_fact"),
                    (T1, DESK, "duty_seat", "Loop Facilities",
                     "asserted_fact"),
                    (T1, DESK_B, "duty_seat", "Loop Grounds",
                     "asserted_fact"),
                    (T1, CONJECTURED, "duty_seat", "Loop Conjecture",
                     "hypothesis"),
                    (T2, ELSEWHERE, "duty_seat", "Elsewhere Desk",
                     "asserted_fact")):
                # an inference carries its method, confidence and expiry
                # (0036's and 0037's CHECKs)
                fact = klass == "asserted_fact"
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, "
                    "expiry) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                    "'{\"source_document\":\"plan.pdf\"}',%s,%s,%s)",
                    (tenant, RELEASE, ontology, node, kind, label, klass,
                     None if fact else "stub-model",
                     None if fact else 0.4,
                     None if fact else NOW + timedelta(days=365)))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, ontology, HALL, DESK))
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
                        "WHERE tenant_id = %s", (loop.CAMPUS_TZ, T1))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # The intake damper counts a campus's unverified reports over the
        # database's wall clock (twenty a minute): at this module's pace
        # its tables can file more than that inside one minute, and the
        # door would queue them. Held open by construction, not by speed,
        # as the tree's other door-heavy witnesses hold it.
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the worker, the seats, and the reads a witness may use ──────────
    def _beat(self, confident=False, place=HALL, now=NOW, **wires):
        """ONE beat of the real worker at a past `now` (the story's `NOW`
        unless a witness names a later one): the routing it does seals an
        `ack_deadline` already behind the database's clock, so the stale
        arm is live from the first beat. A confident understanding resolves
        the report to `place`, in the release in force at the beat (U3 must
        name that release), so a witness that ratifies a newer one leaves
        later routing working. `wires` are the send seams' fakes."""
        with self.conn.cursor() as cur:
            in_force, _ontology = _release_in_force(cur, T1)
        second = ANNEX if place == HALL else HALL

        def answer(step, prompt, on_progress):
            out = loop._confident(step)
            if step == "u3":
                out = {**out, "graph_release_ref": in_force, "candidates": [
                    {"entity_ref": place, "rank": 1, "score": 0.95},
                    {"entity_ref": second, "rank": 2, "score": 0.20}]}
            return out

        mind = confident and worker.Understanding(
            call=answer,
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind or None,
                          now=now, **wires)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _client(self, handle=DISPATCHER):
        c = self.TestClient(self.app)
        r = c.post("/api/console/session/login",
                   json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _routed_card(self, text, reporter, place=HALL, now=NOW):
        """A fictional report, admitted at the door and routed confidently
        to `DESK` by the worker's own beat, on `place` at `now`."""
        r = self.TestClient(self.app).post(
            "/api/reports", json={"reporter_ref": reporter,
                                  "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        card = r.json()["card_id"]
        self._beat(confident=True, place=place, now=now)
        self.assertEqual(self._tuple(card), ("active", "owner_assigned"))
        self.assertEqual(self._route_seals(card)[-1]["owner_ref"], DESK)
        return card

    def _tuple(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            return cur.fetchone()

    def _route_seals(self, card):
        """The card's `route.resolved` payloads as staged, oldest first."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'route.resolved' ORDER BY created_at, staging_seq",
                        (T1, card))
            return [p for (p,) in cur.fetchall()]

    def _notices(self, client, card):
        r = client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        return {n["notice_id"]: (n["state"], n["owner_ref"])
                for n in r.json()["notices"]}

    def _open_stale(self, client, card):
        r = client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        return [t["task_id"] for t in r.json()["tasks"]
                if t["card_id"] == card
                and t["kind"] == "card_waiting_owner_assigned"]

    def _digest(self):
        """Every table of the `spine` schema, each as one digest of all its
        rows, read past row-level security."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT c.relname FROM pg_class c JOIN pg_namespace "
                        "n ON n.oid = c.relnamespace WHERE n.nspname = "
                        "'spine' AND c.relkind IN ('r','p') ORDER BY 1")
            out = {}
            for (name,) in cur.fetchall():
                cur.execute(sql.SQL(
                    "SELECT count(*), md5(coalesce(string_agg(x::text, '|' "
                    "ORDER BY x::text), '')) FROM spine.{} x").format(
                        sql.Identifier(name)))
                out[name] = cur.fetchone()
            return out

    def _refused_whole(self, client, card, owner_ref, status=409, *, says,
                       reason=REASON, body=None):
        """The desk change refused: its status, its WHOLE sentence (the
        `detail` the operator reads), and no table of `spine` changed."""
        before = self._digest()
        r = client.post(f"/api/console/cards/{card}/reroute",
                        json=body if body is not None else
                        {"owner_ref": owner_ref, "reason": reason})
        self.assertEqual(r.status_code, status, r.text)
        detail = r.json()["detail"]
        if isinstance(detail, list):
            # the request model's refusal: each error's kind, place and
            # sentence, whole (its echo of the input is left aside)
            detail = [(e["type"], tuple(e["loc"]), e["msg"]) for e in detail]
        self.assertEqual(detail, says)
        after = self._digest()
        moved = sorted(t for t in before if before[t] != after.get(t))
        self.assertEqual(moved, [], f"a refused desk change wrote to {moved}")
        return r

    def _notice_rows(self):
        """Every notice row of every campus, whole, read past row-level
        security: what the database says about each notice."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id::text, to_jsonb(n) FROM "
                        "spine.notices n")
            return dict(cur.fetchall())

    def _rerouted(self, client, card, expect_moved):
        """The desk change, answered 200, with the answer read WHOLE against
        what the database shows changed, in both directions: the notices
        whose row changed are exactly `notices_moved`, each changed only in
        its owner (old desk to new desk), and they are `expect_moved`."""
        before = self._notice_rows()
        r = client.post(f"/api/console/cards/{card}/reroute",
                        json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        after = self._notice_rows()
        self.assertEqual(set(after), set(before), "a notice appeared or "
                         "vanished in a desk change")
        changed = sorted(n for n in after if after[n] != before[n])
        for n in changed:
            self.assertEqual(
                ({**before[n], "owner_ref": None},
                 before[n]["owner_ref"], after[n]["owner_ref"]),
                ({**after[n], "owner_ref": None}, DESK, DESK_B),
                f"notice {n} changed in more than its desk")
        self.assertEqual(r.json(), {
            "rerouted": True, "card_id": card, "owner_ref": DESK_B,
            "rerouted_by": DISPATCHER, "notices_moved": changed},
            "the answer is not what the database shows moved")
        self.assertEqual(changed, sorted(expect_moved))
        return r

    def _pages(self, notice):
        """Each page a person was sent for `notice` (`/n/{token}`), as the
        person opens it."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "ORDER BY page_token", (T1, notice))
            tokens = [t for (t,) in cur.fetchall()]
        page = self.TestClient(self.app)
        return {t: page.get(f"/n/{t}").text for t in tokens}

    def _signed(self, text, reporter):
        """A routed card whose one notice a named human signed."""
        d = self._client()
        card = self._routed_card(text, reporter)
        [notice] = list(self._notices(d, card))
        r = d.post(f"/api/console/notices/{notice}/approve",
                   json={"reason": "the residents need to know"})
        self.assertEqual(r.status_code, 200, r.text)
        return card, notice

    # ── F1-F5: the desk moves, the record says who, the clock and the packet
    #    stay the routing's ──────────────────────────────────────────────
    def test_a_DISPATCHER_moves_UNACKNOWLEDGED_work_and_the_record_and_clock_follow(
            self):
        card = self._routed_card(
            "The path lights behind Loop Hall are out along the north lawn.",
            "loop-reporter-1@example.edu")
        routed = self._route_seals(card)[-1]
        d = self._client()
        [draft] = [n for n, (state, owner) in self._notices(d, card).items()
                   if state == "draft"]
        self.assertEqual(self._notices(d, card)[draft], ("draft", DESK))
        with self.conn.cursor() as cur:
            cur.execute("SELECT packet_sha256 FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            [(drafted_sha,)] = cur.fetchall()
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertEqual(packet.locations, (HALL,))

        # The card is already overdue: its sealed deadline is the story's
        # past, so the first beat opened its stale task. A named human
        # answers it, so only a NEW task can put the card back on the list.
        [task] = self._open_stale(d, card)
        r = d.post(f"/api/console/stale/{task}/resolve",
                   json={"reason": "the desk is wrong; moving it now"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._open_stale(d, card), [])

        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card), ("active", "owner_assigned"))

        # F5: the unsent notice names the new desk.
        self.assertEqual(self._notices(d, card)[draft], ("draft", DESK_B))

        # F3: the next beat still lists the overdue card as stale.
        self._beat()
        self.assertEqual(len(self._open_stale(d, card)), 1,
                         "the overdue card left the stale list after its "
                         "desk changed: its sealed deadline was dropped")

        # F2: the ledger shows one new route seal, a seat's, by name.
        r = d.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(r.status_code, 200, r.text)
        seals = [e for e in r.json()["entries"]
                 if e["literal"] == "route.resolved"]
        self.assertEqual(len(seals), 2, seals)
        self.assertEqual(
            (seals[-1]["actor_type"], seals[-1]["actor_kind"],
             seals[-1]["actor_ref"]), ("human", "seat", DISPATCHER))
        self.assertLessEqual(
            {"owner_ref", "override_reason", "rerouted_from", "ack_deadline",
             "reached", "unknown_entities", "graph_release"},
            set(seals[-1]["payload_keys"]))
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.events WHERE event_id = "
                        "%s", (seals[-1]["event_id"],))
            sealed = cur.fetchone()[0]
        self.assertEqual(
            (sealed["owner_ref"], sealed["override_reason"],
             sealed["rerouted_from"], sealed["ack_deadline"]),
            (DESK_B, REASON, DESK, routed["ack_deadline"]))
        self.assertNotIn("issue_class", sealed,
                         "an operator naming a desk named a class")

        # F4: the packet composed after the move is the one the work order
        # was drafted with.
        after = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertEqual(after, packet)
        self.assertEqual(packet_sha256(after), drafted_sha)
        self.assertEqual(
            {k: sealed[k] for k in ("reached", "unknown_entities",
                                    "graph_release")},
            {k: routed[k] for k in ("reached", "unknown_entities",
                                    "graph_release")})

    def test_a_SIGNED_notice_keeps_its_desk_while_the_card_moves(self):
        """F6: only an unsent draft moves; a notice a named human signed
        keeps the desk it was signed under."""
        card = self._routed_card(
            "Loop Hall's basement corridor has no power at the laundry.",
            "loop-reporter-2@example.edu")
        d = self._client()
        [notice] = list(self._notices(d, card))
        r = d.post(f"/api/console/notices/{notice}/approve",
                   json={"reason": "the residents need to know"})
        self.assertEqual(r.status_code, 200, r.text)
        # The card is overdue, so the routing beat opened its stale task.
        stale = self._open_stale(d, card)
        self.assertEqual(len(stale), 1, stale)
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._notices(d, card)[notice], ("approved", DESK))
        self.assertEqual(self._route_seals(card)[-1]["owner_ref"], DESK_B)
        # The move answers no stale task in the operator's name.
        self.assertEqual(self._open_stale(d, card), stale)

    def test_a_notice_SENT_BACK_for_a_fresh_signature_moves_with_the_card(
            self):
        """F5's second unsigned state: a signed notice a reassessment sent
        back (`approved → pending_approval`, its approval cleared) carries
        no signature any more, so it names the new desk. The move back is
        `notify/reassess.py`'s own statement, applied here by the fixture."""
        card = self._routed_card(
            "The porch light at Loop Hall's north entrance is out.",
            "loop-reporter-8@example.edu")
        d = self._client()
        [notice] = list(self._notices(d, card))
        r = d.post(f"/api/console/notices/{notice}/approve",
                   json={"reason": "the residents need to know"})
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'pending_approval', "
                "approval_id = NULL WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'approved'", (T1, notice))
            self.assertEqual(cur.rowcount, 1)
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._notices(d, card)[notice],
                         ("pending_approval", DESK_B))

    def test_a_SENT_notice_and_the_page_people_received_keep_their_desk(
            self):
        """F6's sent half: a notice a named human signed and the worker's
        beat sent is `notice_active`, and its page (`/n/{token}`) reads the
        owner from the notice's row. After the move the notice and that
        page still name the desk it was sent under."""
        card = self._routed_card(
            "The lamp over Loop Hall's side gate is out after dark.",
            "loop-reporter-9@example.edu")
        d = self._client()
        [notice] = list(self._notices(d, card))
        r = d.post(f"/api/console/notices/{notice}/approve",
                   json={"reason": "the residents need to know"})
        self.assertEqual(r.status_code, 200, r.text)
        for _ in range(2):   # one beat arms the approved notice, one sends
            self._beat(adapter=loop.FakeWire(), email_adapter=loop.FakeMail())
        self.assertEqual(self._notices(d, card)[notice],
                         ("notice_active", DESK))
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            tokens = [t for (t,) in cur.fetchall()]
        self.assertTrue(tokens, "the beat sent the notice to nobody, so no "
                        "page shows what people received")
        page = self.TestClient(self.app)
        for token in tokens:
            self.assertIn(f"Owner: {DESK}.", page.get(f"/n/{token}").text)

        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["notices_moved"], [])
        self.assertEqual(self._notices(d, card)[notice],
                         ("notice_active", DESK))
        for token in tokens:
            text = page.get(f"/n/{token}").text
            self.assertIn(f"Owner: {DESK}.", text)
            self.assertNotIn(DESK_B, text)
        self.assertEqual(self._route_seals(card)[-1]["owner_ref"], DESK_B)

    def test_a_card_routed_BY_HAND_moves_and_gains_no_clock(self):
        """A card the manual route placed carries a route seal with no
        `ack_deadline` and no `reached` (`override` seals neither). It is
        unacknowledged work like any other, so it moves; its new seal
        carries neither key, so no clock and no place is invented for it."""
        d = self._client()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'routing_exception') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": DESK, "reason": "placed by hand"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card), ("active", "owner_assigned"))
        self.assertFalse({"ack_deadline", "reached"}
                         & set(self._route_seals(card)[-1]))
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        sealed = self._route_seals(card)[-1]
        self.assertEqual((sealed["owner_ref"], sealed["rerouted_from"]),
                         (DESK_B, DESK))
        self.assertFalse({"ack_deadline", "reached"} & set(sealed))

    # ── F13: the move reads and writes this card only ──────────────────
    def test_ONE_card_moves_and_no_other_card_is_read_or_written(self):
        """The superseded seal is THIS card's newest, never the campus's;
        only THIS card's unsent notices move. Three cards on the one desk:
        the card moved, a neighbour routed beside it on the hall, and a
        later report routed three hours on, on the annex, whose route seal
        is the campus's newest. Their clocks and places differ, so a seal
        read from another card shows in the moved card's clock and packet."""
        with self.conn.cursor() as cur:
            # The annex routes to the same desk in the release in force.
            in_force, ontology = _release_in_force(cur, T1)
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, in_force, ontology, ANNEX, DESK))
        d = self._client()
        card = self._routed_card(
            "The lamp at Loop Hall's east steps is out.",
            "loop-reporter-10@example.edu")
        neighbour = self._routed_card(
            "Loop Hall's study room lights have no power.",
            "loop-reporter-11@example.edu")
        later = self._routed_card(
            "The Loop Annex hallway lights are out.",
            "loop-reporter-12@example.edu", place=ANNEX,
            now=NOW + timedelta(hours=3))
        routed = self._route_seals(card)[-1]
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertEqual(packet.locations, (HALL,))
        self.assertEqual(
            compose_packet(self.conn, tenant_id=T1, card_id=later).locations,
            (ANNEX,))
        self.assertNotEqual(self._route_seals(later)[-1]["ack_deadline"],
                            routed["ack_deadline"])
        # The annex has no residents, so the later card has no notice: the
        # neighbour carries the notice half of this witness.
        def others():
            return (self._route_seals(neighbour), self._notices(d, neighbour),
                    self._route_seals(later))
        before = others()
        self.assertEqual({owner for _state, owner in before[1].values()},
                         {DESK}, "the neighbour has no unsent notice on the "
                         "old desk, so nothing here could show it moving")

        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)

        sealed = self._route_seals(card)[-1]
        self.assertEqual(
            {k: sealed[k] for k in ("ack_deadline", "reached",
                                    "unknown_entities", "graph_release")},
            {k: routed[k] for k in ("ack_deadline", "reached",
                                    "unknown_entities", "graph_release")},
            "the moved card carries another report's clock or places")
        self.assertEqual(compose_packet(self.conn, tenant_id=T1,
                                        card_id=card), packet)
        self.assertEqual(others(), before, "moving one card changed another "
                         "card's seal or notice")

    # ── F14: every notice state the model names, one row each ──────────
    def test_EVERY_notice_STATE_moves_or_keeps_its_desk_by_its_row(
            self):
        """F14, closed by ONE table over the statespec's own `Notice` (read
        from the model, never retyped). For each state, a card whose one
        notice stands in it is moved: exactly the states in `MOVES` take
        the new desk, every other state keeps the old one, and where a
        person can open the notice's page (`/n/{token}`) that page is,
        byte for byte, the page they were sent, naming the old desk. The
        answer is read whole against the database each time (F15). A
        state the model gains later has no row here, so this test fails
        until someone decides its row.

        Each state is reached through a public path: the routing beat
        drafts; the console signs, withdraws, rejects and resolves; the
        beat sends; a beat on a send clock passed in a week before the
        database's (the story's `NOW`) seats an expiry already past, so
        the fence sends nothing and the notice stays `dispatching` (the
        dispatch the clock overtook, #483), and the next beat's sweeper
        ends it `dispatch_expired`; `lifecycle.expire_due_notices`, the
        beat's own sweeper, ends an active notice on a clock passed in
        past its expiry; `reassess_notice` (the ruled second look, which
        has no production caller yet) sends a signed notice back to
        `pending_approval`. No row needs a fixture."""
        d = self._client()
        serial = iter(range(1000))

        def drafted():
            k = next(serial)
            card = self._routed_card(
                f"Loop Hall's yard lamp {k} is out after dark.",
                f"loop-reporter-state-{k}@example.edu")
            [notice] = list(self._notices(d, card))
            return card, notice

        def signed():
            k = next(serial)
            return self._signed(f"Loop Hall's path lamp {k} is out.",
                                f"loop-reporter-signed-{k}@example.edu")

        def act(notice, verb, reason):
            r = d.post(f"/api/console/notices/{notice}/{verb}",
                       json={"reason": reason})
            self.assertEqual(r.status_code, 200, r.text)

        def pending_approval():
            card, notice = signed()
            out = reassess_notice(self.conn, tenant_id=T1, card_id=card,
                                  notice_id=notice, entities=[ANNEX], now=NOW)
            self.assertEqual(out["classification"], "retouch", out)
            return card, notice

        def dispatching():
            card, notice = signed()
            # the send clock a week behind the database's: the dispatch
            # move seats `send_clock + 7 days`, already past, so nothing is
            # sent and the activation refuses (the beat reports that as the
            # dispatch organ's own refusal, which is the point here)
            worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(),
                        email_adapter=loop.FakeMail(), now=NOW,
                        send_clock=NOW)
            return card, notice

        def active():
            card, notice = signed()
            self._beat(adapter=loop.FakeWire(), email_adapter=loop.FakeMail())
            return card, notice

        def withdrawn():
            card, notice = signed()
            act(notice, "withdraw", "the lamp was mended before it went out")
            return card, notice

        def rejected():
            card, notice = drafted()
            act(notice, "reject", "the wording is wrong for this hall")
            return card, notice

        def expired():
            card, notice = active()
            with self.conn.cursor() as cur:
                cur.execute("SELECT expiry FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s", (T1, notice))
                [until] = cur.fetchone()
            lifecycle.expire_due_notices(self.conn, tenant_id=T1,
                                         now=until + timedelta(seconds=1))
            return card, notice

        def dispatch_expired():
            card, notice = dispatching()
            self._beat()
            return card, notice

        def resolved():
            card, notice = active()
            act(notice, "resolve", "the lamp was replaced tonight")
            return card, notice

        #: state → (how a notice reaches it, whether people hold its page)
        rows = {
            Notice.DRAFT: (drafted, False),
            Notice.PENDING_APPROVAL: (pending_approval, False),
            Notice.APPROVED: (signed, False),
            Notice.WITHDRAWN: (withdrawn, False),
            Notice.REJECTED: (rejected, False),
            Notice.DISPATCHING: (dispatching, True),
            Notice.NOTICE_ACTIVE: (active, True),
            Notice.NOTICE_RESOLVED: (resolved, True),
            Notice.EXPIRED: (expired, True),
            Notice.DISPATCH_EXPIRED: (dispatch_expired, True),
        }
        self.assertEqual(
            set(rows), set(Notice), "a notice state the model names has no "
            "row here: decide whether a desk change moves it, and add it")
        for state, (reach, paged) in rows.items():
            with self.subTest(state=state.value):
                card, notice = reach()
                self.assertEqual(self._notices(d, card),
                                 {notice: (state.value, DESK)})
                pages = self._pages(notice)
                self.assertEqual(bool(pages), paged, sorted(pages))
                for text in pages.values():
                    self.assertIn(f"Owner: {DESK}.", text)
                moves = state in MOVES
                self._rerouted(d, card, [notice] if moves else [])
                self.assertEqual(
                    self._notices(d, card),
                    {notice: (state.value, DESK_B if moves else DESK)})
                self.assertEqual(self._pages(notice), pages,
                                 "a page people were sent changed its desk")

    # ── F15: the answer, read whole against the database ───────────────
    def test_EVERY_shape_of_the_ANSWER_is_what_the_database_shows_moved(
            self):
        """F15, closed by a table of the answer's three shapes, each read
        WHOLE (`rerouted`, `card_id`, `owner_ref`, `rerouted_by`,
        `notices_moved`) against the notices whose rows changed, in both
        directions (`_rerouted`): one moved (a draft), none moved (a signed
        notice), and one moved beside one that must not. Production gives a
        card one notice (only routing's slot 0 drafts), so the notice that
        must not move is a neighbour card's draft on the same desk."""
        d = self._client()
        one = self._routed_card("The lamp at Loop Hall's west door is out.",
                                "loop-reporter-answer-1@example.edu")
        [draft] = list(self._notices(d, one))
        none, _signed = self._signed(
            "The lamp at Loop Hall's east door is out.",
            "loop-reporter-answer-2@example.edu")
        beside = self._routed_card("The lamp by Loop Hall's mailroom is out.",
                                   "loop-reporter-answer-3@example.edu")
        [moved] = list(self._notices(d, beside))
        neighbour = self._routed_card(
            "The lamp by Loop Hall's laundry door is out.",
            "loop-reporter-answer-4@example.edu")
        [kept] = list(self._notices(d, neighbour))
        for name, card, expect in (("one moved", one, [draft]),
                                   ("none moved", none, []),
                                   ("one moved beside one that must not",
                                    beside, [moved])):
            with self.subTest(name):
                self._rerouted(d, card, expect)
        self.assertEqual(self._notices(d, neighbour), {kept: ("draft", DESK)})

    # ── F16: every refusal, by its own condition, says its own sentence ─
    def test_EVERY_REFUSAL_says_its_own_sentence_and_writes_nothing(self):
        """F16, closed by ONE table of every refusal the route can give
        (read from `console_api.console_reroute_card` and
        `route/apply.py::reroute`: each status and each whole sentence),
        each driven by its own condition through `POST /reroute`, with no
        table of `spine` changed. Rows the door cannot reach are said:

          * `reroute`'s own blank-reason and no-human sentences sit behind
            the route's 422 (the same predicate, checked first) and behind
            `require_operator` (a witnessed seat always has a handle); they
            are driven by calling `reroute` itself, below the table;
          * a card at `(active, owner_assigned)` with no route seal is made
            by a fixture: every act that reaches that tuple seals one;
          * a desk only an older release holds is the NEWER_RELEASE test's
            (it ratifies a release for the whole campus), same sentence as
            the other desks the release in force does not hold;
          * not reachable at all: the store's generic sentence
            (`_a_refusal`'s IntegrityError line), and the overlay, the
            escalation, the door-busy and the waiting-alarm sentences: the
            `reroute` guard reads no overlay, so the engine raises none."""
        d = self._client()
        anon = self.TestClient(self.app)
        serial = iter(range(1000))
        ok = {"owner_ref": DESK_B, "reason": REASON}

        def routed():
            k = next(serial)
            return self._routed_card(
                f"Loop Hall's fence lamp {k} is out.",
                f"loop-reporter-refusal-{k}@example.edu")

        def bare(base, resolve=None, tenant=T1):
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tenant,))
                try:
                    cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                                "VALUES (%s,%s) RETURNING card_id",
                                (tenant, base))
                    card = str(cur.fetchone()[0])
                    if resolve is not None:
                        cur.execute("UPDATE spine.cards SET resolve = %s "
                                    "WHERE tenant_id = %s AND card_id = %s",
                                    (resolve, tenant, card))
                finally:
                    cur.execute("SELECT set_config('app.tenant_id',%s,"
                                "false)", (T1,))
            return card

        def assigned(card=None):
            card = card or routed()
            r = d.post(f"/api/console/cards/{card}/assign",
                       json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
            return card, r.json()["assignment_id"]

        def acknowledged(card=None):
            card, assignment = assigned(card)
            r = self._client(ASSIGNEE).post(
                f"/api/console/assignments/{assignment}/acknowledge",
                json={})
            self.assertEqual(r.status_code, 200, r.text)
            return card

        def unanswered():
            return assigned()[0]

        def overdue():
            # the store's own act on a clock passed in: assigned at the
            # story's NOW with thirty minutes, long past by the database's
            card = routed()
            assign_card(self.conn, tenant_id=T1, card_id=card,
                        assignee_ref=ASSIGNEE, assigned_by=DISPATCHER,
                        ack_deadline=NOW + timedelta(minutes=30), now=NOW)
            return card

        def reassigned():
            card, assignment = assigned()
            r = d.post(f"/api/console/assignments/{assignment}/reassign",
                       json={"assignee_ref": loop.OTHER_SEAT,
                             "ack_minutes": 30,
                             "reason": "R. Okafor is off shift tonight"})
            self.assertEqual(r.status_code, 200, r.text)
            return card

        def above_an_acknowledgment():
            card = acknowledged(bare("routing_exception"))
            r = d.post(f"/api/console/cards/{card}/route",
                       json={"owner_ref": DESK, "reason": "placed by hand"})
            self.assertEqual(r.status_code, 200, r.text)
            return card

        def unsealed():
            card = bare("active", "owner_assigned")
            self.assertEqual(self._route_seals(card), [])
            return card

        def blank(field, text):
            return {**ok, field: text}

        def model(kind, where="body", msg="Invalid input."):
            # the app's own 422 handler says each error's kind and where
            # it stood, never the field or the input (`api/app.py`)
            return [(kind, (where,), msg)]

        # ONE routed card the desk change would take (the control below
        # moves it), so each refusal on it is its own condition's: a
        # refusal writes nothing, so the card stays movable throughout.
        card = routed()
        [draft] = list(self._notices(d, card))

        def movable():
            return card

        rows = [
            # (condition, client, card, body, status, the whole sentence)
            ("no session", anon, movable, ok, 401,
             console_session._UNWITNESSED.detail),
            ("a card id that is not one", d, lambda: "lamp-7", ok, 422,
             model("uuid_parsing", where="path")),
            ("a field the body may not carry", d, movable,
             {**ok, "actor_ref": "someone-else"}, 422,
             model("extra_forbidden")),
            ("no desk named", d, movable, {"reason": REASON}, 422,
             model("missing")),
            ("no reason given", d, movable, {"owner_ref": DESK_B}, 422,
             model("missing")),
            ("an empty desk", d, movable, blank("owner_ref", ""), 422,
             model("string_too_short")),
            ("an empty reason", d, movable, blank("reason", ""), 422,
             model("string_too_short")),
            ("a desk too long to be a name", d, movable,
             blank("owner_ref", "s" * 201), 422, model("string_too_long")),
            ("a reason too long to seal", d, movable,
             blank("reason", "r" * 513), 422, model("string_too_long")),
            ("a desk the store cannot hold", d, movable,
             blank("owner_ref", "seat-\x00"), 422,
             model("value_error", msg="Value error, Text contains an "
                   "unsupported null character.")),
            ("a reason with nothing visible", d, movable,
             blank("reason", "\u200b\u2060"), 422, INVISIBLE_REASON),
            ("a card nobody can read", d, lambda: str(uuid.uuid4()), ok, 404,
             console_api._FLAT_MISS),
            ("another campus's card", d, lambda: bare("triaged", tenant=T2),
             ok, 404, console_api._FLAT_MISS),
            ("a blank desk", d, movable, blank("owner_ref", "   "), 409,
             BLANK_DESK),
            ("a triaged card", d, lambda: bare("triaged"), ok, 409,
             moved_elsewhere(("triaged", "none"))),
            ("a card in its routing exception", d,
             lambda: bare("routing_exception"), ok, 409,
             moved_elsewhere(("routing_exception", "none"))),
            ("a closed card", d, lambda: bare("closed_not_campus"), ok, 409,
             moved_elsewhere(("closed_not_campus", "none"))),
            ("an acknowledged card", d, lambda: acknowledged(), ok, 409,
             moved_elsewhere(("active", "acknowledged"))),
            ("a routed card's track moved alone", d,
             lambda: bare("active", "acknowledged"), ok, 409,
             moved_elsewhere(("active", "acknowledged"))),
            ("a card above an acknowledged assignment", d,
             above_an_acknowledgment, ok, 409, ACKED),
            ("a card assigned to a person who has not answered", d,
             unanswered, ok, 409, UNANSWERED),
            ("an assignment past its own acknowledgment deadline", d,
             overdue, ok, 409, UNANSWERED),
            ("a card reassigned to a second person", d, reassigned, ok, 409,
             UNANSWERED),
            ("a card with no route seal", d, unsealed, ok, 409, NO_SEAL),
            ("the desk the card is on", d, movable, blank("owner_ref", DESK),
             409, SAME_DESK),
            ("a desk no release holds", d, movable,
             blank("owner_ref", "seat-loop-nobody"), 409, NOT_A_SEAT),
            ("another campus's desk", d, movable,
             blank("owner_ref", ELSEWHERE), 409, NOT_A_SEAT),
            ("a conjectured seat", d, movable,
             blank("owner_ref", CONJECTURED), 409, NOT_A_SEAT),
            ("a place, not a desk", d, movable, blank("owner_ref", HALL), 409,
             NOT_A_SEAT),
        ]
        for name, client, make, body, status, says in rows:
            with self.subTest(name):
                self._refused_whole(client, make(), None, status, says=says,
                                    body=body)

        # The two sentences the door cannot reach, from `reroute` itself.
        with psycopg.connect(APP_DSN, autocommit=True) as app:
            with app.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            for name, reason, actor, says in (
                    ("a reason with nothing visible", "\u200b", DISPATCHER,
                     BLANK_REASON),
                    ("no named human", REASON, " \u200b", NO_HUMAN)):
                with self.subTest(name):
                    before = self._digest()
                    with self.assertRaises(ValueError) as refused:
                        route_apply.reroute(app, tenant_id=T1, card_id=card,
                                            owner_ref=DESK_B, actor_ref=actor,
                                            reason=reason)
                    self.assertEqual(str(refused.exception), says)
                    self.assertEqual(self._digest(), before)
        # The control: the card every refusal above was asked about moves.
        self._rerouted(d, card, [draft])

    # ── F7, F8, F9, F12: refused, and nothing written ──────────────────
    def test_ACKNOWLEDGED_work_is_refused_and_nothing_is_written(self):
        d = self._client()
        card = self._routed_card(
            "The stair lights in Loop Hall's east wing are dark.",
            "loop-reporter-3@example.edu")
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = self._client(ASSIGNEE).post(
            f"/api/console/assignments/{r.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card), ("active", "acknowledged"))
        self._refused_whole(d, card, DESK_B,
                            says=moved_elsewhere(("active", "acknowledged")))

    def test_the_card_a_MANUAL_ROUTE_opened_above_an_acknowledgment_is_refused(
            self):
        """The #931 path: assigned and acknowledged while it waited in its
        routing exception, then routed by hand, the card stands at
        `(active, owner_assigned)` above an acknowledged assignment. The
        tuple alone would admit it; the assignment refuses it."""
        d = self._client()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'routing_exception') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = self._client(ASSIGNEE).post(
            f"/api/console/assignments/{r.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": DESK, "reason": "placed by hand"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card), ("active", "owner_assigned"))
        self._refused_whole(d, card, DESK_B, says=ACKED)

    def test_a_LIVE_person_assignment_of_the_old_desk_is_refused(self):
        """F12, decided: a seat of the old desk was handed the work and has
        not answered. Moving the desk under that person would leave them
        assigned to another desk's card; the person-level reassign is the
        act for them, so this one refuses."""
        d = self._client()
        card = self._routed_card(
            "The bike shelter lights at Loop Hall flicker and go out.",
            "loop-reporter-4@example.edu")
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        self._refused_whole(d, card, DESK_B, says=UNANSWERED)

    def test_a_TRIAGED_an_EXCEPTED_and_a_CLOSED_card_are_refused(self):
        d = self._client()
        for base in ("triaged", "routing_exception", "closed_not_campus"):
            with self.subTest(base=base):
                with self.conn.cursor() as cur:
                    cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                                "VALUES (%s,%s) RETURNING card_id",
                                (T1, base))
                    card = str(cur.fetchone()[0])
                self._refused_whole(d, card, DESK_B,
                                    says=moved_elsewhere((base, "none")))

    def test_the_TUPLE_refuses_a_track_past_owner_assigned_by_itself(self):
        """The tuple's own half of F7. Production reaches
        `(active, acknowledged)` only beside an acknowledged assignment, so
        the store's assignment read would refuse it too; here the routed
        card's track is moved with no assignment row at all, so the only
        refusal left is the statespec's guard and the engine's CAS."""
        d = self._client()
        card = self._routed_card(
            "The lamp over Loop Hall's west bench path is out.",
            "loop-reporter-7@example.edu")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET resolve = 'acknowledged' "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
        self._refused_whole(d, card, DESK_B,
                            says=moved_elsewhere(("active", "acknowledged")))

    # ── F10, F11: the desk and the reason are checked ──────────────────
    def test_the_NEW_DESK_is_checked_against_the_release_in_force(self):
        d = self._client()
        card = self._routed_card(
            "The entrance lamp at Loop Hall's south door is out.",
            "loop-reporter-5@example.edu")
        for name, desk, says in (
                ("no release holds it", "seat-loop-nobody", NOT_A_SEAT),
                ("the same desk", DESK, SAME_DESK),
                ("another campus's desk", ELSEWHERE, NOT_A_SEAT),
                ("a conjectured seat", CONJECTURED, NOT_A_SEAT),
                ("a place, not a desk", HALL, NOT_A_SEAT)):
            with self.subTest(name):
                self._refused_whole(d, card, desk, says=says)
        # The control: the same card takes a desk the release holds.
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        # Once moved, the desk it is on is the one the NEWEST seal names.
        self._refused_whole(d, card, DESK_B, says=SAME_DESK)
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            [(s["owner_ref"], s.get("rerouted_from"))
             for s in self._route_seals(card)],
            [(DESK, None), (DESK_B, DESK), (DESK, DESK_B)])

    def test_a_desk_a_NEWER_RELEASE_retired_is_refused(self):
        """F10's release half. The card is routed under the release in
        force, which holds a third desk. The campus then ratifies a newer
        release, the same graph without that desk. The release in force is
        now the newer one, so the retired desk is refused, whether the
        desk is read against every release or against the one the card's
        seal names. The newer release's own desk is taken."""
        d = self._client()
        card = self._routed_card(
            "The lamp post by Loop Hall's car park is out.",
            "loop-reporter-13@example.edu")
        sealed_under = self._route_seals(card)[-1]["graph_release"]
        newer = f"{sealed_under}+r546-without-{RETIRED}"
        nodes = ("ontology_release, node_id, node_type, label, "
                 "epistemic_class, provenance, attrs, derivation_rule, "
                 "method_model, confidence, expiry")
        edges = ("ontology_release, edge_type, src_node, dst_node, "
                 "epistemic_class, provenance, attrs, derivation_rule, "
                 "method_model, confidence, expiry")
        with self.conn.cursor() as cur:
            self.assertEqual(_release_in_force(cur, T1)[0], sealed_under)
            cur.execute("SELECT ontology_release FROM spine.graph_releases "
                        "WHERE tenant_id = %s AND release_id = %s",
                        (T1, sealed_under))
            [ontology] = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,"
                "'duty_seat','Loop Retired Desk','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, sealed_under, ontology, RETIRED))
            cur.execute("SELECT ratified_at FROM spine.releases WHERE "
                        "release_id = %s", (sealed_under,))
            [ratified] = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',%s,"
                "'the retired desk gone')",
                (newer, ratified + timedelta(days=1)))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, newer, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"r546b"}'))
            cur.execute(
                f"INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                f"{nodes}) SELECT tenant_id, %s, {nodes} FROM "
                f"spine.graph_nodes WHERE tenant_id = %s AND release_id = %s "
                f"AND node_id <> %s", (newer, T1, sealed_under, RETIRED))
            cur.execute(
                f"INSERT INTO spine.graph_edges (tenant_id, release_id, "
                f"{edges}) SELECT tenant_id, %s, {edges} FROM "
                f"spine.graph_edges WHERE tenant_id = %s AND release_id = %s",
                (newer, T1, sealed_under))
            self.assertEqual(_release_in_force(cur, T1)[0], newer)
        self._refused_whole(d, card, RETIRED, says=NOT_A_SEAT)
        r = d.post(f"/api/console/cards/{card}/reroute",
                   json={"owner_ref": DESK_B, "reason": REASON})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._route_seals(card)[-1]["owner_ref"], DESK_B)

    def test_the_REASON_must_be_visible_and_the_SEAT_witnessed(self):
        d = self._client()
        card = self._routed_card(
            "Loop Hall's loading dock floodlight is dead.",
            "loop-reporter-6@example.edu")
        for reason in ("​", "﻿‍", "   "):
            with self.subTest(reason=repr(reason)):
                before = self._digest()
                r = d.post(f"/api/console/cards/{card}/reroute",
                           json={"owner_ref": DESK_B, "reason": reason})
                self.assertEqual(r.status_code, 422, r.text)
                self.assertEqual(r.json()["detail"], INVISIBLE_REASON)
                self.assertEqual(self._digest(), before)
        self._refused_whole(self.TestClient(self.app), card, DESK_B, 401,
                            says=console_session._UNWITNESSED.detail)
        self._refused_whole(d, str(uuid.uuid4()), DESK_B, status=404,
                            says=console_api._FLAT_MISS)


if __name__ == "__main__":
    unittest.main()
