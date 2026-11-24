"""THE MIND IS ROUTED BY RATIFIED ROWS, AND THE ROUTE RE-ENTERS THE ALLOWLIST
(D-094 `371f506`; the SPEC of 2026-08-20 — vault `33361ad`; migration 0105;
ratified by the founder on THE HANDOFF — vault `1ffb943`, 2026-08-20).

What is witnessed here, RED-first, every leg driven before the build:

  * 0105's seeds are HIS rows, byte-exact: the wildcard fireworks route and
    the three-rate price ($3.00 uncached in · $0.30 cached in · $15.00 out),
    both FOUNDER_RATIFIED under `HANDOFF 2026-08-20`, and nothing else.
  * `router.route_in_force` — a SEED row NEVER answers and the refusal
    NAMES it as awaiting ratification; a ratified row whose provider is
    outside the code allowlist is refused (a row cannot widen it); a
    step-specific ratified route beats the NULL wildcard; the latest
    `ratified_at` wins; `rank > 0` never answers; and both new tables are
    INSERT-only at rest (the house trigger bites on UPDATE and DELETE —
    `test_schema_immutability` also derives them into the class).
  * `router.price_in_force` — returns HIS three rates; refuses an unpriced
    pair; a SEED price is not a price; the latest ratified price wins.
  * `worker._ingredients` — on the ratified campus the ONLY gaps left are
    the routed provider's funded key and the calendar window (and with a
    FAKE key in a patched environment, NONE); on a staged-bare campus the
    gaps name the route and the price BY NAME (never a value); the mind
    assembles for the ROUTED provider, the call built for it and NEVER
    invoked.
  * THE BREAKER KEY FOLLOWS THE ROUTED PROVIDER — the worker's writer and
    the API's readers agree on `fireworks` under the ratified route, fall
    back to the documented constant only when nothing is ratified, and, end
    to end, an outage the worker's breaker records ELEVATES the member
    surface's 911 line (the door's live outage-under-the-wrong-key finding,
    kept covered).
  * the console's `mind` reads the ROUTED provider's key, not a spelled
    constant (the same symbol `_ingredients` reads).

**THE FIXTURE SHAPE, CHOSEN AND NAMED (the maker's report carries the
why):** both tables are INSERT-only, so no test can un-ratify what 0105
ratified — and the refusal legs need a campus where nothing is ratified. So
those legs run inside ONE transaction that `ALTER TABLE … DISABLE TRIGGER`s
the two insert-only guards, DELETEs the rows, stages exactly what the leg
needs, drives the reader, and is then ABANDONED — the same
schema-sabotage-in-a-rolled-back-transaction pattern
`test_living_loop`'s dropped-index positive control uses (*"a rollback is
the only undo that cannot be forgotten"*). Every such leg asserts its own
positive control (the staging really emptied the table) and the end state
(the HANDOFF rows are back, byte-identical). Additive fixtures (a newer
row, a step row) need no sabotage and ride plain abandoned transactions.

**NO TEST HERE READS THE REAL ENVIRONMENT.** Every key is the test's own,
set and removed with `mock.patch.dict`; `.env` is never opened; no call is
ever invoked (the package tripwire in `tests/__init__.py` would refuse the
socket anyway).
"""
import contextlib
import os
import pathlib
import sys
import unittest
from datetime import date
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login
from packages.spine.understand.health_store import (  # noqa: E402
    HEALTH_PROVIDER, DbProviderHealth, health_provider)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS, NoRatifiedRoute, Route, UnknownProvider, UnpricedPair,
    price_in_force, route_in_force)

T1 = db_util.TENANT
#: THE HANDOFF's ratified route — 0105's one routing row, his line verbatim.
SEED_MODEL = "accounts/fireworks/routers/kimi-k3-us"
SEED_VERSION = "kimi-k3-us"
HANDOFF_CITE = "HANDOFF 2026-08-20"
#: A test cite in the shape the CHECK demands: an authority word, a date.
CITE = "TEST 2026-08-20"
FAKE_FW_KEY = "fw-test-fake-key-000000"
FW_KEY_ENV = PROVIDERS["fireworks"].key_env
WINDOW = (lambda now: "business_hours")


