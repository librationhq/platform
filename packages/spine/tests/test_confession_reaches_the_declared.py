"""A CONFESSION REACHES A PERSON NAMED ONLY BY HER OWN DECLARATION (issue
1107), read from the receiving side.

She relies on the hall's lift and told the campus so. She has no residence or
enrolment row here, so the ordinary notice reaches her through her own
declaration alone (§5.5 step 4) and marks her high-need. When a named human
names her among the people that notice harmed, the confession is owed to her
too. Before this change the act counted her as "cannot be resolved to a
membership" and refused the apology for everyone named with her.

One fictional campus (`test_living_loop.prepare_living_campus`). Every human
act is a route and every machine act a worker beat on a passed-in clock. The
fixture writes are the institution's mirror (graph, memberships, contacts,
declarations, one declaration and one membership on another fictional
campus), the declaration and membership changes no member route exists for
yet, the seating of the second card's terminal base (the attestation road is
not walked; `test_confession_told_first.py` seats it the same way), and the
carrier's delivery answer (`send.record_dlr`, the function the SMS carrier's
door will call; that door does not exist yet).

The rows are evidence shapes, not a vocabulary the product declares; each
names the filter of the mint's step ② or ③b it witnesses. Each row has its own
correction, naming its own people, and its own confession POST. Acts run once
in `setUpClass`; each row is asserted in its own test.
"""
import json
import pathlib
import sys
import threading
import time
import types
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.api import session as console_session  # noqa: E402
from packages.spine.criteria import people  # noqa: E402
from packages.spine.notify import confession  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    confession_reach, confession_told_first)
from packages.spine.notify.restore_reach import _OBLIGATION_ENDED  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1, NOW, HALL = loop.T1, loop.NOW, loop.HALL
OKAFOR, TAM, WREN = loop.OKAFOR, loop.TAM, loop.WREN
LIFT = "asset-c1107-hall-lift"    # inside the hall's reach, by a `contains`
FAR = "space-c1107-far-annex"     # outside it: no edge at all
NOOK = "space-c1107-hall-nook"    # joined to the hall only at the doubt margin
OTHER = "00000000-0000-4000-8000-000000001107"   # another fictional campus
ONCALL, EP_ONCALL = "r-okafor", "+12015550172"
HIGH = "restore_reach_high_need"
#: A fixed far-future expiry, never derived from the wall clock.
EXPIRY = datetime(2099, 1, 1, tzinfo=timezone.utc)

# ── the people (fictional) ────────────────────────────────────────────────
MEM = "c1107-mem"            # a membership only
DEC = "c1107-dec"            # a live declaration only, on the hall
BOTH = "c1107-both"          # a membership and a declaration
TWO = "c1107-two"            # declarations on two reached places
LATE = "c1107-late"          # declared on the lift AFTER the harmful notice
SUPER = "c1107-super"        # membership superseded since; live declaration
SUPERONLY = "c1107-superonly"  # membership superseded since; nothing else
REVOKED = "c1107-revoked"    # her only declaration revoked before the act
OFF = "c1107-off"            # declared only on FAR, off the reach
NOOKER = "c1107-nook"        # declared only on NOOK, the doubt margin
ELSEWHERE = "c1107-else"     # evidence only on the other campus
SKEW = "c1107-skew"          # her declaration's target is case-skewed
CASED = "c1107-cased"        # her declaration is held under `C1107-CASED`
GHOST = "c1107-ghost"        # no evidence at all
MIX = "c1107-mix"            # a declaration, named beside OKAFOR and TAM
STOPPED = "c1107-stop"       # declared, and said STOP
LOWNEED = "c1107-lowneed"    # declared, said STOP; the rule rules false
RACER = "c1107-race"         # two authorizations at once
WAITER = "c1107-waitrev"     # revokes while the act waits at the lease
AFTER = "c1107-after"        # revokes after the seal, before the send
MEM2 = "c1107-mem2"          # the membership holder confessed beside AFTER
REOPENED = "c1107-reopen"    # declared; confessed on a reopened card
UNNAMED = "c1107-unnamed"    # declared on the hall; never named
EP = {MEM: "+12015550180", DEC: "+12015550181", BOTH: "+12015550182",
      TWO: "+12015550183", LATE: "+12015550184", SUPER: "+12015550185",
      SUPERONLY: "+12015550186", REVOKED: "+12015550187", OFF: "+12015550188",
      NOOKER: "+12015550189", ELSEWHERE: "+12015550190", SKEW: "+12015550191",
      CASED: "+12015550192", MIX: "+12015550193", STOPPED: "+12015550194",
      LOWNEED: "+12015550195", RACER: "+12015550196", WAITER: "+12015550197",
      AFTER: "+12015550198", MEM2: "+12015550199", REOPENED: "+12015550171",
      UNNAMED: "+12015550170", OKAFOR: loop.EP[OKAFOR], TAM: loop.EP[TAM]}
