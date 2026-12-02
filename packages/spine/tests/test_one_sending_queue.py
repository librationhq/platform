"""#945: ONE SENDING QUEUE, AND NOBODY WAITS WITHOUT LIMIT BEHIND NEW APPROVALS.

The founder's answers of 2 December 2026 (issue 1277): R1 A, "Urgent first, capped wait", with the cap kept by
promotion ("once a routine person has waited the set number of minutes, urgent notices no longer go ahead of her");
R2 A, "Queue now, keep recall" ("Every approval is queued at the next round, with no cap"; the recall is a following
change); R3 A, "First, with high-need" ("They go in the first group with the people who declared a dependence, in
the order they became due").

Every act is a public entry: `worker.beat` as the application's own role (`spine_app`), with the product's seams for
its clocks (`send_clock`, and the budget's clock, `send_budget`), and the console's routes through the in-process
`TestClient` (approve, correct, confess, freeze, the carrier's inbound STOP). The wires are in-process seams whose calls
advance the budget's VIRTUAL clock (`test_wired_worker_attack_r1`'s), so the order and the budget are the product's,
never this machine's speed. Each text is told by its `client_ref`, the delivery row the wire was handed.

THE WAYS IT CAN FAIL, NAMED BEFORE THE CODE (each is a test below; a property main already keeps is named a guard):
  the order   F1 a high-need or correction row behind any other row, in a newer notice or inside one notice ordered
                 by name (test_02); a class placed in the wrong group, in either age (test_01, the table);
              F2 an older row behind a newer one in its group; two approvals minted on one beat ordered by uuid; the
                 approval's clock taken for a due time (test_03);
              F3 promotion counted from birth (a morning release promoted at once), or never; a promoted row ahead of
                 older urgent rows; a held row driven before its hold ends (test_04);
              F4 an email row ordered by another key (test_05);
  the mint    F5 an approval left unminted while older rows use the budget; R2 A's own person, high-need with no
                 phone, on an approval met after the budget is spent, waits for a beat with sending time (test_06);
              F6 a stop between mints not heard (guard, test_07);
              F7 a budget rebuilt after the mint, so a row moves after the organ's 30 s (test_08);
              F8 a minted or resumed notice left `dispatching`, or a direct caller's order changed (test_09);
  refusals    F9 one notice's refusal stopping another's rows; a notice with no due row asked or recorded (test_10);
              F10 a freeze mid-drive taken for a lost race, or recorded more than once per notice (test_11);
              F11 a lost race to another worker recorded, sealed or counted as a refusal, or texting someone twice
                  (test_12);
              F12 a dead wire tried twice for one notice in a beat, or a row behind it not meeting the bound (test_13);
              F13 an ordinary row past the bound under load failed or tasked (guard, test_14);
  its notice  F14 another notice's words, class, consent answer, withdrawn set, page link or card reused (test_15);
  need        F15 an unclassifiable notice not ordered first, writing for someone, or naming a person (test_16);
              F16 a database error taken for an unclassifiable notice (test_17).
The campus filter is not witnessed here: the application's role reads one campus by row-level security, so a
dropped `tenant_id` leg is invisible to any beat this module can run (the pull request says so).

Fictional data only: numbers built at run time in the dialable `+1 NPA 555 01xx` form, `example.edu` addresses.
"""
import itertools
import json
import os
import pathlib
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send, twilio_shape  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify.compose import URGENCY_CLASSES, URGENCY_FLOOR  # noqa: E402
from packages.spine.notify.confession import authorize_confession_send  # noqa: E402
from packages.spine.notify.dispatch import EpochStale, verify_hold_epoch  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.notify.send import (NOT_ATTEMPTED_BOUND,  # noqa: E402
                                        NOT_ATTEMPTED_PAST_BOUND, ROUTINE_WAIT_CAP)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
NOT_REACHED = "not attempted: the provider could not be reached"
#: `_move`'s refusal when a freeze (or the notice's end) stops a hand-over mid-drive, as the release records it.
FREEZE_REFUSAL = ("release refused: the send FREEZE engaged mid-loop: this and every remaining recipient stays "
                  "honestly queued for `resume_send` after the thaw — or the notice ended or reached its own expiry "
                  "(#483), and no wire handoff occurred; its end withdraws the queued rows")
US = timedelta(microseconds=1)

#: THE DECIDED TABLE: each value of the notices' class, as `(urgency, safety_adjacent, harm_correction)`, and the
#: group the one order puts its rows in (1 first). The urgencies are read from 0075's CHECK, plus NULL; a correction
#: is composed `safety_adjacent` at an urgency in `URGENCY_FLOOR` (`confession.py`), so those are its only values.
#: Group 2 for NULL is the orchestrator's D3 A, for the founder's strike. A value the declaration gains fails
#: `test_01` until its row is decided here.
DECIDED = {
    ("routine", False, False): 3,
    ("routine", True, False): 2,
    ("elevated", False, False): 2,
    ("elevated", True, False): 2,
    ("urgent", False, False): 2,
    ("urgent", True, False): 2,
    ("critical", False, False): 2,
    ("critical", True, False): 2,
    (None, False, False): 2,
    (None, True, False): 2,
    ("urgent", True, True): 1,
    ("critical", True, True): 1,
}


class Clock:
    """The send budget's clock: it moves only when a wire says a call took time."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class Wire:
    """A seam (`sms.py`'s shape, or email's) whose every call to a resident takes `seconds` on the virtual clock and
    is written to `ledger` as `(channel, client_ref)`; a page to the on-call costs nothing, so it never moves the
    residents' budget. `before(client_ref)` runs first, as another actor would during the call."""

    wire = "fake"

    def __init__(self, clock, ledger, channel="sms", seconds=1.0, before=None):
        self.clock, self.ledger, self.channel = clock, ledger, channel
        self.seconds, self.before, self.n = seconds, before, 0

    def send(self, *, endpoint, body, client_ref, subject=None):
        if self.before is not None:
            self.before(client_ref)
        self.n += 1
        self.ledger.append((self.channel, client_ref, body))
        if endpoint != wc.EP_ONCALL:
            self.clock.t += self.seconds
        return f"SM{self.channel}{self.n:030x}"


class _Open:
    def __init__(self, wire, kwargs):
        self.wire, self.kwargs = wire, kwargs

    def send(self):
        return Wire.send(self.wire, **self.kwargs)

    def close(self):
        pass


