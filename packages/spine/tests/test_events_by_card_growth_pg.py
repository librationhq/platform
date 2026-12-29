"""PostgreSQL 18 growth witness: a question about one card reads that card's
sealed events, not the campus's whole chain.

`spine.events` only grows. Without `spine.events_by_card` no index on it begins
with the card, so each question about ONE card visits every event the campus
ever sealed: the checkpoint of a card, the claims a human ratified for it, what
a correction still holds, the cards that wait for a person, and, of the events
that have no card, the log of the intake's throttle.

The failures, named first:

  * a read visits events of other cards, or walks the index of the campus, so
    its cost follows the campus's age;
  * the read of the events WITHOUT a card visits all of those, and each page a
    seat opens seals one;
  * with the index an answer is another one: a row that a plain comparison
    keeps out, or lets in, is treated otherwise.

Each read is driven through its own product function, as `spine_app` under row
security, on a history and on four times that history. Then the index is
dropped: the answers are the same and each read visits the whole chain again,
so no count is small because nothing was asked. The answer of an appeal has its
own witness (`test_appeal_answer_by_card_pg.py`), and so does the claim of an
emergency hand-off (`test_handoff_claim_read_growth_pg.py`). Fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest
import uuid
from datetime import datetime, timezone

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.intake.damper import read_throttle_log  # noqa: E402
from packages.spine.notify.correction import active_correction_holds  # noqa: E402
from packages.spine.store.anchor import checkpoint_card, local_tsa_signer  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.read_cost import planned  # noqa: E402
from packages.spine.triage.ratify import RATIFICATION_LITERALS  # noqa: E402

A = db_util.TENANT
B = "00000000-0000-4000-8000-0000000000eb"
EVENTS = "spine.events"
INDEX = "spine.events_by_card"
FIRST, REST = 3000, 9000          # events of the history, then as many more
OF_THE_CARD = 60                  # what a card that was handled has
NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
RATIFIED, AGAIN = RATIFICATION_LITERALS


class EventsByCardGrowthPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        tsa = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tsa.cleanup)
        _generate_local_tsa(tsa.name)
        cls.sign = staticmethod(local_tsa_signer(tsa.name))
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'fictional-by-card-b', 'Fictional B College', "
            "true)", (B,))
        cls.seq = {A: 1_000_000, B: 1_000_000}
        cls._campus(A)
        cls._cards()
        cls._history(FIRST)

    # ── the campus ───────────────────────────────────────────────────────
    @classmethod
    def _campus(cls, tenant):
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (tenant,))

    @classmethod
    def _card(cls, base="active"):
        return str(cls.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, %s) "
            "RETURNING card_id", (A, base)).fetchone()[0])

    @classmethod
    def _seal(cls, card, literal, payload, *, n=1, tenant=A):
        """`n` events on `card` (None: of the kinds the schema admits without
        one). Returns the last one's id."""
        cls._campus(tenant)
        rows = cls.owner.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
            "SELECT %s, %s + g, %s, %s, 'human', 'ops-lead', %s, '\\x00', "
            "sha256(convert_to(%s || g::text, 'UTF8')) "
            "FROM generate_series(1, %s) g RETURNING event_id",
            (tenant, cls.seq[tenant], card, literal, json.dumps(payload),
             f"{tenant}{cls.seq[tenant]}", n)).fetchall()
        cls.seq[tenant] += n
        cls._campus(A)
        return str(rows[-1][0])

    @classmethod
    def _history(cls, n):
        """`n` more events: a third on other cards, a sixth of those of the
        kinds asked for below; a third of no card; a third deliveries, forty to
        a card."""
        cls.owner.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
            "SELECT %(t)s, %(seq)s + g, CASE g %% 3 "
            "    WHEN 0 THEN gen_random_uuid() "
            "    WHEN 1 THEN md5(%(seq)s || '/' || g / 120)::uuid END, "
            "  CASE g %% 3 WHEN 0 THEN (%(kinds)s::text[])[1 + g / 3 %% 6] "
            "    WHEN 1 THEN 'delivery.state_changed' "
            "    ELSE 'access.member_view' END, "
            "  'system_job', 'history', %(payload)s, '\\x00', "
            "  sha256(convert_to(%(seq)s || '/' || g, 'UTF8')) "
            "FROM generate_series(1, %(n)s) g",
            {"t": A, "seq": cls.seq[A], "n": n,
             "kinds": [RATIFIED, "correction.issued", "notice.resolved",
                       "report.received", "route.resolved", "card.reopened"],
             "payload": json.dumps({"scope": "history", "text": "f" * 300})})
        cls.seq[A] += n
        cls.owner.execute(f"ANALYZE {EVENTS}")
        cls.owner.execute("ANALYZE spine.cards")

    @classmethod
    def _cards(cls):
        seal, card = cls._seal, cls._card
        # one that was handled, and what must not count as its own
        cls.handled = card()
        seal(cls.handled, "delivery.state_changed", {"to": "sending"},
             n=OF_THE_CARD)
        seal(cls.handled, "report.received", {}, tenant=B)
        seal(None, "access.member_view", {"scope": "console.card",
                                          "card_id": cls.handled})
        # ratified twice; and two that only say they are this card's
        cls.ratified = card()
        seal(cls.ratified, RATIFIED, {"urgency": "routine", "say": "first"})
        seal(cls.ratified, AGAIN, {"urgency": "critical", "say": "newest"})
        other = card()
        seal(other, AGAIN, {"say": "another card", "card_id": cls.ratified})
        seal(cls.ratified, AGAIN, {"say": "another campus"}, tenant=B)
        # waiting for a person: never ratified; ratified and then returned;
        # and one whose ratification stands elsewhere only
        cls.waiting = [card("triaged") for _ in range(3)]
        seal(cls.waiting[1], RATIFIED, {"say": "disowned"})
        seal(cls.waiting[1], worker._REENTRY, {})
        seal(other, RATIFIED, {"card_id": cls.waiting[2]})
        seal(cls.waiting[2], RATIFIED, {}, tenant=B)
        # corrected: people named; a list that is none; nobody; not its own
        cls.corrected = card()
        cls.named = seal(cls.corrected, "correction.issued",
                         {"harmed_recipients": ["one", "two"]})
        cls.unread = seal(cls.corrected, "correction.issued",
                          {"harmed_recipients": "one, two"})
        seal(cls.corrected, "correction.issued", {"harmed_recipients": []})
        seal(other, "correction.issued", {"harmed_recipients": ["three"]})
        seal(cls.corrected, "correction.issued",
             {"harmed_recipients": ["four"]}, tenant=B)
        # the throttle's log: events of no card, and three that are not in it
        log = {"scope": "intake.damper", "reason": "fictional"}
        cls.logged = [seal(None, "degrade.entered", {**log, "n": n})
                      for n in range(2)]
        seal(None, "degrade.entered", {**log, "mode": "serious_event"})
        seal(None, "degrade.entered", {"scope": "elsewhere"})
        seal(None, "degrade.entered", log, tenant=B)

    # ── the reads ────────────────────────────────────────────────────────
    def _app(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        conn.execute("SET ROLE spine_app")
        self.assertEqual(
            conn.execute("SELECT current_user::text, rolsuper, rolbypassrls "
                         "FROM pg_roles WHERE rolname = current_user").fetchone(),
            ("spine_app", False, False))
        return conn

    def _reads(self, conn):
        """{what is asked: (the answer, rows of the chain visited, pages)}"""
        def checkpoint():
            made = checkpoint_card(conn, tenant_id=A, card_id=self.handled,
                                   sign=self.sign)
            root, first, last = conn.execute(
                "SELECT root_hash, seq_from, seq_to FROM spine.checkpoints "
                "WHERE checkpoint_id = %s", (made,)).fetchone()
            return bytes(root), first, last

        asked = {
            "the checkpoint of a card": checkpoint,
            "the claims a human ratified": lambda: worker._ratified_claims(
                conn, tenant_id=A, card_id=self.ratified),
            "the cards that wait for a person": lambda: worker._route_ratified(
                conn, tenant_id=A, window_at=None, now=NOW),
            "what a correction still holds": lambda: active_correction_holds(
                conn, tenant_id=A, card_id=self.corrected),
            "the throttle's log": lambda: read_throttle_log(conn, tenant_id=A),
        }
        out = {}
        for name, read in asked.items():
            read()              # a session's first statements read the catalogue
            answer, seen = planned(read, EVENTS)
            self.assertTrue(seen, f"{name}: the chain was never asked")
            self.assertEqual({r.role for r in seen}, {"spine_app"}, name)
            out[name] = (answer, sum(r.visited for r in seen),
                         sum(r.pages for r in seen))
        return out

    def _is_right(self, reads):
        answers = {name: answer for name, (answer, _, _) in reads.items()}
        own = self.owner.execute(
            "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s AND "
            "card_id = %s ORDER BY seq", (A, self.handled)).fetchall()
        self.assertEqual(len(own), OF_THE_CARD)
        self.assertEqual(
            answers["the checkpoint of a card"],
            (merkle_root([leaf_hash(bytes(h)) for _, h in own]),
             own[0][0], own[-1][0]))
        self.assertEqual(answers["the claims a human ratified"],
                         {"urgency": "critical", "say": "newest"})
        self.assertEqual(answers["the cards that wait for a person"],
                         {"routed": 0, "drafted": 0, "failures": [],
                          "unclaimed": len(self.waiting)})
        self.assertEqual(
            sorted((h["correction_event_id"], h["reason"], h["people"])
                   for h in answers["what a correction still holds"]),
            sorted([(self.named, "awaiting_confession", 2),
                    (self.unread, "correction_unreadable", 0)]))
        self.assertEqual({r["id"] for r in answers["the throttle's log"]},
                         set(self.logged))

    def test_a_question_about_one_card_does_not_follow_the_history(self):
        conn = self._app()
        young = self._reads(conn)
        self._is_right(young)
        self._history(REST)
        old = self._reads(conn)
        self._is_right(old)
        for name in old:
            with self.subTest(read=name):
                (_, rows, pages), (_, rows4, pages4) = young[name], old[name]
                self.assertLessEqual(rows4, rows + 10, "it reads the history")
                self.assertLessEqual(pages4, pages + 10, "it reads the history")

        with self.subTest("without the index"):
            self.owner.execute(f"DROP INDEX {INDEX}")
            bare = self._reads(self._app())
            self._is_right(bare)
            for name, (answer, rows, _) in bare.items():
                self.assertEqual(answer, old[name][0], name)
                self.assertGreater(rows, FIRST + REST, name)


if __name__ == "__main__":
    unittest.main()
