"""Issue #2533 live PostgreSQL 18 witness for non-finite `ai_model_prices`.

Proves on real PG18 with migration 0105's `CHECK (usd_per_mtok_* >= 0)`:
  1. PostgreSQL orders `'NaN'::numeric > 'Infinity'::numeric > 0`, so both
     `'NaN'::numeric` and `'Infinity'::numeric` satisfy 0105's table CHECK
     constraint and can be inserted into `spine.ai_model_prices`.
  2. `router.price_in_force()` refuses `'NaN'::numeric` and
     `'Infinity'::numeric` in EVERY price column (`usd_per_mtok_in`,
     `usd_per_mtok_cached_in`, `usd_per_mtok_out`) fail-closed with
     `ValueError` (never returning `nan`/`inf` and never misclassifying the
     corrupted row as `UnpricedPair`).
  3. `worker.understanding_gaps()` and `worker.assemble_understanding()` fail
     closed with `ValueError` rather than booting on a `NaN`/`Infinity` price
     row.

Every mutation runs inside an abandoned (rolled-back) transaction so the
seeded HANDOFF 2026-08-20 rows remain untouched.
"""
from __future__ import annotations

import contextlib
from datetime import date
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS,
    UnpricedPair,
    price_in_force,
)

T1 = db_util.TENANT
SEED_MODEL = "accounts/fireworks/routers/kimi-k3-us"
CITE = "TEST 2026-12-14"
FAKE_FW_KEY = "fw-test-fake-key-000000"
FW_KEY_ENV = PROVIDERS["fireworks"].key_env
WINDOW = lambda _now: "business_hours"  # noqa: E731


class _Rolled(Exception):
    """Sentinel that abandons a fixture transaction."""


class NonFiniteModelPricesLivePgTest(unittest.TestCase):
    """Live PG18 witness for issue #2533 (`router.price_in_force`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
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

    def _insert_price_row(self, cur, *, model_id: str, vals: tuple[str, str, str]):
        cur.execute(
            "INSERT INTO spine.ai_model_prices "
            "(provider, model_id, usd_per_mtok_in, usd_per_mtok_cached_in, "
            "usd_per_mtok_out, authority, cite, ratified_at, source) "
            "VALUES ('fireworks', %s, %s::numeric, %s::numeric, %s::numeric, "
            "'FOUNDER_RATIFIED', %s, %s, 'issue 2533 pg witness')",
            (model_id, vals[0], vals[1], vals[2], CITE, date(2026, 12, 14)),
        )

    def test_pg_accepts_nan_and_infinity_past_check_and_price_in_force_refuses_fail_closed(self):
        columns = (
            "usd_per_mtok_in",
            "usd_per_mtok_cached_in",
            "usd_per_mtok_out",
        )
        for bad_literal in ("NaN", "Infinity"):
            for col_idx, col_name in enumerate(columns):
                vals = ["3.00", "0.30", "15.00"]
                vals[col_idx] = bad_literal
                model_id = f"fictional-2533-{bad_literal.lower()}-{col_name}"
                with self.subTest(literal=bad_literal, column=col_name):
                    with self._rolled_back() as cur:
                        # Positive control: PG18's `CHECK (... >= 0)` admits NaN/Infinity.
                        self._insert_price_row(
                            cur, model_id=model_id, vals=tuple(vals)
                        )
                        with self.assertRaises(ValueError) as caught:
                            price_in_force(self.conn, "fireworks", model_id)
                        self.assertNotIsInstance(caught.exception, UnpricedPair)
                        self.assertIn(col_name, str(caught.exception))

        # Control: the seeded HANDOFF row is untouched and still returns valid floats.
        self.assertEqual(
            price_in_force(self.conn, "fireworks", SEED_MODEL),
            (3.0, 0.3, 15.0),
        )

    def test_worker_boot_pricing_gate_refuses_latest_nan_and_infinity_price_row(self):
        for bad_literal in ("NaN", "Infinity"):
            with self.subTest(literal=bad_literal):
                with self._rolled_back() as cur:
                    # Newer ratified_at shadows the HANDOFF 2026-08-20 price row.
                    self._insert_price_row(
                        cur,
                        model_id=SEED_MODEL,
                        vals=(bad_literal, "0.30", "15.00"),
                    )
                    with mock.patch.dict(
                        os.environ,
                        {
                            FW_KEY_ENV: FAKE_FW_KEY,
                            "SPINE_DATABASE_URL": db_util.DSN,
                            "SPINE_TENANT_ID": T1,
                        },
                    ):
                        with self.assertRaises(ValueError):
                            worker.understanding_gaps(
                                self.conn, window_at=WINDOW
                            )
                        with self.assertRaises(ValueError):
                            worker.assemble_understanding(
                                self.conn,
                                window_at=WINDOW,
                                host="127.0.0.1",
                                port=1,
                            )

        self.assertEqual(
            price_in_force(self.conn, "fireworks", SEED_MODEL),
            (3.0, 0.3, 15.0),
        )


if __name__ == "__main__":
    unittest.main()
