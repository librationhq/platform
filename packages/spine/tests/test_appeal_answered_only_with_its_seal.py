"""AN APPEAL BECOMES ANSWERED ONLY WITH ITS SEALED ANSWER, NEVER BY A WRITE
TO ITS ROW ALONE (issue #696; the cure of the mark #634's attack left on
`test_appeal_clock_attack.AnswerWrittenByTheRole`).

A person who says a decision about her was wrong is owed an answer from a
named human. On main the application's own database role (and any code
running as the owner) could mark her appeal answered by writing its row
alone: no human's answer was sealed, every seat's list dropped her, her
escalation and her page stopped, and her receipt page failed. The schema now
refuses it (`db/migrations/*_an_appeal_is_answered_with_its_seal.sql`): at
commit, an appeal that became answered has exactly one `appeal.answered` of
its campus naming it, matching it, and the converse.

THE WAYS IT CAN FAIL, each driven below (R = the receiving side, A/B/C =
the three tables, F = the failure modes, S = the stored rows):
  R1  the role's direct write: refused, and she is still listed, paged and
      shown unanswered; then the holder's answer through the route ends it;
  A   a guard that refuses too much: every outcome of the live CHECK,
      answered through the route where lawful, lands with one act;
  B   each match field: one row where only that field differs, refused;
  C   each state of the live CHECK: answered from it without its act,
      refused; with it, admitted;
  F1  replica mode; F2 an INSERT born answered; F3 COPY, in one transaction
      and in two, and one writable-CTE statement; F4 an act alone, committed
      on its own; F5 SET CONSTRAINTS ALL IMMEDIATE; F6 the session's campus
      switched before commit; F7 a savepoint rolled back over the act, and
      over the row; F8 a lawful answer inside an outer transaction, and its
      rollback; F9 two answers at once, and a forged act racing the answer,
      each held open by a lock seen waiting; F10 a retry after a lost reply;
      F11 the answering seat deactivated between its lock and its commit
      (the orchestrator's amendment: accepted); F12 a TRUNCATE in the same
      transaction as an opened appeal, a staged notice or an answered
      appeal's rewritten route: still refused by 0112's and 0131's guards
      by name; F13 two appeals answered in one transaction, each judged on
      its own;
  S   the migration's own check over stored rows: refused by counts, every
      campus read, and refused for a role that cannot read them all.

Every witness drives a public entry (the reports door, the console's routes
in a signed-in fictional seat's session, the worker's beat, her page read
with only her receipt) or writes the schema itself as the role that would
(a real login of the application's role on this test database only, or the
owner). No clock is read by the guard; no test sleeps to hold a state: a
held lock, seen waiting, does. Every identity, campus and seat is fictional.
"""
import json
import pathlib
import re
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_appeal_clock as clock  # noqa: E402
from packages.spine.tests.test_appeal_holder_answers import (  # noqa: E402
    _client, _result, _run, _waiters)
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_texts)

T1, T2, T2_SEAT = clock.T1, clock.T2, clock.T2_SEAT
SEAT, ONCALL, PW = clock.SEAT, clock.ONCALL, clock.PW
OKAFOR = "r-okafor"
REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS = REPO / "db" / "migrations"
DAYLIGHT = lambda now: "business_hours"  # noqa: E731
REASON = "Fictional: the notice log shows it reached her building."
POLICY = "retention/v0:answered-with-its-seal (fictional)"
MARK = "DRAFT — not seated"

# ── the words, written out (never read from the product) ─────────────────
HELD = "You said this was wrong. A named human holds that."
#: her page's line for each answer (ruling 263's sentences), by outcome. A
#: value the live CHECK gains fails table A until its row is written here.
SAID = {
    "covered": "Answered: you were covered. The person who checked found "
               "that our notice did reach you.",
    "should_have_been": "Answered: you should have been covered, and a "
                        "correction follows. The person who checked found "
                        "that you should have been told, and that we did "
                        "not tell you.",
    "correctly_not_covered": "Answered: you were correctly not covered. The "
                             "person who checked found the problem was not "
                             "where you were, so no notice went to you.",
    "record_expired": f"Answered: the record has expired under {POLICY}. We "
                      "no longer keep the record that would show what "
                      "happened, so we cannot say more than this.",
    "handling_stands": "Answered: the way your report was handled was right. "
                       "The person who checked what you said found that "
                       "your report had been handled correctly.",
    "handling_was_wrong": "Answered: the way your report was handled was "
                          "wrong. The person who checked what you said found "
                          "that your report had been handled wrongly.",
}
#: where each answer is lawful: a contest of her report, a question with no
#: object (`appeal.answer_appeal`'s refusals decide; a handling answer is a
#: contest's alone, and "was wrong" only once her report is reopened)
KINDS = {
    "covered": ("contest", "question"),
    "should_have_been": ("contest", "question"),
    "correctly_not_covered": ("contest", "question"),
    "record_expired": ("contest", "question"),
    "handling_stands": ("contest",),
    "handling_was_wrong": ("reopened contest",),
}
#: 0112's refusal of a TRUNCATE, whole
NOT_TRUNCATABLE = ("the appeals table is the covenant's human appeal (E5.3 "
                   "floor 3: none can remove it) and is not truncatable — "
                   "TRUNCATE is every removal at once.")
