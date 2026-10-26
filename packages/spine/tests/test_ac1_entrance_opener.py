"""G-LS-2 / AC-1 · RULING 76'S OPENER ON AN ACCESSIBLE ENTRANCE, walked as one story.

**WHAT IS WALKED.** A member reports the Aspen west door opener by the web
form; the card goes from `POST /api/reports` to
`("resolved", "verified_resolved", "protect_complete")` by routes and beats
alone, on the seeded campus (`db/migrations/0032_the_synthetic_campus_graph.sql`:
`asset-opener-aspen-w` routed to `seat-doors-access` on `access.entrance`),
in a fresh tenant (the class's own database, no card before the story, and no
checkpoint for the tenant until the ending beat), and the route's export is
judged GREEN by the published verifier in its own process with the CA and
the head pinned. It is the story ledger row G-LS-2
(`exchange/CAPABILITY_LEDGER.md:154`) owes, and it walks the entrance-opener
half of AC-1's beta (`exchange/CAPABILITY_LEDGER.md:137`). The work order is
closed by the console's close route, never by a relayed poll, and the protect
axis is moved only by the notice's honest end.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (the living loop's rule, as
`test_journey_1_member_reports.py` keeps it): after the fixture this file
calls no organ. Every member act and every human act is an HTTP route; every
machine act is `worker.beat`; everything else is a read, but for leg (a)'s
positive control, a write the database must refuse.

**THREE INSTRUMENTS, EACH WITHIN ITS REACH.**
- The database. The fixture writes its rows through the machine
  connection, which after the fixture only `_beat` uses. The story reads
  through its own connection, opened read-only, so PostgreSQL refuses any
  write the story sends through it (the lenders' included). Leg (a) opens
  with a positive control: a write that matches no row, which the database
  must refuse.
- The checkpoint count. In product code only `store/anchor.py` inserts into
  `spine.checkpoints`. The count for the tenant is asserted 0 at leg (a), 0
  just before the ending beat, the measured count just after it, and the
  same rows after the stranger's export, so a re-anchor before the ending
  beat, or between it and the export's return, turns the story red
  whatever route it takes.
- The tooth, a text check over this file. It refuses the relayed-close and
  anchoring names, any lender of `LivingLoop` but `_sign_in`, `_authority`
  and `_skeptic`, the machine connection outside the fixture and `_beat`,
  a new connection outside the fixture and `_mind`'s health factory, and,
  outside the fixture, any identifier or string that names a switch out of
  read-only. A name built at run time passes it; the first two instruments
  do not depend on text.

| leg | act | who |
|---|---|---|
| (a) belt, fresh | the positive control (a refused write); reads of `spine.checkpoints`, `spine.cards` and `spine.events` | the story's read-only connection |
| (b) report | `POST /api/reports` | the MEMBER |
| (b) understand, route, draft | **BEAT 1** (the stub mind, the fake wire) | the WORKER |
| (c) notice | `POST /api/console/notices/{id}/approve` | NAMED HUMAN |
| (c) send | **BEAT 2** (the fake wire) | the WORKER |
| (c) notice ends | `POST /api/console/notices/{id}/resolve` | NAMED HUMAN |
| (d) assign, acknowledge | `POST /api/console/cards/{id}/assign`, `POST /api/console/assignments/{id}/acknowledge` | NAMED HUMAN |
| (d) the console close | `POST /api/console/work-orders/{wo_id}/close` `{"cause": "done"}` | NAMED HUMAN |
| (e) clocks | `GET /api/console/stale`, `POST /api/console/stale/{task_id}/resolve` | NAMED HUMAN |
| (f) verification | `POST /api/console/cards/{id}/attest-verification` | NAMED HUMAN |
| (g) the ending | **BEAT 3** with the local test authority | the WORKER |
| (h) the stranger | `GET /api/console/cards/{id}/export`, `verifier/verify_libration_export.py` | named human, ANOTHER PROCESS |

**THE SEAMS.** Nothing in the product is patched; these are the arguments
and stand-ins this file hands the product:
- the stub mind, `worker.beat`'s `understanding` argument on the first beat
  only, with a fake prompt builder and the model name `stub-model`;
- the mind's fixed `"business_hours"` window;
- a `DbProviderHealth` the test builds over its own connection factory;
- the beats' `window_at=None`;
- the fixed beat clock `now=living.NOW` (2026-08-12 14:00 UTC); the routes
  are handed no clock and run on the real one;
- the fake wire (`test_living_loop.FakeWire`);
- the local test authority (`openssl`) for the ending beat and the verifier.

**WHAT THIS CANNOT DO.**
- The model is a stub: U1-U4 and U6-U8 are scripted answers, not an
  understanding pass. U5 is not even that: at these bytes the pipeline skips
  it before any dispatch for want of a recall producer
  (`packages/spine/understand/pipeline.py`, `STEPS_WITHOUT_AN_INPUT`).
- The wire is a fake, so nothing reaches a person.
- The clocks are split: the beats run at `living.NOW`, the routes at the
  real time.
- One audience member: the protect road with more than one recipient is not
  walked here.
- The read-only belt covers the story's connection only. A write through a
  writable connection the tooth cannot see (one opened by a name built at
  run time, or a session switched out of read-only by a built string) is
  refused by nothing here unless it changes an asserted outcome. A
  re-anchor through any route, up to the export's return, is one that the
  checkpoint count refuses.
- The verification is the seat's RECORDED WEAKENING, not the reporter's word.
  A web reporter cannot be asked at these bytes: `ride_back.askable` refuses
  any report that is not a matched text (`not_an_sms_report`,
  `packages/spine/ride_back.py:260-261`), and that module's docstring lists
  "ask a web reporter (ruling 137's web half)" among what it does not do
  (`packages/spine/ride_back.py:50`). So the attestation is accepted only as
  the weakening `reporter_ride_back` -> `operator_attestation` with a typed
  override reason (`packages/spine/verification.py`, `attest_verification`),
  and this file asserts that weakening from the verified chain. The
  reporter's ride-back on this report is NOT walked here; the texted
  ride-back is `test_verification.RideBack`'s. G-LS-1 states the law
  "Attestation is refused where the reporter can be asked"
  (`exchange/CAPABILITY_LEDGER.md:153`), so the expectation is that when
  ruling 137's web half lands this attestation is refused and this story
  must walk the ask.
- One scenario, once: AC-1's scenarios and repeated runs are not this file.
- The authority is the local test authority (`openssl`), not a real TSA.
"""
import ast
import os
import pathlib
import re
import unittest
from datetime import timedelta

