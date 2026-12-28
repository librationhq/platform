"""PostgreSQL 18 witness of one question: "are the words of this report erased?"
(`store/envelope.py`, `_ERASED_KEY_OF_REPORT_SQL`), as the prompt and the clock
over waiting cards ask it.

The failures, named first:

  * AN ANSWER IS ANOTHER ONE. Erased words reach the model, or a card nobody may
    read any more pages somebody for ever; or words that stand are kept from the
    model, or a card that waits is not named. A nameless reporter is written in
    three ways in a report and in two ways in a key.
  * THE COST FOLLOWS THE CAMPUS'S AGE. No row ever leaves the table of keys. A
    server that turns the question round reads all of it for one card, and it
    does so where nobody looks: on a connection that has asked often and stayed
    open while the campus grew, as the worker's does, or on tables that nobody
    has analyzed. A test that asks once on a tidy database sees nothing.

Both reads are driven through their own product functions, under row security.
The cost is a fixed number of pages for each card that is asked about, whatever
the size of the campus. Fictional data only.
"""
from __future__ import annotations

import itertools
import pathlib
import sys
import unittest
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import prompts  # noqa: E402

T = db_util.TENANT
ELSEWHERE = "00000000-0000-4000-8000-0000000007e1"
ADA, BEN = "ada@example.edu", "ben@example.edu"
WORDS, RETOLD = "report_content", "ai_prose"

#: Closed cards of the campus, which grows from a quarter of them, and the most
#: pages of one table (its indexes included) that asking about FOUR cards may
#: touch. Asked rightly it is three or four pages of the keys for a card and
#: twice that of the reports, at any size; read round the wrong way it is a page
#: and more for every ten cards.
CLOSED, LIMIT = 4000, 60


def _owner(case):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    case.addClassCleanup(conn.close)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    return conn


def _asks_as_the_app(case, *settings):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    case.addCleanup(conn.close)
    for statement in ("SET ROLE spine_app", *settings):
        conn.execute(statement)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    return conn


def _named_by_the_clock(conn) -> set:
    """The cards the clock would hand to a person. It opens nothing here, so
    the next pass is asked the same."""
    named = set()

    def note(conn, *, card_id, kind, **_):
        if kind == "card_waiting_received":
            named.add(card_id)
        return 0
    with mock.patch.object(escalation, "_open", note):
        escalation.sweep_stale(conn, tenant_id=T)
    return named


class _Campus(unittest.TestCase):

    @classmethod
    def _card(cls, reports, keys, *, campus=T, overlay="none") -> str:
        """A received card, a day old. `reports`: who sent each, as the report
        names them; its words are the card and its place in the list. `keys`:
        (whose, of what, erased?)."""
        card = str(cls.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay, created_at) "
            "VALUES (%s, 'received', %s, now() - interval '1 day') "
            "RETURNING card_id", (campus, overlay)).fetchone()[0])
        for n, who in enumerate(reports):
            cls.owner.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, intake_priority, "
                "content_text, provenance) VALUES (%s, %s, 'member_web', %s, "
                "'unverified', 'normal', %s, '{}')",
                (campus, card, who, f"{card} {n}"))
        for whose, what, erased in keys:
            cls.owner.execute(
                "INSERT INTO spine.dek_registry (tenant_id, card_id, person_ref, "
                "data_class, wrapped_dek, salt_commitment, shredded_at) VALUES "
                "(%s, %s, %s, %s, '\\x01', '\\x02', CASE WHEN %s THEN now() END)",
                (campus, card, whose, what, erased))
        return card


class ReportWordsErasedAnswersPgTest(_Campus):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = _owner(cls)

    @staticmethod
    def _erased(who, keys) -> bool:
        """The rule once more, in plain words and without the database."""
        nameless = who in (None, "", "anonymous")
        return any(what == WORDS and erased and
                   (whose in ("anonymous", "") if nameless else whose == who)
                   for whose, what, erased in keys)

    @staticmethod
    def _cases():
        senders = (None, "", "anonymous", ADA)
        for who in senders:
            yield (who,), ()
            # one key: every spelling, one that is somebody else's, both kinds
            for key in itertools.product(("anonymous", "", ADA, BEN),
                                         (WORDS, RETOLD), (True, False)):
                yield (who,), (key,)
            # two keys that say different things
            for a, b in (("anonymous", ""), ("", "anonymous"), (ADA, BEN),
                         (BEN, ADA), (ADA, "anonymous"), ("anonymous", ADA)):
                yield (who,), ((a, WORDS, True), (b, WORDS, False))
        # two reports on one card, the key of the first one's sender erased
        for a, b in itertools.product((*senders, BEN), repeat=2):
            first, second = a or "anonymous", b or "anonymous"
            yield (a, b), ((first, WORDS, True), *(
                ((second, WORDS, False),) if second != first else ()))

    def test_every_way_to_name_a_reporter_gets_the_right_answer(self):
        reads, waits = {}, set()
        for reports, keys in self._cases():
            card = self._card(reports, keys)
            stands = [n for n, who in enumerate(reports)
                      if not self._erased(who, keys)]
            reads[card] = {f"{card} {n}" for n in stands}, (reports, keys)
            if stands:
                waits.add(card)
        gone = ((ADA, WORDS, True),)
        # these the clock names although no word of them stands
        waits |= {self._card((), ()), self._card((ADA,), gone, overlay="engaged")}
        # and a campus elsewhere, where the same people sent something too
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'fictional-elsewhere', 'Fictional Elsewhere', true)",
            (ELSEWHERE,))
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (ELSEWHERE,))
        for keys in (gone, ((ADA, WORDS, False),), (("anonymous", WORDS, True),)):
            self._card((ADA, None), keys, campus=ELSEWHERE)

        self.assertGreater(len(waits), 40)
        self.assertGreater(sum(not words for words, _ in reads.values()), 20)
        for plans, conn in (
                ("made for these values", _asks_as_the_app(self)),
                ("kept for all values", _asks_as_the_app(
                    self, "SET plan_cache_mode = force_generic_plan"))):
            if plans == "kept for all values":
                conn.prepare_threshold = 0
            for card, (words, case) in reads.items():
                with self.subTest(plan=plans, reports=case[0], keys=case[1]):
                    blocks = prompts._reports(conn, card)
                    self.assertEqual(len(blocks), len(words))
                    self.assertEqual(
                        {w for w in words for b in blocks if w in b}, words)
            with self.subTest("the clock over waiting cards", plan=plans):
                named = _named_by_the_clock(conn)
                self.assertEqual(
                    {reads[c][1] if c in reads else c for c in named ^ waits},
                    set())