class TwoPhase(Wire):
    """A seam that opens before the record moves (`provider.opened`'s shape). `opens` lists each open by
    `client_ref`; `on_open(client_ref)` runs inside it; `dead` makes every open wait out the connect deadline on the
    virtual clock and reach nothing."""

    def __init__(self, clock, ledger, *, dead=False, on_open=None, **kw):
        super().__init__(clock, ledger, **kw)
        self.dead, self.on_open, self.opens = dead, on_open, []

    def open_send(self, *, endpoint, body, client_ref, subject=None):
        self.opens.append(client_ref)
        if self.on_open is not None:
            self.on_open(client_ref)
        if self.dead:
            self.clock.t += twilio_shape.SMS_CONNECT_SECONDS
            raise SendNotAttempted(NOT_REACHED)
        return _Open(self, {"endpoint": endpoint, "body": body, "client_ref": client_ref,
                            **({"subject": subject} if subject is not None else {})})


class Killed(BaseException):
    """A worker's death, raised inside its wire before anything is written."""


def _numbers():
    for area in sorted(twilio_shape.GEOGRAPHIC_AREA_CODES - {"415", "617"}):
        for line in range(100, 200):
            number = "+1" + area + "555" + f"{line:04d}"
            if not twilio_shape.is_dialable_fictional_number(number):
                raise AssertionError("the fixture's numbers left the dialable fictional form")
            yield number


def approve(client, notice):
    """THE ONE APPROVE CALL OF THIS MODULE: the console's route, as the seeded seat."""
    wc.sign_in(client)
    r = client.post(f"/api/console/notices/{notice}/approve", json={"reason": "the outage affects this hall"})
    if r.status_code != 200:
        raise AssertionError(r.text)