import psycopg

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.understand.health_store import DbProviderHealth

T = db_util.TENANT
SEAT = "dean-rivera"
REPORTER = "wren@example.edu"
OPENER = "asset-opener-aspen-w"
DOORS = "seat-doors-access"
TEXT = "The Aspen west door opener will not open the door for a wheelchair."
#: One of 0005's six ratified reason codes (`spine.verification_params`,
#: kind 'reason'). Chosen because it is what is true here: the person this
#: leaf would ask, the web reporter, is someone the system has no way to
#: reach for the question at these bytes (no web ride-back exists).
#: The other five are false here:
#: - no_affected_person_identified: the reporter and the audience member are
#:   both identified;
#: - contact_would_create_safety_or_privacy_risk: nothing in this story makes
#:   contact risky; it is impossible, not dangerous;
#: - effect_requires_instrumented_or_regulated_test: the seat checks the
#:   opener by hand, with no instrument;
#: - pre_service_no_person_yet: the opener is in service, with a member on it;
#: - reporter_declined_and_no_sample_population: no one ever asks the
#:   reporter, so the reporter never declines.
REASON_CODE = "affected_people_unreachable"
#: Checkpoint rows the ending beat writes for the tenant, measured at these
#: bytes (beats 1 and 2 pass no signer, so they anchor nothing). Measured:
#: two rows, seq 1-27 and seq 1-28, of a card whose 28 events are the
#: tenant's only events.
K_CHECKPOINTS = 2