BARE = ("UPDATE spine.appeals SET state = 'answered', answer_class = %s, "
        "answered_by = %s WHERE tenant_id = %s AND appeal_id = %s")
STAGE = ("INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
         "payload) VALUES (%s, %s, 'appeal.answered', %s)")


def _refusal(appeal_id):
    """The guard's refusal, whole: its function's name and the appeal's id,
    and nothing of her, her receipt or a seat's reason."""
    return ("an_appeal_is_answered_with_its_seal: an appeal is answered "
            "only together with its one appeal.answered, staged in the same "
            "transaction by the seat of its campus that answered it, and "
            f"that act only with its answer. appeal_id={appeal_id}")


def _stored(rows, acts):
    """The migration's refusal over stored rows, whole: counts only."""
    return (f"0153 does not apply over these records: {rows} answered "
            f"appeals lack their one matching appeal.answered, and {acts} "
            "appeal.answered lack their answered appeal")


class _Seal(clock._Walks):
    """The fictional campus (`test_appeal_clock`'s, with its on-call) and a
    second campus with one seat, on the class's own database."""

    _app_login = clock.AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        clock._open_campus(cls)
        clock._second_campus(cls)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, "
                "'fictional-subject', 'notice_delivery', %s, now() + "
                "interval '1 day')", (T1, POLICY))

    # ── fixtures ─────────────────────────────────────────────────────────
    def _owner(self, autocommit=True):
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        if not autocommit:
            conn.commit()
        return conn

    def _card(self, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id::text", (tenant,))
            card = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        return card

    def _appeal(self, tag, *, state="routed", card=True):
        """An appeal row as the store keeps one: held by the on-call when
        routed, on a card of its own unless `card` is False."""
        card_id = self._card() if card else None
        aid = str(uuid.uuid4())
        self._q("INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES (%s, %s, %s, "
                "%s, %s, %s, %s)", aid, T1, card_id, f"{tag}@example.edu",
                json.dumps({"uncovered_claim": {
                    "description": f"Fictional: {tag}.", "where": None,
                    "when": None}}),
                state, ONCALL if state == "routed" else None)
        return aid, card_id

    @staticmethod
    def _payload(aid, by, outcome="covered"):
        return {"appeal_id": aid, "outcome": outcome, "reason": REASON,
                **({"policy": POLICY} if outcome == "record_expired" else {}),
                "_actor": {"type": "human", "ref": by}}

    def _stage(self, conn, tenant, card, payload):
        conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                     (tenant,))
        conn.execute(STAGE, (tenant, card, json.dumps(payload)))
        conn.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))

    def _write(self, conn, aid, *, outcome="covered", by=ONCALL, acts=()):
        """The row answered and each act in `acts` ((tenant, card, payload))
        staged after it, in ONE transaction on `conn`."""
        with conn.transaction():
            conn.execute(BARE, (outcome, by, T1, aid))
            for tenant, card, payload in acts:
                self._stage(conn, tenant, card, payload)

    def _refused(self, write, aid):
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            write()
        self.assertEqual(caught.exception.diag.message_primary,
                         _refusal(aid))
        return caught.exception

    def _row(self, aid):
        return self._q("SELECT state, routed_to, answer_class, answered_by "
                       "FROM spine.appeals WHERE appeal_id = %s", aid)

    def _acts(self, aid):
        """Every `appeal.answered` naming `aid`, in every campus."""
        return [(t, c, p) for t, c, p in self._q(
            "SELECT tenant_id::text, card_id::text, payload FROM "
            "spine.event_staging WHERE literal = 'appeal.answered' "
            "AND lower(payload->>'appeal_id') = %s "
            "ORDER BY created_at, staging_seq", aid)]

    def _untouched(self, aid, state="routed", routed_to=ONCALL):
        self.assertEqual(self._row(aid), [(state, routed_to, None, None)],
                         "a refused write changed her appeal")
        self.assertEqual(self._acts(aid), [], "a refused write staged an act")

    def _answered(self, aid, card, by=ONCALL, outcome="covered",
                  routed_to=ONCALL):
        self.assertEqual(self._row(aid),
                         [("answered", routed_to, outcome, by)])
        self.assertEqual(self._acts(aid),
                         [(T1, card, self._payload(aid, by, outcome))])

    def _holder(self, aid):
        return self._q("SELECT routed_to FROM spine.appeals WHERE "
                       "appeal_id = %s", aid)[0][0]

    def _post_as(self, handle, path, body):
        self._sign_in(handle)
        r = self.client.post(path, json=body)
        self.client.cookies.clear()
        return r

    def _open_for(self, handle):
        """The appeal ids `handle`'s own session lists as open."""
        self._sign_in(handle)
        r = self.client.get("/api/console/appeals")
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        return [a["appeal_id"] for a in r.json()["appeals"]]

    def _live(self, constraint):
        """The values of a CHECK on spine.appeals, read from the catalog."""
        [(definition,)] = self._q(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
            "conname = %s AND conrelid = 'spine.appeals'::regclass",
            constraint)
        return tuple(re.findall(r"'([^']*)'", definition))