class OneSendingQueue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "one-sending-queue-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)   # the institution's mirror and the fixtures
        cls.addClassCleanup(cls.conn.close)
        cls.app = cls._app()
        cls.ontology = wc.open_release(cls.conn)
        wc.set_roster(cls.client)
        cls.numbers = _numbers()
        cls.emails = itertools.count(1)
        # THE CAMPUS CLOCK (Q-31): a routine notice needs one; seated as the living loop seats it, when absent.
        tz = cls._q("SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,))[0][0]
        if tz is None:
            tz = "America/Los_Angeles"
            cls._q("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s", (tz, T1))
        cls.tz = ZoneInfo(tz)
        policy = dict(cls._q("SELECT policy_key, value FROM spine.send_policy WHERE policy_key IN "
                             "('fallback_cascade_window','quiet_hours')"))
        cls.planning = dict(tenant_timezone=tz, quiet_hours=policy["quiet_hours"],
                            cascade_window_minutes=int(policy["fallback_cascade_window"]["minutes"]))
        local = wc.db_now(cls.conn).astimezone(cls.tz)
        cls.day = (local + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
        cls.slots = itertools.count()
        for hour in range(9, 19):   # every window this module walks is daytime on the campus clock
            at = cls.day.replace(hour=hour)
            [plan] = plan_channels(urgency="routine", safety_adjacent=False, channels=["sms"], now=at,
                                   **cls.planning)
            assert plan.deferred_until is None, f"the campus's quiet hours cover {at}: the fixture needs daytime"

    @classmethod
    def _app(cls):
        app = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True)
        cls.addClassCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        return app

    @classmethod
    def _q(cls, sql, args=()):
        with cls.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else cur.rowcount

    # ── the campus ───────────────────────────────────────────────────────
    def window(self, span=1):
        """A daytime stretch of the campus's own clock, 30 minutes a span, never shared by two tests; whatever the
        test leaves due is sent at its end, so that no test's rows wait in the next test's queue."""
        k = next(self.slots)
        for _ in range(span - 1):
            next(self.slots)
        start = (self.day + timedelta(minutes=30 * k)).astimezone(timezone.utc)
        self.addCleanup(self.drain, start + timedelta(minutes=30 * span - 1), True)
        return start

    def draft(self, halls, people):
        """Drafted notices over fresh halls. `halls`: `{hall: (urgency, safety_adjacent)}`; `people`: `{name:
        {"in": {hall: "member" | "declared"}, "sms": bool, "email": bool}}` (a declaration is high-need, as the
        release's ontology marks every declaration holder). Returns `({hall: notice}, {hall: card}, {name: ref})`."""
        tag = wc.letters()
        space = {h: f"space-queue-{tag}-{h}" for h in halls}
        card, ref, notice = {}, {}, {}
        with self.conn.cursor() as cur:
            for h in halls:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, "
                    "label, epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, wc.RELEASE, self.ontology, space[h], f"Queue Hall {tag} {h}"))
                cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id",
                            (T1,))
                card[h] = str(cur.fetchone()[0])
            for name, how in people.items():
                ref[name] = f"{name}-{wc.letters()}"
                for h, kind in how["in"].items():
                    if kind == "declared":
                        cur.execute(
                            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, target_ref, "
                            "target_kind, relation, placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
                            (T1, ref[name], space[h], wc.NOW - timedelta(days=5)))
                    else:
                        cur.execute(
                            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, "
                            "source, as_of, mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                            (T1, ref[name], space[h], wc.NOW - timedelta(days=30), wc.NOW - timedelta(hours=1),
                             wc.NOW))
                for channel in ("sms", "email"):
                    if how.get(channel, channel == "sms"):
                        endpoint = (next(self.numbers) if channel == "sms"
                                    else f"queue{next(self.emails)}@example.edu")
                        cur.execute(
                            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, "
                            "as_of, mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                            (T1, ref[name], channel, endpoint, wc.NOW - timedelta(hours=1), wc.NOW))
        for h, (urgency, safety) in halls.items():
            out = assess_and_draft(self.conn, tenant_id=T1, card_id=card[h], entities=[space[h]],
                                   owner_ref=wc.OWNER, now=wc.NOW, urgency=urgency, safety_adjacent=safety)
            wanted = sum(1 for how in people.values() if h in how["in"])
            if out["recipient_count"] != wanted:
                raise AssertionError(f"the draft did not name every resident of {h}: {out}")
            notice[h] = str(out["notice_id"])
        return notice, card, ref

    def one(self, urgency="urgent", safety=False, **person):
        """One notice over a hall of one ordinary resident, `p`."""
        notice, card, ref = self.draft({"h": (urgency, safety)}, {"p": {"in": {"h": "member"}, **person}})
        return notice["h"], ref["p"]

    def corrected(self, at, count):
        """`count` halls whose one resident, `h`, was sent an ordinary notice that a named human then corrected,
        naming her as harmed. Returns `[(card, correction event, ref)]`; nothing is confessed yet."""
        made = []
        for _ in range(count):
            notice, card, ref = self.draft({"h": ("urgent", False)}, {"h": {"in": {"h": "member"}}})
            approve(self.client, notice["h"])
            made.append((notice["h"], card["h"], ref["h"]))
        self.beat(at, *self.free())
        fold_staging(self.conn, tenant_id=T1)
        out = []
        for notice, card, ref in made:
            [(approved,)] = self._q("SELECT event_id::text FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                                    "AND literal = 'notice.approved'", (T1, card))
            wc.sign_in(self.client)
            r = self.client.post(f"/api/console/cards/{card}/corrections", json={
                "reason": "the notice sent residents toward the closed stair", "corrects_event_id": approved,
                "corrects_notice_id": notice, "harmed_recipients": [ref]})
            self.assertEqual(r.status_code, 200, r.text)
            fold_staging(self.conn, tenant_id=T1)
            [(issued,)] = self._q("SELECT event_id::text FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                                  "AND literal = 'correction.issued'", (T1, card))
            out.append((card, issued, ref))
        return out

    def confess(self, card, event, urgency):
        """The confession of a correction: the console's route at its one urgency (`urgent`), and the act itself
        for `critical`, which no route carries. Returns the confession's notice id."""
        expiry = wc.db_now(self.conn) + timedelta(days=6)
        if urgency == "urgent":
            wc.sign_in(self.client)
            r = self.client.post(f"/api/console/cards/{card}/confessions",
                                 json={"correction_event_id": event, "expiry": expiry.isoformat()})
            self.assertEqual(r.status_code, 200, r.text)
        else:
            [(operator,)] = self._q("SELECT operator_id::text FROM spine.operators WHERE tenant_id = %s "
                                    "AND handle = %s", (T1, wc.SEAT))
            authorize_confession_send(self.conn, tenant_id=T1, card_id=card, correction_event_id=event,
                                      expiry=expiry, authorizer={"operator_id": operator, "handle": wc.SEAT},
                                      urgency=urgency)
        [(notice,)] = self._q("SELECT notice_id::text FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
                              "AND harm_correction", (T1, card))
        return notice

    # ── the worker ───────────────────────────────────────────────────────
    def wires(self, seconds=1.0, **kw):
        clock, ledger = Clock(), []
        return Wire(clock, ledger, "sms", seconds, **kw), Wire(clock, ledger, "email", seconds), clock, ledger

    def free(self, email=False):
        """Wires that cost nothing; the email seam only when asked (a resident with no email address on file is
        recorded `no_endpoint` on every email row a beat with an email seam mints)."""
        clock, ledger = Clock(), []
        return Wire(clock, ledger, "sms", 0.0), (Wire(clock, ledger, "email", 0.0) if email else None)

    def beat(self, at, sms, email=None, *, seconds=SEND_BUDGET_SECONDS, budget=None, conn=None):
        """One `worker.beat` at send clock `at`, as the application's role; `seconds=0` is a beat whose budget is
        spent before it begins (it mints, and hands nothing to a wire). Returns the dispatch organ's report."""
        out = worker.beat(conn or self.app, tenant_id=T1, adapter=sms, email_adapter=email, now=wc.NOW,
                          send_clock=at,
                          send_budget=budget or SendBudget(seconds, clock=sms.clock))
        for organ in ("lifecycle", "dispatch", "page_delivery", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out["dispatch"]

    def mint(self, at, *notices, email=False):
        """Approve each through the one approve call, then a beat at `at` whose budget is already spent."""
        for notice in notices:
            approve(self.client, notice)
        return self.beat(at, *self.free(email), seconds=0)

    def drain(self, at, email=False):
        """Every due row of every notice sent, so that no test's rows wait in the next test's queue. Housekeeping:
        what it reports is not asserted (a notice a test left refused keeps its alarm on every beat)."""
        sms, mail = self.free(email)
        worker.beat(self.app, tenant_id=T1, adapter=sms, email_adapter=mail, now=wc.NOW, send_clock=at,
                    send_budget=SendBudget(10 ** 9, clock=sms.clock))

    def texted(self, ledger):
        """The ledger as `[(notice, recipient, channel)]`, each text told by the delivery row it was handed (pages to
        the on-call are not rows and are left out)."""
        refs = [ref for _, ref, _ in ledger]
        rows = dict((d, (n, r, c)) for d, n, r, c in self._q(
            "SELECT delivery_id::text, notice_id::text, recipient_ref, channel FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND delivery_id::text = ANY(%s)", (T1, refs)))
        return [rows[ref] for ref in refs if ref in rows]

    def rows(self, notice):
        """`{(recipient, channel): (state, detail, receipt_ref, attempt_count)}`."""
        return {(r, c): (s, d, p, a) for r, c, s, d, p, a in self._q(
            "SELECT recipient_ref, channel, state, coalesce(detail,''), receipt_ref, attempt_count "
            "FROM spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s", (T1, notice))}

    def row_id(self, notice, ref, channel="sms"):
        [(d,)] = self._q("SELECT delivery_id::text FROM spine.delivery_projections WHERE tenant_id = %s "
                         "AND notice_id = %s AND recipient_ref = %s AND channel = %s", (T1, notice, ref, channel))
        return d

    def state(self, notice):
        return self._q("SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                       (T1, notice))[0][0]

    def refusals(self, notice):
        """Every `delivery.release_refused` seal's reason for the notice."""
        return [r for (r,) in self._q(
            "SELECT payload->>'reason' FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'delivery.release_refused' AND payload->>'notice_id' = %s ORDER BY created_at",
            (T1, notice))]

    def entry(self, report, notice, key):
        found = [e for e in report.get(key, []) if e.get("notice_id") == notice]
        self.assertEqual(len(found), 1, f"{notice} in {key}: {report}")
        return found[0]

    def revoke(self, notice):
        """The approval's case token, issued and then revoked: no production writer of `revoked_at` exists yet
        (`test_epoch_hold` drives the column the same way)."""
        [(approval,)] = self._q("SELECT approval_id::text FROM spine.notices WHERE tenant_id = %s "
                                "AND notice_id = %s", (T1, notice))
        token = issue_token(self.conn, tenant_id=T1, approval_id=approval, kind="case")
        n = self._q("UPDATE spine.approval_tokens SET revoked_at = now() WHERE tenant_id = %s AND token_id = %s",
                    (T1, token))
        self.assertEqual(n, 1, "the fixture revoked nothing")

    # ── the order ────────────────────────────────────────────────────────
    def test_01_every_class_takes_its_decided_place_in_either_age(self):
        """F1, the table. Every value of the notices' class, each read from the product's declaration (0075's CHECK,
        equal to `compose.URGENCY_CLASSES`, plus NULL; crossed with `safety_adjacent`, and with `harm_correction`
        where `URGENCY_FLOOR` allows it), one notice of one resident each, minted one a minute on beats whose budget
        is spent. Then one beat drives them all. Twice: once with the ages WITH the classes (group 1's oldest), once
        AGAINST them (group 3's oldest). Property: the wire's ledger is the decided groups, each by its due time."""
        [(check,)] = self._q("SELECT pg_get_constraintdef(c.oid) FROM pg_constraint c WHERE c.conrelid = "
                             "'spine.notices'::regclass AND c.contype = 'c' AND pg_get_constraintdef(c.oid) "
                             "LIKE '%%urgency%%'")
        declared = re.findall(r"'([a-z_]+)'::text", check)
        self.assertEqual(sorted(declared), sorted(URGENCY_CLASSES), check)
        values = {(u, s, False) for u in [*declared, None] for s in (False, True)}
        values |= {(u, True, True) for u in declared if u in URGENCY_FLOOR}
        self.assertEqual(set(DECIDED), values, "a value of the class has no decided row, or a row decides nothing")
        for ages in ("with", "against"):
            with self.subTest(ages=ages):
                t = self.window()
                order = sorted(values, key=lambda v: (DECIDED[v], repr(v)), reverse=(ages == "against"))
                harmed = iter(self.corrected(t, sum(1 for v in order if v[2])))
                notice, label = {}, {}
                for i, v in enumerate(order):
                    if v[2]:
                        card, event, _ = next(harmed)
                        notice[v] = self.confess(card, event, v[0])
                        self.mint(t + timedelta(minutes=1 + i))
                    else:
                        notice[v], _ = self.one(urgency=v[0], safety=v[1])
                        self.mint(t + timedelta(minutes=1 + i), notice[v])
                    label[notice[v]] = repr(v)
                at = t + timedelta(minutes=len(order) + 2)
                self.assertLess(at - (t + timedelta(minutes=1)), ROUTINE_WAIT_CAP, "the fixture promoted a row")
                sms, email, _, ledger = self.wires()
                self.beat(at, sms)
                got = [label[n] for n, _, _ in self.texted(ledger) if n in label]
                want = [repr(v) for v in sorted(order, key=lambda v: (DECIDED[v], order.index(v)))]
                self.assertEqual(got, want, f"ages {ages}: the wire's ledger is not the decided groups by due time")
                self.drain(at + timedelta(minutes=1))

    def test_02_declared_and_harmed_people_go_first_by_due_time_whatever_their_name(self):
        """F1. An older ROUTINE notice whose high-need resident is named last (`zz`); then a correction for one
        harmed person (`h`); then a newer URGENT notice with a high-need resident (`zy`) and an ordinary one (`c`).
        Property: the declared and the harmed first, in the order they became due (zz, h, zy), then urgent work (c),
        then routine work (a, b)."""
        t = self.window()
        [(card, event, h)] = self.corrected(t, 1)
        notice, _, ref = self.draft({"old": ("routine", False), "new": ("urgent", False)}, {
            "a": {"in": {"old": "member"}}, "b": {"in": {"old": "member"}}, "zz": {"in": {"old": "declared"}},
            "c": {"in": {"new": "member"}}, "zy": {"in": {"new": "declared"}}})
        self.mint(t + timedelta(minutes=1), notice["old"])
        confession = self.confess(card, event, "urgent")
        self.mint(t + timedelta(minutes=2))
        self.mint(t + timedelta(minutes=3), notice["new"])
        sms, email, _, ledger = self.wires()
        out = self.beat(t + timedelta(minutes=10), sms)
        self.assertEqual(self.texted(ledger), [
            (notice["old"], ref["zz"], "sms"), (confession, h, "sms"), (notice["new"], ref["zy"], "sms"),
            (notice["new"], ref["c"], "sms"), (notice["old"], ref["a"], "sms"), (notice["old"], ref["b"], "sms")])
        self.assertEqual(out["dispatched"], [])
        for n, accepted in ((notice["old"], 3), (confession, 1), (notice["new"], 2)):
            self.assertEqual(self.entry(out, n, "released"), {
                "notice_id": n, "accepted": accepted, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0})
        self.drain(t + timedelta(minutes=11))

    def test_03_in_a_group_the_due_time_then_the_approval_never_the_uuid(self):
        """F2. Two urgent notices approved one after the other and minted on ONE beat (one due time): the first
        approved goes first, whichever uuid is smaller; a third, approved LAST but minted on a beat whose send clock is
        earlier (an earlier due time), goes before both: the approval's clock is a tie-break only, never a wait."""
        t = self.window()
        (n1, r1), (n2, r2), (n3, r3) = (self.one() for _ in range(3))
        first, second = sorted([(n1, r1), (n2, r2)], reverse=True)   # the larger uuid is approved first
        self.mint(t + timedelta(minutes=5), first[0], second[0])
        self.mint(t + timedelta(minutes=1), n3)
        sms, email, _, ledger = self.wires()
        self.beat(t + timedelta(minutes=8), sms)
        self.assertEqual(self.texted(ledger), [(n3, r3, "sms"), (first[0], first[1], "sms"),
                                               (second[0], second[1], "sms")])
        self.drain(t + timedelta(minutes=9))

    def test_04_a_routine_row_is_promoted_at_the_cap_counted_from_its_due_time(self):
        """F3. An urgent notice (u), then a routine one (r) a minute later, then an urgent one (n). Driven when r
        has waited the cap less a microsecond: u, n, r. Again with fresh notices, driven when r has waited exactly
        the cap: u, r, n (promoted among urgent work by its due time, never ahead of the older u). Then a routine
        notice minted in quiet hours (held to the window's end, D): nothing of it is driven at D less a microsecond,
        and an urgent notice minted at D plus a minute goes ahead of it at D plus five minutes: its wait is counted
        from D, never from its birth."""
        t = self.window(span=3)
        for promoted, start in ((False, t), (True, t + timedelta(minutes=40))):
            with self.subTest(promoted=promoted):
                (u, ru), (r, rr), (n, rn) = self.one("urgent"), self.one("routine"), self.one("urgent")
                self.mint(start, u)
                self.mint(start + timedelta(minutes=1), r)
                self.mint(start + timedelta(minutes=2), n)
                at = start + timedelta(minutes=1) + ROUTINE_WAIT_CAP - (US if not promoted else timedelta(0))
                sms, email, _, ledger = self.wires()
                self.beat(at, sms)
                want = [(u, ru), (r, rr), (n, rn)] if promoted else [(u, ru), (n, rn), (r, rr)]
                self.assertEqual(self.texted(ledger), [(x, y, "sms") for x, y in want])
                self.drain(at + timedelta(minutes=1))
        night = (self.day + timedelta(hours=14, minutes=30)).astimezone(timezone.utc)   # 23:30 on the campus
        (held, rh) = self.one("routine")
        self.mint(night, held)
        [(due,)] = self._q("SELECT deferred_until FROM spine.delivery_projections WHERE tenant_id = %s "
                           "AND notice_id = %s", (T1, held))
        [plan] = plan_channels(urgency="routine", safety_adjacent=False, channels=["sms"], now=night,
                               **self.planning)
        self.assertEqual(due, plan.deferred_until, "the fixture's routine notice was not held for quiet hours")
        sms, email, _, ledger = self.wires()
        self.beat(due - US, sms)
        self.assertEqual(self.texted(ledger), [], "a held row was driven before its hold ended")
        self.assertEqual(self.rows(held)[(rh, "sms")][0], "queued")
        (urgent, ru) = self.one("urgent")
        self.mint(due + timedelta(minutes=1), urgent)
        self.beat(due + timedelta(minutes=5), sms)
        self.assertEqual(self.texted(ledger), [(urgent, ru, "sms"), (held, rh, "sms")])
        self.drain(due + timedelta(minutes=6))

    def test_05_every_channel_takes_the_same_key(self):
        """F4. For every channel of `send._ACCEPT_STATE`, a resident reachable only on it, in an older ROUTINE notice
        and in a newer URGENT one, all driven on one beat with both wires on one ledger. Property: urgent work first,
        then routine, each by recipient: the channel takes the one key."""
        t = self.window()
        channels = sorted(send._ACCEPT_STATE)
        people = {}
        for ch in channels:
            only = {c: c == ch for c in channels}
            people[f"o-{ch}"] = {"in": {"old": "member"}, **only}
            people[f"n-{ch}"] = {"in": {"new": "member"}, **only}
        notice, _, ref = self.draft({"old": ("routine", False), "new": ("urgent", False)}, people)
        self.mint(t + timedelta(minutes=1), notice["old"], email=True)
        self.mint(t + timedelta(minutes=2), notice["new"], email=True)
        sms, email, _, ledger = self.wires()
        self.beat(t + timedelta(minutes=5), sms, email)
        self.assertEqual(self.texted(ledger),
                         [(notice["new"], ref[f"n-{ch}"], ch) for ch in channels]
                         + [(notice["old"], ref[f"o-{ch}"], ch) for ch in channels])
        self.drain(t + timedelta(minutes=6), email=True)

    # ── the mint ─────────────────────────────────────────────────────────
    def test_06_every_approval_is_minted_and_her_follow_up_opens_on_that_beat(self):
        """F5, R2 A's own person. An older hall of four is queued; then two urgent approvals before one beat whose
        budget three texts spend (10 s a text): the first of three residents, the second of an ordinary resident and a
        high-need resident with no phone. Property: both are minted and active on that beat; the older hall's rows
        go first; nothing is left pending; her follow-up at the send is open on that beat; the ordinary resident,
        unsent, has none."""
        t = self.window()
        old, _, oref = self.draft({"h": ("urgent", False)}, {n: {"in": {"h": "member"}} for n in "abcd"})
        self.mint(t, old["h"])
        notice, _, ref = self.draft({"p": ("urgent", False), "q": ("urgent", False)}, {
            "x": {"in": {"p": "member"}}, "y": {"in": {"p": "member"}}, "z": {"in": {"p": "member"}},
            "o": {"in": {"q": "member"}}, "hn": {"in": {"q": "declared"}, "sms": False}})
        approve(self.client, notice["p"])
        approve(self.client, notice["q"])
        sms, email, _, ledger = self.wires(seconds=10.0)
        out = self.beat(t + timedelta(minutes=5), sms)
        self.assertEqual(self.texted(ledger), [(old["h"], oref[n], "sms") for n in "abc"])
        self.assertEqual((self.state(notice["p"]), self.state(notice["q"])), ("notice_active", "notice_active"))
        self.assertNotIn("over_budget", out)
        self.assertNotIn("resumed", out)
        self.assertEqual(self.entry(out, notice["q"], "dispatched"), {
            "notice_id": notice["q"], "accepted": 0, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0,
            "over_budget": 1, "suppressed": 1, "deferred": 0, "withdrawn": 0})
        self.assertEqual([e for e in out["released"] if e["notice_id"] in notice.values()], [])
        self.assertEqual(self.rows(notice["q"]), {
            (ref["o"], "sms"): ("queued", "", None, 0),
            (ref["hn"], "sms"): ("endpoint_suppressed", "no_endpoint", None, 0)})
        self.assertEqual(wc.tasks(self.conn, notice["q"]), {ref["hn"]: [("endpoint_suppressed", True)]})
        self.drain(t + timedelta(minutes=6))

    def test_07_a_stop_between_mints_leaves_the_rest_pending(self):
        """F6, a guard. Three approvals; the worker's stop flag rises once the first is minted. Property: one notice
        minted and active, the other two still `approved` with their items `pending`, counted `over_budget`, and
        nothing handed to a wire."""
        t = self.window()
        made = [self.one() for _ in range(3)]
        for n, _ in made:
            approve(self.client, n)
        ids = [n for n, _ in made]

        def stop():
            return bool(self._q("SELECT 1 FROM spine.notices WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[]) "
                                "AND state <> 'approved'", (T1, ids)))
        sms, email, _, ledger = self.wires()
        with mock.patch.object(worker, "_stop_requested", stop):
            out = worker.beat(self.app, tenant_id=T1, adapter=sms, now=wc.NOW, send_clock=t)["dispatch"]
        states = {n: self.state(n) for n in ids}
        self.assertEqual(sorted(states.values()), ["approved", "approved", "notice_active"])
        self.assertEqual([wc.notice_state(self.conn, n) for n in ids if states[n] == "approved"],
                         [("approved", 1)] * 2)
        self.assertEqual(out.get("over_budget"), 2, out)
        self.assertEqual(self.texted(ledger), [])
        self.drain(t + timedelta(minutes=1))

    def test_08_the_mint_spends_the_one_budget_and_nothing_rebuilds_it(self):
        """F7. Three approvals whose mint costs 20 s each on the budget's clock (a slow database, on the virtual
        clock). Property: all three are minted; the organ's 30 s are then gone, so no row is handed to a wire on this
        beat; each is counted `over_budget` on its own `dispatched` entry."""
        t = self.window()
        made = [self.one() for _ in range(3)]
        for n, _ in made:
            approve(self.client, n)
        ids = [n for n, _ in made]
        sms, email, clock, ledger = self.wires()

        def budget_clock():
            minted = self._q("SELECT count(*) FROM spine.notices WHERE tenant_id = %s "
                             "AND notice_id = ANY(%s::uuid[]) AND state <> 'approved'", (T1, ids))[0][0]
            return clock.t + 20.0 * minted
        out = self.beat(t, sms, budget=SendBudget(SEND_BUDGET_SECONDS, clock=budget_clock))
        self.assertEqual([self.state(n) for n in ids], ["notice_active"] * 3)
        self.assertEqual(self.texted(ledger), [], "a row was handed to a wire after the organ's budget was spent")
        for n in ids:
            self.assertEqual(self.entry(out, n, "dispatched")["over_budget"], 1)
        self.drain(t + timedelta(minutes=1))

    def test_09_a_stranded_notice_is_activated_and_driven_in_the_one_order(self):
        """F8. A direct caller (`send.run_send`, no keyword) dies inside its wire before anything is written: it
        tried its rows in main's order (by recipient, `a` before the high-need `zz`), and left the notice
        `dispatching`. A beat past the stranded threshold resumes it: the notice is activated and its rows go in the
        one order (zz first), on that beat, reported under `released`."""
        t = self.window()
        notice, _, ref = self.draft({"h": ("urgent", False)}, {"a": {"in": {"h": "member"}},
                                                                "zz": {"in": {"h": "declared"}}})
        approve(self.client, notice["h"])
        self.assertGreaterEqual(worker._arm_approved(self.app, tenant_id=T1), 1)
        [(item,)] = self._q("SELECT outbox_id::text FROM spine.outbox WHERE tenant_id = %s "
                            "AND payload_ref->>'notice_id' = %s", (T1, notice["h"]))

        def die(_):
            raise Killed("the worker died inside its wire")
        dying = TwoPhase(Clock(), [], on_open=die)
        with self.assertRaises(Killed):
            send.run_send(self.app, tenant_id=T1, outbox_id=item, claimant="queue-dying", adapter=dying,
                          send_clock=t)
        self.assertEqual(dying.opens, [self.row_id(notice["h"], ref["a"])], "a direct caller's order moved")
        self.assertEqual(self.state(notice["h"]), "dispatching")
        sms, email, _, ledger = self.wires()
        out = self.beat(t + timedelta(seconds=send.SEND_UNKNOWN_SECONDS + 1), sms)
        self.assertEqual(out["resumed"], {"resumed": 1, "refused": 0})
        self.assertEqual(self.state(notice["h"]), "notice_active")
        self.assertEqual(self.texted(ledger), [(notice["h"], ref["zz"], "sms"), (notice["h"], ref["a"], "sms")])
        self.assertEqual(self.entry(out, notice["h"], "released")["accepted"], 2)
        self.drain(t + timedelta(minutes=2))

    # ── refusals and races ───────────────────────────────────────────────
    def test_10_a_refused_notice_stops_only_its_own_rows(self):
        """F9. Two urgent notices whose rows interleave in the order (each has a high-need resident and an ordinary
        one); the first's approval is revoked before the beat. And a routine notice already sent by text, its email
        leg held 15 minutes behind, whose approval is revoked too. Property: the other notice's rows all go; the
        revoked one's rows stay `queued`, each carrying the refusal, sealed once; the routine notice, with no due row,
        is neither asked nor recorded."""
        t = self.window()
        sent, _, sref = self.draft({"s": ("routine", False)}, {"m": {"in": {"s": "member"}, "email": True}})
        self.mint(t, sent["s"], email=True)
        self.beat(t, *self.free(email=True))
        self.assertEqual(self.rows(sent["s"])[(sref["m"], "sms")][0], "dispatched")
        notice, _, ref = self.draft({"x": ("urgent", False), "y": ("urgent", False)}, {
            "xa": {"in": {"x": "member"}}, "xh": {"in": {"x": "declared"}},
            "ya": {"in": {"y": "member"}}, "yh": {"in": {"y": "declared"}}})
        self.mint(t + timedelta(minutes=1), notice["x"], notice["y"])
        self.revoke(notice["x"])
        self.revoke(sent["s"])
        with self.assertRaises(EpochStale) as why:
            verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice["x"])
        sms, email, _, ledger = self.wires()
        out = self.beat(t + timedelta(minutes=5), sms)
        self.assertEqual(self.texted(ledger), [(notice["y"], ref["yh"], "sms"), (notice["y"], ref["ya"], "sms")])
        refused = f"release refused: {why.exception}"
        self.assertEqual(self.rows(notice["x"]), {(ref[k], "sms"): ("queued", refused, None, 0)
                                                  for k in ("xa", "xh")})
        self.assertEqual(self.refusals(notice["x"]), [str(why.exception)])
        self.assertEqual(self.entry(out, notice["x"], "released"),
                         {"notice_id": notice["x"], "epoch_refused": str(why.exception)})
        self.assertEqual(self.refusals(sent["s"]), [])
        self.assertEqual([e for e in out["released"] if e["notice_id"] == sent["s"]], [])
        self.drain(t + timedelta(minutes=6))

    def test_11_a_freeze_mid_drive_is_a_refusal_recorded_once_per_notice(self):
        """F10. Two urgent notices interleaved in the order; the campus is frozen through the console while the
        wire opens the second row. Property: that row and every row behind it stay `queued`, each carrying the
        freeze's refusal; each notice is sealed refused exactly once; only the first row was texted."""
        t = self.window()
        notice, _, ref = self.draft({"x": ("urgent", False), "y": ("urgent", False)}, {
            "xa": {"in": {"x": "member"}}, "xh": {"in": {"x": "declared"}},
            "ya": {"in": {"y": "member"}}, "yh": {"in": {"y": "declared"}}})
        self.mint(t, notice["x"], notice["y"])
        target = self.row_id(notice["y"], ref["yh"])

        def freeze(client_ref):
            if client_ref == target:
                wc.sign_in(self.client)
                r = self.client.post("/api/console/send-posture/freeze",
                                     json={"reason": "the carrier is failing; stop every send"})
                self.assertEqual(r.status_code, 200, r.text)
        clock, ledger = Clock(), []
        wire = TwoPhase(clock, ledger, on_open=freeze)
        try:
            self.beat(t + timedelta(minutes=2), wire)
        finally:
            wc.sign_in(self.client)
            r = self.client.post("/api/console/send-posture/freeze/lift", json={"reason": "the carrier is back"})
            self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.texted(ledger), [(notice["x"], ref["xh"], "sms")])
        for n, people in ((notice["x"], ("xa",)), (notice["y"], ("yh", "ya"))):
            for k in people:
                self.assertEqual(self.rows(n)[(ref[k], "sms")], ("queued", FREEZE_REFUSAL, None, 0))
            self.assertEqual(len(self.refusals(n)), 1, f"{n} sealed {self.refusals(n)}")
        self.drain(t + timedelta(minutes=3))

    def test_12_a_lost_race_costs_one_row_and_nobody_is_texted_twice(self):
        """F11. One urgent notice of three residents. While the first worker's wire opens the second resident's
        row, a second worker (its own connection, as the application's role) runs a whole beat. Property: each
        resident is texted exactly once; the first worker writes, seals and counts nothing for the rows the second
        moved first, records no refusal, and still reaches the next row it can."""
        t = self.window()
        notice, _, ref = self.draft({"h": ("urgent", False)}, {n: {"in": {"h": "member"}} for n in "abc"})
        self.mint(t, notice["h"])
        target = self.row_id(notice["h"], ref["b"])
        other = self._app()
        second, second_mail, _, theirs = self.wires()
        reports = []

        def race(client_ref):
            if client_ref == target and not reports:
                reports.append(self.beat(t + timedelta(minutes=1), second, conn=other))
        clock, mine = Clock(), []
        wire = TwoPhase(clock, mine, on_open=race)
        out = self.beat(t + timedelta(minutes=1), wire)
        self.assertEqual(self.texted(mine), [(notice["h"], ref["a"], "sms")])
        self.assertEqual(wire.opens, [self.row_id(notice["h"], ref["a"]), target],
                         "the first worker opened the wire for a row that had left `queued` before its turn")
        self.assertEqual(self.texted(theirs), [(notice["h"], ref["b"], "sms"), (notice["h"], ref["c"], "sms")])
        self.assertEqual({k: v[0] for k, v in self.rows(notice["h"]).items()},
                         {(ref[n], "sms"): "dispatched" for n in "abc"})
        self.assertEqual({k: v[3] for k, v in self.rows(notice["h"]).items()},
                         {(ref[n], "sms"): 1 for n in "abc"})
        self.assertEqual(self.refusals(notice["h"]), [])
        self.assertEqual(self.entry(out, notice["h"], "released"), {
            "notice_id": notice["h"], "accepted": 1, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0})
        self.drain(t + timedelta(minutes=2))

    def test_13_a_dead_wire_is_tried_once_per_notice_and_every_row_meets_the_bound(self):
        """F12. A wire that reaches nothing. Two urgent notices past the not-attempted bound, interleaved (a high-need
        and an ordinary resident each), and a third not yet past it. Property: one open per notice (the first row of
        each in the order); every row past the bound is failed with the bound's words; the third's rows stay
        `queued`, carrying the wire's own words."""
        t = self.window()
        notice, _, ref = self.draft({"x": ("urgent", False), "y": ("urgent", False), "z": ("urgent", False)}, {
            "xa": {"in": {"x": "member"}}, "xh": {"in": {"x": "declared"}},
            "ya": {"in": {"y": "member"}}, "yh": {"in": {"y": "declared"}},
            "za": {"in": {"z": "member"}}, "zb": {"in": {"z": "member"}}})
        self.mint(t, notice["x"], notice["y"])
        at = t + NOT_ATTEMPTED_BOUND + timedelta(minutes=1)
        self.mint(at - timedelta(minutes=1), notice["z"])
        clock, ledger = Clock(), []
        dead = TwoPhase(clock, ledger, dead=True)
        self.beat(at, dead)
        self.assertEqual(dead.opens, [self.row_id(notice["x"], ref["xh"]), self.row_id(notice["y"], ref["yh"]),
                                      self.row_id(notice["z"], ref["za"])])
        for h, people in (("x", ("xa", "xh")), ("y", ("ya", "yh"))):
            for k in people:
                self.assertEqual(self.rows(notice[h])[(ref[k], "sms")][:2], ("failed", NOT_ATTEMPTED_PAST_BOUND))
        self.assertEqual(self.rows(notice["z"]), {(ref[k], "sms"): ("queued", NOT_REACHED, None, 0)
                                                  for k in ("za", "zb")})
        self.drain(at + timedelta(minutes=1))

    def test_14_under_load_an_ordinary_row_past_the_bound_stays_owed_with_no_task(self):
        """F13, a guard (his selection of 26 November as relayed on #502). Two ordinary residents queued past the
        not-attempted bound on a beat whose budget is spent. Property: both stay `queued`, counted `over_budget`,
        and no follow-up is opened."""
        t = self.window()
        notice, _, ref = self.draft({"h": ("urgent", False)}, {n: {"in": {"h": "member"}} for n in "ab"})
        self.mint(t, notice["h"])
        out = self.beat(t + NOT_ATTEMPTED_BOUND + timedelta(minutes=1), *self.free(), seconds=0)
        self.assertEqual({k: v[0] for k, v in self.rows(notice["h"]).items()},
                         {(ref[n], "sms"): "queued" for n in "ab"})
        self.assertEqual(self.entry(out, notice["h"], "released")["over_budget"], 2)
        self.assertEqual(wc.tasks(self.conn, notice["h"]), {})
        self.drain(t + NOT_ATTEMPTED_BOUND + timedelta(minutes=2))

    # ── each row keeps its own notice ────────────────────────────────────
    def test_15_each_row_is_driven_with_its_own_notices_words_class_consent_withdrawals_link_and_card(self):
        """F14. An urgent notice A and a routine notice B whose rows interleave in the order. `s` is in both and texts
        STOP after the mint: A's class overrides it, B's honours it. `w` is a member of A's hall and declared on B's,
        and revokes the declaration after the mint: B withholds her, A does not. Property: each text carries its own
        notice's signed words and its own row's page link, and each move is sealed on its own notice's card."""
        t = self.window()
        notice, card, ref = self.draft({"a": ("urgent", False), "b": ("routine", False)}, {
            "aa": {"in": {"a": "member"}}, "s": {"in": {"a": "member", "b": "member"}},
            "w": {"in": {"a": "member", "b": "declared"}}, "bh": {"in": {"b": "declared"}},
            "bb": {"in": {"b": "member"}}})
        self.mint(t, notice["b"])
        self.mint(t + timedelta(minutes=1), notice["a"])
        [(phone,)] = self._q("SELECT endpoint FROM spine.member_contacts WHERE tenant_id = %s AND member_ref = %s",
                             (T1, ref["s"]))
        r = self.client.post("/webhooks/sms/inbound", json={"from_number": phone, "body": "STOP"})
        self.assertEqual((r.status_code, r.json().get("disposition")), (200, "consent"), r.text)
        self._q("UPDATE spine.declared_dependencies SET revoked_at = now() WHERE tenant_id = %s AND member_ref = %s",
                (T1, ref["w"]))
        sms, email, _, ledger = self.wires()
        self.beat(t + timedelta(minutes=5), sms)
        a, b = notice["a"], notice["b"]
        self.assertEqual(self.texted(ledger), [
            (b, ref["bh"], "sms"), (a, ref["aa"], "sms"), (a, ref["s"], "sms"), (a, ref["w"], "sms"),
            (b, ref["bb"], "sms")])
        self.assertEqual(self.rows(b)[(ref["s"], "sms")][:2], ("endpoint_suppressed", "opted_out"))
        self.assertEqual(self.rows(b)[(ref["w"], "sms")][:2], ("endpoint_suppressed", "declaration_revoked"))
        words = dict(self._q("SELECT n.notice_id::text, a.artifact FROM spine.notices n JOIN spine.approvals a "
                             "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                             "WHERE n.tenant_id = %s AND n.notice_id = ANY(%s::uuid[])", (T1, [a, b])))
        tokens = dict(self._q("SELECT delivery_id::text, page_token::text FROM spine.delivery_projections "
                              "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])", (T1, [a, b])))
        rows = dict(self._q("SELECT delivery_id::text, notice_id::text FROM spine.delivery_projections "
                            "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])", (T1, [a, b])))
        base = os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")
        self.assertNotEqual(send.signed_words(words[a]), send.signed_words(words[b]))
        for _, delivery, body in ledger:
            if delivery in rows:
                self.assertEqual(body, f"{send.signed_words(words[rows[delivery]])}\n{base}/n/{tokens[delivery]}")
        sealed = self._q("SELECT payload->>'delivery_id', card_id::text FROM spine.event_staging WHERE tenant_id = %s "
                         "AND literal = 'delivery.state_changed' AND payload->>'delivery_id' = ANY(%s)",
                         (T1, list(rows)))
        self.assertTrue(sealed)
        owner = {a: card["a"], b: card["b"]}
        self.assertEqual([(d, c) for d, c in sealed if c != owner[rows[d]]], [])
        self.drain(t + timedelta(minutes=6))

    # ── need ─────────────────────────────────────────────────────────────
    def test_16_a_notice_whose_need_cannot_be_read_goes_first_named_only_by_its_id(self):
        """F15. An older urgent notice (o), then a newer one (u) on which a row for someone its sealed snapshot never
        signed is found (a shape this repository does not write). Property: the newer notice's rows go first; its
        entry names it by id and says its need could not be read, and names nobody; nobody on it is tasked."""
        t = self.window()
        (o, ro), (u, ru) = self.one(), self.one()
        self.mint(t + timedelta(minutes=1), o)
        self.mint(t + timedelta(minutes=2), u)
        ghost = f"ghost-{wc.letters()}"
        self._q("INSERT INTO spine.delivery_projections (tenant_id, notice_id, recipient_ref, channel, endpoint, "
                "state, created_at, updated_at) VALUES (%s,%s,%s,'sms',%s,'queued',%s,%s)",
                (T1, u, ghost, next(self.numbers), t + timedelta(minutes=2), t + timedelta(minutes=2)))
        sms, email, _, ledger = self.wires()
        out = self.beat(t + timedelta(minutes=5), sms)
        self.assertEqual(self.texted(ledger), [(u, ru, "sms"), (o, ro, "sms")])
        self.assertEqual(self.entry(out, u, "released"), {
            "notice_id": u, "accepted": 1, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 1,
            "need_unclassifiable": True})
        text = repr(out)
        for who in (ghost, ru, ro):
            self.assertNotIn(who, text)
        self.assertEqual(wc.tasks(self.conn, u), {})
        self.drain(t + timedelta(minutes=6))

    def test_17_a_database_error_reading_need_is_no_refusal(self):
        """F16. The need read raises a database error (the one fault no public entry can provoke at that read, so it
        is raised there). Property: the organ reports the error and hands nothing to a wire; it is never taken for an
        unclassifiable notice."""
        from packages.spine.notify import restore_reach
        t = self.window()
        n, r = self.one()
        self.mint(t, n)
        sms, email, _, ledger = self.wires()
        broken = psycopg.errors.QueryCanceled("canceling statement due to statement timeout")
        with mock.patch.object(restore_reach, "_high_need", side_effect=broken):
            out = worker.beat(self.app, tenant_id=T1, adapter=sms, now=wc.NOW,
                              send_clock=t + timedelta(minutes=1),
                              send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=sms.clock))
        self.assertIn("QueryCanceled", out["errors"].get("dispatch", ""), out["errors"])
        self.assertEqual(self.texted(ledger), [])
        self.assertEqual(self.rows(n)[(r, "sms")][0], "queued")
        self.drain(t + timedelta(minutes=2))

    # ── the report and the alarm ─────────────────────────────────────────
    def test_18_a_notice_minted_on_the_beat_whose_words_are_refused_keeps_one_entry_and_the_alarm(self):
        """#873's alarm stays. A notice whose approval carries no signed words (a seal from before them: the
        INSERT-only store holds one only as an inserted row, `test_refused_seal_holds_nobody_back`'s shape) is minted
        on the beat. Property: its one entry is its `dispatched` one, carrying the refusal's kind; it is not also in
        `released`; the organ's alarm names it, and nobody."""
        from packages.spine.notify.compose import NEWEST_SNAPSHOT, rendering_artifact
        from packages.spine.notify.token import snapshot_commitment
        t = self.window()
        notice, card, ref = self.draft({"h": ("urgent", False)}, {"p": {"in": {"h": "member"}}})
        n, c = notice["h"], card["h"]
        [(snap, _)] = self._q(NEWEST_SNAPSHOT, (T1, c, False))
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=str(snap), notice_id=n)
        legacy = {k: art[k] for k in ("snapshot_id", "recipient_count", "criteria_version", "criteria_trace",
                                      "sample", "sample_suppressed", "k_threshold")}
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, rendering_hash, artifact, "
            "snapshot_digest) VALUES (%s,%s,%s,'hand-minted seal (witness)',%s,%s,%s) RETURNING approval_id",
            (T1, c, wc.SEAT, b"\x00" * 32, json.dumps(legacy),
             snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=str(snap))))
        self.assertEqual(self._q("UPDATE spine.notices SET state = 'approved', approval_id = %s WHERE tenant_id = %s "
                                 "AND notice_id = %s AND state = 'draft'", (approval, T1, n)), 1)
        sms, email, _, ledger = self.wires()
        out = worker.beat(self.app, tenant_id=T1, adapter=sms, now=wc.NOW, send_clock=t,
                          send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=sms.clock))
        self.assertEqual(out["errors"].get("dispatch"),
                         "the wire refused 1 notice(s) whose words cannot be sent, recorded on each one's rows; "
                         f"every other notice was driven: notice {n!r} (legacy)")
        self.assertNotIn(ref["p"], repr(out["errors"]))
        self.assertEqual(self.entry(out["dispatch"], n, "dispatched"), {
            "notice_id": n, "accepted": 0, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0,
            "suppressed": 0, "deferred": 0, "withdrawn": 0, "words_refused": "legacy"})
        self.assertEqual([e for e in out["dispatch"]["released"] if e["notice_id"] == n], [])
        self.assertEqual(self.texted(ledger), [])


if __name__ == "__main__":
    unittest.main()