MEMBERS = (MEM, BOTH, SUPER, SUPERONLY, MEM2)
DECLARED = (  # (member_ref as held, target, kind)
    (DEC, HALL, "space"), (BOTH, HALL, "space"), (TWO, HALL, "space"),
    (TWO, LIFT, "asset"), (SUPER, HALL, "space"), (REVOKED, HALL, "space"),
    (OFF, FAR, "space"), (NOOKER, NOOK, "space"), (SKEW, HALL.upper(), "space"),
    (CASED.upper(), HALL, "space"), (MIX, HALL, "space"),
    (STOPPED, HALL, "space"), (LOWNEED, HALL, "space"), (RACER, HALL, "space"),
    (WAITER, HALL, "space"), (AFTER, HALL, "space"),
    (REOPENED, HALL, "space"), (UNNAMED, HALL, "space"))

#: Each row: (its correction's harmed set, the card it is on).
ROWS = {
    "membership_only": ((MEM,), 1),
    "declaration_only": ((DEC,), 1),
    "both": ((BOTH,), 1),
    "two_places": ((TWO,), 1),
    "declared_after": ((LATE,), 1),
    "superseded_with_declaration": ((SUPER,), 1),
    "superseded_only": ((SUPERONLY,), 1),
    "revoked_before": ((REVOKED,), 1),
    "off_the_reach": ((OFF,), 1),
    "doubt_margin": ((NOOKER,), 1),
    "other_campus": ((ELSEWHERE,), 1),
    "case_skewed_target": ((SKEW,), 1),
    "case_skewed_member": ((CASED,), 1),
    "beside_a_ghost": ((DEC, GHOST), 1),
    "ghost_alone": ((GHOST,), 1),
    "mixed": ((MIX, OKAFOR, TAM), 1),
    "stop": ((STOPPED,), 1),
    "rule_rules_false": ((LOWNEED,), 1),
    "race": ((RACER,), 1),
    "revoked_at_the_lease": ((WAITER,), 1),
    "revoked_after_seal": ((AFTER, MEM2), 1),
    "reopened": ((REOPENED,), 2),
    # posted after the declaration-only person's confession, which it
    # corrects; the walk skips it in the first round
    "of_a_confession": ((DEC,), 1),
}
#: Rows the walk confesses out of the plain loop, each for its own reason.
APART = ("race", "revoked_at_the_lease", "rule_rules_false", "ghost_alone",
         "of_a_confession")


def unresolved(n):
    """The refusal's whole sentence for `n` unresolved people ([DECISION 3])."""
    return (f"{n} of the named harmed members cannot be resolved to a "
            "membership in this tenant or to their own live declaration on a "
            "place the corrected notice reached: a confession's Recipients "
            "are built from REAL evidence, so a person with neither cannot "
            "be sealed honestly. That is C2/D-034's reach-ref territory (the "
            "ruled-but-unbuilt retention) — refusing the whole confession "
            "rather than sealing a guess into an immutable row")


#: ③b's own three refusals, whole (`people.union_declared_dependencies`).
KEYLESS = ("the ratified `declared_depends_on` rule carries no "
           "`high_need_on_blocks` key, so every holder would be silently "
           "flagged NOT high-need — a person's urgency downgraded by a "
           "MISSING dict key. `ontology_types.meta` is `jsonb NOT NULL "
           "DEFAULT '{}'` with no key constraint, so a release may lawfully "
           "ratify the rule without it")
REACHED_NOTHING = ("the expansion reached nothing, so no declaration can be "
                   "unioned — an empty union returned cleanly is a silent "
                   "zero")


def _ruleless(ontology):
    return (f"ontology {ontology!r} ratifies no `declared_depends_on` rule, "
            "so §5.5 step 4's `high_need` flag has no law behind it and every "
            "holder would be silently flagged NOT high-need")


def _rules(edit):
    """`people.expansion_rules` with `edit` applied to the real rules."""
    real = people.expansion_rules

    def rules(cur, release):
        out = dict(real(cur, release))
        edit(out)
        return out
    return rules


def _drop_key(rules):
    rules["declared_depends_on"] = {
        k: v for k, v in rules["declared_depends_on"].items()
        if k != "high_need_on_blocks"}


def _drop_rule(rules):
    del rules["declared_depends_on"]


def _rule_false(rules):
    rules["declared_depends_on"] = {**rules["declared_depends_on"],
                                    "high_need_on_blocks": False}


#: The five stores a refused act must leave untouched.
WRITTEN = ("impact_snapshots", "event_staging", "notices", "approvals",
           "outbox")


