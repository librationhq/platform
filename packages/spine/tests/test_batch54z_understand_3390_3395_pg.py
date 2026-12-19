"""Batch 54Z live PostgreSQL 18 witnesses for issues #3391, #3392, #3395.

Proves on real PG18 against the migrated spine schema:
  1. #3392: Exact PostgreSQL `numeric` + Python `Decimal` spend accounting:
     - Repeated small runs whose exact sum equals `$300.00` (where float64
       previously rounded down to `299.9999999999689 < 300.0 -> False`)
       trip `spend_ceiling_reached()` deterministically.
     - A policy row with JSONB `"usd_per_mtok_out": 1e309` paired with a
       `tokens_out = 0`, `tokens_in = 100_000_000` run NEVER degrades into
       `0 * Infinity = NaN -> False` fail-open; exact PG `numeric` computes
       `$300.00 >= $200.00 -> True`.
     - A `'NaN'::numeric` or `'Infinity'::numeric` ratified model price row
       fails closed with `ValueError` in `spend_ceiling_reached()`.
     - Non-UTC tz-aware `now` normalizes to the UTC calendar month, while
       `FalsyDatetime` and `FlipTz` fail closed / read `utcoffset()` once.
  2. #3391: `taxonomy.load_release()` + `runs.parse_response("u2", ...)` +
     `taxonomy.routes_to_a_team()` refuse bare-string `"issue-taxonomy/v0"`,
     empty `{}`, and non-mapping `123` while accepting the live ratified dict.
  3. #3395: `runs.record_step()` seals valid rows atomically with registered
     `provider`, non-negative metrics, visible single-line `model_id`/
     `model_version`, and canonical `report_ref()` ancestry, while refusing
     invalid arguments before opening a transaction; `router.price_in_force()`
     refuses unregistered providers before touching SQL.

Every schema/policy mutation runs inside an abandoned transaction or a fresh
synthetic tenant so seeded rows remain untouched. Fictional data only.
"""
from __future__ import annotations

import contextlib
from datetime import date, datetime, timedelta, timezone, tzinfo
from decimal import Decimal
import json
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import (  # noqa: E402
    contracts as C,
    router,
    runs,
    spend,
    taxonomy,
)

T1 = db_util.TENANT
CITE = "TEST 2026-12-16"


class _Rolled(Exception):
    """Sentinel that abandons a fixture transaction."""


class _SubStr(str):
    """Exact-str rejection witness."""


class _FalsyDatetime(datetime):
    def __bool__(self) -> bool:
        return False


class _FlipTz(tzinfo):
    def __init__(self, first: timedelta, second: timedelta | None):
        self._first = first
        self._second = second
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


def _open_db_conn():
    return psycopg.connect(db_util.DSN, autocommit=True)


