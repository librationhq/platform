"""#1086 — A WAITING NOTICE NEVER GOES TO AN ADDRESS THE ROSTER HAS REPLACED.

DD-022 (`DELEGATED_DECISIONS.md`, 1 December 2026) extends ruling 7 of
2026-09-02 (F-011, "the roster's word wins at the drive"). A waiting row whose
own address is no longer her live contact on that channel, because the roster
gave her another one, goes to no wire, in any class: the emergency band and the
confession included. Its word is the one main already gives that row where main
withholds it (`declaration_revoked`, then `opted_out`), and otherwise
`no_endpoint`; the follow-up by a named human opens. Addresses are compared
byte for byte. Nothing is delivered to her new address: DD-022 puts that to the
founder.

Before #1086 the drive re-resolved her live contact only to see whether one
remained (`send.py::_consent_why`, the at-drive rule). With a NEW one live, the
row's OLD address went to the wire with her page link, NEW got nothing, the row
read as sent, and nobody was asked to reach her.

The failure modes these witness, named before the code:
  R1 the drive hands the row to the OLD address (or, unasked, to NEW);
  R2 it is withheld under a word the last inch does not read as owed, its seal
     does not name the delivery, or nobody is asked to reach her;
  R3 the emergency band (safety-adjacent, urgent, critical) or the confession
     is let through (DD-022's "in any class");
  R4 main's own word for a row it already withholds is replaced: `opted_out`
     for a STOP on OLD or for her new contact opted out;
  R5 the same address read as a move: a re-mirror, STOP then START, STOP ALL,
     a move away and back, or a row with no address of its own;
  R6 the row's address compared with the wrong live contact: anyone's on the
     campus (a shared number), another channel's, another campus's;
  R7 one row's answer reused for the next, in one notice or across notices;
  R8 a part or a reformatted form of the address read as the same address;
  R9 a door skips the rule: the release (the quiet hold, the stagger), the
     resume, the resend after an ambiguous outcome;
  R10 a second beat, or a second worker racing the first, withholds or seals
     again; a refusal before the drive withholds anything.

Two limits are witnessed as they stand (stated in `send.py::_consent_why`):
  L1 a roster move committed during the fan-out, after the drive's one consent
     read, does not stop a later row of the same pass;
  L2 her email waiting out its stagger behind a text withheld at the drive keeps
     its clock (the mint re-bases it, #905; the drive does not).

Every act is a public entry where the tree has one: a signed-in seat approves
through the console's route (`test_roster_withdrawn_at_drive._approve`, the one
helper issue 493 will change); `worker.beat` drives through fake wires on a send
clock passed in; the signed escalations read is what a stranger checks
(unsigned: 401). Written directly, and said so where it is done: the roster's
move (no roster-sync writer exists); a notice a dead worker left `dispatching`
with its rows (the resume door: #488 test_b's crash-path shape, approved by
`record_approval`); an endpoint's STOP, through the one writer the STOP paths
use (`send.record_endpoint_suppression`); a second campus's contacts.

THE TABLES read their axes from the product: `compose.URGENCY_CLASSES` and an
unclassified notice, crossed with safety-adjacent; the channels of
`send._ACCEPT_STATE`; the confession, built by its own composer; the release
door only where `cascade.plan_channels` gives the row a clock. A class or a
channel added to those declarations fails `test_0` until its row is decided
here.

Fixtures are fictional: example.edu mail, dialable 555-01xx numbers.
"""
import collections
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
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.consent_commands import stop_all  # noqa: E402
from packages.spine.notify import compose  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    _ACCEPT_STATE, RECONCILIATION_WINDOW, record_dlr,
    record_endpoint_suppression)
from packages.spine.notify.twilio_shape import (  # noqa: E402
    GEOGRAPHIC_AREA_CODES)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_roster_withdrawn_at_drive as rw  # noqa: E402

T1, SEAT, OWNER = rw.T1, rw.SEAT, rw.OWNER
#: A second fictional campus, for R6's other-campus case.
T2 = "00000000-0000-4000-8000-000000001086"

#: The axes, from the product's own declarations.
CHANNELS = tuple(_ACCEPT_STATE)
CLASSES = tuple(compose.URGENCY_CLASSES) + (None,)
CONFESSION = "confession"
KINDS = tuple((u, sa) for u in CLASSES for sa in (False, True)) + (CONFESSION,)

#: DECIDED ROWS. Each class and channel the product declares has been decided
#: under DD-022 (a replaced address goes to no wire, in any class); a value
#: added to a declaration fails `test_0` until someone decides its row here.
_DECIDED_CLASSES = frozenset({"routine", "elevated", "urgent", "critical",
                              None})
#: Each channel's seam, by the keyword `worker.beat` takes it under.
_SEAMS = {"sms": "adapter", "email": "email_adapter"}

#: The four consent states of the second table, as (a STOP on the row's own
#: address, her live contact on that channel opted out).
STATES = {"stop": (True, False), "opted": (False, True),
          "both": (True, True), "neither": (False, False)}

#: The word the STOP store is written under, per channel (`api/app.py`'s
#: STOP; `send.py`'s complaint).
_STOP_SOURCE = {"sms": "sms_stop", "email": "complaint"}


class Wire:
    """A seam's fake, for either channel: no provider, no network. Records
    every address it is handed; for the addresses it is told to, the transport
    dies after the bytes left (the outcome nobody knows); `on_send` lets a
    witness act at the moment a row is handed over."""

    wire = "fake"

    def __init__(self, ambiguous=(), on_send=None):
        self.ambiguous, self.on_send, self.sent = set(ambiguous), on_send, []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.sent.append(endpoint)
        if self.on_send is not None:
            self.on_send(endpoint)
        if endpoint in self.ambiguous:
            raise SendAmbiguous("the transport died after the bytes left")
        return f"FK-rr-{client_ref[:8]}"


def _wires(ambiguous=(), on_send=None):
    return {ch: Wire(ambiguous, on_send) for ch in CHANNELS}


def _sent(wires):
    return collections.Counter(e for w in wires.values() for e in w.sent)