class EntranceOpener(unittest.TestCase):
    """One fresh tenant, one card, one story."""

    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        # THE TWO CONNECTIONS. The machine's is writable: the fixture's rows
        # go through it, and after the fixture only `_beat` uses it. The
        # story's is read-only for every statement it runs, so every write
        # the story sends through it is one the database refuses. `set_config` is
        # not a data write, so the read-only session may set its tenant.
        cls.machine = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn = psycopg.connect(
            db_util.DSN, autocommit=True,
            options="-c default_transaction_read_only=on")
        for c in (cls.machine, cls.conn):
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        # ponytail: copied from `test_verification.RideBack.setUpClass`'s
        # audience rows, cut to ONE person on the seeded opener, so the
        # assessment has exactly one recipient and one notice is drafted;
        # a shared fixture helper is the upgrade if a third story needs it.
        story = living.NOW
        with cls.machine.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',%s,%s)",
                (T, living.OKAFOR, OPENER,
                 story - timedelta(days=30),
                 story - timedelta(hours=1), story))
            for channel, endpoint in (("sms", living.EP[living.OKAFOR]),
                                      ("email", "okafor@example.edu")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                    (T, living.OKAFOR, channel, endpoint,
                     story - timedelta(hours=1), story))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.machine.close()
        for k, v in cls._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    # ── reads ────────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _tuple(self, card):
        return self._q("SELECT base, resolve, protect FROM spine.cards "
                       "WHERE tenant_id = %s AND card_id = %s", T, card)[0]

    def _release(self):
        return self._q("SELECT release_id FROM graph.releases "
                       "WHERE tenant_id = %s ORDER BY ratified_at DESC, "
                       "release_id DESC LIMIT 1", T)[0][0]

    def _checkpoints(self):
        return self._q("SELECT seq_from, seq_to FROM spine.checkpoints "
                       "WHERE tenant_id = %s ORDER BY seq_to", T)

    def _mind(self, release):
        # ponytail: the stub mind's shape, copied from
        # `test_verification.RideBack._mind` and cut to the one card (no
        # per-card keying); a shared stub is the upgrade if more stories
        # walk the seeded campus.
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
                # No "u5": the pipeline skips it before any dispatch at
                # these bytes (`STEPS_WITHOUT_AN_INPUT`), so an answer here
                # would be dead code.
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, card_so_far, **_kw:
                f"prompt for {step} :: {card_id}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    def _beat(self, mind=None, sign=None, ca=None):
        wire = living.FakeWire()
        out = worker.beat(self.machine, tenant_id=T, adapter=wire,
                          understanding=mind, sign=sign, trusted_ca_pem=ca,
                          window_at=None, now=living.NOW)
        return out, wire

    # ── THE STORY ────────────────────────────────────────────────────────
    def test_the_ENTRANCE_OPENER_is_REPORTED_by_WEB_and_ENDS_RESOLVED_by_ROUTES_and_BEATS_alone(  # noqa: E501
            self):
        # ── (a) THE BELT, then A FRESH TENANT: no card, no card-bearing
        # event, no checkpoint.
        # The positive control: one write through the story's connection.
        # `AND false` matches no row, so it cannot change a row even with
        # the belt off; it is built from a spine table, the tenant
        # predicate and `false`, and the database must refuse it as a write.
        with self.assertRaises(
                psycopg.errors.ReadOnlySqlTransaction,
                msg="the story's connection can write after the fixture"):
            self.conn.execute("DELETE FROM spine.cards WHERE tenant_id = %s "
                              "AND false", (T,))
        self.assertEqual(self._checkpoints(), [],
                         "the tenant is not fresh: a checkpoint exists "
                         "before the story")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    T)[0][0], 0,
            "the tenant is not fresh: a card exists before the story")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.events WHERE tenant_id = %s "
                    "AND card_id IS NOT NULL", T)[0][0], 0,
            "the tenant is not fresh: a card-bearing event exists before "
            "the story")
        release = self._release()

        # ── (b) A MEMBER REPORTS BY WEB; BEAT 1 UNDERSTANDS, ROUTES, DRAFTS.
        r = self.client.post("/api/reports", json={
            "reporter_ref": REPORTER, "content_text": TEXT})
        self.assertEqual(r.status_code, 200,
                         f"the web report was refused: {r.text}")
        self.assertEqual(r.json()["disposition"], "admitted",
                         f"the web report was not admitted: {r.text}")
        card = r.json()["card_id"]
        out, _wire = self._beat(mind=self._mind(release))
        self.assertEqual(out["errors"], {},
                         f"the understanding beat refused: {out}")
        routes = self._q(
            "SELECT payload FROM spine.events WHERE tenant_id = %s AND "
            "card_id = %s AND literal = 'route.resolved'", T, card)
        self.assertEqual(len(routes), 1, "not exactly one route.resolved "
                                         f"event on the card: {routes}")
        [(route,)] = routes
        self.assertEqual(
            (route.get("issue_class"), route.get("owner_ref")),
            ("access.entrance", DOORS),
            f"the card was not routed on access.entrance to {DOORS}: "
            f"{route}")
        drafts = self._q("SELECT notice_id::text, state FROM spine.notices "
                         "WHERE tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual([s for _n, s in drafts], ["draft"],
                         f"not exactly one notice was drafted: {drafts}")
        notice = drafts[0][0]

        # ── (c) PROTECT BY THE PRODUCT: approve, send, the notice ends.
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the people who use this "
                                             "entrance must be told"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's approval was refused: {r.text}")
        out, wire = self._beat()
        self.assertEqual(out["errors"], {}, f"the send beat refused: {out}")
        self.assertEqual(wire.sent, [living.EP[living.OKAFOR]],
                         "the send beat did not reach the one audience "
                         "member over the fake wire")
        self.assertNotEqual(self._tuple(card)[2], "protect_complete",
                            "the protect axis completed before the notice "
                            "ended")
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the opener works again and "
                                             "the notice is over"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's notice resolve was refused: {r.text}")
        self.assertEqual(self._tuple(card)[2], "protect_complete",
                         "the protect axis was not moved by the notice's "
                         "honest end")
        self.assertEqual(
            {s for (s,) in self._q("SELECT status FROM spine.audiences "
                                   "WHERE tenant_id = %s AND card_id = %s",
                                   T, card)}, {"served"},
            "an audience row is not served after the notice ended")

        # ── (d) THE CONSOLE CLOSE: assign, acknowledge, close `done`.
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200,
                         f"the assignment was refused: {r.text}")
        r = self.client.post(
            f"/api/console/assignments/{r.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(r.status_code, 200,
                         f"the acknowledgement was refused: {r.text}")
        self.assertNotEqual(self._tuple(card)[1], "work_done",
                            "the work was done before anyone closed it")
        wos = self._q("SELECT wo_id::text FROM spine.work_orders WHERE "
                      "tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual(len(wos), 1, "not exactly one work order on the "
                                      f"card: {wos}")
        [(wo,)] = wos
        r = self.client.post(f"/api/console/work-orders/{wo}/close",
                             json={"cause": "done"})
        self.assertEqual(r.status_code, 200,
                         f"the console's close was refused: {r.text}")
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"),
                         "the console's close did not finish the work")

        # ── (e) THE CLOCKS: at least one open clock on the card, and every
        # one answered. Only non-empty is asserted, not which kinds open.
        answered = []
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] == card:
                answered.append(task.get("kind"))
                r = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(r.status_code, 200,
                                 f"a clock's answer was refused: {r.text}")
        self.assertTrue(answered, "no open clock on the card was answered: "
                                  "leg (e) walked nothing")
        self.assertEqual(
            [t for t in self.client.get("/api/console/stale").json()["tasks"]
             if t["card_id"] == card], [],
            "an open clock remains on the card after every one was answered")

        # ── (f) THE WEAKENING: the seat attests; a web reporter cannot be
        # asked at these bytes, so it is accepted only as the recorded
        # weakening of the leaf's class.
        r = self.client.post(
            f"/api/console/cards/{card}/attest-verification",
            json={"reason_code": REASON_CODE,
                  "evidence": "the seat opened the Aspen west door with the "
                              "opener five times; it opens every time",
                  "override_reason": "a web reporter cannot be asked "
                                     "whether the fix held; the seat "
                                     "checked the opener by hand"})
        self.assertEqual(r.status_code, 200,
                         f"the seat's attestation was refused: {r.text}")
        self.assertEqual(self._tuple(card)[:2], ("active", "verified_resolved"),
                         "the attestation did not verify the work")
        self.assertEqual(
            [(p.get("override") or {}).get("old") for lit, p in self._q(
                "SELECT literal, payload FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s ORDER BY created_at, "
                "staging_seq", T, card)
             if lit == "verification.class_selected"
             and p.get("class") == "operator_attestation"],
            ["reporter_ride_back"],
            "the attestation was not the recorded weakening of "
            "reporter_ride_back")

        # ── (g) THE ENDING: one beat with the local test authority.
        sign, ca, ca_path = self._authority()
        self.assertEqual(self._checkpoints(), [],
                         "the card was re-anchored before its ending")
        out, _wire = self._beat(sign=sign, ca=ca)
        self.assertEqual(out["errors"], {},
                         f"the ending beat refused: {out}")
        self.assertEqual(out["terminal"],
                         {"resolved": 1, "returned": 0, "held": []},
                         "the ending beat did not resolve exactly this card")
        self.assertEqual(self._tuple(card),
                         ("resolved", "verified_resolved", "protect_complete"),
                         f"the ending beat did not resolve the card: {out}")
        # The ending beat writes K_CHECKPOINTS rows (measured), and each
        # row's first and last seq are events of this card.
        ended = self._checkpoints()
        seqs = [s for (s,) in self._q(
            "SELECT seq FROM spine.events WHERE tenant_id = %s AND "
            "card_id = %s ORDER BY seq", T, card)]
        self.assertEqual(
            [(f in seqs and t in seqs) for f, t in ended],
            [True] * K_CHECKPOINTS,
            f"the ending did not anchor exactly this card's events "
            f"{K_CHECKPOINTS} time(s): checkpoints {ended}, card seqs {seqs}")

        # ── (h) THE STRANGER: the route's export, GREEN in another process,
        # carries this card's story in order.
        events = [e for e in self._skeptic(card, ca_path)
                  if e["card_id"] == card]
        self.assertEqual(self._checkpoints(), ended,
                         "a checkpoint was written after the ending")
        human = ("human", SEAT)
        steps = [
            ("report.received",
             lambda e: (e["actor_type"], e["actor_ref"])
             == ("human", REPORTER)),
            ("route.resolved", lambda e: True),
            ("notice.approved",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("notice.resolved",
             lambda e: (e["actor_type"], e["actor_ref"]) == human),
            ("workorder.closed",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("cause") == "done"),
            ("verification.class_selected",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("class") == "operator_attestation"
             and e["payload"].get("override", {}).get("old")
             == "reporter_ride_back"),
            ("verification.confirmed",
             lambda e: (e["actor_type"], e["actor_ref"]) == human
             and e["payload"].get("reason_code") == REASON_CODE),
            ("card.proof_finalized",
             lambda e: (e["actor_type"], e["actor_ref"])
             == ("system_job", "worker.terminal")),
        ]
        self.assertEqual(events[0]["literal"], "report.received",
                         "the verified chain does not open this card with "
                         "its report")
        rest = events
        for literal, holds in steps:
            hits = [i for i, e in enumerate(rest)
                    if e["literal"] == literal and holds(e)]
            self.assertTrue(
                hits, f"the verified chain does not carry {literal!r} as "
                      f"this story's act AFTER the acts before it: "
                      f"{[(e['literal'], e['actor_type'], e['actor_ref']) for e in events]}")  # noqa: E501
            rest = rest[hits[0] + 1:]

    # ── THE TOOTH: what a text check over this file can confine ─────────
    def test_the_TOOTH_no_relayed_close_or_anchoring_name_no_other_lender_no_writable_connection_but_the_beats(  # noqa: E501
            self):
        # It reads identifiers and string constants only; a name built at
        # run time passes it. No SQL-verb text check: every SQL string here
        # goes to the read-only story connection (the database refuses a
        # write) or to the machine connection (confined below), so one
        # would add no reach. `read[_]only` names both session switches
        # (`default_transaction_` and `transaction_` + that word) in SET,
        # RESET, set_config, libpq options and psycopg's attribute;
        # `read\s+write` names every transaction-mode clause (BEGIN, START
        # TRANSACTION, SET TRANSACTION, SET SESSION CHARACTERISTICS). RESET
        # ALL leaves the session read-only (measured: the write after it is
        # refused). The brackets and `\s` keep the pattern from matching
        # itself.
        switch = re.compile(r"read[_]only|read\s+write", re.I)
        tree = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
        up = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
        home = {}
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef):
                home.update({n: fn.name for n in ast.walk(fn) if n not in home})
        for n in ast.walk(tree):
            fn, at = home.get(n), getattr(n, "lineno", "?")
            ids = ({n.id} if isinstance(n, ast.Name)
                   else {n.attr} if isinstance(n, ast.Attribute)
                   else {n.arg} if isinstance(n, ast.keyword) and n.arg
                   else {n.asname, *n.name.split(".")} - {None}
                   if isinstance(n, ast.alias) else set())
            self.assertFalse(ids & {"record_poll", "checkpoint_card"},
                             f"names: a relayed close or an anchoring name "
                             f"is back at line {at}: {ids}")
            if "LivingLoop" in ids:
                self.assertIn(getattr(up[n], "attr", None),
                              {"_sign_in", "_authority", "_skeptic"},
                              f"lenders: a LivingLoop lender outside the "
                              f"allow-list at line {at}")
            if "machine" in ids:
                self.assertIn(fn, {"setUpClass", "tearDownClass", "_beat"},
                              f"machine: the writable connection is used "
                              f"outside the fixture and the beat at line {at}")
            if "connect" in ids:
                self.assertIn(fn, {"setUpClass", "_mind"},
                              f"connect: a connection is opened outside the "
                              f"fixture and the health factory at line {at}")
            text = ids | ({n.value} if isinstance(n, ast.Constant)
                          and isinstance(n.value, str) else set())
            if fn != "setUpClass":
                self.assertFalse([t for t in text if switch.search(t)],
                                 f"switch: a way out of read-only is written "
                                 f"outside the fixture at line {at}")