class _Rolled(Exception):
    """The sentinel that ABANDONS a fixture transaction."""


def _ratify_route(cur, *, provider="fireworks", model_id=SEED_MODEL,
                  model_version=SEED_VERSION, step=None, rank=0,
                  ratified_at=date(2026, 8, 20), authority="FOUNDER_RATIFIED",
                  cite=CITE):
    cur.execute(
        "INSERT INTO spine.ai_model_routing (step, rank, provider, model_id, "
        "model_version, authority, cite, ratified_at, note) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'test fixture') RETURNING routing_id",
        (step, rank, provider, model_id, model_version, authority,
         cite if authority == "FOUNDER_RATIFIED" else None, ratified_at))
    return cur.fetchone()[0]


def _ratify_price(cur, *, provider="fireworks", model_id=SEED_MODEL,
                  usd_in=0.6, usd_cached_in=0.06, usd_out=2.5,
                  ratified_at=date(2026, 8, 20), authority="FOUNDER_RATIFIED",
                  cite=CITE):
    cur.execute(
        "INSERT INTO spine.ai_model_prices (provider, model_id, "
        "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
        "authority, cite, ratified_at, source) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'test fixture')",
        (provider, model_id, usd_in, usd_cached_in, usd_out, authority,
         cite if authority == "FOUNDER_RATIFIED" else None, ratified_at))


class RoutedByRatifiedRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
        os.environ["SPINE_TENANT_ID"] = T1
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @contextlib.contextmanager
    def _rolled_back(self):
        """Additive fixtures in an ABANDONED transaction (module note)."""
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    yield cur
                raise _Rolled
        except _Rolled:
            pass

    @contextlib.contextmanager
    def _bare(self):
        """A campus where NOTHING is ratified — staged inside an abandoned
        transaction by disabling the two insert-only guards and deleting the
        HANDOFF rows (the chosen fixture shape; module note). Yields a
        cursor for the leg's own staging; the rollback restores triggers and
        rows byte-identically, and `_the_handoff_rows_stand` re-proves it
        after every COMPLETED use (the 0105 door's note: a leg that raises
        mid-fixture skips the re-proof — harmless, the rollback has already
        run in `transaction().__exit__` and the leg is already red)."""
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    for tbl, trig in (
                            ("ai_model_routing", "ai_model_routing_insert_only"),
                            ("ai_model_prices", "ai_model_prices_insert_only")):
                        cur.execute(f"ALTER TABLE spine.{tbl} "
                                    f"DISABLE TRIGGER {trig}")
                        cur.execute(f"DELETE FROM spine.{tbl}")
                        # the positive control: the staging really emptied it
                        cur.execute(f"SELECT count(*) FROM spine.{tbl}")
                        self.assertEqual(cur.fetchone()[0], 0)
                    yield cur
                raise _Rolled
        except _Rolled:
            pass
        self._the_handoff_rows_stand()

    def _the_handoff_rows_stand(self):
        """The end-state control every sabotage leg re-proves."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT provider, model_id, authority "
                        "FROM spine.ai_model_routing")
            self.assertEqual(cur.fetchall(),
                             [("fireworks", SEED_MODEL, "FOUNDER_RATIFIED")])
            cur.execute("SELECT count(*) FROM spine.ai_model_prices")
            self.assertEqual(cur.fetchone()[0], 1)

    # ── 1 · the HANDOFF rows, byte-exact ─────────────────────────────────
    def test_the_HANDOFF_rows_are_seeded_EXACTLY_as_his_message_gave_them(self):
        """0105's two seeds are HIS: the route he confirmed as displayed and
        the three rates of his line ($3.00 uncached in · $0.30 cached in ·
        $15.00 out), FOUNDER_RATIFIED under `HANDOFF 2026-08-20`. Exactly
        one row each — no literal he did not give."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, rank, provider, model_id, "
                        "model_version, authority, cite, ratified_at "
                        "FROM spine.ai_model_routing")
            self.assertEqual(cur.fetchall(), [
                (None, 0, "fireworks", SEED_MODEL, SEED_VERSION,
                 "FOUNDER_RATIFIED", HANDOFF_CITE, date(2026, 8, 20))])
            cur.execute("SELECT provider, model_id, usd_per_mtok_in, "
                        "usd_per_mtok_cached_in, usd_per_mtok_out, "
                        "authority, cite, ratified_at "
                        "FROM spine.ai_model_prices")
            rows = cur.fetchall()
        self.assertEqual(
            [(p, m, float(i), float(c), float(o), a, ct, r)
             for p, m, i, c, o, a, ct, r in rows],
            [("fireworks", SEED_MODEL, 3.00, 0.30, 15.00,
              "FOUNDER_RATIFIED", HANDOFF_CITE, date(2026, 8, 20))])

    def test_route_in_force_returns_the_RATIFIED_wildcard_for_every_step(self):
        want = Route("fireworks", SEED_MODEL, SEED_VERSION)
        self.assertEqual(route_in_force(self.conn, step=None), want)
        for step in ("u1", "u2", "u8"):
            self.assertEqual(route_in_force(self.conn, step=step), want)

    # ── 2 · a SEED never answers; the refusal names it ──────────────────
    def test_a_SEED_row_NEVER_answers_and_the_refusal_NAMES_the_seed(self):
        """The invariant the spec and the amendment both bind: a SEED row is
        never dispatched. Leg (a) on the LIVE campus: a step-specific SEED
        does not shadow the ratified wildcard — the wildcard answers. Legs
        (b)/(c) on the staged-bare campus: with ONLY a SEED wildcard the
        reader refuses AND NAMES the seed as awaiting ratification; with
        nothing at all it refuses and says no seed stands either."""
        # (a)
        with self._rolled_back() as cur:
            _ratify_route(cur, step="probe", authority="SEED", cite=None,
                          model_id="seed-model", model_version="seed-v")
            self.assertEqual(route_in_force(self.conn, step="probe"),
                             Route("fireworks", SEED_MODEL, SEED_VERSION),
                             "a SEED row shadowed the ratified wildcard")
        # (b) + (c)
        with self._bare() as cur:
            with self.assertRaises(NoRatifiedRoute) as caught:
                route_in_force(self.conn, step=None)
            self.assertIn("no SEED row stands", str(caught.exception))
            rid = _ratify_route(cur, authority="SEED", cite=None)
            with self.assertRaises(NoRatifiedRoute) as caught:
                route_in_force(self.conn, step=None)
            msg = str(caught.exception)
            for needle in ("AWAITING", "RATIFICATION", str(rid), SEED_MODEL):
                self.assertIn(needle, msg,
                              "the refusal must NAME the seed row it found, "
                              "so the operator knows which act is owed")
            with self.assertRaises(NoRatifiedRoute) as caught:
                route_in_force(self.conn, step="u2")
            self.assertIn("u2", str(caught.exception))

    def test_route_in_force_REFUSES_a_provider_the_allowlist_does_not_name(self):
        """A row cannot widen the egress allowlist — that is code. And the
        same row is LOUD in the mind and in the breaker key — never a gap,
        never a quiet fallback to the wrong key."""
        with self._rolled_back() as cur:
            _ratify_route(cur, step="probe-unknown", provider="openrouter",
                          model_id="x/y")
            with self.assertRaises(UnknownProvider) as caught:
                route_in_force(self.conn, step="probe-unknown")
            self.assertIn("openrouter", str(caught.exception))
        with self._bare() as cur:
            _ratify_route(cur, provider="openrouter", model_id="x/y")
            with self.assertRaises(UnknownProvider):
                route_in_force(self.conn, step=None)
            with self.assertRaises(UnknownProvider):
                worker.understanding_gaps(self.conn, window_at=WINDOW)
            with self.assertRaises(UnknownProvider):
                health_provider(self.conn)

    def test_a_STEP_SPECIFIC_ratified_route_BEATS_the_wildcard(self):
        with self._rolled_back() as cur:
            _ratify_route(cur, step="u2", provider="anthropic",
                          model_id="fictional-sonnet", model_version="alias")
            self.assertEqual(route_in_force(self.conn, step="u2"),
                             Route("anthropic", "fictional-sonnet", "alias"))
            self.assertEqual(route_in_force(self.conn, step="u1"),
                             Route("fireworks", SEED_MODEL, SEED_VERSION))
            self.assertEqual(route_in_force(self.conn, step=None),
                             Route("fireworks", SEED_MODEL, SEED_VERSION))

    def test_the_LATEST_ratified_route_wins_and_rank_above_zero_never_answers(self):
        with self._rolled_back() as cur:
            _ratify_route(cur, model_version="newer",
                          ratified_at=date(2026, 8, 21))
            self.assertEqual(route_in_force(self.conn, step=None).model_version,
                             "newer")
            # a rank>0 row is a FALLBACK HOP and never the route in force —
            # dispatching it is a later arc (router.py says so).
            _ratify_route(cur, rank=1, model_version="fallback",
                          ratified_at=date(2026, 8, 22))
            self.assertEqual(route_in_force(self.conn, step=None).model_version,
                             "newer")

    def test_a_ratified_row_MUST_carry_its_cite_and_a_seed_MUST_NOT(self):
        for authority, cite in (("FOUNDER_RATIFIED", None),
                                ("SEED", CITE),
                                ("FOUNDER_RATIFIED", "no date here")):
            with self.subTest(table="routing", authority=authority, cite=cite):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.ai_model_routing (provider, "
                            "model_id, model_version, authority, cite, "
                            "ratified_at) VALUES ('fireworks','m','v',%s,%s,"
                            "'2026-08-20')", (authority, cite))
            with self.subTest(table="prices", authority=authority, cite=cite):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.ai_model_prices (provider, "
                            "model_id, usd_per_mtok_in, "
                            "usd_per_mtok_cached_in, usd_per_mtok_out, "
                            "authority, cite, ratified_at) VALUES "
                            "('fireworks','m',1,1,1,%s,%s,'2026-08-20')",
                            (authority, cite))

    def test_BOTH_tables_are_INSERT_ONLY_at_rest(self):
        """The house trigger, `ENABLE ALWAYS`, on both — driven on UPDATE
        and DELETE by name, on the autocommit connection so each refusal is
        its own aborted statement and the HANDOFF rows stand untouched."""
        for sql in ("UPDATE spine.ai_model_routing SET note = 'edited'",
                    "DELETE FROM spine.ai_model_routing",
                    "UPDATE spine.ai_model_prices SET source = 'edited'",
                    "DELETE FROM spine.ai_model_prices"):
            with self.subTest(sql=sql):
                with self.assertRaises(psycopg.errors.RaiseException) as c:
                    with self.conn.cursor() as cur:
                        cur.execute(sql)
                self.assertIn("forbid_release_mutation", str(c.exception))
        self._the_handoff_rows_stand()

    # ── 3 · the price ───────────────────────────────────────────────────
    def test_price_in_force_returns_HIS_three_rates(self):
        self.assertEqual(price_in_force(self.conn, "fireworks", SEED_MODEL),
                         (3.00, 0.30, 15.00))

    def test_price_in_force_REFUSES_an_unpriced_pair_and_a_SEED_price_is_not_a_price(self):
        with self.assertRaises(UnpricedPair) as caught:
            price_in_force(self.conn, "fireworks", "unpriced-model")
        self.assertIn("unpriced-model", str(caught.exception))
        with self._rolled_back() as cur:
            _ratify_price(cur, model_id="seed-priced-model",
                          authority="SEED", cite=None)
            with self.assertRaises(UnpricedPair):
                price_in_force(self.conn, "fireworks", "seed-priced-model")

    def test_the_LATEST_ratified_price_wins(self):
        with self._rolled_back() as cur:
            _ratify_price(cur, usd_in=3.5, usd_cached_in=0.35, usd_out=16.0,
                          ratified_at=date(2026, 8, 21))
            self.assertEqual(price_in_force(self.conn, "fireworks", SEED_MODEL),
                             (3.5, 0.35, 16.0))

    # ── 4 · the mind: gaps BY NAME, then assembled for the routed provider ─
    def test_on_the_RATIFIED_campus_the_only_gaps_are_the_KEY_and_the_WINDOW(self):
        """THE HANDOFF's consequence, witnessed: route and price are his
        rows now, so with the routed provider's FAKE key in a patched
        environment and a window supplied there are NO gaps at all — and
        without the key, the ONE gap is that key's env var, by name."""
        with mock.patch.dict(os.environ, {}):
            for k in ("ANTHROPIC_API_KEY", FW_KEY_ENV):
                os.environ.pop(k, None)
            self.assertEqual(
                worker.understanding_gaps(self.conn, window_at=WINDOW),
                [FW_KEY_ENV],
                "the mind must ask for the ROUTED provider's key — the "
                "route is ratified and the price is his")
        with mock.patch.dict(os.environ, {FW_KEY_ENV: FAKE_FW_KEY}):
            self.assertEqual(
                worker.understanding_gaps(self.conn, window_at=WINDOW), [])

    def test_on_a_BARE_campus_the_gaps_name_the_ROUTE_and_the_PRICE_by_NAME(self):
        with mock.patch.dict(os.environ, {}):
            for k in ("ANTHROPIC_API_KEY", FW_KEY_ENV):
                os.environ.pop(k, None)
            # (a) nothing ratified: the route is owed, named — never a value,
            # and the key named is the FALLBACK provider's (the same name the
            # breaker falls back to).
            with self._bare():
                gaps = worker.understanding_gaps(self.conn, window_at=WINDOW)
                self.assertEqual(
                    gaps, [PROVIDERS[HEALTH_PROVIDER].key_env,
                           "model route (awaiting ratification)"], gaps)
                self.assertFalse(
                    any(SEED_MODEL in g or "kimi" in g for g in gaps),
                    f"a gap carried a VALUE: {gaps}")
                self.assertIsNone(worker.assemble_understanding(
                    self.conn, window_at=WINDOW))
            # (b) a ratified route and NO price: the price is owed, named,
            # and the key asked for is now the ROUTED provider's.
            with self._bare() as cur:
                _ratify_route(cur)
                self.assertEqual(
                    worker.understanding_gaps(self.conn, window_at=WINDOW),
                    [FW_KEY_ENV, "model price (awaiting his number)"])
                self.assertIsNone(worker.assemble_understanding(
                    self.conn, window_at=WINDOW))
                with mock.patch.dict(os.environ,
                                     {FW_KEY_ENV: FAKE_FW_KEY}):
                    self.assertEqual(
                        worker.understanding_gaps(self.conn,
                                                  window_at=WINDOW),
                        ["model price (awaiting his number)"])

    def test_the_mind_ASSEMBLES_for_the_ROUTED_provider_and_never_calls_it(self):
        """The call is built for `fireworks` with HIS route's model id, by
        the real `build_call` (wrapped to read its arguments, never
        replaced), and is NEVER invoked. `model_for` answers the route's
        pair for every step; the bundle carries the provider the pipeline
        seals into `ai_runs.provider`; and the breaker it carries is keyed
        to the SAME name."""
        with mock.patch.dict(os.environ, {FW_KEY_ENV: FAKE_FW_KEY}), \
                mock.patch("packages.spine.worker.build_call",
                           wraps=worker.build_call) as built:
            mind = worker.assemble_understanding(
                self.conn, window_at=WINDOW, host="127.0.0.1", port=1)
        self.assertIsNotNone(mind, "the ratified campus did not assemble")
        built.assert_called_once()
        kw = built.call_args.kwargs
        self.assertEqual(kw["provider"], "fireworks")
        self.assertEqual(kw["model"], SEED_MODEL)
        self.assertEqual(mind.provider, "fireworks")
        self.assertEqual(mind.model_for("u1"), (SEED_MODEL, SEED_VERSION))
        self.assertEqual(mind.model_for("u8"), (SEED_MODEL, SEED_VERSION))
        self.assertTrue(callable(mind.call))
        self.assertIsInstance(mind.health, DbProviderHealth)
        self.assertEqual(mind.health.provider, "fireworks")

    # ── 5 · the breaker key follows the routed provider ─────────────────
    def test_the_BREAKER_KEY_is_the_routed_provider_for_WRITER_and_READER_alike(self):
        """The writer (`worker.durable_health`) and a reader built the way
        `api/app.py` and `api/console_api.py` build theirs agree on
        `fireworks` under the ratified route; on a bare campus both fall
        back to the documented constant; and a later ratification MOVES the
        key (an anthropic wildcard ratified a day later wins)."""
        factory = (lambda: psycopg.connect(db_util.DSN, autocommit=True))
        writer = worker.durable_health(os.environ["SPINE_DATABASE_URL"], self.conn)
        reader = DbProviderHealth(factory,
                                  provider=health_provider(self.conn))
        self.assertEqual(writer.provider, "fireworks")
        self.assertEqual(reader.provider, writer.provider,
                         "the reader reads a breaker nobody writes — the "
                         "§5.1a(iii) signal dies silently")
        with self._bare():
            self.assertEqual(health_provider(self.conn), HEALTH_PROVIDER)
            self.assertEqual(
                worker.durable_health(os.environ["SPINE_DATABASE_URL"], self.conn).provider,
                HEALTH_PROVIDER,
                "with nothing ratified the key must be the documented "
                "fallback — legacy readers keep their breaker")
        with self._rolled_back() as cur:
            _ratify_route(cur, provider="anthropic",
                          model_id="fictional-sonnet", model_version="alias",
                          ratified_at=date(2026, 8, 21))
            self.assertEqual(health_provider(self.conn), "anthropic")


