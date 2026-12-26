"""PostgreSQL 18 witness: the proof that an appeal was answered is looked for on
the appeal's own card, never along the whole chain of the campus.

An appeal counts as answered only when its `appeal.answered` act is sealed in
`spine.events` (issue #696). Two SQL strings in `escalation.py` say so, and
eight statements carry them. With an index by card each proof must read the
events of its own card. It reads the history of the campus instead if

  * the card is compared only by `IS NOT DISTINCT FROM`, which no index serves;
  * or the index is also asked for "events without a card". HALF OF THIS CHAIN
    HAS NONE, as on a campus whose pages are read (`access.member_view`).

ALL EIGHT statements are driven, each caught from its own product function and
planned as `spine_app` under row security: the appeal clock's fetch and its
second look under the lock, the console's open escalations, the page lane and
its choice of a seat, the retention hold, and the two receipts. One string can
be planned well in one statement and badly in the next, so none stands for
another. What is counted is what was read of `spine.events` for the proof,
never a clock. Without the index the same statements must return the same rows
and read far more, so no count is small because nothing was asked.

And no unanswered appeal may drop out: the awkward shapes are compared by name.

The index: the one the migrations carry, whatever its name and its columns
after `(tenant_id, card_id)`; if they carry none, one made here, in this
class's own database. Fictional data only (`example.edu`).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal, escalation, paging, retention  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
SEAT = "ops-lead"          # a seat the migrations seed on the fictional campus
ORDINARY = 40              # answered appeals, one to a card
OF_A_CARD = 20             # other events of each of those cards
NOISE = 3000               # events of other cards, and as many of no card
WORDS = "Fictional: the notice reached her building."


class _Stop(BaseException):
    """Ends the product's function once its statement is in hand. Not an
    `Exception`: the sweeps guard each appeal and each arm against those."""


def _nodes(plan):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


def _nodes_of_the_proof(plan):
    """What reads `spine.events` under the proof's own alias."""
    nodes = [n for n in _nodes(plan) if n.get("Alias") in ("_ans_ev", "s_ev")]
    if not nodes:
        raise AssertionError("the plan never looks for the sealed answer")
    return nodes + [c for n in nodes for c in _nodes(n)
                    if c["Node Type"] == "Bitmap Index Scan"]


def _read_for_the_proof(nodes):
    """Rows of `spine.events` visited for the proof, and entries an index
    handed to a bitmap: read, even when their rows are not visited.
    The plan gives removed rows as a whole number for an average pass, rounded:
    each is taken at the least it can stand for."""
    return math.floor(sum(
        (n["Actual Rows"] + sum(max(0, n.get(f"Rows Removed by {why}", 0) - .5)
                                for why in ("Filter", "Index Recheck")))
        * n["Actual Loops"] for n in nodes))


class AppealAnswerByCardPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.seq = 1_000_000
        cls.report = str(uuid.uuid4())
        cls.due, cls.quiet = {}, {}
        cls.looked_for = {}    # appeal -> the card its sealed answer is sought on
        cls._load()

    # ── the campus ───────────────────────────────────────────────────────
    @classmethod
    def _card(cls):
        card = str(uuid.uuid4())
        cls.owner.execute("INSERT INTO spine.cards (tenant_id, card_id) "
                          "VALUES (%s, %s)", (T1, card))
        return card

    @classmethod
    def _events(cls, n, card, literal, actor_type, actor, payload):
        """`n` events on `card`: an id, None, or "other" (a new one each)."""
        cls.owner.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
            "SELECT %s, %s + g, CASE WHEN %s THEN gen_random_uuid() "
            "ELSE %s::uuid END, %s, %s, %s, %s, '\\x00', '\\x00' "
            "FROM generate_series(1, %s) g",
            (T1, cls.seq, card == "other", None if card == "other" else card,
             literal, actor_type, actor, json.dumps(payload), n))
        cls.seq += n

    @classmethod
    def _lived_card(cls):
        """A card with a history of its own."""
        card = cls._card()
        cls._events(OF_A_CARD, card, "delivery.state_changed", "system_job",
                    "noise", {})
        return card

    @classmethod
    def _noise(cls):
        n = NOISE // ORDINARY
        cls._events(n, "other", "report.received", "system_job", "noise", {})
        cls._events(n, None, "access.member_view", "human", SEAT,
                    {"scope": "console.queue"})

    @classmethod
    def _appeal(cls, card, *, answered=True, folded=True, seals=(), staged=1,
                concerns=None):
        """An appeal ten hours old on `card`. Answered as the product answers
        (the staged act, then the row, which 0153 judges), then `seals`: the
        events sealed for it, as (card, the appeal id if another) each."""
        appeal_id = str(uuid.uuid4())
        cls.owner.execute(
            "INSERT INTO spine.appeals (tenant_id, appeal_id, card_id, "
            "opened_by, concerns, state, routed_to, created_at) VALUES (%s, %s, "
            "%s, 'fictional@example.edu', %s, 'routed', %s, "
            "now() - interval '10 hours')",
            (T1, appeal_id, card,
             json.dumps(concerns or {"report_id": "none"}), SEAT))
        if not answered:
            return appeal_id
        body = {"appeal_id": appeal_id, "outcome": "covered", "reason": WORDS}
        for _ in range(staged):
            cls.owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                "payload) VALUES (%s, %s, 'appeal.answered', %s)",
                (T1, card, json.dumps(
                    {**body, "_actor": {"type": "human", "ref": SEAT},
                     **({"scope": "tenant"} if card is None else {})})))
        cls.owner.execute(
            "UPDATE spine.appeals SET state = 'answered', answer_class = "
            "'covered', answered_by = %s WHERE tenant_id = %s AND appeal_id = %s",
            (SEAT, T1, appeal_id))
        for on, other in seals:
            cls._events(1, on, "appeal.answered", "human", SEAT,
                        {**body, "appeal_id": other or appeal_id,
                         **({"scope": "tenant"} if on is None else {})})
        if folded:
            cls.owner.execute(
                "UPDATE spine.event_staging SET folded = true WHERE tenant_id = "
                "%s AND literal = 'appeal.answered' AND payload->>'appeal_id' = "
                "%s", (T1, appeal_id))
            cls.looked_for[appeal_id] = card and str(uuid.UUID(card))
        return appeal_id

    @classmethod
    def _load(cls):
        due, quiet, card = cls.due, cls.quiet, cls._card
        # the oldest, so the clock's second look is at this one; her report and
        # an unanchored claim, so that both receipts can be asked about it
        c = cls._lived_card()
        due["sealed nowhere"] = cls._appeal(
            c, concerns={"report_id": cls.report, "uncovered_claim": WORDS})
        for n in range(ORDINARY):
            cls._noise()
            c = cls._lived_card()
            quiet[f"answered and sealed {n}"] = cls._appeal(
                c, seals=[(c, None)],
                concerns={"report_id": cls.report} if n == 0 else None)
        # unanswered, each in a shape that could hide it
        due["nobody answered"] = cls._appeal(card(), answered=False)
        due["no card, nobody answered"] = cls._appeal(None, answered=False)
        two = card()
        quiet["first of two on one card"] = cls._appeal(two, seals=[(two, None)])
        due["second of two on one card"] = cls._appeal(two, answered=False)
        due["sealed on another card"] = cls._appeal(card(), seals=[(card(), None)])
        due["sealed without its card"] = cls._appeal(card(), seals=[(None, None)])
        due["no card, sealed on a card"] = cls._appeal(
            None, seals=[(card(), None)], concerns={"uncovered_claim": WORDS})
        c = card()
        due["sealed for another appeal"] = cls._appeal(
            c, seals=[(c, str(uuid.uuid4()))])
        # answered, each in a shape that could be lost
        quiet["not folded yet"] = cls._appeal(card(), folded=False)
        quiet["no card, not folded yet"] = cls._appeal(None, folded=False)
        quiet["no card, answered"] = cls._appeal(
            None, seals=[(None, None)], concerns={"uncovered_claim": WORDS})
        c = card()
        quiet["answered twice"] = cls._appeal(
            c, staged=2, seals=[(c, None), (c, None)])
        c = card()
        quiet["the card id in another spelling"] = cls._appeal(
            "{" + c.upper() + "}", seals=[(c.replace("-", "").upper(), None)])
        cls.owner.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                          "contact_ref) VALUES (%s, %s)", (T1, SEAT))
        if not cls._by_card():
            cls.owner.execute("CREATE INDEX events_by_card_for_this_test ON "
                              "spine.events (tenant_id, card_id, seq)")
        for table in ("events", "event_staging", "appeals", "cards"):
            cls.owner.execute(f"ANALYZE spine.{table}")
        cls.of_card = dict(cls.owner.execute(
            "SELECT card_id::text, count(*) FROM spine.events GROUP BY 1"))

    @classmethod
    def _by_card(cls):
        """The usable indexes that find the events of one card."""
        return [name for (name,) in cls.owner.execute(
            "SELECT i.indexrelid::regclass::text FROM pg_index i "
            "WHERE i.indrelid = 'spine.events'::regclass AND i.indisvalid "
            "AND i.indnatts >= 2 "
            "AND pg_get_indexdef(i.indexrelid, 1, true) = 'tenant_id' "
            "AND pg_get_indexdef(i.indexrelid, 2, true) = 'card_id'")]

    # ── what the product sends ───────────────────────────────────────────
    def _sent(self, entry, nth=1):
        """The `nth` statement `entry` sends that carries the proof, with its
        parameters; the entry goes no further and what it wrote is undone."""
        real, seen = psycopg.Cursor.execute, []

        def execute(cur, query, params=None, **kw):
            if isinstance(query, str) and "FROM spine.events " in query and (
                    "_ans_ev." in query or "s_ev." in query):
                seen.append((query, params))
                if len(seen) == nth:
                    raise _Stop
            return real(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", execute), \
                self.assertRaises(_Stop):
            entry()
        return seen[-1]

    def _asks_only_its_cards(self, entry, about, nth=1):
        """The rows `entry`'s statement returns, once it is shown to read the
        cards of the appeals it asks `about`, and the chain without an index."""
        sql, params = self._sent(entry, nth)

        def run():
            rows = self.app.execute(sql, params).fetchall()
            plan = self.app.execute(
                "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + sql,
                params).fetchone()[0][0]["Plan"]
            nodes = _nodes_of_the_proof(plan)
            return rows, _read_for_the_proof(nodes), [
                n["Index Cond"] for n in nodes if "Index Cond" in n]

        # one transaction, so that `now()`, and an age counted from it, is one
        with self.app.transaction(force_rollback=True):
            rows, read, searched = run()
            self.app.execute("RESET ROLE")
            for name in self._by_card():
                self.app.execute(f"DROP INDEX {name}")
            self.app.execute("SET LOCAL ROLE spine_app")
            rows_without, read_without, _ = run()
        self.assertEqual(rows, rows_without)
        self.assertGreater(read_without, NOISE, "the walk was never asked for")
        # one proof may read its card's events twice: as entries and as rows
        self.assertLessEqual(
            read, 2 * sum(self.of_card.get(self.looked_for[a], 0)
                          for a in about if a in self.looked_for),
            f"it reads the chain ({read_without} without an index), not the "
            "cards asked about")
        # an index searched without the card is walked along the whole campus,
        # and gives back few rows for it: the count alone would not show that
        self.assertEqual([c for c in searched if "card_id" not in c], [])
        return rows

    def test_a_sealed_answer_is_found_on_its_card_and_no_unanswered_appeal_is_lost(self):  # noqa: E501
        self.app = app = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        app.execute("SET ROLE spine_app")
        self.assertEqual(
            app.execute("SELECT current_user::text, rolsuper, rolbypassrls "
                        "FROM pg_roles WHERE rolname = current_user").fetchone(),
            ("spine_app", False, False))
        cur = app.cursor()
        due, everyone = self.due.values(), {**self.due, **self.quiet}
        name_of = {v: k for k, v in everyone.items()}
        one = self.due["sealed nowhere"]
        its_card = self.looked_for[one]

        def names(ids):
            return sorted(name_of[str(i)] for i in ids)

        def clock():
            return escalation.sweep_appeal_clocks(app, tenant_id=T1)

        with self.subTest("the appeal clock, on every beat"):
            rows = self._asks_only_its_cards(clock, everyone.values())
            self.assertEqual(names(r[0] for r in rows), sorted(self.due))
        with self.subTest("the clock's second look, under the lock"):
            self.assertEqual(
                self._asks_only_its_cards(clock, [one], nth=2), [(SEAT,)])

        # The clock itself reminds a seat of exactly those appeals; from here
        # on they are escalated, which is what the next two readers list.
        self.assertEqual(clock()["escalated"], len(self.due))
        with self.subTest("the console's open escalations"):
            rows = self._asks_only_its_cards(
                lambda: escalation.read_stale_tasks(app, tenant_id=T1), due)
            self.assertEqual(names(r[0] for r in rows), sorted(self.due))
        with self.subTest("the page lane, on every beat after hours"):
            rows = self._asks_only_its_cards(
                lambda: paging.sweep_pages(
                    app, tenant_id=T1, window_at=lambda _: "after_hours"), due)
            self.assertEqual(names(r[0] for r in rows), sorted(self.due))
        with self.subTest("which seat to page"):
            self.assertTrue(self._asks_only_its_cards(
                lambda: paging._appeal_page_recipient(
                    cur, tenant_id=T1, appeal_id=one, fallback=SEAT,
                    card_id=its_card), [one]))
        with self.subTest("the retention hold"):
            rows = self._asks_only_its_cards(
                lambda: retention._collect_slice_external_holds(
                    cur, tenant_id=T1, card_id=its_card, slice_report_ids=[],
                    person_ref="fictional", card_base="resolved",
                    card_overlay="none"), [one])
            self.assertEqual(names(r[0] for r in rows), ["sealed nowhere"])
        with self.subTest("her receipt: the contests of her report"):
            rows = self._asks_only_its_cards(
                lambda: appeal.contests(cur, tenant_id=T1, report_id=self.report),
                [one, self.quiet["answered and sealed 0"]])
            self.assertEqual([r[2] and r[2]["reason"] for r in rows],
                             [None, WORDS])
        with self.subTest("her receipt: an unanchored appeal"):
            self._asks_only_its_cards(
                lambda: appeal.receipt(cur, tenant_id=T1, appeal_id=one), [one])
            told = {name: appeal.OUTCOME_WORDS["covered"] in appeal.receipt(
                        cur, tenant_id=T1, appeal_id=everyone[name])
                    for name in ("no card, answered", "no card, sealed on a card")}
            self.assertEqual(told, {"no card, answered": True,
                                    "no card, sealed on a card": False})


if __name__ == "__main__":
    unittest.main()