class ReportWordsErasedCostPgTest(_Campus):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = _owner(cls)
        # nobody else may read these tables, or analyze them, while we count
        for table in ("cards", "reports", "dek_registry"):
            cls.owner.execute(
                f"ALTER TABLE spine.{table} SET (autovacuum_enabled = false)")
        cls._closed(CLOSED // 4)
        cls.stand = {cls._card((ADA,), ((ADA, WORDS, False),)),
                     cls._card((None,), (("anonymous", WORDS, False),))}
        cls.gone = {cls._card((BEN,), ((BEN, WORDS, True),)),
                    cls._card(("",), (("", WORDS, True),))}

    @classmethod
    def _closed(cls, cards):
        """`cards` more cards of the history, one in ten of them erased."""
        cls.owner.execute(
            "WITH c AS (INSERT INTO spine.cards (tenant_id, base) "
            "  SELECT %(t)s, 'closed_not_campus' FROM generate_series(1, %(n)s) "
            "  RETURNING card_id), "
            "p AS MATERIALIZED (SELECT card_id, CASE WHEN row_number() OVER () "
            "  %% 4 > 0 THEN 'member-' || card_id || '@example.edu' END AS who "
            "  FROM c), "
            "r AS (INSERT INTO spine.reports (tenant_id, card_id, "
            "  source_channel, reporter_ref, verification_tier, "
            "  intake_priority, content_text, provenance) SELECT %(t)s, "
            "  card_id, 'member_web', who, 'unverified', 'normal', "
            "  repeat('an old fictional report. ', 16), '{}' FROM p) "
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class, "
            "  card_id, wrapped_dek, salt_commitment, shredded_at) "
            "SELECT %(t)s, COALESCE(who, 'anonymous'), k, card_id, '\\x01', "
            "  '\\x02', CASE WHEN get_byte(uuid_send(card_id), 15) < 26 "
            "  THEN now() END "
            "FROM p, unnest(ARRAY['report_content', 'ai_prose']) k",
            {"t": T, "n": cards})

    @classmethod
    def _analyze(cls):
        for table in ("cards", "reports", "dek_registry"):
            cls.owner.execute(f"VACUUM ANALYZE spine.{table}")

    @classmethod
    def _forget(cls):
        """Every statistic of the three tables gone, as after a restore."""
        for table in ("cards", "reports", "dek_registry"):
            cls.owner.execute(
                "SELECT pg_clear_relation_stats('spine', %s)", (table,))
            cls.owner.execute(
                "SELECT pg_clear_attribute_stats('spine', %s, attname, false) "
                "FROM pg_attribute WHERE attrelid = %s::regclass "
                "AND attnum > 0 AND NOT attisdropped",
                (table, f"spine.{table}"))

    def _pages(self, conn) -> dict:
        """Pages of each table and of its indexes, as the server counted them."""
        for session in (self.owner, conn):      # what each still holds back
            session.execute("SELECT pg_stat_force_next_flush()")
        return dict(self.owner.execute(
            "SELECT relname::text, heap_blks_read + heap_blks_hit "
            "  + idx_blks_read + idx_blks_hit FROM pg_statio_all_tables "
            "WHERE schemaname = 'spine' "
            "AND relname IN ('reports', 'dek_registry')").fetchall())

    def test_a_card_costs_the_same_at_any_size_of_the_campus(self):
        def shown(conn):
            return {card for card in (*self.stand, *self.gone)
                    if prompts._reports(conn, card)}
        reads = {"the clock over waiting cards": _named_by_the_clock,
                 "the words for the prompt": shown}

        def asked(read, conn, campus, turns=range(1, 15)):
            """The driver prepares a statement after five uses, and the server
            weighs one plan for all values after five more."""
            for turn in turns:
                before = self._pages(conn)
                self.assertEqual(reads[read](conn), self.stand)
                after = self._pages(conn)
                if turn not in (1, turns[-1]):
                    continue
                for table, pages in after.items():
                    with self.subTest(read, campus=campus, turn=turn,
                                      table=table):
                        self.assertGreater(pages, before[table],
                                           "nothing was asked")
                        self.assertLessEqual(
                            pages - before[table], LIMIT,
                            "it reads the history of the campus")
            return conn

        self._analyze()
        kept = {read: asked(read, _asks_as_the_app(self), "a quarter, analyzed")
                for read in reads}
        self._closed(CLOSED - CLOSED // 4)
        for read, conn in kept.items():
            asked(read, conn, "grown, the connection kept", range(15, 17))
            asked(read, _asks_as_the_app(self), "grown, a new connection")
        for state, reach in (("grown and analyzed again", self._analyze),
                             ("grown, never analyzed", self._forget)):
            reach()
            for read in reads:
                asked(read, _asks_as_the_app(self), state)


if __name__ == "__main__":
    unittest.main()