class ConfessionReachesTheDeclared(unittest.TestCase):
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _understanding = loop.LivingLoop._understanding

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        try:
            cls._walk(cls())
        except BaseException:
            cls.conn.close()
            db_util.stop_db()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── seams and reads ────────────────────────────────────────────────
    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _beat(self, wire):
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          email_adapter=loop.FakeMail(),
                          understanding=self._understanding(),
                          window_at=lambda now: "business_hours", now=NOW,
                          send_clock=self._db_now())
        assert out["errors"] == {}, out
        return out

    def _sql(self, query, args=()):
        with self.conn.cursor() as cur:
            cur.execute(query, args)
            return cur.fetchall() if cur.description else None

    def _counts(self):
        return {t: self._sql(f"SELECT count(*) FROM spine.{t} "
                             "WHERE tenant_id = %s", (T1,))[0][0]
                for t in WRITTEN}

    def _client(self):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        client = TestClient(app)
        r = client.post("/api/console/session/login",
                        json={"handle": loop.OTHER_SEAT, "password": loop.PW})
        assert r.status_code == 200, r.text
        return client

    def _confess(self, row, client=None):
        """The confession POST for a row's correction: (status, body, the
        five stores' counts before, after)."""
        before = self._counts()
        r = (client or self.client).post(
            f"/api/console/cards/{self.card[ROWS[row][1]]}/confessions",
            json={"correction_event_id": self.event[row],
                  "expiry": EXPIRY.isoformat()})
        return r.status_code, r.json(), before, self._counts()

    def _waiting_at_the_lease(self):
        """A lock seen WAITING in `pg_locks` (bounded; never a sleep as the
        synchronization: the loop reads the lock table until it shows)."""
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if self._sql("SELECT count(*) FROM pg_locks WHERE "
                         "locktype = 'advisory' AND NOT granted")[0][0]:
                return True
            time.sleep(0.02)
        return False

    def _leased(self, row, during, clients):
        """Hold the row's lease from a connection of its own, start one
        confession POST per client in its own thread (the second only once
        the first is seen waiting at the lease, so it queues behind it), run
        `during`, release, and return the answers in start order."""
        key = f"confession:{T1}:{self.event[row]}"
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        answers = [None] * len(clients)
        threads = []
        try:
            holder.execute("SELECT pg_advisory_lock(hashtextextended(%s,0))",
                           (key,))
            for i, client in enumerate(clients):
                def post(i=i, client=client):
                    r = client.post(
                        f"/api/console/cards/{self.card[1]}/confessions",
                        json={"correction_event_id": self.event[row],
                              "expiry": EXPIRY.isoformat()})
                    answers[i] = (r.status_code, r.json())
                t = threading.Thread(target=post)
                t.start()
                threads.append(t)
                if i == 0:
                    assert self._waiting_at_the_lease(), "nobody waited"
            during(holder)
            holder.execute(
                "SELECT pg_advisory_unlock(hashtextextended(%s,0))", (key,))
            for t in threads:
                t.join(120)
        finally:
            holder.close()
        return answers

    def _event_of(self, harmed, card):
        [(event,)] = self._sql(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued' "
            "AND payload->'harmed_recipients' = %s::jsonb",
            (T1, card, json.dumps(list(harmed))))
        return event

    def _correct(self, card, approved, notice, harmed):
        r = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice sent people toward the closed lift",
                  "corrects_event_id": approved, "corrects_notice_id": notice,
                  "harmed_recipients": list(harmed)})
        assert r.status_code == 200, r.text

    def _approved_event(self, card):
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "notice.approved"][0]

    def _approve(self, notice):
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the hall must be told"})
        assert r.status_code == 200, r.text

    # ── the walk ───────────────────────────────────────────────────────
    def _walk(self):
        cls = type(self)
        # ── the mirror: LIFT inside the hall's reach, FAR outside, NOOK at
        # the doubt margin only
        for node, kind, label in ((LIFT, "asset", "Loop Hall lift"),
                                  (FAR, "space", "Far Annex"),
                                  (NOOK, "space", "Loop Hall nook")):
            self._sql(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, loop.RELEASE, self.ontology, node, kind, label))
        self._sql(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
            "provenance, attrs) SELECT %s,%s,%s,e,%s,d,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}','{}' FROM (VALUES "
            "('contains',%s),('adjacent_to',%s)) v(e, d)",
            (T1, loop.RELEASE, self.ontology, HALL, LIFT, NOOK))
        for ref in MEMBERS:
            self._sql(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T1, ref, HALL, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        for ref, endpoint in EP.items():
            if ref in (OKAFOR, TAM):
                continue
            self._sql(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))
        for ref, target, kind in DECLARED:
            self._sql(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,%s,'depends on the lift',%s)",
                (T1, ref, target, kind, NOW - timedelta(days=5)))
        # Another campus, where ELSEWHERE holds a membership and a
        # declaration on a node of the hall's name: a read that forgot the
        # campus would resolve her.
        self._sql("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                  "synthetic) VALUES (%s,'c1107-other','Other College',true)",
                  (OTHER,))
        self._sql("INSERT INTO spine.declared_dependencies (tenant_id, "
                  "member_ref, target_ref, target_kind, relation, placed_at) "
                  "VALUES (%s,%s,%s,'space','depends on it',%s)",
                  (OTHER, ELSEWHERE, HALL, NOW - timedelta(days=5)))
        self._sql(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref,"
            " relation, valid_from, source, as_of, mirrored_at) VALUES "
            "(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (OTHER, ELSEWHERE, HALL, NOW - timedelta(days=30),
             NOW - timedelta(hours=1), NOW))
        # Quiet hours placed away from every send instant of the walk.
        local = self._db_now().astimezone(ZoneInfo(loop.CAMPUS_TZ))
        self._sql("UPDATE spine.send_policy SET value = %s "
                  "WHERE policy_key = 'quiet_hours'",
                  (json.dumps({
                      "start": (local + timedelta(hours=3)).strftime("%H:%M"),
                      "end": (local + timedelta(hours=4)).strftime("%H:%M")}),))

        # ① the roster; the harmful notice N1, reported, signed and sent
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text
        card1 = self._report("Loop Hall lost power and the lift is out.")
        self._beat(loop.FakeWire())
        cls.n1, _ = self._notice_of(card1)
        self._approve(cls.n1)
        self._beat(loop.FakeWire())
        # ② the second card, for the reopen row: its notice N2 is signed,
        # sent and ended by a named human; the card rests at a terminal
        # (seated), and a named human reopens it through the route
        card2 = self._report("Loop Hall is dark again and the lift is out.")
        self._beat(loop.FakeWire())
        cls.n2, _ = self._notice_of(card2)
        self._approve(cls.n2)
        self._beat(loop.FakeWire())
        r = self.client.post(f"/api/console/notices/{cls.n2}/resolve",
                             json={"reason": "the outage is over"})
        assert r.status_code == 200, r.text
        # the waiting card's clocks, answered by a named human (0115: a
        # stale card cannot rest at a terminal)
        for (task,) in self._sql(
                "SELECT task_id::text FROM spine.escalation_tasks WHERE "
                "tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
                (T1, card2)):
            r = self.client.post(f"/api/console/stale/{task}/resolve",
                                 json={"reason": "answered at the desk"})
            assert r.status_code == 200, r.text
        self._sql("UPDATE spine.cards SET base = 'resolved', resolve = "
                  "'verified_resolved' WHERE tenant_id = %s AND card_id = %s",
                  (T1, card2))
        r = self.client.post(f"/api/console/cards/{card2}/reopen", json={
            "reason": "the guidance sent residents toward the closed lift"})
        assert r.status_code == 200, r.text
        cls.reopen = r.json()
        cls.card = {1: card1, 2: card2}
        # ③ what changed after the harmful notice; `now()` because 0055
        # refuses a revocation later than the database's clock
        self._sql(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
            "target_ref, target_kind, relation, placed_at) VALUES "
            "(%s,%s,%s,'asset','depends on the lift',now())", (T1, LATE, LIFT))
        self._sql("UPDATE spine.memberships SET superseded_at = now() WHERE "
                  "tenant_id = %s AND member_ref = ANY(%s)",
                  (T1, [SUPER, SUPERONLY]))
        self._sql("UPDATE spine.declared_dependencies SET revoked_at = now() "
                  "WHERE tenant_id = %s AND member_ref = %s", (T1, REVOKED))
        for ref in (STOPPED, LOWNEED):
            r = self.client.post("/webhooks/sms/inbound",
                                 json={"from_number": EP[ref], "body": "STOP"})
            assert r.json()["disposition"] == "consent", r.text
        # ④ each row's correction, through its route; one beat seals them
        self._sign_in()
        approved = {1: self._approved_event(card1),
                    2: self._approved_event(card2)}
        for row, (harmed, card) in ROWS.items():
            if row != "of_a_confession":
                self._correct(cls.card[card], approved[card],
                              {1: cls.n1, 2: cls.n2}[card], harmed)
        self._beat(loop.FakeWire())
        cls.event = {row: self._event_of(harmed, cls.card[card])
                     for row, (harmed, card) in ROWS.items()
                     if row != "of_a_confession"}

        # ⑤ the confessions, from the second seat
        self._sign_in(loop.OTHER_SEAT)
        cls.answer = {}
        for row in ROWS:
            if row in APART:
                continue
            cls.answer[row] = self._confess(row)
            if row == "revoked_after_seal":
                # AFTER revokes between the seal and the send
                self._sql("UPDATE spine.declared_dependencies SET revoked_at "
                          "= now() WHERE tenant_id = %s AND member_ref = %s",
                          (T1, AFTER))
        with mock.patch.object(people, "expansion_rules",
                               _rules(_rule_false)):
            cls.answer["rule_rules_false"] = self._confess("rule_rules_false")
        # ③b's own refusals, then the count, on the correction naming only
        # the ghost: which refusal comes first
        cls.ghost = {}
        with mock.patch.object(people, "expansion_rules", _rules(_drop_key)):
            cls.ghost["keyless"] = self._confess("ghost_alone")
        with mock.patch.object(people, "expansion_rules", _rules(_drop_rule)):
            cls.ghost["ruleless"] = self._confess("ghost_alone")
        empty = types.SimpleNamespace(reached=(), ontology_release=cls.ontology)
        with mock.patch.object(confession, "expand", lambda *a, **k: empty):
            cls.ghost["reached_nothing"] = self._confess("ghost_alone")
        cls.ghost["plain"] = self._confess("ghost_alone")
        # the doors' own refusals, as on main
        cls.doors = {}
        before = self._counts()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        r = TestClient(app).post(
            f"/api/console/cards/{card1}/confessions",
            json={"correction_event_id": cls.event["declaration_only"],
                  "expiry": EXPIRY.isoformat()})
        cls.doors["no_session"] = (r.status_code, r.json())
        for extra in ("approver_ref", "reason"):
            r = self.client.post(
                f"/api/console/cards/{card1}/confessions",
                json={"correction_event_id": cls.event["declaration_only"],
                      "expiry": EXPIRY.isoformat(), extra: "dean-rivera"})
            cls.doors[extra] = (r.status_code, r.json())
        cls.doors_wrote = (before, self._counts())
        # two authorizations of one correction at once, the first held at
        # the lease
        cls.race = self._leased("race", lambda holder: None,
                                [self._client(), self._client()])
        cls.answer["race"] = (*cls.race[0], None, None)
        # her declaration revoked while the act waits at the lease
        cls.wait_before = self._counts()
        cls.waited = self._leased(
            "revoked_at_the_lease",
            lambda holder: holder.execute(
                "UPDATE spine.declared_dependencies SET revoked_at = now() "
                "WHERE tenant_id = %s AND member_ref = %s", (T1, WAITER)),
            [self._client()])
        cls.wait_after = self._counts()
        # a correction of the declaration-only person's confession, naming
        # her: since #2646 the confession carries forward the originating seeds
        # (and legacy seeds=NULL rows walk the ancestor lineage), so confessing
        # against a confession resolves her declaration instead of deadlocking.
        cls.confession = {
            row: n for row in cls.event for (n,) in self._sql(
                "SELECT notice_id::text FROM spine.notices WHERE tenant_id = "
                "%s AND correction_event_id = %s", (T1, cls.event[row]))}
        # (absent where her own confession was refused: the row then has no
        # answer and its test fails by name)
        reconfessed = cls.confession.get("declaration_only")
        self._sign_in()
        if reconfessed:
            self._correct(card1, approved[1], reconfessed, [DEC])
        # ⑥ the wire: the confessions fly, the corrections fold; a second
        # beat must change nothing that was sent
        cls.wire = loop.FakeWire()
        self._beat(cls.wire)
        self._beat(cls.wire)
        self._sign_in(loop.OTHER_SEAT)
        if reconfessed:
            [(cls.event["of_a_confession"],)] = self._sql(
                "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
                "AND literal = 'correction.issued' AND "
                "payload->>'corrects_notice_id' = %s", (T1, reconfessed))
            cls.answer["of_a_confession"] = self._confess("of_a_confession")
        # ⑦ the reads: as sent, then after the carrier's answer
        cls.read = {"sent": self._reads()}
        for (receipt,) in self._sql(
                "SELECT receipt_ref FROM spine.delivery_projections d JOIN "
                "spine.notices n ON n.tenant_id = d.tenant_id AND n.notice_id "
                "= d.notice_id WHERE d.tenant_id = %s AND n.harm_correction "
                "AND d.channel = 'sms' AND d.state = 'dispatched'", (T1,)):
            record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                       status="delivered", channel="sms")
        cls.read["accepted"] = self._reads()

    def _reads(self):
        out = {}
        for row, notice in self.confession.items():
            out[row] = (
                confession_reach(self.conn, tenant_id=T1, notice_id=notice),
                confession_told_first(self.conn, tenant_id=T1,
                                      notice_id=notice))
        return out

    # ── the receiving side ─────────────────────────────────────────────
    def _deps(self, member):
        return [d for (d,) in self._sql(
            "SELECT dep_id::text FROM spine.declared_dependencies WHERE "
            "tenant_id = %s AND member_ref = %s ORDER BY target_ref",
            (T1, member))]

    def _membership(self, member):
        [(m,)] = self._sql(
            "SELECT membership_id::text FROM spine.memberships WHERE "
            "tenant_id = %s AND member_ref = %s", (T1, member))
        return m

    def _traces(self, notice):
        """The confession's sealed traces, whole, keyed through the shield
        (reason_refs → memberships ∪ declared_dependencies → member_ref)."""
        by = {}
        for (t,) in self._sql(
                "SELECT t FROM spine.notices n JOIN spine.approvals a "
                "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id"
                " JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
                "AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t"
                " WHERE n.tenant_id = %s AND n.notice_id = %s", (T1, notice)):
            [(member,)] = self._sql(
                "SELECT DISTINCT member_ref FROM (SELECT membership_id AS ref,"
                " member_ref FROM spine.memberships WHERE tenant_id = %(t)s "
                "UNION ALL SELECT dep_id, member_ref FROM "
                "spine.declared_dependencies WHERE tenant_id = %(t)s) m "
                "WHERE m.ref = ANY(%(r)s::uuid[])",
                {"t": T1, "r": t["reason_refs"]})
            by.setdefault(member, []).append(t)
        return by

    def _declared_trace(self, member, edge_types, high_need=True):
        deps = self._deps(member)
        return [{"reason_refs": deps, "reason_count": len(deps),
                 "high_need": high_need, "under_doubt": False, "stale": False,
                 "declared": True, "corroborated_by_one_reason": True,
                 "edge_types": edge_types}]

    def _membership_trace(self, trace):
        """A membership-only trace without `stale` and the conjunction that
        reads it: the mint measures a membership's age on the wall clock."""
        return {k: v for k, v in trace.items()
                if k not in ("stale", "corroborated_by_one_reason")}

    def _assert_confessed(self, row, traces, channels=None, after=None):
        """200, whole; each named person texted once by the confession wire;
        the reach tally and the told-first record, whole, as sent and after
        the carrier's answer; her sealed traces, whole."""
        harmed = ROWS[row][0]
        status, body, _, _ = self.answer[row]
        self.assertEqual(status, 200, body)
        notice = self.confession[row]
        self.assertEqual((status, body), (200, {
            "notice_id": notice, "state": "approved",
            "approved_by": loop.SEAT, "authorized_by": loop.OTHER_SEAT}))
        channels = channels or {}
        after = after or {}
        for m in harmed:
            self.assertEqual(self.wire.sent.count(EP[m]),
                             0 if m in after else 1, m)
        for stage, outcome, sms in (("sent", "pending", "dispatched"),
                                    ("accepted", "reached",
                                     "gateway_accepted")):
            reach, told = self.read[stage][row]
            # a person with no email contact has her email leg recorded
            # withheld at the send (no endpoint), as on main
            want = {m: ({k: after[m][k] for k in ("outcome", "channels")}
                        if m in after else {"outcome": outcome, "channels": {
                            "sms": sms, "email": "endpoint_suppressed",
                            **channels.get(m, {})}}) for m in harmed}
            self.assertEqual(reach, {
                "notice_id": notice, "correction_event_id": self.event[row],
                "harmed": want, "unsigned_deliveries": {}}, stage)
            held = {}
            for m in harmed:
                if m in after:
                    held[after[m]["held"]] = held.get(after[m]["held"], 0) + 1
                elif stage == "sent":
                    # her email leg, withheld for no endpoint, opens her
                    # last inch at once (R6); with a live email, she waits
                    why = "unreached" if m in channels else "last_inch_open"
                    held[why] = held.get(why, 0) + 1
            self.assertEqual(told, {"told_first": not held,
                                    "holding": dict(sorted(held.items()))},
                             stage)
        got = self._traces(notice)
        self.assertEqual(sorted(got), sorted(harmed), "who was sealed")
        for m, want in traces.items():
            self.assertEqual(got[m], want, m)

    def _assert_refused(self, answer, n=1, detail=None):
        status, body, before, after = answer
        self.assertEqual((status, body),
                         (409, {"detail": detail or unresolved(n)}))
        self.assertEqual(after, before, "the refusal wrote something")

    # ── the rows: who resolves ─────────────────────────────────────────
    def test_membership_only_is_confessed_as_on_main(self):  # ② as on main
        self._assert_confessed("membership_only", {})
        [t] = self._traces(self.confession["membership_only"])[MEM]
        self.assertEqual(self._membership_trace(t), {
            "reason_refs": [self._membership(MEM)], "reason_count": 1,
            "high_need": False, "under_doubt": False, "declared": False,
            "edge_types": []})

    def test_declaration_only_live_on_the_reach_is_confessed(self):  # ③b
        self._assert_confessed("declaration_only",
                               {DEC: self._declared_trace(DEC, [])})

    def test_both_kinds_of_evidence_seal_both_reasons(self):
        self._assert_confessed("both", {BOTH: [{
            "reason_refs": [self._membership(BOTH)] + self._deps(BOTH),
            "reason_count": 2, "high_need": True, "under_doubt": False,
            "stale": False, "declared": True,
            "corroborated_by_one_reason": True, "edge_types": []}]})

    def test_two_reached_places_are_one_person_one_text(self):  # (b) reuse
        deps = self._deps(TWO)
        self.assertEqual(len(set(deps)), 2)
        self._assert_confessed("two_places",
                               {TWO: self._declared_trace(TWO, ["contains"])})

    def test_a_declaration_placed_after_the_harm_on_a_reached_place_resolves(
            self):
        self._assert_confessed("declared_after",
                               {LATE: self._declared_trace(LATE, ["contains"])})

    def test_a_superseded_membership_with_a_live_declaration_resolves(self):
        # ② `superseded_at IS NULL`: her superseded row is not sealed
        self._assert_confessed("superseded_with_declaration",
                               {SUPER: self._declared_trace(SUPER, [])})

    # ── the rows: who does not ─────────────────────────────────────────
    def test_a_superseded_membership_alone_refuses(self):  # ② superseded
        self._assert_refused(self.answer["superseded_only"])

    def test_a_declaration_revoked_before_the_act_refuses(self):  # ③b revoked
        self._assert_refused(self.answer["revoked_before"])

    def test_a_declaration_off_the_reach_refuses(self):  # ③b reached set
        self._assert_refused(self.answer["off_the_reach"])

    def test_a_declaration_only_at_the_doubt_margin_refuses(self):  # doubt
        self._assert_refused(self.answer["doubt_margin"])

    def test_the_same_ref_on_another_campus_refuses(self):  # tenant, ② ③b
        self._assert_refused(self.answer["other_campus"])

    def test_a_case_skewed_target_refuses(self):  # ③b target_ref
        self._assert_refused(self.answer["case_skewed_target"])

    def test_a_member_ref_differing_only_by_case_refuses(self):  # named filter
        self._assert_refused(self.answer["case_skewed_member"])

    def test_beside_a_ghost_the_refusal_counts_ONE(self):  # unresolved set
        self._assert_refused(self.answer["beside_a_ghost"], n=1)

    def test_a_correction_of_a_confession_resolves_her_declaration(self):  # #2646
        self.assertIn("of_a_confession", self.answer,
                      "her own confession was refused: nothing to correct")
        status, body, _, _ = self.answer["of_a_confession"]
        self.assertEqual(status, 200, body)
        self.assertEqual(body["state"], "approved")
        self.assertEqual(body["approved_by"], loop.SEAT)
        self.assertEqual(body["authorized_by"], loop.OTHER_SEAT)
        self.assertEqual(
            self._traces(body["notice_id"]),
            {DEC: self._declared_trace(DEC, [])},
        )
        self.assertEqual(self.wire.sent.count(EP[DEC]), 1)

    def test_the_refusals_come_in_this_order(self):
        """③b's own refusals now come before the count: on the correction
        naming only the ghost, each under its own condition, nothing
        written; with none of them, the count."""
        self._assert_refused(self.ghost["keyless"], detail=KEYLESS)
        self._assert_refused(self.ghost["ruleless"],
                             detail=_ruleless(self.ontology))
        self._assert_refused(self.ghost["reached_nothing"],
                             detail=REACHED_NOTHING)
        self._assert_refused(self.ghost["plain"])

    def test_the_doors_refuse_as_on_main_and_write_nothing(self):
        self.assertEqual(self.doors["no_session"],
                         (401, {"detail": console_session._UNWITNESSED.detail}))
        for extra in ("approver_ref", "reason"):
            status, body = self.doors[extra]
            self.assertEqual(status, 422, body)
            self.assertEqual([(e["type"], e["loc"]) for e in body["detail"]],
                             [("extra_forbidden", ["body"])])
        before, after = self.doors_wrote
        self.assertEqual(after, before)

    # ── the two more rows ──────────────────────────────────────────────
    def test_mixed_three_are_confessed_and_each_texted_once(self):
        self._assert_confessed(
            "mixed", {MIX: self._declared_trace(MIX, [])},
            channels={OKAFOR: {"email": "dispatched"},
                      TAM: {"email": "dispatched"}})
        traces = self._traces(self.confession["mixed"])
        for m in (OKAFOR, TAM):
            self.assertEqual(self._membership_trace(traces[m][0]), {
                "reason_refs": [self._membership(m)], "reason_count": 1,
                "high_need": False, "under_doubt": False, "declared": False,
                "edge_types": []}, m)

    def _task_and_page(self, row, member):
        tasks = self._sql(
            "SELECT task_id::text, reason, high_need FROM "
            "spine.restore_reach_tasks WHERE tenant_id = %s AND notice_id = %s"
            " AND member_ref = %s", (T1, self.confession[row], member))
        pages = self._sql(
            "SELECT p.subject_id::text FROM spine.pages p WHERE p.tenant_id = "
            "%s AND p.subject_kind = %s AND p.subject_id::text = ANY(%s)",
            (T1, HIGH, [t[0] for t in tasks]))
        return [t[1:] for t in tasks], [p in {t[0] for t in tasks}
                                        for (p,) in pages]

    def test_STOP_withholds_and_her_task_pages_the_on_call_seat(self):
        suppressed = {"outcome": "suppressed",
                      "channels": {"sms": "endpoint_suppressed",
                                   "email": "endpoint_suppressed"},
                      "held": "last_inch_open"}
        self._assert_confessed("stop", {STOPPED: self._declared_trace(
            STOPPED, [])}, after={STOPPED: suppressed})
        self.assertEqual(self._task_and_page("stop", STOPPED),
                         ([("endpoint_suppressed", True)], [True]))

    def test_a_rule_ruling_high_need_false_seals_false_and_pages_nobody(self):
        suppressed = {"outcome": "suppressed",
                      "channels": {"sms": "endpoint_suppressed",
                                   "email": "endpoint_suppressed"},
                      "held": "last_inch_open"}
        self._assert_confessed(
            "rule_rules_false",
            {LOWNEED: self._declared_trace(LOWNEED, [], high_need=False)},
            after={LOWNEED: suppressed})
        self.assertEqual(self._task_and_page("rule_rules_false", LOWNEED),
                         ([("endpoint_suppressed", False)], []))

    # ── the ways it can fail ───────────────────────────────────────────
    def test_two_authorizations_at_once_confess_once(self):
        [first, second] = self.race
        self.assertEqual(first[0], 200, first[1])
        notice = self.confession["race"]
        self.assertEqual(first, (200, {
            "notice_id": notice, "state": "approved",
            "approved_by": loop.SEAT, "authorized_by": loop.OTHER_SEAT}))
        ev = self.event["race"]
        self.assertEqual(second, (409, {"detail": (
            f"correction {ev!r} — the naming that says we harmed people over "
            f"notice {self.n1!r} — has ALREADY been confessed by notice(s) "
            f"{[f'{notice} (approved)']}: one sealed correction is confessed "
            "ONCE. A second arming would send the people we harmed the same "
            "apology twice — past their own STOP, because a confession "
            "carries the emergency carve-out — and would leave 'did we tell "
            "that person?' with two tallies and no record. If the harmed set "
            "or the words were wrong, that is a NEW correction a named human "
            "seals, not a second flight of this one. EVERY notice on this "
            "card carrying this correction: "
            f"{[f'{notice} (state=approved, armed=True)']} — the unarmed "
            "`approved` ones are stranded attempts that never flew and are "
            "NOT what refuses this act; they are listed because a refusal "
            "that hid them would be a partial account of the one record that "
            "has to be whole")}))
        self.assertEqual(self._sql(
            "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND "
            "correction_event_id = %s", (T1, ev)), [(1,)])
        self._assert_confessed("race", {RACER: self._declared_trace(RACER,
                                                                    [])})

    def test_a_revocation_while_the_act_waits_at_the_lease_refuses_whole(self):
        self.assertEqual(self.waited, [(409, {"detail": unresolved(1)})])
        self.assertEqual(self.wait_after, self.wait_before)
        self.assertNotIn("revoked_at_the_lease", self.confession)
        self.assertEqual(self.wire.sent.count(EP[WAITER]), 0)

    def test_a_revocation_after_the_seal_withholds_her_and_sends_the_others(
            self):
        withheld = {"outcome": "suppressed",
                    "channels": {"sms": "endpoint_suppressed",
                                   "email": "endpoint_suppressed"},
                    "held": "no_last_inch"}
        self._assert_confessed(
            "revoked_after_seal", {AFTER: self._declared_trace(AFTER, [])},
            after={AFTER: withheld})
        [(detail,)] = self._sql(
            "SELECT detail FROM spine.delivery_projections WHERE tenant_id = "
            "%s AND notice_id = %s AND recipient_ref = %s AND channel = 'sms'",
            (T1, self.confession["revoked_after_seal"], AFTER))
        self.assertEqual(detail, "declaration_revoked")
        self.assertIn(detail, _OBLIGATION_ENDED)
        self.assertEqual(self._task_and_page("revoked_after_seal", AFTER),
                         ([], []))

    def test_an_unnamed_declaration_holder_appears_nowhere(self):
        refs = {r for row, n in self.confession.items()
                for ts in self._traces(n).values() for t in ts
                for r in t["reason_refs"]}
        for m, endpoint in ((UNNAMED, EP[UNNAMED]), (WREN, loop.EP[WREN])):
            self.assertTrue(self._deps(m), m)
            self.assertEqual(set(self._deps(m)) & refs, set(), m)
            self.assertEqual(self.wire.sent.count(endpoint), 0, m)
            for row in self.confession:
                self.assertNotIn(m, self.read["sent"][row][0]["harmed"])

    def test_a_reopened_card_confesses_her(self):
        self.assertEqual((self.reopen["base"], self.reopen["prior_terminal"]),
                         ("reopened_for_correction", "resolved"))
        self._assert_confessed("reopened",
                               {REOPENED: self._declared_trace(REOPENED, [])})

    def test_each_refused_row_texted_nobody(self):
        for m in (SUPERONLY, REVOKED, OFF, NOOKER, ELSEWHERE, SKEW, CASED,
                  WAITER):
            self.assertEqual(self.wire.sent.count(EP[m]), 0, m)


if __name__ == "__main__":
    unittest.main()
