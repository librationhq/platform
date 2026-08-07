# D5 piece 1 · §5.1 gets a BUDGET, and the budget is a WALL a person is
# told about. RED-FIRST — every law here failed against the pre-wiring
# pipeline (the `spend_ceiling` block reverts to nothing and the
# over-ceiling pass calls the model); the sabotage notes in the campaign
# ledger record which line each test kills.
#
# `spine.ai_runs` is immutable-at-rest and the spend sum is tenant+month
# scoped, so isolation here is a FRESH TENANT per test (a truncation is
# impossible and a shared tenant would let one test's tokens gate the
# next). The reader's month math is witnessed directly; the breaker's
# refusal-to-call is witnessed through the real pipeline.
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_pipeline import _claim  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand import spend as S  # noqa: E402

T = db_util.TENANT


class SpendTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures ──────────────────────────────────────────────────────
    def _use(self, tid):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))

    def _fresh_tenant(self):
        """A brand-new synthetic tenant, so this test's `ai_runs` rows
        never sum into another's — the only isolation an immutable,
        month-bucketed ledger allows."""
        tid = str(uuid.uuid4())
        self._use(tid)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (tid, f"spend-{tid[:8]}", "Spend Test University (synthetic)"))
        return tid

    def _card(self, tid):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (tid,))
            return str(cur.fetchone()[0])

    def _run_row(self, tid, card, *, tokens_in=0, tokens_out=0, created_at=None):
        """One `ai_runs` row with chosen token counts (and optionally a
        chosen month). INSERT is lawful on the immutable table; only
        UPDATE/DELETE/TRUNCATE are not."""
        cols = ("tenant_id, card_id, step, model_id, model_version, "
                "prompt_hash, input_refs, output, tokens_in, tokens_out")
        vals = [tid, card, "u1", "m", "v", b"\x00", "[]", "{}",
                tokens_in, tokens_out]
        if created_at is not None:
            cols += ", created_at"
            vals.append(created_at)
        ph = ", ".join(["%s"] * len(vals))
        with self.conn.cursor() as cur:
            cur.execute(f"INSERT INTO spine.ai_runs ({cols}) VALUES ({ph})",
                        vals)

    def _scalar(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return row[0] if row else None

    def _prompts(self):
        return {s: f"prompt for {s}" for s in C.STEPS}

    # ── the reader: sum the immutable ledger, price by the seeded rates ─
    def test_the_reader_sums_this_months_tokens_and_prices_them(self):
        tid = self._fresh_tenant()
        card = self._card(tid)
        # 1 MTok in @ $3 + 2 MTok out @ $15 = 3 + 30 = $33.
        self._run_row(tid, card, tokens_in=1_000_000, tokens_out=2_000_000)
        self.assertAlmostEqual(S.spend_this_month_usd(self.conn, tenant_id=tid), 33.0,
                               places=6)

    def test_last_months_spend_does_not_count_against_this_month(self):
        """The ceiling is a MONTHLY budget; a run priced last month is
        last month's, and the reader's window must exclude it or the
        breaker would carry a spent June into a fresh July."""
        tid = self._fresh_tenant()
        card = self._card(tid)
        now = datetime.now(timezone.utc)
        last_month = now.replace(day=1, hour=12) - timedelta(days=5)
        self._run_row(tid, card, tokens_out=100_000_000, created_at=last_month)
        self._run_row(tid, card, tokens_out=1_000_000)  # $15 this month
        self.assertAlmostEqual(S.spend_this_month_usd(self.conn, tenant_id=tid), 15.0,
                               places=6)

    def test_the_ceiling_is_a_wall_the_token_that_crosses_it_trips(self):
        """$15/MTok out: 13,333,333 tokens is $199.999995 — under. Two
        more tokens is $200.000025 — the breaker trips. (Exactly $200.0
        is not reachable in whole tokens at 3/15, so what is witnessed is
        the wall and its DIRECTION, not the `>=` equal case.)"""
        tid = self._fresh_tenant()
        card = self._card(tid)
        self._run_row(tid, card, tokens_out=13_333_333)
        self.assertFalse(S.spend_ceiling_reached(self.conn, tenant_id=tid),
                         "$199.999995 is under the $200 wall and must pass")
        self._run_row(tid, card, tokens_out=2)
        self.assertTrue(S.spend_ceiling_reached(self.conn, tenant_id=tid),
                        "$200.000025 is over the $200 wall and must trip")

    def test_an_unratified_ceiling_never_silently_gates(self):
        """No `ai_spend_ceiling` row means no one has set a budget — the
        absence of a rule is not a rule that refuses everything. Witnessed
        in a rolled-back transaction so the global seed is untouched for
        every other test."""
        tid = self._fresh_tenant()
        card = self._card(tid)
        self._run_row(tid, card, tokens_out=100_000_000)  # $1,500, far over
        self.assertTrue(S.spend_ceiling_reached(self.conn, tenant_id=tid),
                        "sanity: with the ceiling row, this over-spend gates")
        with psycopg.connect(db_util.DSN, autocommit=False) as c2:
            with c2.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tid,))
                cur.execute("DELETE FROM spine.send_policy "
                            "WHERE policy_key = 'ai_spend_ceiling'")
                self.assertFalse(
                    S.spend_ceiling_reached(c2, tenant_id=tid),
                    "no ratified ceiling must NEVER read as $0 and gate")
            c2.rollback()

    # ── the breaker: over the ceiling, the model is NOT called ─────────
    def test_over_the_ceiling_the_pass_abstains_whole_to_a_human(self):
        """The load-bearing promise: over budget, NO model call happens,
        and the card lands in front of a named human with the budget's
        own recorded cause — never stranded, never silently dropped."""
        tid = self._fresh_tenant()
        card = self._card(tid)
        self._run_row(tid, card, tokens_out=20_000_000)  # $300 > $200

        calls = []
        def spy(step, prompt, on_progress):
            calls.append(step)
            raise AssertionError("the model was called over the ceiling")

        out = P.run_pipeline(
            self.conn, tenant_id=tid, card_id=card, call=spy,
            prompts=self._prompts(), input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

        self.assertEqual(calls, [],
                         "OVER THE CEILING THE MODEL MUST NOT BE CALLED")
        self.assertEqual(out["route"], "triage_review",
                         "a budget-stopped card belongs to a human")
        self.assertEqual(out["causes"], ["spend_ceiling"])
        self.assertTrue(
            all(isinstance(c, C.Abstained) and c.cause == "spend_ceiling"
                for c in out["claims"].values()),
            "every step abstains with the budget's own distinct cause")
        self.assertEqual(
            self._scalar("SELECT base FROM spine.cards WHERE tenant_id = %s "
                         "AND card_id = %s", tid, card),
            "triage_review",
            "the card moved ON to a human, not stranded in understanding")
        self.assertEqual(
            self._scalar(
                "SELECT count(*) FROM spine.event_staging WHERE card_id = %s "
                "AND literal = 'understand.pipeline_degraded' "
                "AND payload->'cause' ? 'spend_ceiling'", card),
            1,
            "the degrade is SEALED with the budget's cause, not just returned")

    def test_under_the_ceiling_the_model_is_called(self):
        """The mirror: under budget, the breaker is closed and the pass
        runs. Under the fully-seeded tenant `T` (spend ~$0 in this fresh
        DB), the lawful path dispatches — proving the guard does not trip
        spuriously and shut understanding down."""
        self._use(T)
        card = self._card(T)
        self.assertFalse(
            S.spend_ceiling_reached(self.conn, tenant_id=T),
            "T's month spend is ~$0 here — the guard must be closed")

        calls = []
        def spy(step, prompt, on_progress):
            calls.append(step)
            on_progress()
            return _claim(step)

        out = P.run_pipeline(
            self.conn, tenant_id=T, card_id=card, call=spy,
            prompts=self._prompts(), input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

        self.assertTrue(calls, "UNDER the ceiling the model IS called")
        self.assertNotIn("spend_ceiling", out["causes"],
                         "nothing here is a budget abstain")


if __name__ == "__main__":
    unittest.main()