class TheRoleCannotAnswerHer(_Seal):
    """R1 and the three tables."""

    def _kept(self, aid):
        """Everything a refused write could move: her row whole, every
        staged act naming her, her clock, and the seat's listing of her."""
        return (
            self._q("SELECT to_jsonb(a) FROM spine.appeals a "
                    "WHERE appeal_id = %s", aid),
            self._q("SELECT staging_id, literal, payload, created_at, folded "
                    "FROM spine.event_staging WHERE payload->>'appeal_id' = "
                    "%s ORDER BY staging_seq", aid),
            self._clock(aid),
            [(t["kind"], t.get("appeal_id"), t.get("card_id"))
             for t in self._mine(aid)])

    def test_R1_the_role_s_direct_write_is_refused_and_she_stays_listed_paged_and_unanswered_until_the_holder_answers(self):  # noqa: E501
        app = self._app_login()
        self.assertEqual(self._beat()["errors"], {})   # page every backlog
        mine = self._report("r1-direct")
        aid = self._contest(mine, "Fictionally, nobody told me the hall "
                                  "was dark.")["appeal_id"]
        holder = self._holder(aid)
        self.assertEqual(holder, ONCALL, "fixture: not held by the on-call")
        self._age(aid)
        self.assertEqual(self._beat(window=DAYLIGHT)["errors"], {})
        self.assertEqual(len(self._mine(aid)), 1, "fixture: not escalated")
        self.assertEqual(self._pages(aid), [], "fixture: paged in daylight")
        before, page = self._kept(aid), self._her_page(mine["receipt"])
        self.assertIn(f"{HELD} {MARK}", _page_texts(page))
        with self.assertRaises(psycopg.errors.CheckViolation,
                               msg="the application's role answered her "
                                   "appeal by writing its row alone"
                               ) as refused:
            app.execute(BARE, ("covered", holder, T1, aid))
        self.assertEqual(refused.exception.diag.message_primary,
                         _refusal(aid))
        self.assertEqual(refused.exception.diag.constraint_name,
                         "an_appeal_answered_has_its_seal")
        for kept in ("r1-direct", "nobody told me", "hall", mine["receipt"],
                     mine["receipt"][:8]):
            self.assertNotIn(kept, str(refused.exception),
                             "the refusal carries her words or her receipt")
        self.assertEqual(self._kept(aid), before, "a refused write moved her")
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refused write")
        self.assertIn(aid, self._open_for(holder),
                      "the holder's list dropped her")
        wire = clock.FakeWire()
        self.assertEqual(self._beat(wire)["errors"], {})
        [paged] = self._pages(aid)
        self.assertEqual([s[0] for s in wire.sent if f"(ref {paged})" in s[1]],
                         [clock.EP_ONCALL], "the page lane did not page her")
        # the holder answers through the route: one act, her answer, and her
        # escalation ends
        r = self._answer(aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._acts(aid), [(T1, mine["card_id"], {
            "appeal_id": aid, "outcome": "covered",
            "reason": "Fictional: the notice reached her building.",
            "_actor": {"type": "human", "ref": holder}})])
        self.assertIn(f"{HELD} {SAID['covered']} {MARK}",
                      _page_texts(self._her_page(mine["receipt"])))
        self.assertEqual(self._mine(aid), [], "her escalation did not end")
        self.assertNotIn(aid, self._open_for(holder))

    # ── table A: the lawful side, every outcome ──────────────────────────
    def _lawful_case(self, tag, kind):
        """(her receipt, the appeal, its card or None for a question)."""
        if kind == "question":
            asked = self._unanchored(f"{tag}@example.edu",
                                     f"Fictionally, nobody told me about "
                                     f"{tag}.", where=f"{tag} annex")
            return asked["receipt"], asked["appeal_id"], asked["card_id"]
        mine = self._report(tag)
        if kind == "reopened contest":
            r = self._post_as(SEAT, f"/api/console/cards/{mine['card_id']}"
                              "/not-campus",
                              {"reason": "Fictional: the lights are the "
                                         "city's."})
            self.assertEqual(r.status_code, 200, r.text)
        aid = self._contest(mine, f"Fictionally, {tag} was wrong.")[
            "appeal_id"]
        if kind == "reopened contest":
            r = self._post_as(self._holder(aid),
                              f"/api/console/cards/{mine['card_id']}/reopen",
                              {"reason": "Fictional: the lights were the "
                                         "hall's own after all."})
            self.assertEqual(r.status_code, 200, r.text)
        return mine["receipt"], aid, mine["card_id"]

    def test_A_every_outcome_of_the_live_check_answered_through_the_route_lands_with_one_act(self):  # noqa: E501
        live = self._live("appeals_answer_class_check")
        self.assertEqual(sorted(live), sorted(SAID),
                         "an answer the CHECK admits has no row here: decide "
                         "where it is lawful and what her page says")
        for outcome in live:
            for kind in KINDS[outcome]:
                with self.subTest(outcome=outcome, kind=kind):
                    tag = f"a-{outcome}-{kind}".replace(" ", "-")
                    receipt, aid, card = self._lawful_case(tag, kind)
                    holder = self._holder(aid)
                    body = {"outcome": outcome, "reason": REASON}
                    if outcome == "record_expired":
                        body["policy"] = POLICY
                    elif kind == "question":
                        body["checked_cards"] = []
                    r = self._post_as(
                        holder, f"/api/console/appeals/{aid}/answer", body)
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json(), {"appeal_id": aid,
                                                "outcome": outcome,
                                                "answered_by": holder})
                    payload = {k: v for k, v in body.items()}
                    payload.update(appeal_id=aid, _actor={
                        "type": "human", "ref": holder})
                    self.assertEqual(self._acts(aid), [(T1, card, payload)])
                    self.assertEqual(self._row(aid), [
                        ("answered", holder, outcome, holder)])
                    self.assertIn(f"{HELD} {SAID[outcome]} {MARK}",
                                  _page_texts(self._her_page(receipt)))

    # ── table B: one field differs, refused ──────────────────────────────
    def test_B_an_act_that_differs_from_its_answer_in_ONE_thing_is_refused_with_nothing_written(self):  # noqa: E501
        """As the owner, which row security does not narrow: each filter
        is the guard's own. Each row writes the answer, then its act(s), in
        one transaction; only the named field differs from the lawful row
        (the last), which is admitted."""
        other, _ = self._appeal("b-other-appeal")

        def act(aid, mine, outcome="covered", **change):
            payload = self._payload(aid, ONCALL, outcome)
            payload.update(change.pop("payload", {}))
            for key in change.pop("drop", ()):
                payload.pop(key)
            return (change.get("tenant", T1), change.get("card", mine),
                    payload)

        rows = {
            "campus": lambda aid, card: dict(
                acts=[act(aid, card, tenant=T2)]),
            "card": lambda aid, card: dict(
                acts=[act(aid, card, card=self._card())]),
            "appeal": lambda aid, card: dict(
                acts=[act(aid, card, payload={"appeal_id": other})]),
            "appeal id in upper case": lambda aid, card: dict(
                acts=[act(aid, card, payload={"appeal_id": aid.upper()})]),
            "outcome": lambda aid, card: dict(
                acts=[act(aid, card,
                          payload={"outcome": "should_have_been"})]),
            "a policy on another outcome": lambda aid, card: dict(
                acts=[act(aid, card, payload={"policy": POLICY})]),
            "record-expired without its policy": lambda aid, card: dict(
                outcome="record_expired",
                acts=[act(aid, card, "record_expired", drop=("policy",))]),
            "a machine's actor": lambda aid, card: dict(
                acts=[act(aid, card, payload={"_actor": {
                    "type": "system_job", "ref": ONCALL}})]),
            "an actor with a third key": lambda aid, card: dict(
                acts=[act(aid, card, payload={"_actor": {
                    "type": "human", "ref": ONCALL, "via": "console"}})]),
            "another seat's name on the act": lambda aid, card: dict(
                acts=[act(aid, card, payload={"_actor": {
                    "type": "human", "ref": SEAT}})]),
            "a name that is no seat": lambda aid, card: dict(
                by="nobody-at-this-desk",
                acts=[act(aid, card, payload={"_actor": {
                    "type": "human", "ref": "nobody-at-this-desk"}})]),
            "a seat of another campus": lambda aid, card: dict(
                by=T2_SEAT,
                acts=[act(aid, card, payload={"_actor": {
                    "type": "human", "ref": T2_SEAT}})]),
            "no act": lambda aid, card: dict(acts=[]),
            "two acts": lambda aid, card: dict(
                acts=[act(aid, card), act(aid, card)]),
        }
        for name, make in rows.items():
            with self.subTest(differs=name):
                aid, card = self._appeal(f"b-{name}".replace(" ", "-"))
                spec = make(aid, card)
                self._refused(lambda: self._write(
                    self.conn, aid, outcome=spec.get("outcome", "covered"),
                    by=spec.get("by", ONCALL), acts=spec["acts"]), aid)
                self._untouched(aid)
        with self.subTest(differs="her appeal has no card"):
            aid, _ = self._appeal("b-no-card", card=False)
            self._refused(lambda: self._write(
                self.conn, aid, acts=[act(aid, None)]), aid)
            self._untouched(aid)
        # (round two, on main 015b92fd: a guard that judged only an appeal
        # with a card passed every row above, since each of them stages an
        # act and the act's own guard refused it; this is the floors' leg's
        # own write, the row of an appeal with no card answered alone)
        with self.subTest(differs="her appeal has no card, and no act"):
            aid, _ = self._appeal("b-no-card-bare", card=False)
            self._refused(lambda: self._write(self.conn, aid, acts=[]), aid)
            self._untouched(aid)
        self._untouched(other)
        with self.subTest(differs="nothing: the lawful row"):
            aid, card = self._appeal("b-lawful")
            self._write(self.conn, aid, acts=[act(aid, card)])
            self._answered(aid, card)

    # ── table C: each state of the live CHECK ────────────────────────────
    def test_C_from_every_state_of_the_live_check_the_role_answers_only_with_its_act(self):  # noqa: E501
        app = self._app_login()
        live = self._live("appeals_state_check")
        moved = {"opened": True, "routed": True, "answered": False}
        self.assertEqual(sorted(live), sorted(moved),
                         "a state the CHECK admits has no row here: decide "
                         "whether answering from it is judged")
        for state in live:
            with self.subTest(state=state, act=False):
                if moved[state]:
                    aid, card = self._appeal(f"c-{state}-bare", state=state)
                    routed = ONCALL if state == "routed" else None
                    self._refused(lambda: self._write(app, aid), aid)
                    self._untouched(aid, state, routed)
                else:
                    # an answered appeal is judged once: a later write of its
                    # route queues nothing and keeps its answer
                    aid, card = self._appeal("c-answered-rerouted")
                    self._write(app, aid, acts=[(T1, card, self._payload(
                        aid, ONCALL))])
                    with app.transaction():
                        app.execute("UPDATE spine.appeals SET routed_to = %s "
                                    "WHERE tenant_id = %s AND appeal_id = %s",
                                    (OKAFOR, T1, aid))
                    self._answered(aid, card, routed_to=OKAFOR)
            if moved[state]:
                with self.subTest(state=state, act=True):
                    aid, card = self._appeal(f"c-{state}-lawful",
                                             state=state)
                    self._write(app, aid, acts=[(T1, card, self._payload(
                        aid, ONCALL))])
                    self._answered(aid, card, routed_to=(
                        ONCALL if state == "routed" else None))


