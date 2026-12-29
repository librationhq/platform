"""PostgreSQL 18 growth witness: claiming an emergency reads its own card's events.

0127's guard decides, before a person may take an emergency, whether the card's
callback is truly in the sealed record (`spine.eh_predecessor`). It asks five
questions about one card's events. With no index that begins with the card, each
of the five reads every event of the campus, inside the two seconds that the
claim has for a statement.

The failures, named first:

  * the claim's cost follows the campus's age, in its trigger, where no
    statement of the product shows it;
  * the index is there and the decision differs from the one made without it, on
    a sound record or on a forged or damaged one.

Fictional data only.
"""
from __future__ import annotations

import importlib
import json
import pathlib
import sys
import unittest
from uuid import uuid4

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.governed_handoff_common import (  # noqa: E402
    handoff_fold, handoff_isolated_store_fixture, handoff_web)
from packages.spine.tests.read_cost import planned  # noqa: E402
from packages.spine.triage.handoff import claim_handoff  # noqa: E402

INDEX = "events_by_card"
ACTOR = {"type": "system_job", "ref": "member_web_surface"}
CONTACT, DEFLECTION = "redirect.contact_attempted", "redirect.deflection_sealed"


def said(report: str) -> dict:
    return {"surface": "member_web", "report_ref": report}


class HandoffClaimReadGrowthPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        handoff_isolated_store_fixture(self)

    # ── the growth ──────────────────────────────────────────────────────────

    def _history(self, cards: int) -> None:
        """`cards` more cards of this campus, each with the two sealed events
        that the guard looks for and two others, sealed by the real fold."""
        self.conn.execute(
            "WITH c AS (INSERT INTO spine.cards (tenant_id) "
            "  SELECT %s FROM generate_series(1, %s) RETURNING card_id) "
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "SELECT %s, c.card_id, l, jsonb_build_object('surface', 'member_web', "
            "  'report_ref', gen_random_uuid(), '_actor', %s::jsonb) "
            "FROM c, unnest(%s::text[]) WITH ORDINALITY AS u(l, n) ORDER BY c.card_id, n",
            (db_util.TENANT, cards, db_util.TENANT, json.dumps(ACTOR),
             [DEFLECTION, CONTACT, "report.received", "report.received"]))
        folded = handoff_fold(self)
        self.assertGreaterEqual(folded["sealed"], 4 * cards)
        self.assertEqual(folded["quarantined"], 0)
        self.conn.execute("ANALYZE spine.events")
        self.conn.execute("ANALYZE spine.event_staging")

    def _emergency(self) -> tuple[str, str]:
        """One emergency from the member's page, sealed and found, that nobody
        has taken."""
        _, card = handoff_web(self)
        handoff_fold(self)
        episode, owner = self.conn.execute(
            "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s) "
            "RETURNING episode_id::text, owner_operator_id", (db_util.TENANT, card)).fetchone()
        self.assertIsNone(owner)
        return episode, card

    def _claim(self, conn, episode: str) -> dict:
        who = conn.execute("SELECT operator_id::text, handle, display_name FROM spine.operators "
                           "WHERE tenant_id = %s", (db_util.TENANT,)).fetchone()
        return claim_handoff(
            conn, tenant_id=db_util.TENANT, episode_id=episode,
            operator=WitnessedOperator(operator_id=who[0], handle=who[1], display_name=who[2],
                                       tenant_id=db_util.TENANT, campus="Fictional Campus"),
            body={"request_id": str(uuid4()), "reason": "Fictional safety exercise."})

    def test_the_cost_of_a_claim_does_not_follow_the_history(self):
        self.conn.execute("ALTER TABLE spine.events SET (autovacuum_enabled = false)")
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
        conn.execute("SET ROLE spine_app")

        def counted() -> tuple[int, int]:
            """Rows and pages of `spine.events` and its indexes that the server
            has counted, those of functions and triggers included.

            They count for every session, and an idle session hands its own in
            up to ten seconds late. So the one that sealed the emergency hands
            in first: its pages must not fall into the claim."""
            self.conn.execute("SELECT pg_stat_force_next_flush()")
            conn.execute("SELECT pg_stat_force_next_flush()")
            conn.execute("SELECT pg_stat_clear_snapshot()")
            return conn.execute(
                "SELECT pg_stat_get_tuples_returned(t) + pg_stat_get_tuples_fetched(t) + "
                "    sum(pg_stat_get_tuples_fetched(indexrelid))::bigint, "
                "  pg_stat_get_blocks_fetched(t) + sum(pg_stat_get_blocks_fetched(indexrelid))::bigint "
                "FROM (SELECT 'spine.events'::regclass::oid AS t) x JOIN pg_index ON indrelid = t "
                "GROUP BY t").fetchone()

        cost = []
        for more in (200, 600):
            self._history(more)
            self._claim(conn, self._emergency()[0])     # the first after ANALYZE plans anew
            episode, card = self._emergency()
            # The least of three, because planning anew (another table was analysed
            # in between) reads the catalogue in one asking, and a real growth
            # shows in every one.
            asked = []
            for _ in range(3):
                decided, (read,) = planned(
                    lambda: conn.execute(
                        "SELECT spine.eh_predecessor(h.tenant_id, h.card_id) "
                        "FROM spine.emergency_handoffs h WHERE h.tenant_id = %s AND h.card_id = %s",
                        (db_util.TENANT, card)).fetchone()[0], "spine.emergency_handoffs")
                self.assertEqual((decided["status"], read.role), ("eligible", "spine_app"))
                asked.append(read.pages)
            before = counted()
            taken = self._claim(conn, episode)
            after = counted()
            self.assertEqual(taken["owner_handle"], "dean-rivera")
            cost.append({"rows": after[0] - before[0], "pages": after[1] - before[1],
                         "pages of the decision": min(asked)})
        young, old = cost
        for what in young:
            with self.subTest(what=what):
                self.assertGreater(young[what], 0, "nothing was counted")
                self.assertLessEqual(old[what], young[what] + 10,
                                     f"a claim reads the events of other cards: {cost}")

    # ── the decision ────────────────────────────────────────────────────────

    def _seal(self, card, literal, payload):
        """One more event at the end of the chain, as a writer with the table's
        own rights could put it there."""
        c = self.conn
        seq, prev = c.execute("SELECT seq + 1, row_hash FROM spine.events WHERE tenant_id = %s "
                              "ORDER BY seq DESC LIMIT 1", (db_util.TENANT,)).fetchone()
        body = c.execute("SELECT convert_to(spine.eh_canonical(%s::jsonb), 'UTF8')", (json.dumps({
            "tenant_id": db_util.TENANT, "seq": seq, "card_id": card, "literal": literal,
            "actor": ACTOR, "payload": payload}),)).fetchone()[0]
        c.execute("INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type, actor_ref, "
                  "payload, canonical_bytes, prev_hash, row_hash) VALUES (%s, %s, %s, %s, %s, %s, "
                  "%s::jsonb, %s, %s, public.digest(%s::bytea || %s::bytea, 'sha256'))",
                  (db_util.TENANT, seq, card, literal, ACTOR["type"], ACTOR["ref"],
                   json.dumps(payload), body, prev, prev, body))

    def _stage(self, card, literal, payload, folded=True):
        self.conn.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, folded) "
                          "VALUES (%s, %s, %s, %s::jsonb, %s)",
                          (db_util.TENANT, card, literal, json.dumps({**payload, "_actor": ACTOR}), folded))

    def _cases(self, other_report: str, other_card: str) -> dict:
        """name -> (what is done to a sound, sealed emergency, the decision it gives).
        `other_report` is a second emergency's, on `other_card`."""
        ev, st = "spine.events", "spine.event_staging"
        ours = "tenant_id = %(t)s AND card_id = %(c)s AND literal = "

        def sql(*statements):
            return lambda card, report: [self.conn.execute(
                s, {"t": db_util.TENANT, "c": card, "r": report, "oc": other_card,
                    "o": other_report}) for s in statements]

        def second(*, seal=True, pin=True, deflected=True, folded=True):
            def do(card, report):
                other = other_report        # on this card now, as a merge leaves it
                sql("UPDATE spine.reports SET card_id = %(c)s "
                    "WHERE tenant_id = %(t)s AND report_id = %(o)s")(card, report)
                if deflected:
                    self._stage(card, DEFLECTION, said(other), folded)
                    self._seal(card, DEFLECTION, said(other))
                self._stage(card, CONTACT, said(other), folded)
                if seal:
                    self._seal(card, CONTACT, said(other))
                if not pin:
                    sql("UPDATE spine.emergency_handoffs SET predecessor = NULL, predecessor_seq = NULL "
                        "WHERE tenant_id = %(t)s AND card_id = %(c)s")(card, report)
            return do

        def spoil(literal, change):
            return sql(f"UPDATE {ev} SET {change} WHERE {ours}'{literal}'")

        contact, deflection = f"{ours}'{CONTACT}'", f"{ours}'{DEFLECTION}'"
        seq = f"(SELECT seq FROM {ev} WHERE {contact})"
        elsewhere = f"UPDATE {ev} SET card_id = %(oc)s WHERE {deflection}"
        return {
            "sound": (sql(), "eligible"),
            "no staged callback": (sql(f"DELETE FROM {st} WHERE {contact}"), "no_compatible_predecessor"),
            # the staged row
            "a report that is no identifier": (sql(
                f"UPDATE {st} SET payload = payload || '{{\"report_ref\": \"nobody\"}}' WHERE {contact}"),
                "source_incompatible"),
            "one word more in the staged row": (sql(
                f"UPDATE {st} SET payload = payload || '{{\"more\": 1}}' WHERE {contact}"), "source_incompatible"),
            "a staged row by somebody else": (sql(
                f"UPDATE {st} SET payload = payload || '{{\"_actor\": {{\"type\": \"human\", \"ref\": "
                f"\"dean-rivera\"}}}}' WHERE {contact}"), "source_incompatible"),
            "a report of another card": (sql(
                "UPDATE spine.reports SET card_id = %(oc)s WHERE tenant_id = %(t)s AND report_id = %(r)s"),
                "source_incompatible"),
            "quarantined by its row": (sql(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) SELECT tenant_id, "
                "jsonb_build_object('staging_id', staging_id), 'Fictional marker.' "
                f"FROM {st} WHERE {contact}"), "quarantined_predecessor"),
            "quarantined by its report": (sql(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) VALUES (%(t)s, "
                f"jsonb_build_object('literal', '{CONTACT}', 'payload', jsonb_build_object('report_ref', "
                "%(r)s::text)), 'Fictional marker.')"), "quarantined_predecessor"),
            "no staged deflection": (sql(f"DELETE FROM {st} WHERE {deflection}"), "no_compatible_predecessor"),
            # staged against sealed
            "not sealed yet": (sql(f"UPDATE {st} SET folded = false WHERE {contact}",
                                   f"DELETE FROM {ev} WHERE {contact}"), "awaiting_fold"),
            "not sealed yet, a stray one is": (sql(
                f"UPDATE {st} SET folded = false WHERE {contact}",
                f"UPDATE {ev} SET payload = payload || jsonb_build_object('report_ref', gen_random_uuid()) "
                f"WHERE {contact}"), "ambiguous_predecessor"),
            "said to be sealed, and is not": (sql(f"DELETE FROM {ev} WHERE {contact}"), "ambiguous_predecessor"),
            "sealed, and said not to be": (sql(f"UPDATE {st} SET folded = false WHERE {contact}"),
                                           "ambiguous_predecessor"),
            "sealed twice": (lambda card, report: self._seal(card, CONTACT, said(report)), "ambiguous_predecessor"),
            "a second sealed callback nobody staged": (lambda card, report: self._seal(
                card, CONTACT, said(str(uuid4()))), "ambiguous_predecessor"),
            # the sealed callback, forged or damaged
            "one word more in the sealed row": (spoil(CONTACT, "payload = payload || '{\"more\": 1}'"),
                                                "source_incompatible"),
            "sealed for a person": (spoil(CONTACT, "actor_type = 'human'"), "source_incompatible"),
            "sealed for another machine": (spoil(CONTACT, "actor_ref = 'somebody_else'"), "source_incompatible"),
            "sealed before it was staged": (spoil(CONTACT, "recorded_at = recorded_at - interval '1 day'"),
                                            "source_incompatible"),
            "its bytes are damaged": (spoil(CONTACT, "canonical_bytes = '\\x00'"), "source_incompatible"),
            "its hash is damaged": (spoil(CONTACT, "row_hash = '\\x00'"), "source_incompatible"),
            "its link is damaged": (spoil(CONTACT, "prev_hash = '\\x00'"), "source_incompatible"),
            "the event before it is damaged": (sql(
                f"UPDATE {ev} SET row_hash = '\\x00' WHERE tenant_id = %(t)s AND seq = {seq} - 1"),
                "source_incompatible"),
            "the event before it is gone": (sql(
                f"DELETE FROM {ev} WHERE tenant_id = %(t)s AND seq = {seq} - 1"), "source_incompatible"),
            "it is on another card": (sql(f"UPDATE {ev} SET card_id = gen_random_uuid() WHERE {contact}"),
                                      "ambiguous_predecessor"),
            # the sealed deflection
            "the deflection is on another card": (sql(elsewhere), "ambiguous_predecessor"),
            "two sealed deflections": (sql(
                f"UPDATE {ev} e SET card_id = d.card_id, literal = d.literal, payload = d.payload, "
                f"actor_type = d.actor_type, actor_ref = d.actor_ref FROM {ev} d WHERE e.tenant_id = %(t)s "
                f"AND e.seq = 1 AND d.tenant_id = %(t)s AND d.card_id = %(c)s AND d.literal = '{DEFLECTION}'"),
                "ambiguous_predecessor"),
            "the deflection is sealed after it": (lambda card, report: (
                sql(elsewhere)(card, report), self._seal(card, DEFLECTION, said(report))),
                "ambiguous_predecessor"),
            "the deflection is a person's": (spoil(DEFLECTION, "actor_type = 'human'"), "ambiguous_predecessor"),
            "the deflection's bytes are damaged": (spoil(DEFLECTION, "canonical_bytes = '\\x00'"),
                                                   "source_incompatible"),
            # against the emergency's own record
            "another callback was pinned": (sql(
                "UPDATE spine.emergency_handoffs SET predecessor = predecessor || '{\"seq\": 1}' "
                "WHERE tenant_id = %(t)s AND card_id = %(c)s"), "ambiguous_predecessor"),
            # several callbacks
            "two sound callbacks": (second(), "unsupported_occurrence"),
            "two, and none was pinned": (second(pin=False), "ambiguous_predecessor"),
            "two, one not sealed": (second(seal=False), "ambiguous_predecessor"),
            "two, one without a deflection": (second(deflected=False), "ambiguous_predecessor"),
            "two, and a third sealed one": (lambda card, report: (
                second()(card, report), self._seal(card, CONTACT, said(str(uuid4())))), "ambiguous_predecessor"),
            "one staged twice": (lambda card, report: self._stage(card, CONTACT, said(report)),
                                 "ambiguous_predecessor"),
        }

    def test_the_decision_is_the_same_without_the_index(self):
        self._history(50)
        report, card = handoff_web(self)
        other = handoff_web(self)
        handoff_fold(self)
        self.conn.execute("INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s)",
                          (db_util.TENANT, card))
        uses = "SELECT pg_stat_get_xact_numscans(%s::regclass)"

        def decide():
            with self.conn.transaction():
                self.conn.execute("SET LOCAL ROLE spine_app")
                got = self.conn.execute("SELECT spine.eh_predecessor(%s, %s)",
                                        (db_util.TENANT, card)).fetchone()[0]
                self.conn.execute("RESET ROLE")
            return got

        seen = set()
        for name, (change, expected) in self._cases(*other).items():
            with self.subTest(case=name), self.conn.transaction(force_rollback=True):
                for table in ("events", "event_staging", "emergency_handoffs", "reports"):
                    self.conn.execute(f"ALTER TABLE spine.{table} DISABLE TRIGGER USER")
                change(card, report)
                self.conn.execute("SET LOCAL enable_seqscan = off")
                before = self.conn.execute(uses, (f"spine.{INDEX}",)).fetchone()[0]
                with_it = decide()
                if with_it["staging_id_transport"]:     # it came as far as the sealed events
                    self.assertGreater(self.conn.execute(uses, (f"spine.{INDEX}",)).fetchone()[0], before)
                self.conn.execute(f"DROP INDEX spine.{INDEX}")
                self.conn.execute("SET LOCAL enable_seqscan = on")
                self.conn.execute("SET LOCAL enable_indexscan = off")
                self.conn.execute("SET LOCAL enable_bitmapscan = off")
                without = decide()
                self.assertEqual(with_it, without)
                self.assertEqual(with_it["status"], expected)
                seen.add(with_it["status"])
        self.assertEqual(seen, {
            "eligible", "awaiting_fold", "no_compatible_predecessor", "source_incompatible",
            "quarantined_predecessor", "ambiguous_predecessor", "unsupported_occurrence"})


if __name__ == "__main__":
    unittest.main()