class RosterReplacedAtDrive(unittest.TestCase):
    _rw = rw.RosterWithdrawnAtDrive.__dict__
    _db_now, _sign_in, _approve = (_rw["_db_now"], _rw["_sign_in"],
                                   _rw["_approve"])
    _quiet_over = _rw["_quiet_over"]

    @classmethod
    def setUpClass(cls):
        """#488's campus (`test_roster_withdrawn_at_drive.setUpClass`), on a
        database this class builds itself."""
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
                "ratified_at, note) VALUES (%s,'graph','founder (#1086)',"
                "'2026-12-01','the roster-replaced campus')", (rw.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, rw.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"rr"}'))
        cls._numbers = (f"+1{npa}555{line:04d}"
                        for npa in sorted(GEOGRAPHIC_AREA_CODES - {"201"})
                        for line in range(100, 200))

    # ── fixture ──────────────────────────────────────────────────────
    def _ref(self, label):
        return f"rr-{label}-{rw._letters()}"

    def _address(self, channel):
        """A fresh fictional address on `channel`, unique in this database."""
        if channel == "sms":
            return next(self._numbers)
        return f"rr-{rw._letters()}@example.edu"

    def _quiet_away(self, instant):
        """A campus clock and a quiet window that does NOT cover `instant`."""
        self._quiet_over(instant + timedelta(hours=4))

    def _hall(self, urgency, people, *, safety_adjacent=False, high_need=()):
        """A card and its drafted notice for one hall whose residents are
        `people`, `{ref: {channel: endpoint}}`: each holds exactly those
        contacts, live and consenting. A ref in `high_need` is in the audience
        by her declared dependency on the hall (§5.5), the way
        `test_no_phone_paged_at_the_send` seats her. Returns (notice, space,
        card)."""
        tag = rw._letters()
        space = f"space-rr-{tag}"
        anchor = self._db_now()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, rw.RELEASE, self.ontology, space, f"Moved Hall {tag}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for ref, contacts in people.items():
                if ref in high_need:
                    cur.execute(
                        "INSERT INTO spine.declared_dependencies (tenant_id, "
                        "member_ref, target_ref, target_kind, relation, "
                        "placed_at) VALUES (%s,%s,%s,'space','depends on it',"
                        "%s)", (T1, ref, space, anchor - timedelta(days=5)))
                else:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                        "'sis.housing',%s,%s)",
                        (T1, ref, space, anchor - timedelta(days=30),
                         anchor - timedelta(hours=1), anchor))
                for channel, endpoint in contacts.items():
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,"
                        "%s)", (T1, ref, channel, endpoint,
                                anchor - timedelta(hours=1), anchor))
        notice = self._draft(card, space, urgency, len(people),
                             safety_adjacent=safety_adjacent)
        return notice, space, card

    def _draft(self, card, space, urgency, count, *, safety_adjacent=False):
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref=OWNER,
                                   now=self._db_now(), urgency=urgency,
                                   safety_adjacent=safety_adjacent)
        self.assertEqual(drafted["recipient_count"], count, drafted)
        return drafted["notice_id"]

    def _another_notice(self, space, urgency, count):
        """A second card's notice for the same hall."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        return self._draft(card, space, urgency, count)

    def _roster(self, ref, channel, endpoint, *, opted_out=False,
                conn=None):
        """THE ROSTER'S WRITE: her live contact on `channel` is superseded and
        `endpoint` inserted live in its place (a move when it differs, a
        re-mirror when it does not). Written directly: it stands in for a
        roster sync, a writer no product door makes on this tree. Supersede
        first: 0070's one-live index refuses the reverse order."""
        with (conn or self.conn).cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s "
                        "AND channel = %s AND superseded_at IS NULL",
                        (T1, ref, channel))
            self.assertEqual(cur.rowcount, 1)
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,%s,%s,'sis.contacts',now(),now())",
                (T1, ref, channel, endpoint, opted_out))

    def _stop(self, channel, endpoint):
        """A STOP heard on `endpoint`, recorded in the endpoint's own store by
        the writer every STOP path uses (Q-37), and nothing else."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            record_endpoint_suppression(
                cur, tenant_id=T1, channel=channel, endpoint=endpoint,
                suppressed=True, source=_STOP_SOURCE[channel])

    def _stranded(self, notice, rows, *, approve=True):
        """A notice a dead worker left `dispatching` with `rows`, `[(ref,
        channel, endpoint)]`, still queued. Written directly: #488 test_b's
        crash-path shape. Approved by the compose step's `record_approval`
        (the console route would also arm it on the rail), unless the
        confession's composer already approved it."""
        if approve:
            record_approval(self.conn, tenant_id=T1, notice_id=notice,
                            approver_ref=SEAT,
                            reason="the outage affects this hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            for ref, channel, endpoint in rows:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "VALUES (%s,%s,%s,%s,%s,'queued')",
                    (T1, notice, ref, channel, endpoint))

    def _confession(self, people, *, settle, armed=False):
        """A confession to `people`, built through its own composer as
        `test_confession` builds one: a hall's notice is signed
        (`record_approval`) and driven by one beat at `settle`, to the
        addresses they hold then, so no later beat mints it; the harmed are
        sealed into its audience (`mint_correction_audience`); and the
        correction's human approves the confession
        (`compose_and_approve_confession`). With `armed`, it is put on §5.7's
        rail as `test_confession._outbox_for` puts it (its approval's `case`
        token and a pending outbox item, written directly: the worker never
        arms a confession, and `authorize_confession_send` needs a sealed
        correction event). Returns the confession's id."""
        from packages.spine.tests.test_confession import _NA1_AUTHORIZER
        notice, _, card = self._hall("elevated", people)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT, reason="the outage affects it")
        self._beat(settle)
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card, corrected_notice_id=notice,
            harmed_recipients=list(people))
        confession = compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card,
            confession_snapshot_id=snapshot, approver_ref=SEAT,
            reason="reaching the harmed now", authorizer=_NA1_AUTHORIZER,
            expiry=self._db_now() + timedelta(days=2))
        if armed:
            with self.conn.cursor() as cur:
                cur.execute("SELECT approval_id FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (T1, confession))
                approval = str(cur.fetchone()[0])
            issue_token(self.conn, tenant_id=T1, approval_id=approval,
                        kind="case")
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                    (T1, json.dumps({"notice_id": str(confession)})))
        return confession

    def _beat(self, clock, wires=None, conn=None):
        """One beat on the send clock passed in (the same instant as the
        beat's domain `now`), each channel on its own fake seam."""
        wires = wires or _wires()
        out = worker.beat(conn or self.conn, tenant_id=T1, now=clock,
                          send_clock=clock,
                          **{_SEAMS[ch]: wires[ch] for ch in CHANNELS})
        for organ in ("lifecycle", "dispatch", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return wires, out

    def _row(self, notice, ref, channel):
        """(delivery_id, state, detail, endpoint, deferred_until)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, state, coalesce(detail,''), "
                "endpoint, deferred_until FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND "
                "recipient_ref = %s AND channel = %s",
                (T1, notice, ref, channel))
            return cur.fetchone()

    def _seals(self, literal, key, value):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = %s AND payload->>%s = %s",
                        (literal, key, value))
            return [{k: v for k, v in p.items() if k != "_actor"}
                    for (p,) in cur.fetchall()]

    def _owner(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT owner_ref FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _tasks(self, notices):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text, member_ref, reason, high_need, "
                "resolved_at IS NULL FROM spine.restore_reach_tasks WHERE "
                "tenant_id = %s AND notice_id::text = ANY(%s) "
                "ORDER BY notice_id, member_ref, opened_at",
                (T1, list(notices)))
            return cur.fetchall()

    def _listed(self):
        """The escalations list as a signed-in seat reads it, `{(notice,
        member): (reason, owner)}`, and the unsigned read's status."""
        self.client.cookies.clear()
        unsigned = self.client.get("/api/console/escalations").status_code
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return unsigned, {(e["notice_id"], e["member_ref"]):
                          (e["reason"], e["notice_owner_ref"])
                          for e in r.json()["escalations"]}

    def _planner(self, now):
        """`cascade.plan_channels`, asked with this campus's own policy rows
        and clock, as the mint asks it for one person's channels (#905)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT policy_key, value FROM spine.send_policy "
                        "WHERE policy_key IN ('fallback_cascade_window',"
                        "'quiet_hours')")
            policy = dict(cur.fetchall())
            cur.execute("SELECT timezone FROM spine.tenants WHERE "
                        "tenant_id = %s", (T1,))
            tz = cur.fetchone()[0]

        def plan(urgency, safety_adjacent, harm_correction, channels):
            return plan_channels(
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction, channels=list(channels),
                tenant_timezone=tz, quiet_hours=policy["quiet_hours"],
                cascade_window_minutes=int(
                    policy["fallback_cascade_window"]["minutes"]),
                now=now)
        return plan

    def _assert_replaced(self, notice, ref, channel, addresses, wires,
                         listing, word="no_endpoint", why="",
                         followed_up=True):
        """R1, R2 from the receiving side: no address in `addresses` reached
        any wire; the row is withheld under `word`; exactly one drive seal
        names it, whole; a signed seat sees her listed under the suppression
        and an unsigned read is refused."""
        sent = _sent(wires)
        for address in addresses:
            self.assertEqual(sent[address], 0,
                             f"R1 {why}: {address!r} reached a wire")
        did, state, detail, _, _ = self._row(notice, ref, channel)
        self.assertEqual((state, detail), ("endpoint_suppressed", word),
                         f"R2 {why}: the row's state and word")
        self.assertEqual(
            self._seals("delivery.endpoint_suppressed", "delivery_id", did),
            [{"notice_id": notice, "member_ref": ref, "channel": channel,
              "why": word, "delivery_id": did}],
            f"R2 {why}: the drive's seal")
        unsigned, listed = listing
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed.get((notice, ref)),
                         ("endpoint_suppressed", self._owner(notice))
                         if followed_up else None,
                         f"R2 {why}: the named human's list")

    def _assert_sent_once(self, notice, ref, channel, address, wires,
                          listing, why=""):
        """The converse: the row went to its own address exactly once, is
        at its channel's accept rung, and she is not listed."""
        self.assertEqual(_sent(wires)[address], 1,
                         f"{why}: {address!r} was not sent exactly once")
        self.assertEqual(self._row(notice, ref, channel)[1],
                         _ACCEPT_STATE[channel], why)
        self.assertNotIn((notice, ref), listing[1], why)

    # ── the declarations ─────────────────────────────────────────────
    def test_0_every_declared_class_and_channel_has_a_decided_row(self):
        """A class added to `compose.URGENCY_CLASSES`, or a channel added to
        `send._ACCEPT_STATE`, has no decided row here: refused until someone
        decides it (and gives the channel a seam)."""
        self.assertEqual(set(CLASSES), _DECIDED_CLASSES,
                         "an urgency class changed: decide its row under "
                         "DD-022 before the tables may pass")
        self.assertEqual(set(CHANNELS), set(_SEAMS),
                         "a channel changed: decide its row and its seam")

    # ── table one: every class, channel and door ─────────────────────
    def test_e_the_RELEASE_withholds_every_HELD_class_and_channel(self):
        """R1, R2, R9 (the release), R10 (a second beat). The rows are the
        (class, channel) pairs to which `plan_channels` gives a clock for a
        person holding that channel alone, asked here under a quiet window
        that covers the approval; the confession is asked too, under every
        class, and is never held. Each notice is approved on the console's
        route; the beat holds it; the roster replaces each resident's one
        contact; the release drives every row in one pass."""
        start = self._db_now()
        self._quiet_over(start)
        plan = self._planner(start)
        held = [(kind, ch) for kind in KINDS if kind != CONFESSION
                for ch in CHANNELS
                if plan(kind[0], kind[1], False, [ch])[0].deferred_until]
        self.assertTrue(held, "no class is held: this table proves nothing")
        self.assertEqual(
            [(u, ch) for u in CLASSES for ch in CHANNELS
             if plan(u, True, True, [ch])[0].deferred_until], [],
            "plan_channels holds a confession: build its release row")
        cases = []
        for kind in dict.fromkeys(k for k, _ in held):
            people = {self._ref(ch): {ch: self._address(ch)}
                      for k, ch in held if k == kind}
            notice, _, _ = self._hall(kind[0], people,
                                      safety_adjacent=kind[1])
            self._approve(notice)
            cases += [(kind, notice, ref, ch, old, self._address(ch))
                      for ref, c in people.items() for ch, old in c.items()]
        wires, _ = self._beat(start)
        for kind, notice, ref, ch, old, _ in cases:
            self.assertEqual(_sent(wires)[old], 0, kind)
            self.assertEqual(self._row(notice, ref, ch)[1], "queued", kind)
        for _, _, ref, ch, _, new in cases:
            self._roster(ref, ch, new)
        later = start + timedelta(hours=2)
        wires, _ = self._beat(later)
        listing = self._listed()
        for kind, notice, ref, ch, old, new in cases:
            self._assert_replaced(notice, ref, ch, (old, new), wires,
                                  listing, why=f"release {kind} {ch}")
        notices = {c[1] for c in cases}
        tasks = self._tasks(notices)
        self.assertEqual(len(tasks), len(cases), tasks)
        again, _ = self._beat(later + timedelta(minutes=1))
        for kind, notice, ref, ch, old, new in cases:
            self.assertEqual(_sent(again)[old] + _sent(again)[new], 0)
            did = self._row(notice, ref, ch)[0]
            self.assertEqual(len(self._seals("delivery.endpoint_suppressed",
                                             "delivery_id", did)), 1,
                             "R10: a second beat sealed the withholding "
                             "again")
        self.assertEqual(self._tasks(notices), tasks,
                         "R10: a second beat opened or moved a task")

    def test_f_the_RESUME_withholds_every_class_and_channel(self):
        """R1, R2, R3, R9 (the resume). Every class, unclassified included,
        with and without safety-adjacent, and the confession, on every
        channel: a notice a dead worker left `dispatching` with each
        resident's row queued to her OLD address; the roster replaces it; the
        beat finds the notice stranded and resumes it."""
        start = self._db_now()
        cases = []
        for kind in (CONFESSION,) + KINDS[:-1]:   # the confession's beat first
            people = {self._ref(ch): {ch: self._address(ch)}
                      for ch in CHANNELS}
            rows = [(r, ch, e) for r, c in people.items()
                    for ch, e in c.items()]
            if kind == CONFESSION:
                notice = self._confession(people, settle=start)
                self._stranded(notice, rows, approve=False)
            else:
                notice, _, _ = self._hall(kind[0], people,
                                          safety_adjacent=kind[1])
                self._stranded(notice, rows)
            cases += [(kind, notice, r, ch, e, self._address(ch))
                      for r, ch, e in rows]
        for _, _, ref, ch, _, new in cases:
            self._roster(ref, ch, new)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5))
        listing = self._listed()
        for kind, notice, ref, ch, old, new in cases:
            self._assert_replaced(notice, ref, ch, (old, new), wires,
                                  listing, why=f"resume {kind} {ch}")

    def test_g_the_RESEND_after_an_AMBIGUOUS_outcome_withholds_every_class(
            self):
        """R1, R2, R3, R9 (the resend). The same table at the third door:
        each notice is approved (the console's route; the confession by its
        composer) and sent at once to her OLD address; the transport dies
        after the bytes left; the roster replaces her address; past the
        reconciliation window the beat moves the row back to `queued` and
        the release drives it."""
        start = self._db_now()
        self._quiet_away(start)
        cases = []
        for kind in (CONFESSION,) + KINDS[:-1]:
            people = {self._ref(ch): {ch: self._address(ch)}
                      for ch in CHANNELS}
            if kind == CONFESSION:
                notice = self._confession(people, settle=start, armed=True)
            else:
                notice, _, _ = self._hall(kind[0], people,
                                          safety_adjacent=kind[1])
                self._approve(notice)
            cases += [(kind, notice, r, ch, e, self._address(ch))
                      for r, c in people.items() for ch, e in c.items()]
        first, _ = self._beat(start, _wires(ambiguous={c[4] for c in cases}))
        for kind, notice, ref, ch, old, _ in cases:
            self.assertEqual(_sent(first)[old], 1, kind)
            self.assertEqual(self._row(notice, ref, ch)[1],
                             "outcome_ambiguous", kind)
        for _, _, ref, ch, _, new in cases:
            self._roster(ref, ch, new)
        wires, out = self._beat(start + RECONCILIATION_WINDOW
                                + timedelta(minutes=1))
        self.assertGreaterEqual(
            out["dispatch"].get("reconcile", {}).get("resent", 0),
            len(cases), out["dispatch"])
        listing = self._listed()
        for kind, notice, ref, ch, old, new in cases:
            self._assert_replaced(notice, ref, ch, (old, new), wires,
                                  listing, why=f"resend {kind} {ch}")

    # ── table two: the word, one judgment used twice ─────────────────
    def test_h_the_WORD_is_main_s_for_an_UNMOVED_row_in_the_same_state(self):
        """R3, R4, R7. At the resume door, every class and channel crossed
        with four states: a STOP on the row's own address; her live contact
        opted out; both; neither. Each moved row (OLD replaced by NEW, the
        state then set) sits in one notice beside an UNMOVED row in the same
        state (its address her live one), and both are driven in one pass.
        The moved row's expected word is the word the product gives the
        unmoved row, with `no_endpoint` where that row was sent. So: a STOP on
        OLD after the move, on an urgent notice, is `no_endpoint`, not a send
        (DD-022); her new contact opted out while a routine row waits is
        `opted_out`, as on main; a confession to a replaced address is
        followed up at once with or without a STOP on OLD (R1)."""
        start = self._db_now()
        notices = []
        for kind in KINDS[::-1]:                 # the confession's beat first
            plan, people = [], {}
            for ch in CHANNELS:
                for state in STATES:
                    for moved in (True, False):
                        ref = self._ref(f"{'mv' if moved else 'un'}-{state}")
                        old = self._address(ch)
                        people[ref] = {ch: old}
                        plan.append((ref, ch, state, moved, old,
                                     self._address(ch) if moved else old))
            rows = [(r, ch, old) for r, ch, _, _, old, _ in plan]
            if kind == CONFESSION:
                notice = self._confession(people, settle=start)
                self._stranded(notice, rows, approve=False)
            else:
                notice, _, _ = self._hall(kind[0], people,
                                          safety_adjacent=kind[1])
                self._stranded(notice, rows)
            notices.append((kind, notice, plan))
        for _, _, plan in notices:
            for ref, ch, state, moved, old, live in plan:
                stop, opted = STATES[state]
                if moved or opted:
                    self._roster(ref, ch, live, opted_out=opted)
                if stop:
                    self._stop(ch, old)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5))
        sent = _sent(wires)
        listing = self._listed()
        for kind, notice, plan in notices:
            judged = {}
            for ref, ch, state, moved, old, _ in plan:
                if moved:
                    continue
                _, row_state, detail, _, _ = self._row(notice, ref, ch)
                if row_state == _ACCEPT_STATE[ch]:
                    judged[(ch, state)] = None
                    self.assertEqual(sent[old], 1, (kind, ch, state))
                    self.assertNotIn((notice, ref), listing[1])
                else:
                    self.assertEqual(row_state, "endpoint_suppressed")
                    judged[(ch, state)] = detail
                    self.assertEqual(sent[old], 0, (kind, ch, state))
            for ch in CHANNELS:
                self.assertIsNone(
                    judged[(ch, "neither")],
                    f"{kind} {ch}: a row to her LIVE address, with no STOP "
                    "and no opt-out, was not sent: DD-022 reached past the "
                    "replaced address")
            for ref, ch, state, moved, old, new in plan:
                if moved:
                    self._assert_replaced(
                        notice, ref, ch, (old, new), wires, listing,
                        word=judged[(ch, state)] or "no_endpoint",
                        why=f"{kind} {ch} {state}")

    # ── the same address is not a move ───────────────────────────────
    def test_i_the_SAME_address_is_NOT_a_move(self):
        """R5, at the resume door, on a routine and an urgent notice: the
        roster re-mirrors her same number, and her same email; STOP then
        START re-insert the same number (`api/app.py::_sms_consent`, the
        STOP/START writer); STOP ALL re-inserts it opted out
        (`consent_commands.stop_all`); the roster moves her away and back. Each
        is answered exactly as on main: sent to that address, except STOP
        ALL's routine row, which main withholds `opted_out` (the urgent one
        is sent, Q-38). And a row with no address of its own (NULL endpoint;
        today's product never mints one queued) is answered as on main: the
        consent says send, and the seam is handed the row's own (empty)
        address."""
        start = self._db_now()
        cases = []
        for urgency in ("routine", "urgent"):
            people = {self._ref(how): {ch: self._address(ch)}
                      for how, ch in (("remirror", "sms"),
                                      ("remirror", "email"),
                                      ("stopstart", "sms"),
                                      ("stopall", "sms"),
                                      ("awayback", "sms"),
                                      ("null", "sms"))}
            notice, _, _ = self._hall(urgency, people)
            rows = [(r, ch, None if r.startswith("rr-null") else e)
                    for r, c in people.items() for ch, e in c.items()]
            self._stranded(notice, rows)
            cases += [(urgency, notice, r, ch, e) for r, c in people.items()
                      for ch, e in c.items()]
        for _, _, ref, ch, old in cases:
            how = ref.split("-")[1]
            if how == "remirror":
                self._roster(ref, ch, old)
            elif how == "stopstart":
                api_app._sms_consent(T1, old, opted_out=True)
                api_app._sms_consent(T1, old, opted_out=False)
            elif how == "stopall":
                with self.conn.transaction(), self.conn.cursor() as cur:
                    stop_all(cur, T1, old)
            elif how == "awayback":
                self._roster(ref, ch, self._address(ch))
                self._roster(ref, ch, old)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5))
        listing = self._listed()
        sent = _sent(wires)
        for urgency, notice, ref, ch, old in cases:
            how = ref.split("-")[1]
            why = f"R5 {urgency} {how} {ch}"
            if how == "stopall" and urgency == "routine":
                self.assertEqual(sent[old], 0, why)
                self.assertEqual(self._row(notice, ref, ch)[1:3],
                                 ("endpoint_suppressed", "opted_out"), why)
            elif how == "null":
                self.assertEqual(self._row(notice, ref, ch)[1:4:2],
                                 (_ACCEPT_STATE[ch], None), why)
            else:
                self._assert_sent_once(notice, ref, ch, old, wires, listing,
                                       why=why)
        self.assertEqual(sent[None], 2, "R5: the NULL rows were not driven")

    def test_i2_a_move_AWAY_and_BACK_before_the_RELEASE_sends_to_it(self):
        """R5 at the release door: a routine notice held for quiet hours; the
        roster moves her to NEW and back to OLD before the window ends; the
        release sends to OLD, once, as on main."""
        start = self._db_now()
        self._quiet_over(start)
        ref, old, new = self._ref("back"), self._address("sms"), \
            self._address("sms")
        notice, _, _ = self._hall("routine", {ref: {"sms": old}})
        self._approve(notice)
        self._beat(start)
        self._roster(ref, "sms", new)
        self._roster(ref, "sms", old)
        wires, _ = self._beat(start + timedelta(hours=2))
        self.assertEqual(_sent(wires)[new], 0)
        self._assert_sent_once(notice, ref, "sms", old, wires, self._listed(),
                               why="R5 away and back")

    # ── whose live contact the row is compared with ──────────────────
    def test_j_the_EMAIL_held_by_the_STAGGER_is_withheld_when_REPLACED(self):
        """R9 (the stagger). An elevated notice to a resident with a phone
        and an email: the text goes at once, the email waits out the
        stagger. The roster replaces her email; when it is due it is
        withheld, and nothing goes to either email. Her text is still live
        (inside its window), so she is not yet listed."""
        start = self._db_now()
        ref, phone, old, new = (self._ref("stagger"), self._address("sms"),
                                self._address("email"),
                                self._address("email"))
        notice, _, _ = self._hall("elevated", {ref: {"sms": phone,
                                                     "email": old}})
        self._approve(notice)
        first, _ = self._beat(start)
        self.assertEqual(_sent(first)[phone], 1)
        due = self._row(notice, ref, "email")[4]
        self.assertIsNotNone(due, "the email was not staggered")
        self._roster(ref, "email", new)
        wires, _ = self._beat(due + timedelta(minutes=1))
        self.assertEqual(_sent(wires)[phone], 0)
        self._assert_replaced(notice, ref, "email", (old, new), wires,
                              self._listed(), why="the staggered email",
                              followed_up=False)

    def test_k_her_OWN_live_contact_decides_not_anyone_s(self):
        """R6, R7, at the release door, every row in one pass: a number two
        residents share live (A and B), and the roster moves A off it: A's
        row is withheld, B's is sent, and the number receives it exactly
        once. Two residents swap numbers (C and D): both rows are withheld,
        neither number receives anything, both are followed up. Two moves
        in a row (E: OLD, NEW, NEWER): withheld, nothing to any of the
        three."""
        start = self._db_now()
        self._quiet_over(start)
        shared, c_num, d_num = (self._address("sms") for _ in range(3))
        e_old, e_new, e_newer, a_new = (self._address("sms")
                                        for _ in range(4))
        a, b, c, d, e = (self._ref(x) for x in "abcde")
        notice, _, _ = self._hall("routine", {
            a: {"sms": shared}, b: {"sms": shared}, c: {"sms": c_num},
            d: {"sms": d_num}, e: {"sms": e_old}})
        self._approve(notice)
        self._beat(start)
        self._roster(a, "sms", a_new)
        self._roster(c, "sms", d_num)
        self._roster(d, "sms", c_num)
        self._roster(e, "sms", e_new)
        self._roster(e, "sms", e_newer)
        wires, _ = self._beat(start + timedelta(hours=2))
        listing = self._listed()
        self._assert_replaced(notice, a, "sms", (a_new,), wires, listing,
                              why="moved off a shared number")
        self._assert_sent_once(notice, b, "sms", shared, wires, listing,
                               why="R6: the other holder of the number")
        self._assert_replaced(notice, c, "sms", (c_num, d_num), wires,
                              listing, why="swapped")
        self._assert_replaced(notice, d, "sms", (c_num, d_num), wires,
                              listing, why="swapped")
        self._assert_replaced(notice, e, "sms", (e_old, e_new, e_newer),
                              wires, listing, why="moved twice")

    def test_n_ANOTHER_campus_s_contacts_do_not_touch_this_row(self):
        """R6. Another campus holds the same member refs: for M1 (unmoved
        here) a different number; for M2 (moved here, OLD to NEW) M2's OLD
        number. Neither touches this campus's rows: M1 is sent to her OLD,
        M2 is withheld. The other campus's rows are written directly."""
        start = self._db_now()
        self._quiet_over(start)
        m1, m2 = self._ref("one"), self._ref("two")
        old1, old2, new2, other = (self._address("sms") for _ in range(4))
        notice, _, _ = self._hall("routine", {m1: {"sms": old1},
                                              m2: {"sms": old2}})
        self._approve(notice)
        self._beat(start)
        self._roster(m2, "sms", new2)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s,'moved-other',"
                        "'Cedar Fixture College',true) ON CONFLICT DO "
                        "NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
            try:
                for ref, number in ((m1, other), (m2, old2)):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                        "now(),now())", (T2, ref, number))
            finally:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
        wires, _ = self._beat(start + timedelta(hours=2))
        listing = self._listed()
        self.assertEqual(_sent(wires)[other], 0)
        self._assert_sent_once(notice, m1, "sms", old1, wires, listing,
                               why="R6: another campus's number")
        self._assert_replaced(notice, m2, "sms", (old2, new2), wires,
                              listing, why="another campus holds OLD")

    def test_p_a_HIGH_NEED_person_is_followed_up_at_the_send(self):
        """The founder's answer of 24 November (restore_reach.py, "at once,
        at the send"): on an elevated notice (it overrides quiet hours) at
        the resume, a high-need person whose text row to a replaced number is
        withheld `no_endpoint` while her email is live and sent is listed at
        once; a person who is not high-need, in the same shape, waits for
        her email and is not listed. R6 (another channel): a third resident
        whose number and email the roster left alone, both rows driven in
        the same pass, is sent on both, each compared with her live contact
        on ITS channel."""
        high, plain, steady = (self._ref("high"), self._ref("plain"),
                               self._ref("steady"))
        people = {r: {"sms": self._address("sms"), "email":
                      self._address("email")} for r in (high, plain, steady)}
        notice, _, _ = self._hall("elevated", people, high_need={high})
        self._stranded(notice, [(r, ch, e) for r, c in people.items()
                                for ch, e in c.items()])
        news = {r: self._address("sms") for r in (high, plain)}
        for r, new in news.items():
            self._roster(r, "sms", new)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5))
        unsigned, listed = self._listed()
        for r in people:
            self.assertEqual(_sent(wires)[people[r]["email"]], 1)
            self.assertEqual(self._row(notice, r, "email")[1], "dispatched")
        self._assert_sent_once(notice, steady, "sms", people[steady]["sms"],
                               wires, (unsigned, listed),
                               why="R6: her number, left alone")
        self._assert_replaced(notice, high, "sms",
                              (people[high]["sms"], news[high]), wires,
                              (unsigned, listed), why="high-need")
        self.assertEqual(self._row(notice, plain, "sms")[1:3],
                         ("endpoint_suppressed", "no_endpoint"))
        self.assertNotIn((notice, plain), listed,
                         "a person whose email is live was listed")

    def test_q_with_her_EMAIL_live_and_REACHED_she_is_never_listed(self):
        """#488 test_d's shape for a replaced number: a routine notice held
        for quiet hours; the roster replaces her number; the release withholds
        her text and hands her email to its seam; her provider reports it
        delivered; nobody is asked to reach her."""
        start = self._db_now()
        self._quiet_over(start)
        ref, old, new, mail = (self._ref("reached"), self._address("sms"),
                               self._address("sms"), self._address("email"))
        notice, _, _ = self._hall("routine", {ref: {"sms": old,
                                                    "email": mail}})
        self._approve(notice)
        self._beat(start)
        self._roster(ref, "sms", new)
        later = start + timedelta(hours=2)
        wires, _ = self._beat(later)
        self.assertEqual(_sent(wires)[old] + _sent(wires)[new], 0)
        self.assertEqual(_sent(wires)[mail], 1)
        self.assertEqual(self._row(notice, ref, "sms")[1:3],
                         ("endpoint_suppressed", "no_endpoint"))
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "recipient_ref = %s AND channel = 'email'",
                        (T1, notice, ref))
            receipt = cur.fetchone()[0]
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered", channel="email")
        self._beat(later + timedelta(minutes=1))
        self.assertEqual(self._row(notice, ref, "email")[1],
                         "gateway_accepted")
        unsigned, listed = self._listed()
        self.assertEqual(unsigned, 401)
        self.assertNotIn((notice, ref), listed)

    # ── racing, refusing, and the limits ─────────────────────────────
    def test_s_two_WORKERS_on_one_moved_row_withhold_it_ONCE(self):
        """R10. Two workers' beats drive the same moved row at once: a third
        connection holds the row's lock until BOTH are seen waiting for it in
        `pg_locks` (polled, never a sleep standing in for the order). Exactly
        one withholds and seals; the other's compare-and-swap refuses it, as
        main's does, and its release records the refusal; nothing reaches a
        wire."""
        start = self._db_now()
        self._quiet_over(start)
        ref, old, new = self._ref("race"), self._address("sms"), \
            self._address("sms")
        notice, _, _ = self._hall("routine", {ref: {"sms": old}})
        self._approve(notice)
        self._beat(start)
        self._roster(ref, "sms", new)
        did = self._row(notice, ref, "sms")[0]
        later = start + timedelta(hours=2)
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT 1 FROM spine.delivery_projections WHERE "
                       "delivery_id = %s FOR UPDATE", (did,))
        conns = []
        for _ in range(2):
            c = psycopg.connect(db_util.DSN, autocommit=True)
            self.addCleanup(c.close)
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            conns.append(c)
        wires = [_wires(), _wires()]
        outs = [None, None]

        def drive(i):
            outs[i] = worker.beat(conns[i], tenant_id=T1, now=later,
                                  send_clock=later,
                                  **{_SEAMS[ch]: wires[i][ch]
                                     for ch in CHANNELS})
        threads = [threading.Thread(target=drive, args=(i,))
                   for i in range(2)]
        for t in threads:
            t.start()
        pids = [c.info.backend_pid for c in conns]
        deadline = time.monotonic() + 120
        waiting = threading.Event()
        while True:
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(DISTINCT pid) FROM pg_locks WHERE "
                            "NOT granted AND pid = ANY(%s)", (pids,))
                if cur.fetchone()[0] == 2:
                    break
            self.assertLess(time.monotonic(), deadline,
                            "the two workers were never both seen waiting")
            waiting.wait(0.05)
        holder.rollback()
        for t in threads:
            t.join(120)
        for out in outs:
            self.assertNotIn("dispatch", out["errors"], out["errors"])
        for w in wires:
            self.assertEqual(_sent(w)[old] + _sent(w)[new], 0)
        mine = [entry for out in outs
                for entry in out["dispatch"]["released"]
                if entry["notice_id"] == notice]
        self.assertEqual(sorted(("withheld" in e and e["withheld"] == 1,
                                 "epoch_refused" in e) for e in mine),
                         [(False, True), (True, False)], mine)
        refused = next(e["epoch_refused"] for e in mine
                       if "epoch_refused" in e)
        self.assertIn(did, refused)
        self.assertIn("was not 'queued'", refused)
        self.assertEqual(
            self._seals("delivery.release_refused", "notice_id", notice),
            [{"notice_id": notice, "reason": refused}])
        final, _ = self._beat(later + timedelta(minutes=1))
        self._assert_replaced(notice, ref, "sms", (old, new), final,
                              self._listed(), why="raced")
        self.assertEqual(len(self._tasks({notice})), 1)

    def test_t_a_REFUSAL_before_the_drive_withholds_NOTHING(self):
        """R10. A campus freeze thrown before the release: the epoch refuses
        the notice at the head, so nothing is withheld; both rows (one
        moved, one not) stay `queued` carrying exactly the refusal main writes
        (`release refused: …`), one `delivery.release_refused` seal carries
        it, and no wire is handed anything. The thaw: the next release
        withholds the moved row and sends the other."""
        start = self._db_now()
        self._quiet_over(start)
        mv, un = self._ref("frozen"), self._ref("thawed")
        mv_old, mv_new, un_old = (self._address("sms") for _ in range(3))
        notice, _, _ = self._hall("routine", {mv: {"sms": mv_old},
                                              un: {"sms": un_old}})
        self._approve(notice)
        self._beat(start)
        self._roster(mv, "sms", mv_new)
        with self.conn.cursor() as cur:
            # 0083 refuses an anonymous flip: the fixture names itself.
            cur.execute("SELECT set_config('app.freeze_actor','test-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: a refusal before the drive',false)")
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = true "
                        "WHERE tenant_id = %s AND NOT frozen", (T1,))
            if cur.rowcount == 0:
                cur.execute("INSERT INTO spine.tenant_send_freeze "
                            "(tenant_id, frozen) VALUES (%s, true) "
                            "ON CONFLICT (tenant_id) DO NOTHING", (T1,))

        def thaw():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = "
                            "false WHERE tenant_id = %s AND frozen", (T1,))
        self.addCleanup(thaw)
        later = start + timedelta(hours=2)
        wires, out = self._beat(later)
        thaw()
        mine = [e for e in out["dispatch"]["released"]
                if e["notice_id"] == notice]
        self.assertEqual(len(mine), 1, out["dispatch"])
        reason = mine[0]["epoch_refused"]
        for ref, address in ((mv, mv_old), (un, un_old)):
            self.assertEqual(self._row(notice, ref, "sms")[1:3],
                             ("queued", f"release refused: {reason}"))
        for address in (mv_old, mv_new, un_old):
            self.assertEqual(_sent(wires)[address], 0, address)
        self.assertEqual(
            self._seals("delivery.release_refused", "notice_id", notice),
            [{"notice_id": notice, "reason": reason}])
        for ref in (mv, un):
            self.assertEqual(
                self._seals("delivery.endpoint_suppressed", "delivery_id",
                            self._row(notice, ref, "sms")[0]), [],
                "R10: a refused release withheld a row")
        wires, _ = self._beat(later + timedelta(minutes=1))
        listing = self._listed()
        self._assert_replaced(notice, mv, "sms", (mv_old, mv_new), wires,
                              listing, why="after the thaw")
        self._assert_sent_once(notice, un, "sms", un_old, wires, listing,
                               why="the unmoved row after the thaw")

    def test_u_LIMIT_a_move_DURING_the_fan_out_does_not_stop_a_later_row(
            self):
        """L1, witnessed as it stands. The drive reads consent once, before
        the loop. The fake wire commits the roster's move of B (OLD to NEW,
        on another connection) at the moment A's row is handed to it; B's row,
        later in the same pass, is driven on the read taken before the loop
        and goes to B's OLD. A per-row read would close this; it is the same
        window the STOP has always had (send.py, "WHY THE DRIVE ASKS
        AGAIN")."""
        start = self._db_now()
        a, b = self._ref("a"), self._ref("b")
        a_old, b_old, b_new = (self._address("sms") for _ in range(3))
        self.assertLess(a, b)
        notice, _, _ = self._hall("urgent", {a: {"sms": a_old},
                                             b: {"sms": b_old}})
        self._stranded(notice, [(a, "sms", a_old), (b, "sms", b_old)])
        other = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(other.close)
        other.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

        def move_b(endpoint):
            if endpoint == a_old:
                self._roster(b, "sms", b_new, conn=other)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5),
                              _wires(on_send=move_b))
        self.assertEqual(wires["sms"].sent, [a_old, b_old],
                         "L1 changed: say so, and cure the description")
        self.assertEqual(self._row(notice, b, "sms")[1], "dispatched")

    def test_v_LIMIT_her_EMAIL_keeps_its_STAGGER_behind_a_withheld_text(
            self):
        """L2, witnessed as it stands. A routine notice held for quiet hours
        to a resident with a phone and an email: her text is due at the
        window's end, her email one stagger later. The roster replaces her
        number; at the window's end the text is withheld, and her email still
        waits out its stagger (the mint re-bases it, #905; the drive does
        not); it is sent when due."""
        start = self._db_now()
        self._quiet_over(start)
        ref, old, new, mail = (self._ref("rebase"), self._address("sms"),
                               self._address("sms"), self._address("email"))
        notice, _, _ = self._hall("routine", {ref: {"sms": old,
                                                    "email": mail}})
        self._approve(notice)
        self._beat(start)
        text_due = self._row(notice, ref, "sms")[4]
        mail_due = self._row(notice, ref, "email")[4]
        self.assertLess(text_due, mail_due)
        self._roster(ref, "sms", new)
        wires, _ = self._beat(text_due + timedelta(seconds=30))
        self.assertEqual(self._row(notice, ref, "sms")[1:3],
                         ("endpoint_suppressed", "no_endpoint"))
        self.assertEqual(self._row(notice, ref, "email")[1:5:3],
                         ("queued", mail_due),
                         "L2 changed: say so, and cure the description")
        self.assertEqual(_sent(wires)[mail], 0)
        wires, _ = self._beat(mail_due + timedelta(seconds=30))
        self.assertEqual(_sent(wires)[mail], 1)

    def test_w_two_NOTICES_for_one_person_get_two_answers_in_one_pass(self):
        """R7 across notices, and no redirect. A routine notice is held to
        her OLD number; the roster moves her to NEW; a second notice is then
        minted, to NEW, and held too. One release drives both: the first is
        withheld, the second is sent to NEW, once; OLD receives nothing."""
        start = self._db_now()
        self._quiet_over(start)
        ref, old, new = self._ref("twice"), self._address("sms"), \
            self._address("sms")
        first, space, _ = self._hall("routine", {ref: {"sms": old}})
        self._approve(first)
        self._beat(start)
        self._roster(ref, "sms", new)
        second = self._another_notice(space, "routine", 1)
        self._approve(second)
        self._beat(start + timedelta(minutes=1))
        self.assertEqual(self._row(second, ref, "sms")[1:4:2],
                         ("queued", new))
        wires, _ = self._beat(start + timedelta(hours=2))
        listing = self._listed()
        self._assert_replaced(first, ref, "sms", (old,), wires, listing,
                              why="the first notice")
        self._assert_sent_once(second, ref, "sms", new, wires, listing,
                               why="R7: the second notice")

    def test_x_a_PART_or_a_REFORMATTED_form_is_ANOTHER_address(self):
        """R8 (DD-022: byte for byte; a limit). On an urgent notice at the
        resume: the roster re-mirrors her email in other letter case, her
        number in another format, and gives another a number that shares
        all but its area code with her old one. Each is another address:
        each row is withheld `no_endpoint`, and nothing is sent to either
        form."""
        start = self._db_now()
        case, fmt, tail = self._ref("case"), self._ref("fmt"), \
            self._ref("tail")
        mail, number = self._address("email"), self._address("sms")
        tail_old = self._address("sms")
        npas = sorted(GEOGRAPHIC_AREA_CODES - {tail_old[2:5]})
        moves = {case: ("email", mail, mail.upper()),
                 fmt: ("sms", number,
                       f"+1 ({number[2:5]}) {number[5:8]}-{number[8:]}"),
                 tail: ("sms", tail_old, f"+1{npas[0]}{tail_old[5:]}")}
        notice, _, _ = self._hall("urgent", {r: {ch: o} for r, (ch, o, _)
                                             in moves.items()})
        self._stranded(notice, [(r, ch, o) for r, (ch, o, _)
                                in moves.items()])
        for r, (ch, _, new) in moves.items():
            self._roster(r, ch, new)
        wires, _ = self._beat(self._db_now() + timedelta(minutes=5))
        listing = self._listed()
        for r, (ch, old, new) in moves.items():
            self._assert_replaced(notice, r, ch, (old, new), wires, listing,
                                  why=f"R8 {r}")


if __name__ == "__main__":
    unittest.main()