class TheGuardHoldsEveryRoute(_Seal):
    """The failure modes F1 to F12, and the stored rows (S)."""

    def test_F1_replica_mode_does_not_walk_through(self):
        aid, _ = self._appeal("f1-replica")

        def write():
            with self.conn.transaction():
                self.conn.execute("SET LOCAL session_replication_role = "
                                  "replica")
                self.conn.execute(BARE, ("covered", ONCALL, T1, aid))
        self._refused(write, aid)
        self._untouched(aid)

    def _born(self, conn, aid, card, by=ONCALL):
        conn.execute(
            "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
            "opened_by, concerns, state, routed_to, answer_class, "
            "answered_by) VALUES (%s, %s, %s, 'f2-born@example.edu', "
            "'{\"uncovered_claim\": {}}', 'answered', %s, 'covered', %s)",
            (aid, T1, card, by, by))

    def test_F2_an_appeal_born_answered_needs_its_act_in_the_same_transaction(self):  # noqa: E501
        app = self._app_login()
        aid, card = str(uuid.uuid4()), self._card()
        self._refused(lambda: self._born(app, aid, card), aid)
        self.assertEqual(self._row(aid), [], "a bare answered appeal landed")
        with self.conn.transaction():
            self._born(self.conn, aid, card)
            self._stage(self.conn, T1, card, self._payload(aid, ONCALL))
        self._answered(aid, card)

    def test_F3_COPY_and_one_writable_CTE_statement_are_judged_alike(self):
        cols = ("appeal_id, tenant_id, card_id, opened_by, concerns, state, "
                "routed_to, answer_class, answered_by")

        def copy_row(cur, aid, card):
            with cur.copy(f"COPY spine.appeals ({cols}) FROM STDIN") as cp:
                cp.write_row((aid, T1, card, "f3-copy@example.edu",
                              '{"uncovered_claim": {}}', "answered", ONCALL,
                              "covered", ONCALL))

        def copy_act(cur, aid, card):
            with cur.copy("COPY spine.event_staging (tenant_id, card_id, "
                          "literal, payload) FROM STDIN") as cp:
                cp.write_row((T1, card, "appeal.answered",
                              json.dumps(self._payload(aid, ONCALL))))
        with self.subTest(copy="both, one transaction"):
            aid, card = str(uuid.uuid4()), self._card()
            with self.conn.transaction(), self.conn.cursor() as cur:
                copy_row(cur, aid, card)
                copy_act(cur, aid, card)
            self._answered(aid, card)
        with self.subTest(copy="two transactions"):
            aid, card = str(uuid.uuid4()), self._card()

            def first():
                with self.conn.transaction(), self.conn.cursor() as cur:
                    copy_row(cur, aid, card)

            def second():
                with self.conn.transaction(), self.conn.cursor() as cur:
                    copy_act(cur, aid, card)
            self._refused(first, aid)
            self._refused(second, aid)
            self.assertEqual((self._row(aid), self._acts(aid)), ([], []))
        cte = ("WITH answered AS (UPDATE spine.appeals SET state = "
               "'answered', answer_class = 'covered', answered_by = %s WHERE "
               "tenant_id = %s AND appeal_id = %s RETURNING tenant_id, "
               "card_id, appeal_id) INSERT INTO spine.event_staging "
               "(tenant_id, card_id, literal, payload) SELECT tenant_id, "
               "card_id, 'appeal.answered', jsonb_build_object('appeal_id', "
               "appeal_id::text, 'outcome', %s::text, 'reason', %s::text, "
               "'_actor', jsonb_build_object('type', 'human', 'ref', "
               "%s::text)) FROM answered")
        with self.subTest(cte="matching"):
            aid, card = self._appeal("f3-cte")
            self.conn.execute(cte, (ONCALL, T1, aid, "covered", REASON,
                                    ONCALL))
            self._answered(aid, card)
        with self.subTest(cte="another outcome on the act"):
            aid, card = self._appeal("f3-cte-other")
            self._refused(lambda: self.conn.execute(cte, (
                ONCALL, T1, aid, "should_have_been", REASON, ONCALL)), aid)
            self._untouched(aid)

    def test_F4_an_act_staged_on_its_own_is_refused_at_its_own_commit(self):
        aid, card = self._appeal("f4-alone")
        self._refused(lambda: self.conn.execute(STAGE, (
            T1, card, json.dumps(self._payload(aid, ONCALL)))), aid)
        self._untouched(aid)
        # and so a later bare write has nothing to stand on
        self._refused(lambda: self._write(self.conn, aid), aid)
        self._untouched(aid)
        # an act that matches a row carrying an answer's columns, while the
        # row is not answered (0004's CHECK binds those columns only once it
        # is), is refused: the appeal it names must be answered at commit
        def unanswered():
            with self.conn.transaction():
                self.conn.execute(
                    "UPDATE spine.appeals SET answer_class = 'covered', "
                    "answered_by = %s WHERE tenant_id = %s AND "
                    "appeal_id = %s", (ONCALL, T1, aid))
                self._stage(self.conn, T1, card, self._payload(aid, ONCALL))
        self._refused(unanswered, aid)
        self._untouched(aid)
        # an act whose id is not an appeal's names none
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            self.conn.execute(STAGE, (T1, card, json.dumps(
                self._payload("not-an-appeal", ONCALL))))
        self.assertEqual(caught.exception.diag.message_primary,
                         _refusal("(not an appeal's id)"))

    def test_F5_SET_CONSTRAINTS_ALL_IMMEDIATE_refuses_at_the_statement(self):
        for name, statement in (
                ("a bare write", lambda aid, card: self.conn.execute(
                    BARE, ("covered", ONCALL, T1, aid))),
                ("a forged act", lambda aid, card: self.conn.execute(
                    STAGE, (T1, card, json.dumps(
                        self._payload(aid, ONCALL)))))):
            with self.subTest(before=name):
                aid, card = self._appeal(f"f5-{name}".replace(" ", "-"))
                reached = []

                def write():
                    with self.conn.transaction():
                        self.conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                        statement(aid, card)
                        reached.append("past the statement")
                self._refused(write, aid)
                self.assertEqual(reached, [], "refused only at commit")
                self._untouched(aid)

    def test_F6_a_session_switched_to_another_campus_before_commit_is_refused(self):  # noqa: E501
        app = self._app_login()
        aid, card = self._appeal("f6-switched")

        def write():
            with app.transaction():
                app.execute(BARE, ("covered", ONCALL, T1, aid))
                app.execute(STAGE, (T1, card, json.dumps(
                    self._payload(aid, ONCALL))))
                app.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T2,))
        self._refused(write, aid)
        self._untouched(aid)

    def test_F7_a_savepoint_rolled_back_over_the_act_or_over_the_row(self):
        aid, card = self._appeal("f7-act")

        def act_undone():
            with self.conn.transaction():
                self.conn.execute(BARE, ("covered", ONCALL, T1, aid))
                with self.conn.transaction():
                    self._stage(self.conn, T1, card,
                                self._payload(aid, ONCALL))
                    raise psycopg.Rollback()
        self._refused(act_undone, aid)
        self._untouched(aid)
        aid, card = self._appeal("f7-row")

        def row_undone():
            with self.conn.transaction():
                with self.conn.transaction():
                    self.conn.execute(BARE, ("covered", ONCALL, T1, aid))
                    raise psycopg.Rollback()
                self._stage(self.conn, T1, card, self._payload(aid, ONCALL))
        self._refused(row_undone, aid)
        self._untouched(aid)

    def _contested(self, tag):
        mine = self._report(tag)
        aid = self._contest(mine, f"Fictionally, {tag} was wrong.")[
            "appeal_id"]
        self.assertEqual(self._holder(aid), ONCALL, "fixture: not held")
        return mine, aid

    def test_F8_a_lawful_answer_inside_an_outer_transaction_lands_at_its_commit_and_never_on_its_rollback(self):  # noqa: E501
        seat = self._owner()
        mine, aid = self._contested("f8-outer")
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=ONCALL,
                                 outcome="covered", reason=REASON)
            self._untouched(aid)
        self._answered(aid, mine["card_id"])
        mine, aid = self._contested("f8-rolled-back")
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=ONCALL,
                                 outcome="covered", reason=REASON)
            raise psycopg.Rollback()
        self._untouched(aid)

    def test_F9_two_answers_at_once_leave_one_and_a_forged_act_waits_for_the_answer_then_is_refused(self):  # noqa: E501
        seat, other = self._owner(), _client()
        self.addCleanup(other.close)
        mine, aid = self._contested("f9-twice")

        def answer():
            other.post("/api/console/session/login",
                       json={"handle": ONCALL, "password": PW})
            return other.post(f"/api/console/appeals/{aid}/answer",
                              json={"outcome": "covered", "reason": REASON})
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=ONCALL,
                                 outcome="covered", reason=REASON)
            t, box = _run(answer)
            _waiters(self.conn, 1)
        r = _result(self, t, box)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(r.json()["detail"], appeal.ANSWERED_ALREADY)
        self._answered(aid, mine["card_id"])
        # a forged act, committed while the answer holds her lock, waits for
        # it and is then refused: the answer stands with its one act
        mine, aid = self._contested("f9-forged")
        forger = self._owner()

        def forge():
            forger.execute(STAGE, (T1, mine["card_id"], json.dumps(
                self._payload(aid, ONCALL))))
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=ONCALL,
                                 outcome="covered", reason=REASON)
            t, box = _run(forge)
            _waiters(self.conn, 1)
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            _result(self, t, box)
        self.assertEqual(caught.exception.diag.message_primary,
                         _refusal(aid))
        self._answered(aid, mine["card_id"])

    def test_F10_a_retry_after_a_lost_reply_is_409_and_one_act(self):
        mine, aid = self._contested("f10-retry")
        body = {"outcome": "covered", "reason": REASON}
        first = self._post_as(ONCALL, f"/api/console/appeals/{aid}/answer",
                              body)
        self.assertEqual(first.status_code, 200, first.text)
        again = self._post_as(ONCALL, f"/api/console/appeals/{aid}/answer",
                              body)
        self.assertEqual((again.status_code, again.json()["detail"]),
                         (409, appeal.ANSWERED_ALREADY))
        self._answered(aid, mine["card_id"])

    def test_F11_a_seat_deactivated_between_its_lock_and_its_commit_still_answered(self):  # noqa: E501
        """The orchestrator's amendment of 1 December 2026: the answering
        seat must be a seat of her campus, active or not."""
        seat = self._owner()
        mine, aid = self._contested("f11-left")

        def back():
            self._q("UPDATE spine.operators SET active = true WHERE "
                    "tenant_id = %s AND handle = %s", T1, ONCALL)
        self.addCleanup(back)
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=ONCALL,
                                 outcome="covered", reason=REASON)
            self._q("UPDATE spine.operators SET active = false WHERE "
                    "tenant_id = %s AND handle = %s", T1, ONCALL)
        back()
        self._answered(aid, mine["card_id"])

    def test_F12_a_TRUNCATE_after_an_unjudged_write_meets_the_permanence_guards_by_name(self):  # noqa: E501
        answered, card = self._appeal("f12-answered")
        self._write(self.conn, answered, acts=[(T1, card, self._payload(
            answered, ONCALL))])
        owner = self._owner(autocommit=False)
        for name, write, table in (
                ("an opened appeal", lambda: owner.execute(
                    "INSERT INTO spine.appeals (tenant_id, card_id, "
                    "opened_by, concerns) VALUES (%s, %s, "
                    "'f12@example.edu', '{\"uncovered_claim\": {}}')",
                    (T1, card)), "spine.appeals"),
                ("an answered appeal's route rewritten", lambda: owner.execute(
                    "UPDATE spine.appeals SET routed_to = %s WHERE "
                    "appeal_id = %s", (OKAFOR, answered)), "spine.appeals"),
                ("a staged notice", lambda: owner.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'notice.drafted', "
                    "'{\"notice_id\": \"n-f12\", \"audience_idx\": 0}')",
                    (T1, card)), "spine.event_staging")):
            with self.subTest(after=name):
                write()
                with self.assertRaises(psycopg.DatabaseError) as caught:
                    owner.execute(f"TRUNCATE {table}")
                owner.rollback()
                if table == "spine.appeals":
                    self.assertEqual(caught.exception.diag.message_primary,
                                     NOT_TRUNCATABLE)
                else:
                    self.assertEqual(caught.exception.diag.constraint_name,
                                     "staging_never_truncated")
        self._answered(answered, card)

    def test_F13_two_appeals_answered_in_one_transaction_are_each_judged(self):  # noqa: E501
        """One judgment is never reused for the next appeal: the first with
        its act, the second bare, in one transaction, is refused for the
        second, and neither lands; each with its own act, both land."""
        first, first_card = self._appeal("f13-first")
        second, second_card = self._appeal("f13-second")

        def write():
            with self.conn.transaction():
                self.conn.execute(BARE, ("covered", ONCALL, T1, first))
                self._stage(self.conn, T1, first_card,
                            self._payload(first, ONCALL))
                self.conn.execute(BARE, ("covered", ONCALL, T1, second))
        self._refused(write, second)
        self._untouched(first)
        self._untouched(second)
        with self.conn.transaction():
            for aid, card in ((first, first_card), (second, second_card)):
                self.conn.execute(BARE, ("covered", ONCALL, T1, aid))
                self._stage(self.conn, T1, card, self._payload(aid, ONCALL))
        self._answered(first, first_card)
        self._answered(second, second_card)

    # ── S: the migration over stored rows ────────────────────────────────
    def test_S_the_migration_refuses_stored_rows_that_break_the_rule_by_counts_reading_every_campus(self):  # noqa: E501
        found = sorted(MIGRATIONS.glob(
            "*_an_appeal_is_answered_with_its_seal.sql"))
        self.assertEqual(len(found), 1, "no migration holds the rule")
        [check] = re.findall(r"^DO \$\$\n.*?^END \$\$;$",
                             found[0].read_text(encoding="utf-8"),
                             re.MULTILINE | re.DOTALL)
        lawful, card = self._appeal("s-lawful")
        self._write(self.conn, lawful, acts=[(T1, card, self._payload(
            lawful, ONCALL))])
        owner = self._owner(autocommit=False)
        far = self._card(T2)
        alone, alone_card = self._appeal("s-act-alone")

        def checked(*setup):
            """The check run after `setup`'s statements, in one transaction
            of the owner, always rolled back (an ALTER's lock held past a
            failed assertion would stop every later statement). Returns
            what it raised, or None."""
            try:
                for statement, params in setup:
                    owner.execute(statement, params)
                owner.execute(check)
            except psycopg.Error as exc:
                return exc
            finally:
                owner.rollback()
            return None
        with self.subTest(stored="every answer with its one act"):
            self.assertIsNone(checked())
        with self.subTest(stored="a seat that answered has left since"):
            self.assertIsNone(checked((
                "UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", (T1, ONCALL))))
        with self.subTest(stored="an answered appeal with no act, "
                                 "in another campus"):
            refused = checked(
                ("ALTER TABLE spine.appeals DISABLE TRIGGER "
                 "an_appeal_born_answered_has_its_seal", None),
                ("SELECT set_config('app.tenant_id', %s, true)", (T2,)),
                ("INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
                 "concerns, state, answer_class, answered_by) VALUES (%s, "
                 "%s, 's-far@example.edu', '{\"uncovered_claim\": {}}', "
                 "'answered', 'covered', %s)", (T2, far, T2_SEAT)),
                ("SELECT set_config('app.tenant_id', %s, true)", (T1,)))
            self.assertIsInstance(refused, psycopg.errors.CheckViolation)
            self.assertEqual(refused.diag.message_primary, _stored(1, 0))
        with self.subTest(stored="an act with no answered appeal"):
            refused = checked(
                ("ALTER TABLE spine.event_staging DISABLE TRIGGER "
                 "a_sealed_answer_has_its_appeal", None),
                (STAGE, (T1, alone_card, json.dumps(
                    self._payload(alone, ONCALL)))))
            self.assertIsInstance(refused, psycopg.errors.CheckViolation)
            self.assertEqual(refused.diag.message_primary, _stored(0, 1))
        with self.subTest(stored="read by a role that cannot read every "
                                 "campus"):
            refused = checked(("SET LOCAL ROLE spine_app", None))
            self.assertIsInstance(refused,
                                  psycopg.errors.InsufficientPrivilege)
            self.assertIn("row-level security",
                          refused.diag.message_primary)
        self._untouched(alone)
        self._answered(lawful, card)


if __name__ == "__main__":
    unittest.main()