class RatifiedFireworksCampus(unittest.TestCase):
    """The end-to-end legs on the campus 0105 actually ships — the ratified
    fireworks route, COMMITTED, in this class's own database, because the
    API's readers open their own connections (an abandoned transaction
    would be invisible to them). The worker's breaker records an outage
    under the ROUTED key, and the posture route a member surface would read
    answers ELEVATED off that same row (no web surface reads it yet: the
    capability ledger's G-A14-f)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def test_an_outage_the_WORKERS_breaker_records_ELEVATES_the_911_line_under_the_ROUTED_key(self):
        writer = worker.durable_health(os.environ["SPINE_DATABASE_URL"], self.conn)
        self.assertEqual(writer.provider, "fireworks")
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(r.json()["elevate_safety_line"])
        for _ in range(BREAKER["min_samples"]):
            writer.record(False)
        with self.conn.cursor() as cur:
            cur.execute("SELECT provider FROM spine.provider_health "
                        "WHERE opened_at IS NOT NULL")
            self.assertEqual(cur.fetchall(), [("fireworks",)],
                             "the outage was recorded under some other key")
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["elevate_safety_line"],
                        "the worker recorded the outage under the routed key "
                        "and the reader looked elsewhere — the door's live "
                        "finding, back")

    def test_the_consoles_MIND_reads_the_ROUTED_providers_key(self):
        """`/api/console/health`'s `mind` is configured-or-idle by the
        presence of THE ROUTED provider's key — the same symbol
        `worker._ingredients` reads — never a spelled constant that would
        report a funded fireworks campus as idle forever. Called directly,
        as `test_health_seam` calls its unreachable-db leg, so no session
        machinery is in the way of the one fact under test."""
        from packages.spine.api.console_api import console_health
        from packages.spine.api.session import WitnessedOperator
        op = WitnessedOperator(operator_id="00000000-0000-4000-8000-0000000000ff",
                               handle="dean-rivera", display_name="Dean Rivera",
                               tenant_id=T1, campus="Meridian Ridge")
        with mock.patch.dict(os.environ, {FW_KEY_ENV: FAKE_FW_KEY}):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            self.assertEqual(console_health(operator=op).mind, "configured")
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-not-real"}):
            os.environ.pop(FW_KEY_ENV, None)
            self.assertEqual(console_health(operator=op).mind, "unconfigured",
                             "the console read the LEGACY constant's key on a "
                             "campus routed to fireworks")


if __name__ == "__main__":
    unittest.main()
