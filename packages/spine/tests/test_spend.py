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
from __future__ import annotations

from contextlib import contextmanager
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from functools import partial
from unittest.mock import patch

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

    def _run_row(self, tid, card, *, tokens_in=0, tokens_out=0, created_at=None,
                 provider=None, model_id="m"):
        """One `ai_runs` row with chosen token counts (and optionally a
        chosen month). INSERT is lawful on the immutable table; only
        UPDATE/DELETE/TRUNCATE are not. `provider` defaults to NULL — the
        LEGACY shape every row written before 0105 carries."""
        cols = ("tenant_id, card_id, step, model_id, model_version, "
                "prompt_hash, input_refs, output, tokens_in, tokens_out, "
                "provider")
        vals = [tid, card, "u1", model_id, "v", b"\x00", "[]", "{}",
                tokens_in, tokens_out, provider]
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

    def test_a_ROUTED_run_is_priced_by_its_RATIFIED_price_at_the_UNCACHED_rate(self):
        """D-094 + THE HANDOFF (2026-08-20): `ai_runs.provider` is NULL on
        every row written before the router (history keeps the 0080 global
        pair) and set on a routed run, which is priced by the
        FOUNDER_RATIFIED `ai_model_prices` row for its `(provider,
        model_id)` when one exists — else the global pair, honestly, never
        a zero. **And HIS PRICING RULE binds every leg: input tokens price
        at the UNCACHED rate** (*"until the wire reports cached tokens,
        price every input token at the uncached rate — the breaker never
        undercounts"*) — the cached rate is seated on the row and applied
        nowhere.

        Four runs, ONE tenant, ONE month, summed step by step:
          1. legacy (provider NULL), 1 MTok in → $3.00 (0080's global rate);
          2. fireworks/kimi-test, 1 MTok in → $0.60 — the TEST row's
             uncached rate, NOT its $0.06 cached rate and NOT the global
             $3.00 (this is the leg the cached-rate sabotage reddens:
             $0.60 vs $0.06 is a tenfold difference no rounding absorbs);
          3. fireworks/unpriced-model, 1 MTok in → $3.00 — an unpriced
             routed pair keeps the global pair, never $0;
          4. fireworks + HIS ratified route id, 1 MTok in + 1 MTok out →
             $3.00 + $15.00 — his own row, input at his UNCACHED $3.00,
             never his cached $0.30.

        The TEST price row rides an ABANDONED transaction (`ai_model_prices`
        is INSERT-only, so a rollback is the only undo, and this conn sees
        its own uncommitted rows); run 4's price row is 0105's own seed."""
        tid = self._fresh_tenant()
        card = self._card(tid)
        his_route = "accounts/fireworks/routers/kimi-k3-us"

        class _Rolled(Exception):
            pass
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.ai_model_prices (provider, "
                        "model_id, usd_per_mtok_in, usd_per_mtok_cached_in, "
                        "usd_per_mtok_out, authority, cite, ratified_at, "
                        "source) VALUES ('fireworks','kimi-test',0.6,0.06,"
                        "2.5,'FOUNDER_RATIFIED','TEST 2026-08-20',"
                        "'2026-08-20','test fixture')")
                self._run_row(tid, card, tokens_in=1_000_000)     # 1 · legacy
                self._run_row(tid, card, tokens_in=1_000_000,     # 2 · priced
                              provider="fireworks", model_id="kimi-test")
                with self.conn.cursor() as cur:
                    cur.execute("SELECT provider FROM spine.ai_runs WHERE "
                                "tenant_id = %s ORDER BY provider NULLS FIRST",
                                (tid,))
                    self.assertEqual(cur.fetchall(), [(None,), ("fireworks",)],
                                     "the legacy row must stay NULL by law")
                self.assertAlmostEqual(
                    S.spend_this_month_usd(self.conn, tenant_id=tid), 3.6,
                    places=6,
                    msg="two runs must carry two prices — the legacy row at "
                        "the global rate, the routed row at its ratified "
                        "UNCACHED rate")
                self._run_row(tid, card, tokens_in=1_000_000,     # 3 · unpriced
                              provider="fireworks", model_id="unpriced-model")
                self.assertAlmostEqual(
                    S.spend_this_month_usd(self.conn, tenant_id=tid), 6.6,
                    places=6)
                self._run_row(tid, card, tokens_in=1_000_000,     # 4 · HIS row
                              tokens_out=1_000_000,
                              provider="fireworks", model_id=his_route)
                self.assertAlmostEqual(
                    S.spend_this_month_usd(self.conn, tenant_id=tid), 24.6,
                    places=6,
                    msg="his pair must price at $3.00 uncached in + $15.00 "
                        "out — a $0.30-cached input read here is the breaker "
                        "undercounting")
                raise _Rolled
        except _Rolled:
            pass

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

    # ── P-8 · the two per-MTok rates, and the version they ride ──────────
    def _ceiling_row(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT value, version FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
            return cur.fetchone()

    def test_a_TERMINATED_call_is_PRICED_estimated_and_flagged(self):
        """**H5, THE ONE-METER RULING (the Thirteenth Council, second
        round ②), RED-FIRST.** Before 0117, a call the client ABORTED
        sealed NULL tokens and the month's SUM priced the storm at $0.00
        — the ceiling undercounted in exactly the hours it exists for
        (measured: the-62 fire2, 15 of 17 rows NULL mid-reasoning). Now a
        terminated call seals a FLAGGED input estimate and the meter
        moves. Against the pre-0117 tree this fails three ways: no
        tokens_estimated column, NULL tokens, a $0.00 month."""
        from packages.spine.understand.client import CallAborted
        tid = self._fresh_tenant()
        card = self._card(tid)

        def aborting(step, prompt, on_progress):
            on_progress()  # progress arrives, then the budget ends it
            raise CallAborted("hard_timeout")

        P.run_pipeline(
            self.conn, tenant_id=tid, card_id=card, call=aborting,
            prompts=self._prompts(), input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT tokens_in, tokens_out, tokens_estimated "
                "FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                "AND step = 'u1'", (tid, card))
            row = cur.fetchone()
        self.assertIsNotNone(row, "the aborted u1 sealed no row at all")
        tin, tout, est = row
        self.assertTrue(est, "a terminated call's row is not FLAGGED — "
                             "an estimate wearing measurement's clothes")
        self.assertGreater(tin, 0,
                           "the input we certainly paid for sealed as "
                           "nothing — the storm is still priced $0.00")
        self.assertEqual(tout, 0,
                         "nothing crossed the wire, so the output "
                         "estimate must be zero, never a guess")
        self.assertGreater(
            S.spend_this_month_usd(self.conn, tenant_id=tid), 0.0,
            "THE METER DID NOT MOVE on a vendor-billed aborted call — "
            "H5's whole finding")

    def test_a_TERMINATED_call_counts_BOTH_TURNS_of_a_Prompt(self):
        """`Prompt` is a pair, so `len(prompt)` is 2 whatever was sent: every
        cut-off call in production sealed ONE input token, and the ceiling
        never saw its price (#1604)."""
        from packages.spine.understand.client import CallAborted
        from packages.spine.understand.runs import Prompt
        tid = self._fresh_tenant()
        card = self._card(tid)

        def aborting(step, prompt, on_progress):
            raise CallAborted("first_progress")

        P.run_pipeline(
            self.conn, tenant_id=tid, card_id=card, call=aborting,
            prompts=lambda step, so_far: Prompt("s" * 800, "u" * 4000),
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT tokens_in, tokens_out, tokens_estimated "
                "FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                "AND step = 'u1'", (tid, card))
            self.assertEqual(cur.fetchone(), (1200, 0, True))

    def test_a_TRUNCATED_stream_prices_the_text_that_ACTUALLY_ARRIVED(self):
        """**THE M4 DOOR'S BLOCKING 1, WITNESSED.** The first cut's
        delivered-output counter was DEAD CODE — `StreamTruncated.events`
        is the client's raw SSE payload STRINGS, the helper skipped every
        non-dict, and zero tests touched it: the suite was green around a
        corpse while four prose sites claimed the counting happened. This
        drives REAL string chunks (the wire's own shape, client.py's
        `chunks.append(data)`) through a truncation and demands the
        answer text that crossed be PRICED. RED against the corpse:
        tokens_out seals 0 and the assertion fails."""
        import json as j
        from packages.spine.understand.client import StreamTruncated
        tid = self._fresh_tenant()
        card = self._card(tid)
        # 400 chars of answer text, as the OpenAI-compat SSE data strings
        # the client actually accumulates before the stream dies.
        chunks = [j.dumps({"choices": [{"delta": {"content": "x" * 40}}]})
                  for _ in range(10)]

        def truncating(step, prompt, on_progress):
            on_progress()
            raise StreamTruncated("stream died mid-answer", events=chunks)

        P.run_pipeline(
            self.conn, tenant_id=tid, card_id=card, call=truncating,
            prompts=self._prompts(), input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT tokens_out, tokens_estimated FROM spine.ai_runs "
                "WHERE tenant_id = %s AND card_id = %s AND step = 'u1'",
                (tid, card))
            tout, est = cur.fetchone()
        self.assertTrue(est)
        self.assertEqual(tout, 100,
                         "400 delivered chars must price as 100 estimated "
                         "tokens — 0 means the counter is a corpse again")

    def test_the_RATES_and_their_VERSION_are_pinned_as_ONE_PAIR(self):
        """**Founder ruling P-8** (`A40-PROMPT-RAT 2026-08-15`): the two
        per-MTok rates seat as MEASUREMENT WITH A SOURCE — the vendor's
        published price list, cross-checked by the router research — and
        **a rate change RIDES A POLICY-VERSION BUMP**, because *"the ledger
        prices historical tokens, and a silently re-priced month is a
        budget that rewrote its own past"*.

        **THE PAIR IS THE POINT.** `_priced_spend` sums the WHOLE calendar
        month of `spine.ai_runs` — a table immutable at rest — and prices
        it at whatever the row says today. A rate edited on the 20th
        therefore re-prices the first nineteen days retroactively, and the
        ceiling that stopped (or failed to stop) a pass last week is
        recomputed against a number that did not exist then. Pinning the
        rates ALONE would let a re-price land silently; pinning the
        version alone would say nothing about the money. Change either and
        this goes RED, and re-seating it is a diff a human reads — which
        is the whole mechanism the ruling asks for.
        """
        value, version = self._ceiling_row()
        # RE-SEATED 2→3 (0117, 2026-08-27): the founder's fresh word on
        # the ceiling — $200 re-affirmed with the cliff arithmetic and a
        # MANDATORY Gate-B re-ratification (second-round ruling ①) — rode
        # an UPDATE of ratified_by/ratified_at with the RATES AND THE
        # NUMBER UNCHANGED, and 0068's bump trigger moved the version as
        # it must. This re-seat is the human-read diff the mechanism
        # demands; the price basis did not move.
        self.assertEqual(
            (value["usd_per_mtok_in"], value["usd_per_mtok_out"], version),
            (3.0, 15.0, 3),
            "THE PRICE BASIS OR ITS VERSION MOVED. A rate change is lawful "
            "— it is a vendor's published number, not a values call — but "
            "it rides a policy-version bump and a re-seat of this pin in "
            "the SAME act (P-8, A40-PROMPT-RAT 2026-08-15)")
        # AND THE $200 IS HIS — card 7 (2026-08-08), re-affirmed with the
        # Gate-B re-ratification mandate 2026-08-27 (0117).
        self.assertEqual(value["usd_month"], 200)

    def test_a_RE_PRICE_cannot_land_without_the_version_MOVING(self):
        """The schema half, DRIVEN rather than asserted from the migration.

        **THE MECHANISM ALREADY EXISTED AND NOTHING SAID SO.**
        `spine.send_policy_bump` (0068, `ENABLE ALWAYS`) sets
        `NEW.version := OLD.version + 1` on every UPDATE of this table —
        for the kill switch's own reason, *"the bump is the SCHEMA'S, not
        the writer's memory"*. So P-8's law is one the database keeps
        whatever the writer intends, and this drives it on the row the
        ruling is about rather than trusting that a trigger written for
        another key still covers this one.

        **THE ONE ESCAPE, FLAGGED NOT BUILT:** the trigger fires on UPDATE,
        so a DELETE + re-INSERT would reset the row to version 1 carrying
        new rates. `spine.send_policy` has no insert-only covenant (unlike
        `spine.releases`), and adding one is a schema act with its own
        door. The pin above is what would catch it.
        """
        before_value, before_version = self._ceiling_row()
        # IN A ROLLED-BACK TRANSACTION, the pattern
        # `test_an_unratified_ceiling_never_silently_gates` already uses in
        # this file — and here it is load-bearing rather than tidy: the
        # trigger's bump is a ONE-WAY ratchet, so a committed drive would
        # leave the seeded version permanently moved and the pin above
        # reading a number no migration wrote.
        with psycopg.connect(db_util.DSN, autocommit=False) as c2:
            with c2.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s "
                    "WHERE policy_key = 'ai_spend_ceiling'",
                    (json.dumps({**before_value, "usd_per_mtok_out": 30.0}),))
                cur.execute("SELECT value, version FROM spine.send_policy "
                            "WHERE policy_key = 'ai_spend_ceiling'")
                after_value, after_version = cur.fetchone()
                self.assertEqual(after_value["usd_per_mtok_out"], 30.0)
                self.assertGreater(
                    after_version, before_version,
                    "A MONTH WAS RE-PRICED AND THE POLICY VERSION DID NOT "
                    "MOVE. Every token already sealed this month is now "
                    "valued at a rate that did not exist when it was spent, "
                    "and nothing in the record says when the price changed "
                    "(P-8)")
            c2.rollback()
        self.assertEqual(self._ceiling_row(), (before_value, before_version))

    # ── Option B: per-campus ceiling under spine_app (NOSUPERUSER NOBYPASSRLS) ─
    @contextmanager
    def _as_spine_app(self, tenant_id: str | None):
        """Open a real PostgreSQL session bound by FORCE RLS as spine_app."""
        with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                if tenant_id is not None:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (tenant_id,))
            try:
                yield app_conn
            finally:
                with app_conn.cursor() as cur:
                    cur.execute("RESET ROLE")

    def test_per_campus_utc_month_rollover_with_local_timezones(self):
        """A local timezone near the UTC month boundary converts to UTC before
        computing the half-open month window, and each campus's spend stays
        isolated from other campuses in the same UTC month."""
        first = self._fresh_tenant()
        first_card = self._card(first)
        second = self._fresh_tenant()
        second_card = self._card(second)
        boundary = datetime(2000, 4, 1, tzinfo=timezone.utc)
        before = boundary - timedelta(microseconds=1)
        self._use(first)
        self._run_row(first, first_card, tokens_out=14_000_000, created_at=before)  # $210
        self._run_row(first, first_card, tokens_out=1_000_000, created_at=boundary)  # $15
        self._use(second)
        self._run_row(second, second_card, tokens_out=6_000_000, created_at=before)  # $90

        east = timezone(timedelta(hours=5, minutes=30))
        west = timezone(timedelta(hours=-5))
        self._use(first)
        self.assertEqual(S.spend_this_month_usd(self.conn, tenant_id=first, now=before), 210.0)
        self.assertTrue(S.spend_ceiling_reached(
            self.conn, tenant_id=first, now=before.astimezone(east)))
        self.assertFalse(S.spend_ceiling_reached(
            self.conn, tenant_id=first, now=boundary.astimezone(west)))
        self.assertEqual(S.spend_this_month_usd(self.conn, tenant_id=first, now=boundary), 15.0)

        self._use(second)
        self.assertEqual(S.spend_this_month_usd(self.conn, tenant_id=second, now=before), 90.0)
        self.assertFalse(S.spend_ceiling_reached(
            self.conn, tenant_id=second, now=before.astimezone(east)))

    def test_spine_app_enforces_per_campus_ceiling_independently(self):
        """Under the spine_app (NOSUPERUSER NOBYPASSRLS, created NOLOGIN in
        0116 with login granted at Gate A while main still connects via
        SPINE_DATABASE_URL) role and founder Option B (per-campus ceiling),
        Campus A reaching $200 trips Campus A (month_spend,
        spend_ceiling_reached, run_pipeline, and GET /api/console/health)
        while Campus B stays open under its own $200 ceiling."""
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api
        from packages.spine.api.app import app as api_app
        from packages.spine.api.session import WitnessedOperator, require_operator

        campus_a = self._fresh_tenant()
        card_a = self._card(campus_a)
        campus_b = self._fresh_tenant()
        card_b = self._card(campus_b)
        june = datetime(2000, 6, 15, tzinfo=timezone.utc)

        with self._as_spine_app(campus_a) as c_a:
            with c_a.cursor() as cur:
                cur.execute(
                    "SELECT current_user, row_security_active('spine.ai_runs'::regclass)")
                self.assertEqual(cur.fetchone(), ("spine_app", True))
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
                    "model_version, prompt_hash, input_refs, output, tokens_in, "
                    "tokens_out, provider, created_at) VALUES "
                    "(%s, %s, 'u1', 'm', 'v', %s, '[]', '{}', 0, 14000000, NULL, %s)",
                    (campus_a, card_a, b"\x00", june),
                )  # $210
            self.assertEqual(
                S.month_spend(c_a, tenant_id=campus_a, now=june),
                S.MonthSpend(amount_usd=210.0, reached=True),
            )
            self.assertTrue(S.spend_ceiling_reached(c_a, tenant_id=campus_a, now=june))

            over_calls = []
            def refuse_call(step, prompt, on_progress):
                over_calls.append(step)
                raise AssertionError("model must not be called over campus ceiling")

            with patch.object(P, "spend_ceiling_reached",
                              partial(S.spend_ceiling_reached, now=june)):
                over_out = P.run_pipeline(
                    c_a, tenant_id=campus_a, card_id=card_a, call=refuse_call,
                    prompts=self._prompts(), input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda step: ("claude-haiku-4-5", "20251001"))
            self.assertEqual(over_calls, [])
            self.assertEqual(over_out["route"], "triage_review")
            self.assertEqual(over_out["causes"], ["spend_ceiling"])

        # Campus B has $90 in the same month and stays open under its own ceiling.
        with self._as_spine_app(campus_b) as c_b:
            with c_b.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
                    "model_version, prompt_hash, input_refs, output, tokens_in, "
                    "tokens_out, provider, created_at) VALUES "
                    "(%s, %s, 'u1', 'm', 'v', %s, '[]', '{}', 0, 6000000, NULL, %s)",
                    (campus_b, card_b, b"\x00", june),
                )  # $90
            self.assertEqual(
                S.month_spend(c_b, tenant_id=campus_b, now=june),
                S.MonthSpend(amount_usd=90.0, reached=False),
            )
            self.assertFalse(S.spend_ceiling_reached(c_b, tenant_id=campus_b, now=june))

        # Seeded tenant T (also below its own $200 ceiling in june) dispatches cleanly under spine_app.
        self._use(T)
        t_card = self._card(T)
        ok_calls = []
        def ok_spy(step, prompt, on_progress):
            ok_calls.append(step)
            on_progress()
            return _claim(step)

        with self._as_spine_app(T) as c_t:
            with patch.object(P, "spend_ceiling_reached",
                              partial(S.spend_ceiling_reached, now=june)):
                ok_out = P.run_pipeline(
                    c_t, tenant_id=T, card_id=t_card, call=ok_spy,
                    prompts=self._prompts(), input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        self.assertTrue(ok_calls)
        self.assertNotIn("spend_ceiling", ok_out["causes"])

        # GET /api/console/health under spine_app reports Campus A's own ceiling & subtotal.
        fake_op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            handle="fictional-health-op",
            display_name="Fictional Health Operator",
            tenant_id=campus_a,
            campus="Fictional Campus",
        )
        api_app.dependency_overrides[require_operator] = lambda: fake_op
        self.addCleanup(api_app.dependency_overrides.pop, require_operator, None)

        @contextmanager
        def app_conn_factory():
            with self._as_spine_app(campus_a) as c:
                yield c

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": campus_a, "SPINE_DATABASE_URL": db_util.DSN}),
            patch.object(console_api, "_conn", app_conn_factory),
            patch.object(console_api, "spend_ceiling_reached",
                         partial(S.spend_ceiling_reached, now=june)),
            patch.object(console_api, "spend_this_month_usd",
                         partial(S.spend_this_month_usd, now=june)),
        ):
            resp = TestClient(api_app).get("/api/console/health")

        self.assertEqual(resp.status_code, 200, resp.text)
        body = resp.json()
        self.assertTrue(body["db_reachable"])
        self.assertTrue(body["spend_ceiling_reached"])
        self.assertAlmostEqual(body["spend_this_month_usd"], 210.0, places=6)

    def test_spine_app_without_session_tenant_or_mismatched_tenant_fails_closed(self):
        """Buildout's Option B edge case: under spine_app (FORCE RLS on
        spine.ai_runs), a session with no app.tenant_id set (or empty,
        malformed, or mismatched app.tenant_id) would sum zero rows if
        unguarded. assert_session_tenant must fail closed with ValueError
        rather than returning $0 / False or calling the model."""
        campus_a = self._fresh_tenant()
        card_a = self._card(campus_a)
        campus_b = self._fresh_tenant()
        july = datetime(2000, 7, 15, tzinfo=timezone.utc)
        self._use(campus_a)
        self._run_row(campus_a, card_a, tokens_out=15_000_000, created_at=july)  # $225 > $200

        for label, session_tid in (
            ("unset", None),
            ("empty", ""),
            ("malformed", "not-a-uuid"),
            ("other_campus", campus_b),
        ):
            with self.subTest(session_tenant=label):
                with self._as_spine_app(session_tid) as app_conn:
                    with self.assertRaises(ValueError):
                        S.month_spend(app_conn, tenant_id=campus_a, now=july)
                    with self.assertRaises(ValueError):
                        S.spend_this_month_usd(app_conn, tenant_id=campus_a, now=july)
                    with self.assertRaises(ValueError):
                        S.spend_ceiling_reached(app_conn, tenant_id=campus_a, now=july)

        # Through the real pipeline on an unset-tenant spine_app connection:
        # fails closed before any model call happens.
        calls = []
        def spy(step, prompt, on_progress):
            calls.append(step)
            raise AssertionError("model must never be called when session tenant is unset")

        with self._as_spine_app(None) as app_conn:
            with patch.object(P, "spend_ceiling_reached",
                              partial(S.spend_ceiling_reached, now=july)):
                with self.assertRaises(ValueError):
                    P.run_pipeline(
                        app_conn, tenant_id=campus_a, card_id=card_a, call=spy,
                        prompts=self._prompts(), input_refs=["report:1"],
                        taxonomy_release="issue-taxonomy/v0",
                        model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        self.assertEqual(calls, [])

        # Also reach spend.py's assert_session_tenant directly inside run_pipeline
        # on an unset-tenant connection (bypassing enter_understanding's earlier card
        # lookup) and verify the refusal cites app.tenant_id with zero model calls.
        with self._as_spine_app(None) as app_conn:
            with (
                patch.object(P, "enter_understanding"),
                patch.object(P, "spend_ceiling_reached",
                             partial(S.spend_ceiling_reached, now=july)),
            ):
                with self.assertRaises(ValueError) as ctx:
                    P.run_pipeline(
                        app_conn, tenant_id=campus_a, card_id=card_a, call=spy,
                        prompts=self._prompts(), input_refs=["report:1"],
                        taxonomy_release="issue-taxonomy/v0",
                        model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        self.assertIn("app.tenant_id", str(ctx.exception))
        self.assertEqual(calls, [])

    def test_negative_token_row_fails_closed_in_live_sql(self):
        """A corrupt row carrying negative tokens in spine.ai_runs must fail
        closed with SpendScopeUnavailable even when larger positive rows
        exist in the same month."""
        tid = self._fresh_tenant()
        card = self._card(tid)
        aug = datetime(2000, 8, 15, tzinfo=timezone.utc)
        self._use(tid)
        self._run_row(tid, card, tokens_out=2_000_000, created_at=aug)
        self._run_row(tid, card, tokens_out=-100, created_at=aug)

        with self._as_spine_app(tid) as app_conn:
            with self.assertRaises(S.SpendScopeUnavailable):
                S.month_spend(app_conn, tenant_id=tid, now=aug)
            with self.assertRaises(S.SpendScopeUnavailable):
                S.spend_this_month_usd(app_conn, tenant_id=tid, now=aug)
            with self.assertRaises(S.SpendScopeUnavailable):
                S.spend_ceiling_reached(app_conn, tenant_id=tid, now=aug)

    def test_console_health_returns_200_with_unread_spend_on_corrupt_row_and_keeps_other_campus_intact(self):
        """A corrupt negative-token row in Campus A makes GET /api/console/health
        return 200 with db_reachable=True and unread spend (None, never False),
        while Campus B in the same UTC month still reports its exact $ and False."""
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api
        from packages.spine.api.app import app as api_app
        from packages.spine.api.session import WitnessedOperator, require_operator

        campus_a = self._fresh_tenant()
        card_a = self._card(campus_a)
        campus_b = self._fresh_tenant()
        card_b = self._card(campus_b)
        sep = datetime(2000, 9, 15, tzinfo=timezone.utc)

        self._use(campus_a)
        self._run_row(campus_a, card_a, tokens_out=2_000_000, created_at=sep)
        self._run_row(campus_a, card_a, tokens_out=-100, created_at=sep)

        self._use(campus_b)
        self._run_row(campus_b, card_b, tokens_out=6_000_000, created_at=sep)  # $90

        def call_health(tenant_id: str):
            op = WitnessedOperator(
                operator_id=str(uuid.uuid4()),
                handle="fictional-health-op",
                display_name="Fictional Health Operator",
                tenant_id=tenant_id,
                campus="Fictional Campus",
            )
            api_app.dependency_overrides[require_operator] = lambda: op
            try:
                with (
                    patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id,
                                            "SPINE_DATABASE_URL": db_util.DSN}),
                    patch.object(console_api, "spend_ceiling_reached",
                                 partial(S.spend_ceiling_reached, now=sep)),
                    patch.object(console_api, "spend_this_month_usd",
                                 partial(S.spend_this_month_usd, now=sep)),
                ):
                    return TestClient(api_app, raise_server_exceptions=False).get(
                        "/api/console/health")
            finally:
                api_app.dependency_overrides.pop(require_operator, None)

        resp_a = call_health(campus_a)
        self.assertEqual(resp_a.status_code, 200, resp_a.text[:200])
        body_a = resp_a.json()
        self.assertTrue(body_a["db_reachable"])
        self.assertIsNone(body_a["spend_ceiling_reached"])
        self.assertIsNone(body_a["spend_this_month_usd"])
        self.assertIsInstance(body_a["provider_breaker_open"], bool)
        self.assertIn(body_a["mind"], ("configured", "unconfigured"))

        resp_b = call_health(campus_b)
        self.assertEqual(resp_b.status_code, 200, resp_b.text[:200])
        body_b = resp_b.json()
        self.assertTrue(body_b["db_reachable"])
        self.assertIs(body_b["spend_ceiling_reached"], False)
        self.assertAlmostEqual(body_b["spend_this_month_usd"], 90.0, places=6)


if __name__ == "__main__":
    unittest.main()