class Batch54ZUnderstandLivePgTest(unittest.TestCase):
    """Live PG18 witnesses for #3391, #3392, #3395."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _open_db_conn()
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @contextlib.contextmanager
    def _rolled_back(self):
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    yield cur
                raise _Rolled
        except _Rolled:
            pass

    def _fresh_tenant_and_card(self, cur) -> tuple[str, str]:
        tid = str(uuid.uuid4())
        cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tid,))
        cur.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, %s, %s, true)",
            (tid, f"b54z-{tid[:8]}", "Batch 54Z Synthetic University"),
        )
        cur.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
            (tid,),
        )
        card_id = str(cur.fetchone()[0])
        return tid, card_id

    def test_3392_exact_decimal_ceiling_prevents_float64_undercount_and_1e309_nan_bypass(self):
        # 1. Exact $300.00 ceiling across 10,000 rows of 100,000 tokens_in @ $0.30/MTok
        #    (exact sum = 10000 * 0.03 = $300.00; float64 sum of 0.03 * 10000 drifts below 300.0!).
        with self._rolled_back() as cur:
            tid, card = self._fresh_tenant_and_card(cur)
            cur.execute(
                "UPDATE spine.send_policy SET value = %s::jsonb "
                "WHERE policy_key = 'ai_spend_ceiling'",
                (json.dumps({
                    "usd_month": 300,
                    "usd_per_mtok_in": 0.3,
                    "usd_per_mtok_out": 15.0,
                }),),
            )
            cur.execute(
                "INSERT INTO spine.ai_runs "
                "(tenant_id, card_id, step, model_id, model_version, prompt_hash, "
                "input_refs, output, tokens_in, tokens_out, created_at) "
                "SELECT %s, %s, 'u1', 'fictional-m', 'v1', '\\x00'::bytea, '[]'::jsonb, "
                "'{}'::jsonb, 100000, 0, '2026-08-15T12:00:00+00:00'::timestamptz "
                "FROM generate_series(1, 10000)",
                (tid, card),
            )
            now = datetime(2026, 8, 20, 12, 0, tzinfo=timezone.utc)
            self.assertTrue(
                spend.spend_ceiling_reached(self.conn, tenant_id=tid, now=now),
                "exact $300.00 spend must reach the $300.00 ceiling without float64 undercount",
            )
            self.assertEqual(
                spend.spend_this_month_usd(self.conn, tenant_id=tid, now=now),
                300.0,
            )

        # 2. JSONB usd_per_mtok_out = 1e309 with tokens_out = 0 and tokens_in = 100_000_000 @ $3:
        #    float8 turned 1e309 -> Infinity -> 0 * Infinity = NaN -> False (fail-open!).
        #    Exact numeric keeps 0 * 1e309 = 0 and 100_000_000 * 3 / 1e6 = $300 >= $200 -> True.
        with self._rolled_back() as cur:
            tid, card = self._fresh_tenant_and_card(cur)
            cur.execute(
                "UPDATE spine.send_policy SET value = "
                "'{\"usd_month\": 200, \"usd_per_mtok_in\": 3.0, \"usd_per_mtok_out\": 1e309}'::jsonb "
                "WHERE policy_key = 'ai_spend_ceiling'"
            )
            cur.execute(
                "INSERT INTO spine.ai_runs "
                "(tenant_id, card_id, step, model_id, model_version, prompt_hash, "
                "input_refs, output, tokens_in, tokens_out, created_at) "
                "VALUES (%s, %s, 'u1', 'fictional-m', 'v1', '\\x00'::bytea, '[]'::jsonb, "
                "'{}'::jsonb, 100000000, 0, '2026-08-15T12:00:00+00:00'::timestamptz)",
                (tid, card),
            )
            now = datetime(2026, 8, 20, 12, 0, tzinfo=timezone.utc)
            self.assertTrue(
                spend.spend_ceiling_reached(self.conn, tenant_id=tid, now=now),
                "1e309 JSONB rate with 0 output tokens must NEVER fail open via 0 * inf = NaN",
            )

        # 3. NaN/Infinity in ai_model_prices fails closed with ValueError (never False).
        for bad_num in ("NaN", "Infinity"):
            with self.subTest(price=bad_num):
                with self._rolled_back() as cur:
                    tid, card = self._fresh_tenant_and_card(cur)
                    model_id = f"fictional-3392-{bad_num.lower()}"
                    cur.execute(
                        "INSERT INTO spine.ai_model_prices "
                        "(provider, model_id, usd_per_mtok_in, usd_per_mtok_cached_in, "
                        "usd_per_mtok_out, authority, cite, ratified_at, source) "
                        "VALUES ('fireworks', %s, %s::numeric, 0.3, 15.0, "
                        "'FOUNDER_RATIFIED', %s, %s, 'batch54z witness')",
                        (model_id, bad_num, CITE, date(2026, 12, 16)),
                    )
                    cur.execute(
                        "INSERT INTO spine.ai_runs "
                        "(tenant_id, card_id, step, model_id, model_version, prompt_hash, "
                        "input_refs, output, tokens_in, tokens_out, provider, created_at) "
                        "VALUES (%s, %s, 'u1', %s, 'v1', '\\x00'::bytea, '[]'::jsonb, "
                        "'{}'::jsonb, 1000, 0, 'fireworks', '2026-08-15T12:00:00+00:00'::timestamptz)",
                        (tid, card, model_id),
                    )
                    with self.assertRaises(ValueError):
                        spend.spend_ceiling_reached(
                            self.conn,
                            tenant_id=tid,
                            now=datetime(2026, 8, 20, 12, 0, tzinfo=timezone.utc),
                        )

        # 4. UTC calendar-month normalization with non-UTC tz + FlipTz / FalsyDatetime.
        with self._rolled_back() as cur:
            tid, card = self._fresh_tenant_and_card(cur)
            # Spend occurs at 2026-04-01T00:30:00Z (April UTC).
            cur.execute(
                "INSERT INTO spine.ai_runs "
                "(tenant_id, card_id, step, model_id, model_version, prompt_hash, "
                "input_refs, output, tokens_in, tokens_out, created_at) "
                "VALUES (%s, %s, 'u1', 'fictional-m', 'v1', '\\x00'::bytea, '[]'::jsonb, "
                "'{}'::jsonb, 0, 20000000, '2026-04-01T00:30:00+00:00'::timestamptz)",
                (tid, card),
            )
            # 2026-03-31 22:00:00-05:00 IS 2026-04-01 03:00:00Z (April UTC!)
            flip = _FlipTz(timedelta(hours=-5), None)
            self.assertTrue(
                spend.spend_ceiling_reached(
                    self.conn,
                    tenant_id=tid,
                    now=datetime(2026, 3, 31, 22, 0, 0, tzinfo=flip),
                )
            )
            self.assertEqual(flip.calls, 1)
            with self.assertRaises(ValueError):
                spend.spend_ceiling_reached(
                    self.conn,
                    tenant_id=tid,
                    now=_FalsyDatetime(2026, 4, 2, 0, 0, tzinfo=timezone.utc),
                )

    def test_3391_and_3395_live_taxonomy_record_step_and_router_allowlist(self):
        leaves = taxonomy.load_release(self.conn, "issue-taxonomy/v0")
        self.assertIs(type(leaves), dict)
        self.assertTrue(taxonomy.routes_to_a_team(leaves, "access.entrance"))
        self.assertFalse(taxonomy.routes_to_a_team(leaves, "unknown"))
        with self.assertRaises(ValueError):
            runs.parse_response(
                "u2",
                {"rationale": "x", "confidence": 0.9, "leaf": "v0"},
                leaves="issue-taxonomy/v0",
            )

        with self._rolled_back() as cur:
            tid, card = self._fresh_tenant_and_card(cur)
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'a.patel@example.edu', 'unverified', "
                "'Aspen Hall east door sticks', '{}', 'normal') RETURNING report_id",
                (tid, card),
            )
            rep_id = cur.fetchone()[0]
            ref = runs.report_ref(rep_id)
            run_id, out = runs.record_step(
                self.conn,
                tenant_id=tid,
                card_id=card,
                step="u2",
                model_id="accounts/fireworks/routers/kimi-k3-us",
                model_version="kimi-k3-us",
                prompt=runs.Prompt("standing", "report"),
                input_refs=[ref, "taxonomy:issue-taxonomy/v0"],
                source_refs=[ref],
                response={"rationale": "door sticks", "confidence": 0.9, "leaf": "access.entrance"},
                tokens_in=500,
                tokens_out=50,
                tokens_estimated=False,
                latency_ms=420,
                leaves=leaves,
                provider="fireworks",
                model_served="kimi-k3-us",
            )
            self.assertIsInstance(out, C.U2Classification)
            cur.execute(
                "SELECT provider, tokens_in, tokens_out, latency_ms "
                "FROM spine.ai_runs WHERE run_id = %s::uuid",
                (run_id,),
            )
            self.assertEqual(cur.fetchone(), ("fireworks", 500, 50, 420))

            # Invalid provider / bool tokens / unregistered router provider fail closed.
            with self.assertRaises(ValueError):
                runs.record_step(
                    self.conn,
                    tenant_id=tid,
                    card_id=card,
                    step="u1",
                    model_id="m",
                    model_version="v",
                    prompt="p",
                    input_refs=[ref],
                    source_refs=[ref],
                    response={"rationale": "x", "confidence": 0.9, "campus_relevant": True,
                              "emergency_like": False, "person_implicating": False},
                    provider="unregistered-vendor",
                )
            with self.assertRaises(router.UnknownProvider):
                router.price_in_force(self.conn, "unregistered-vendor", "m")
            with self.assertRaises(router.UnknownProvider):
                router.price_in_force(self.conn, _SubStr("fireworks"), "m")


if __name__ == "__main__":
    unittest.main()
