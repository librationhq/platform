"""D-082 · THE HEALTH SEAM + THE CONSOLE MOUNT — DEPLOY_RUNBOOK §III.1/§III.4.

Three artifacts the runbook names as the last builder work before Gate A, and
this file is the reason each is a measurement rather than a guess.

**WHAT IS ACTUALLY AT RISK HERE, in the order it would hurt.**

1. **THE PUBLIC ROUTE LEAKING.** `/healthz` is the one surface in this repo a
   stranger reaches with no session at all. The pressure on it is not malice,
   it is HELPFULNESS: the next hand to touch it will want to add the beat age
   ("so the checker can tell"), or a db flag, or a version string, and every
   one of those hands a stranger an inference about a campus. So the witness
   asserts the response body as a WHOLE DICT and not field-by-field —
   `assertEqual(r.json(), {"status": "up"})` — because a field-by-field
   assertion is exactly the shape that stays green while the body grows.
   DRIVEN: adding one field turns it RED (see the arc's report).

2. **THE GATE COMING OFF.** `/api/console/health` says out loud what
   `/healthz` refuses to. It is worth saying only because a named human is
   the one hearing it, so `test_the_honest_picture_REFUSES_without_a_session`
   is the load-bearing test in this file, not a formality.

3. **THE MOUNT SWALLOWING THE API.** Measured before a line was written: with
   a catch-all registered and no prefix guard, `GET /api/nope` answers **200
   with the HTML shell**, so a client checking `res.ok` reads a retired
   endpoint as success. And with the mount registered FIRST rather than last,
   the entire API disappears behind it. Both are DRIVEN here — the second by
   this file physically inverting the route order on the real app and proving
   the API breaks. An ordering assertion whose sabotage cannot fire is
   decoration, and four arcs on this platform have now shipped exactly that.

**THE FIXTURE IS A TEMP `web/dist`, AND THAT IS THE ONLY WAY THIS RUNS ON
CI.** `web/dist` is git-ignored (`web/.gitignore:2`), so a clean checkout has
none and the import-time mount in `app.py` is skipped there. A witness that
needed the developer's own build would be green-by-absence on every CI run —
the vacuum this file exists to avoid. So `setUpClass` strips whatever mount
the import may have made, mounts a fixture directory onto the REAL app (real
routes, real registration order), and puts the route list back verbatim in
`tearDownClass` — the modules sharing this shard's process must not inherit a
mount pointing at a deleted temp directory.

MODULE-LEVEL NOTE — RUN THIS FILE DIRECTLY:
`SPINE_TEST_WORKER=2001 python3 -m unittest
packages.spine.tests.test_health_seam -v`. It is auto-discovered by
`evals/statespec_shards.py` (`GLOB = "test*.py"`) and rides the sharded gate
with no edit to `evals/`.
"""
import inspect
import json
import os
import pathlib
import re
import shlex
import shutil
import sys
import tempfile
import tomllib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    HEALTH_PROVIDER, health_provider)
from packages.spine.understand.router import PROVIDERS  # noqa: E402

T1 = db_util.TENANT
#: The seeded sandbox seat + password (migration 0092, documented there in
#: the open) — the same pair `test_console_freeze.py` signs in as.
SEAT = "dean-rivera"
PW = "meridian-sandbox"
#: TWO env vars now, since D-094 routed the mind. `KEY_ENV` is the FALLBACK
#: constant's — the one the console's `mind` still reads in a DATABASE
#: OUTAGE (the route being unreadable is treated like the route being
#: unratified; the unreachable-db leg below drives exactly that). The
#: ROUTED provider's env var — what `mind` reads whenever the database
#: answers — is resolved in `setUpClass` through the SAME symbol production
#: reads (`health_provider(conn)`), never spelled again: if the route is
#: changed to consult some other name, this file keeps setting the real one
#: and the witness goes RED.
KEY_ENV = PROVIDERS[HEALTH_PROVIDER].key_env

REPO = pathlib.Path(__file__).resolve().parents[3]

#: A stand-in for the vite build's shell. `<div id="root">` is what the real
#: `web/dist/index.html` carries; the comment is a marker only this fixture
#: has, so a test can prove WHICH file was served.
FIXTURE_INDEX = (
    "<!doctype html><html lang=en><head><title>console fixture</title></head>"
    "<body><!--spa-shell-fixture--><div id=\"root\"></div></body></html>")


class HealthSeam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        # A fixed secret: unset, `session.py` signs with an ephemeral per-run
        # key, which is right in production and useless for a repeatable
        # witness (`test_session.py` says the same, for the same reason).
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"

        from fastapi.testclient import TestClient

        from packages.spine.api import app as app_mod
        cls.mod = app_mod
        cls.app = app_mod.app

        cls.dist = pathlib.Path(tempfile.mkdtemp(prefix="spine-console-dist-"))
        (cls.dist / "assets").mkdir()
        (cls.dist / "index.html").write_text(FIXTURE_INDEX, encoding="utf-8")

        # Put the app in a KNOWN mount state. On a developer machine the
        # import above already mounted the real `web/dist`; on CI it did not.
        # Both become "mounted at the fixture, registered last", so the
        # assertions below mean the same thing everywhere.
        cls._saved_routes = list(cls.app.router.routes)
        cls.app.router.routes[:] = [
            r for r in cls._saved_routes
            if getattr(r, "path", None) != "/{spa_path:path}"
            and getattr(r, "name", None) != "console-assets"]
        app_mod.mount_console(cls.app, cls.dist)

        cls.client = TestClient(cls.app)

        # The ROUTED provider's key env (D-094) — through the one shared
        # symbol, on a throwaway connection against the fixture database.
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            cls.ROUTED_KEY_ENV = PROVIDERS[health_provider(conn)].key_env

    @classmethod
    def tearDownClass(cls):
        # VERBATIM restoration. These modules share a shard process; leaving a
        # mount behind that points at the temp directory removed on the next
        # line would fail some other file's tests, in some other file, with an
        # error naming neither.
        cls.app.router.routes[:] = cls._saved_routes
        shutil.rmtree(cls.dist, ignore_errors=True)
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        # The mind is UNCONFIGURED unless a test says otherwise — the honest
        # default, and the state this platform is actually in until the
        # founder's funded key lands. Both env vars, so no test inherits a
        # key another one set.
        os.environ.pop(KEY_ENV, None)
        os.environ.pop(self.ROUTED_KEY_ENV, None)

    def tearDown(self):
        os.environ.pop(KEY_ENV, None)
        os.environ.pop(self.ROUTED_KEY_ENV, None)

    # ── helpers ────────────────────────────────────────────────────────────
    def _sign_in(self):
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return r

    def _health(self):
        r = self.client.get("/api/console/health")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _stamp_beat(self, when):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("UPDATE spine.tenants SET last_beat_at = %s "
                            "WHERE tenant_id = %s", (when, T1))

    # ── 1 · the public route: answers to anyone, tells them nothing ────────
    def test_the_MACHINE_PREFIX_gate_cannot_be_bypassed_by_slashes_or_case(self):
        """**A1 (the 5f073fb1 retro-door's live finding), DRIVEN — then
        CURED.** The SPA gate tested `spa_path.split("/", 1)[0]` raw: a
        leading double slash made the first segment EMPTY and `/API` beat a
        case-sensitive compare — `//api/console/health`, `/API/nope` and
        `//webhooks/x` all returned 200 HTML, the operator gate never
        consulted, while the commit that shipped the gate said "never".
        Measured live 2026-08-20 (the A1 verify-then-close drive): all
        three literals 200 HTML pre-cure. The cure normalizes: drop empty
        segments, casefold the first. The controls pin the lawful sides:
        a single-slash machine path still 404s JSON, and a real SPA path
        still gets the shell."""
        # ABSOLUTE URLs on purpose: httpx reads a RELATIVE "//x" as a
        # protocol-relative URL (host "x"), so a relative probe never
        # carries the double-slash path a real server receives — the drive
        # artifact is itself documented here so no later witness re-learns it.
        for probe in ("http://testserver//api/console/health",
                      "http://testserver/API/nope",
                      "http://testserver//webhooks/x",
                      "http://testserver///api/x",
                      "http://testserver/Api/x",
                      "http://testserver/WEBHOOKS/x"):
            with self.subTest(probe=probe):
                r = self.client.get(probe)
                self.assertEqual(r.status_code, 404, probe)
                self.assertNotIn("text/html",
                                 r.headers.get("content-type", ""),
                                 f"{probe} reached the SPA shell — the "
                                 "machine-prefix gate was bypassed")
        # controls: the gate did not widen
        r = self.client.get("/api/nope")
        self.assertEqual(r.status_code, 404)
        self.assertIn("json", r.headers.get("content-type", ""),
                      "the machine 404 stopped being JSON — the control "
                      "is asserting the API router answered, not the SPA")
        r = self.client.get("/some/deep/console-link")
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/html", r.headers.get("content-type", ""))

    def test_healthz_answers_WITHOUT_a_session(self):
        # No cookie in the jar (setUp cleared it) — the load balancer has no
        # session and never will.
        self.assertEqual(self.client.cookies.get("spine_operator_session"),
                         None)
        r = self.client.get("/healthz")
        self.assertEqual(r.status_code, 200, r.text)

    def test_healthz_LEAKS_NOTHING(self):
        """THE WHOLE BODY, AS ONE VALUE.

        Asserted as a dict rather than key-by-key on purpose: the failure
        this guards is a body that GROWS, and `assertEqual(body["status"],
        "up")` stays green through every field a later hand adds. A beat age
        here tells a stranger whether the campus's worker is dead; a db flag
        tells them when to try again. Neither is theirs.
        """
        body = self.client.get("/healthz").json()
        self.assertEqual(body, {"status": "up"},
                         "`/healthz` grew a field. It is the one surface a "
                         "stranger reaches with no session: every fact added "
                         "here is an inference about a campus handed to "
                         "whoever asks. The honest picture belongs at "
                         "`GET /api/console/health`, behind the operator "
                         "gate.")

    def test_healthz_answers_the_SAME_when_the_world_is_broken(self):
        """It is a LIVENESS check, and this pins the claim its docstring
        makes: a database that cannot be reached changes nothing here.

        This is the honest cost of the shape, made visible rather than
        argued: `/healthz` stays 200 while the campus's database is gone.
        The route's docstring says exactly that, and this test is what makes
        the sentence checkable instead of a promise.
        """
        real = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = (
            "postgresql://postgres:test@127.0.0.1:1/postgres")
        try:
            r = self.client.get("/healthz")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json(), {"status": "up"})
        finally:
            os.environ["SPINE_DATABASE_URL"] = real

    # ── 2 · the operator route: refuses, then tells the truth ──────────────
    def test_the_honest_picture_REFUSES_without_a_session(self):
        """THE LOAD-BEARING TEST IN THIS FILE.

        Everything `/healthz` refuses to say is said here, so the gate is
        the only reason saying it is lawful. 401 and flat — the same one
        `require_operator` gives every acting route.
        """
        r = self.client.get("/api/console/health")
        self.assertEqual(r.status_code, 401, r.text)
        # And nothing leaked in the refusal itself.
        self.assertNotIn("last_beat", r.text)
        self.assertNotIn("breaker", r.text)
        self.assertNotIn("mind", r.text)

        # STRUCTURAL, on `test_console_freeze.py`'s precedent and for its
        # reason: *"a route that merely happens to 401 today could be
        # un-guarded by an edit no behavioural test would catch."* The 401
        # above is the behaviour; this is the guard.
        from packages.spine.api.console_api import console_health
        from packages.spine.api.session import require_operator
        sig = inspect.signature(console_health)
        self.assertIs(sig.parameters["operator"].default.dependency,
                      require_operator,
                      "`/api/console/health` is not behind the acting-plane "
                      "guard — every field it carries is an inference about "
                      "a real campus")

    def test_the_honest_picture_CARRIES_the_four_facts_with_a_session(self):
        """**"THE FOUR FACTS" IS THE RULING'S FOUR, AND THE ROUTE NOW CARRIES
        SEVEN FIELDS — measured, and said here rather than left as a name that
        reads like a count.** The founder's 2026-08-14 ruling names four
        (*"last beat age, DB reachable, breaker state, mind
        configured-or-idle"*); `last_beat_at` (the stamp the age derives
        from) and the D5 spend pair were added after it. The assertion is a
        WHOLE-SET equality for the same reason `/healthz`'s body is asserted
        whole: a field-by-field check stays green through every field a later
        hand adds, and every field here is an inference about a real campus.
        DRIVEN (the A-pass, 2026-08-21): adding `worker_healthy` to
        `ConsoleHealth` turns this RED.
        """
        self._sign_in()
        body = self._health()
        self.assertEqual(
            set(body),
            {"db_reachable", "last_beat_at", "last_beat_age_seconds",
             "provider_breaker_open", "spend_ceiling_reached",
             "spend_this_month_usd", "mind"})
        self.assertTrue(body["db_reachable"])
        self.assertFalse(body["provider_breaker_open"],
                         "a provider that has never failed reads CLOSED")

    # ── 2b · the $200/mo spend breaker, driven to BOTH of its values ───────
    def test_the_spend_breaker_reads_BOTH_ways_against_the_ratified_ceiling(
            self):
        """**THE REASON THIS FIELD SHIPPED AT ALL.** `spend_ceiling_reached`
        answers a bare `False` both for "under budget" and for "no budget is
        set", so on a platform with no ratified ceiling it could only ever
        have said one thing — a constant wearing a measurement's clothes,
        and not worth a stranger's bandwidth or an operator's trust.

        The ceiling IS ratified ($200/mo: seeded by 0080, ratified by 0082),
        so the field is real — and this test is what proves it rather than
        asserting it. It drives BOTH values through the route: under the
        ceiling, then over it, by writing token counts into the immutable
        `ai_runs` ledger the way `test_spend.py` does.
        """
        self._sign_in()
        under = self._health()
        self.assertFalse(under["spend_ceiling_reached"])
        self.assertEqual(under["spend_this_month_usd"], 0.0)

        # 70 MTok in at the seeded $3/MTok = $210, over the $200 ceiling.
        # INSERT is lawful on `ai_runs`; only UPDATE/DELETE are not.
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (T1,))
                card = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                    "model_id, model_version, prompt_hash, input_refs, "
                    "output, tokens_in, tokens_out) VALUES "
                    "(%s,%s,'u1','m','v',%s,'[]','{}',%s,0)",
                    (T1, card, b"\x00", 70_000_000))

        over = self._health()
        self.assertTrue(over["spend_ceiling_reached"],
                        "$210 of priced spend against a ratified $200 "
                        "ceiling must read as REACHED — every understanding "
                        "pass is abstaining to a human and the seat is the "
                        "one place that is visible")
        self.assertAlmostEqual(over["spend_this_month_usd"], 210.0, places=2)

    def test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero(self):
        """0098 seeds no default, deliberately, and a campus whose worker is
        not deployed is the ORDINARY state at T0. `None`, never `0` — an age
        of zero would say the worker beat this instant."""
        self._stamp_beat(None)
        self._sign_in()
        body = self._health()
        self.assertIsNone(body["last_beat_at"])
        self.assertIsNone(body["last_beat_age_seconds"])
        self.assertTrue(body["db_reachable"],
                        "no beat is not an unreadable database — the two "
                        "`None`s are told apart by exactly this field")

    def test_the_beat_AGE_is_the_servers_own_subtraction(self):
        stamp = datetime.now(timezone.utc) - timedelta(seconds=900)
        self._stamp_beat(stamp)
        self._sign_in()
        body = self._health()
        self.assertIsNotNone(body["last_beat_at"])
        # A window, not an equality: the clock moves between the stamp and
        # the read. Wide enough never to flake, narrow enough that a route
        # returning a constant, or seconds-vs-milliseconds, fails.
        self.assertGreaterEqual(body["last_beat_age_seconds"], 890)
        self.assertLess(body["last_beat_age_seconds"], 960)

    def test_the_beat_is_the_RAILS_OWN_READ_and_cannot_disagree(self):
        """The seat has two readouts of `spine.tenants.last_beat_at` — this
        route and the rail's `Sends` row. They must be ONE read: an operator
        told two different last-beats stops believing both."""
        from packages.spine.console.posture import read_send_posture
        stamp = datetime.now(timezone.utc) - timedelta(seconds=61)
        self._stamp_beat(stamp)
        self._sign_in()
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            rail = read_send_posture(conn, tenant_id=T1).last_beat_at
        self.assertEqual(self._health()["last_beat_at"],
                         rail.isoformat().replace("+00:00", "Z")
                         if rail.tzinfo else rail.isoformat())

    # ── 3 · the mind: idle is a STATE, never an error ──────────────────────
    def test_the_mind_with_no_key_reads_UNCONFIGURED_and_does_not_raise(self):
        """C3-1a's *"unconfigured honesty preserved until his funded key
        lands"*. The whole route must still answer 200 — an absent key is
        the platform's lawful posture today, not a fault. (setUp popped
        BOTH the fallback and the routed env vars.)"""
        self._sign_in()
        self.assertEqual(self._health()["mind"], "unconfigured")

    def test_the_mind_with_a_key_reads_CONFIGURED(self):
        """The other half, and the drift guard: this sets
        `PROVIDERS[health_provider(conn)].key_env` — the ROUTED provider's
        env var, through the symbols (D-094) — so a route that started
        reading some other env name fails here instead of reporting a
        funded platform as idle forever."""
        os.environ[self.ROUTED_KEY_ENV] = "sk-not-a-real-key"
        self._sign_in()
        self.assertEqual(self._health()["mind"], "configured")

    def test_the_mind_does_NOT_read_the_legacy_constants_key_on_a_routed_campus(self):
        """The drift this arc closes, driven from the other side: on a
        campus whose ratified route names fireworks, an anthropic key in
        the environment is NOT the mind's key — reporting `configured` off
        it would tell an operator a funded campus is funded for the wrong
        vendor."""
        # the precondition IS part of the witness: 0105's ratified route
        # names fireworks, so the two env vars differ on this campus.
        self.assertNotEqual(self.ROUTED_KEY_ENV, KEY_ENV)
        os.environ[KEY_ENV] = "sk-not-a-real-key"
        self._sign_in()
        self.assertEqual(self._health()["mind"], "unconfigured")

    def test_a_BLANK_key_is_unconfigured_not_configured(self):
        """`_ingredients` strips before testing, and so must this: an env var
        seated as `""` by a deploy template is an absent key wearing a
        present one's clothes."""
        os.environ[self.ROUTED_KEY_ENV] = "   "
        self._sign_in()
        self.assertEqual(self._health()["mind"], "unconfigured")

    # ── 3b · db_reachable: false, and the ceiling that makes it narrow ─────
    def test_an_UNREACHABLE_database_reports_itself_and_does_not_guess(self):
        """`db_reachable: false`, with every DB-derived fact `None` rather
        than a confident default.

        **CALLED DIRECTLY, NOT OVER HTTP, AND THAT IS THE FINDING — NOT A
        CONVENIENCE.** `require_operator` resolves the signed cookie against
        `spine.operators`, which is itself a database round-trip, so a
        database that is fully down never reaches this handler: the gate
        raises first (`test_a_dead_database_is_a_LOUD_500` drives exactly
        that). Over HTTP this field could therefore only ever say `true` —
        an unmakeable claim wearing a measurement's clothes. The branch is
        real and it is what runs when the database goes away BETWEEN the
        gate and these reads, so it is exercised where it can be reached.
        The route's own model docstring states the same ceiling.
        """
        from packages.spine.api.console_api import console_health
        from packages.spine.api.session import WitnessedOperator

        real = os.environ["SPINE_DATABASE_URL"]
        os.environ[KEY_ENV] = "sk-not-a-real-key"
        os.environ["SPINE_DATABASE_URL"] = (
            "postgresql://postgres:test@127.0.0.1:1/postgres")
        try:
            out = console_health(operator=WitnessedOperator(
                operator_id="00000000-0000-4000-8000-0000000000ff",
                handle=SEAT, display_name="Dean Rivera", tenant_id=T1,
                campus="Meridian Ridge"))
        finally:
            os.environ["SPINE_DATABASE_URL"] = real
        self.assertFalse(out.db_reachable)
        self.assertEqual(out.mind, "configured",
                         "in an outage the ROUTE is unreadable, so the mind "
                         "falls back to the CONSTANT's env fact — read "
                         "outside the try, the one thing still knowable — "
                         "the same rule health_provider applies to an "
                         "unratified route")
        self.assertIsNone(out.last_beat_at,
                          "not read — and `db_reachable: false` is what says "
                          "so, rather than this None meaning 'never beat'")
        self.assertIsNone(out.last_beat_age_seconds)
        self.assertIsNone(out.provider_breaker_open,
                          "not read — never reported as CLOSED")
        self.assertIsNone(out.spend_ceiling_reached,
                          "not read — never reported as UNDER the ceiling")
        self.assertIsNone(out.spend_this_month_usd,
                          "not read — never reported as $0 spent")

    def test_a_dead_database_is_a_LOUD_500_and_not_a_quiet_false(self):
        """THE CEILING, DRIVEN. With the database gone, the operator gate
        cannot resolve the session, so this route RAISES — it does not answer
        200 with `db_reachable: false`. The blunt operational signal for a
        dead database is this route failing, and the runbook should say so
        rather than let someone wait for a `false` that cannot arrive.

        **THE 500 IN THE NAME IS NOW MEASURED RATHER THAN INFERRED (the
        A-pass, 2026-08-21).** `TestClient` re-raises server exceptions by
        default, so the leg below sees the `OperationalError` and never
        reads a status code — the name promised a number no assertion here
        had ever taken. The second leg makes the same request on a client
        that does NOT re-raise, which is what a real caller (uvicorn, the
        checker, the operator's browser) receives: **500**.
        """
        from fastapi.testclient import TestClient
        self._sign_in()          # a real cookie, minted while the world works
        real = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = (
            "postgresql://postgres:test@127.0.0.1:1/postgres")
        try:
            with self.assertRaises(psycopg.OperationalError):
                self.client.get("/api/console/health")
            quiet = TestClient(self.app, raise_server_exceptions=False)
            quiet.cookies = self.client.cookies
            self.assertEqual(quiet.get("/api/console/health").status_code, 500,
                             "the name says LOUD 500 — this is the leg that "
                             "reads the number a real caller gets")
        finally:
            os.environ["SPINE_DATABASE_URL"] = real

    def test_a_missing_TENANT_env_is_LOUD_and_not_a_database_outage(self):
        """The narrow catch, driven. A deploy that forgot `SPINE_TENANT_ID`
        must not be reported as `db_reachable: false` — that sends a human to
        the wrong system in the middle of the night.

        **RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION WAS THE
        HTTP LEG ALONE — `assertRaises(KeyError)` on
        `client.get("/api/console/health")` — AND IT WAS VACUOUS.** The
        raise it catches never comes from this route: `require_operator`
        resolves the cookie through `session._resolve_operator`, which reads
        `os.environ["SPINE_TENANT_ID"]` itself (`session.py:438`, before it
        opens a connection), so the gate raises one layer above the handler
        and the handler's own catch is never reached. DRIVEN: with
        the route's tenant read moved inside the `try` and `KeyError` added
        to the caught tuple — the exact defect this witness names — the HTTP
        leg returned **OK**, while the handler called directly returned
        `db_reachable=False`: the false report this test exists to forbid,
        shipped green.

        So the handler is driven WHERE IT CAN BE REACHED — called directly,
        on the identical ceiling and for the identical reason
        `test_an_UNREACHABLE_database_reports_itself_and_does_not_guess`
        states in the open. The HTTP leg is kept for what it really proves:
        the gate is loud about this too.
        """
        from packages.spine.api.console_api import console_health
        from packages.spine.api.session import WitnessedOperator
        self._sign_in()
        real = os.environ["SPINE_TENANT_ID"]
        del os.environ["SPINE_TENANT_ID"]
        try:
            with self.assertRaises(KeyError):
                self.client.get("/api/console/health")
            with self.assertRaises(KeyError):
                console_health(operator=WitnessedOperator(
                    operator_id="00000000-0000-4000-8000-0000000000ff",
                    handle=SEAT, display_name="Dean Rivera", tenant_id=T1,
                    campus="Meridian Ridge"))
        finally:
            os.environ["SPINE_TENANT_ID"] = real

    # ── 4 · the SPA mount: serves the shell, shadows nothing ───────────────
    def test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404(self):
        """`/console/cards/{id}` is resolved by TanStack Router in the
        BROWSER. Typed into the address bar or reloaded it reaches this
        server, which has no route for it; without the fallback the console
        is unreachable by link and every refresh is a 404."""
        for path in ("/", "/console", "/emergency-help",
                     "/console/cards/6f1b2c34-0000-4000-8000-000000000001"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 200, path)
                self.assertTrue(
                    r.headers["content-type"].startswith("text/html"), path)
                self.assertIn("spa-shell-fixture", r.text, path)

    def test_the_fallback_REFUSES_the_machine_prefixes(self):
        """MEASURED BEFORE THIS WAS WRITTEN: with no guard, `GET /api/nope`
        answers 200 with the HTML shell, and a client checking `res.ok`
        reads a retired endpoint as SUCCESS before parsing `<!doctype html>`
        as JSON. A miss on the machine surface stays a flat JSON 404."""
        for path in ("/api", "/api/nope", "/api/console/nope",
                     "/webhooks", "/webhooks/nope"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 404, path)
                self.assertNotIn("spa-shell-fixture", r.text, path)
                self.assertTrue(
                    r.headers["content-type"].startswith("application/json"),
                    f"{path} answered {r.headers['content-type']} — a machine "
                    "surface must miss in the register it hits in")

    def test_a_non_GET_miss_becomes_405_and_stays_JSON(self):
        """THE ONE EXTERNALLY-VISIBLE BEHAVIOUR CHANGE THIS MOUNT MAKES,
        pinned so it is a recorded decision and not a 2am discovery.

        The fallback is GET-only. Starlette records a path-matched,
        method-mismatched route as a PARTIAL match and answers **405** where
        an unrouted path previously answered 404 — so a mistyped webhook URL
        (`POST /webhooks/nope`) now reads Method Not Allowed rather than Not
        Found. Accepted, not cured: 405 is a true statement about a path with
        no POST handler, the body stays `application/json`, and no client
        ever parses HTML as a result. Widening the catch-all to every method
        purely to turn 405 back into 404 would be code written for cosmetics.
        """
        for method, path in (("POST", "/api/does-not-exist"),
                             ("POST", "/webhooks/nope"),
                             ("PUT", "/api/nope")):
            with self.subTest(method=method, path=path):
                r = self.client.request(method, path)
                self.assertEqual(r.status_code, 405)
                self.assertTrue(
                    r.headers["content-type"].startswith("application/json"),
                    "a machine surface must miss in the register it hits in")
                self.assertNotIn("spa-shell-fixture", r.text)

    def test_the_REAL_api_routes_are_untouched_by_the_mount(self):
        """The other half of the same guarantee: the guard above must not have
        been bought by breaking the routes it protects."""
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(set(r.json()), {"elevate_safety_line"})

        # The webhook surface: reached, and refusing on its own terms (a body
        # it does not accept) rather than answering HTML or 405 from a
        # catch-all that swallowed it.
        r = self.client.post("/webhooks/sms/inbound", json={})
        self.assertNotEqual(r.status_code, 404, r.text)
        self.assertNotIn("spa-shell-fixture", r.text)

        # And the gated console route still refuses rather than 404-ing.
        self.assertEqual(
            self.client.get("/api/console/health").status_code, 401)

    def test_the_members_notice_page_is_not_shadowed(self):
        """`GET /n/{token}` is server-rendered onto a dying phone (E15.3). It
        is a REAL route registered above the mount, so it answers itself."""
        r = self.client.get("/n/not-a-real-token")
        self.assertNotIn("spa-shell-fixture", r.text)

    def test_a_MALFORMED_notice_link_gets_the_shell_and_its_911_line(self):
        """`/n/` is deliberately NOT a refused prefix. Nothing but a mangled
        notice link reaches here, it is read by a frightened person and not
        by a machine, and the SPA shell it gets carries the standing safety
        line (§5.1a leg (i)) and a way back. A JSON 404 would be correct and
        useless."""
        r = self.client.get("/n/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("spa-shell-fixture", r.text)

    def test_INVERTING_the_route_order_really_does_break_the_api(self):
        """THE ORDERING ASSERTION, DRIVEN ON THIS APP.

        `mount_console`'s guarantee is registration ORDER — Starlette matches
        `app.routes` in order and returns on the first full match, so a
        catch-all registered last shadows nothing. That is only a guarantee
        if the inverse is a real failure, so this test performs the inverse
        on the real app and proves the API disappears. Without this, the
        paragraph in `mount_console` is a claim nobody checked.
        """
        healthy = self.client.get("/api/intake/safety-posture")
        self.assertEqual(healthy.status_code, 200)
        notice = self.client.get("/n/not-a-real-token").text

        saved = list(self.app.router.routes)
        spa = [r for r in saved
               if getattr(r, "path", None) == "/{spa_path:path}"]
        self.assertEqual(len(spa), 1,
                         "the fallback must be registered exactly once")
        try:
            self.app.router.routes.remove(spa[0])
            self.app.router.routes.insert(0, spa[0])       # the sabotage

            # Leg 1 — the typed API is gone. The prefix guard turns every
            # API path into a 404, so the routes do not merely answer wrong,
            # they cease to exist.
            self.assertEqual(
                self.client.get("/api/intake/safety-posture").status_code,
                404,
                "mounting the console FIRST must swallow the API — if this "
                "passes, the ordering guarantee is not what protects it and "
                "`mount_console`'s docstring is wrong")

            # Leg 2 — the member's notice page answers with the SPA shell
            # instead of its own server-rendered HTML.
            shadowed = self.client.get("/n/not-a-real-token")
            self.assertIn("spa-shell-fixture", shadowed.text)
            self.assertNotEqual(shadowed.text, notice)
        finally:
            self.app.router.routes[:] = saved

        # Restored, and green again — so a later failure in this file is not
        # this test's leftovers.
        self.assertEqual(
            self.client.get("/api/intake/safety-posture").status_code, 200)

    def test_the_mount_is_registered_exactly_once(self):
        """**RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION WAS THE
        RUNTIME COUNT ALONE** — `paths.count("/{spa_path:path}") == 1` — and
        it could only ever re-measure THIS FILE'S OWN `setUpClass`, which
        strips every fallback the import made and mounts exactly one. DRIVEN
        with `app.py` calling `mount_console(app, CONSOLE_DIST)` TWICE (two
        fallbacks live in the imported app — the exact defect this name
        claims to catch): it returned **OK**. That is the same vacuum
        `test_NOTHING_registers_a_route_below_the_mount_call` names two
        tests down, in the same file, unnoticed.

        So the count is taken where it lives — in the SOURCE, which is also
        the only shape that works on CI, where `web/dist` is git-ignored and
        no import-time mount happens at all. The runtime leg is kept for the
        half it does prove: ONE call registers ONE fallback.
        """
        paths = [getattr(r, "path", None) for r in self.app.router.routes]
        self.assertEqual(paths.count("/{spa_path:path}"), 1)
        src = (REPO / "packages" / "spine" / "api" / "app.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            len(re.findall(r"(?m)^\s*mount_console\(app,", src)), 1,
            "app.py registers the SPA fallback more than once (or not at "
            "all). Two mounts means two catch-alls, and the second is dead "
            "code that the next reader will move, re-order, or 'fix'.")

    def test_NOTHING_registers_a_route_below_the_mount_call(self):
        """`app.py`'s ordering, read out of `app.py` — and the second draft of
        this test, because the first one was DECORATION and driving it proved
        so.

        **THE VACUUM, NAMED.** The first version asserted
        `app.routes[-1] == "/{spa_path:path}"` at runtime. It cannot fail:
        `setUpClass` strips the import-time mount and re-mounts the fixture,
        so the fallback is appended last BY THIS FILE, and the assertion only
        ever re-measured the test's own setup. Driven with a route appended
        below the mount call in `app.py` — the exact defect it claims to
        catch — it returned **OK**. A green witness for a shipped defect is
        worse than no witness, because the next reader stops looking.

        So the ordering is checked where it actually lives: in the SOURCE.
        This also works identically on CI, where `web/dist` is git-ignored,
        no import-time mount happens, and every runtime shape of this
        question is vacuous by construction.

        **RE-GRADED A SECOND TIME (the A-pass, 2026-08-21) — THE SOURCE READ
        WAS RIGHT AND ITS PATTERN WAS TOO NARROW.** The old expectation
        enumerated five decorator verbs (`get|post|put|patch|delete`) plus
        `mount`/`include_router`, so THE SAME DEFECT IN ANOTHER SHAPE walked
        straight past it. DRIVEN: `@app.api_route("/api/late-arrival",
        methods=["GET"])` appended below the mount call returned **OK** —
        a genuinely unreachable route, shipped green. `@app.head`,
        `@app.options`, `@app.websocket` and `app.add_api_route(...)` all
        escaped identically. The pattern now matches ANY `@app.<verb>`
        decorator and ANY `app.<call>(` below the anchor: nothing but the
        `else`-branch's log line lives down there, so a broad match costs
        nothing and an enumerated one costs the whole guarantee.
        """
        src = (REPO / "packages" / "spine" / "api" / "app.py").read_text(
            encoding="utf-8")
        anchor = "mount_console(app, CONSOLE_DIST)"
        self.assertIn(anchor, src,
                      "the mount call moved or was renamed — this witness is "
                      "now blind; re-anchor it before trusting a green run")
        below = src[src.index(anchor) + len(anchor):]
        # `@target.get` / `target.mount` inside `mount_console` are the
        # fallback's OWN registration and are bound to the parameter, not to
        # `app`; only `app`-bound registrations are the defect.
        stragglers = re.findall(r"(?m)^\s*(@app\.\w+|app\.\w+\()", below)
        self.assertEqual(
            stragglers, [],
            "a route is registered BELOW the SPA fallback in app.py. "
            "Starlette matches in registration order, so it is unreachable: "
            "an `/api/*` path there answers the fallback's flat 404 and any "
            "other path answers the HTML shell. Move it above the mount.")

    def test_a_missing_build_serves_the_api_and_NOT_a_fake_console(self):
        """CI's real state (`web/dist` is git-ignored) and any image whose
        copy failed. The API must keep working; the console must 404 rather
        than render a shell with nothing in it."""
        saved = list(self.app.router.routes)
        empty = pathlib.Path(tempfile.mkdtemp(prefix="spine-no-dist-"))
        try:
            self.app.router.routes[:] = [
                r for r in saved
                if getattr(r, "path", None) != "/{spa_path:path}"
                and getattr(r, "name", None) != "console-assets"]
            self.mod.mount_console(self.app, empty)
            self.assertEqual(self.client.get("/console").status_code, 404)
            self.assertEqual(
                self.client.get("/api/intake/safety-posture").status_code, 200)
        finally:
            self.app.router.routes[:] = saved
            shutil.rmtree(empty, ignore_errors=True)


class DockerfileDeclaration(unittest.TestCase):
    """The image's pins, held to the declaration they mirror.

    §III.1 asks for *"the four pinned deps from
    `packages/spine/pyproject.toml`"*, and the Dockerfile installs them via the
    hash-locked runtime requirements file (`packages/spine/requirements-runtime.txt`).
    A duplicated pin drifts silently and is discovered in production, so both
    the Dockerfile's install directives and the runtime lock are held here
    against `pyproject.toml`. No database, no docker daemon: this reads the
    checked-in files directly.
    """

    _PIP_BIN_RE = re.compile(r"pip(?:\d+(?:\.\d+)*)?$")
    _PYTHON_BIN_RE = re.compile(r"python(?:\d+(?:\.\d+)*)?$")
    _ENV_ASSIGN_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\+?=.*")
    _SHELL_OPS = frozenset({"&&", "||", ";", "|", "&", "(", ")", "{", "}", "\n"})
    _SHELL_BINS = frozenset({"sh", "bash", "dash", "ash", "zsh", "ksh"})
    _SHELL_CONTROL_KEYWORDS = frozenset({
        "if", "then", "elif", "else", "fi",
        "for", "while", "until", "do", "done",
        "case", "in", "esac", "!", "{",
    })
    _SHELL_EXPORT_BUILTINS = frozenset({
        "export", "declare", "typeset", "local", "readonly",
    })
    # Closed positive allowlist for PIP_* environment variables. The real
    # Dockerfile sets zero PIP_* variables (passing --no-cache-dir on the CLI),
    # so any PIP_* variable outside this allowlist is rejected across ENV, ARG,
    # and RUN assignments/exports.
    _ALLOWED_PIP_ENV_VARS = frozenset()

    def _pins(self, text):
        return set(re.findall(r'"([A-Za-z0-9_.\[\]-]+==[0-9][^"]*)"', text))

    def _logical_dockerfile_lines(self, image):
        text = image.removeprefix("\ufeff").replace("\r\n", "\n")
        self.assertNotIn("\r", text, "Dockerfile must use LF or CRLF line endings")
        escape = "\\"
        lines = text.split("\n")
        for line in lines:
            directive = re.fullmatch(
                r"\s*#\s*(syntax|escape|check)\s*=\s*(.*?)\s*", line, re.I)
            if directive is None:
                break
            if directive[1].lower() == "escape" and directive[2] in ("\\", "`"):
                escape = directive[2]
        instructions = "\n".join(
            line for line in lines
            if line.strip() and not line.lstrip().startswith("#"))
        logical = re.sub(rf"{re.escape(escape)}[ \t]*\n", "", instructions)
        return logical.split("\n")

    def _check_pip_env_name(self, name, context):
        upper = name.upper()
        if upper.startswith("PIP_") and upper not in self._ALLOWED_PIP_ENV_VARS:
            self.fail(
                f"Dockerfile {context} must not set pip environment "
                f"variable {name!r} (allowlist: {sorted(self._ALLOWED_PIP_ENV_VARS)})")

    def _check_run_segment_pip_env(self, seg):
        for tok in seg:
            match = self._ENV_ASSIGN_RE.fullmatch(tok)
            if match:
                self._check_pip_env_name(match.group(1), "RUN")
        cmd_idx = self._command_head_index(seg)
        if cmd_idx < len(seg) and os.path.basename(seg[cmd_idx]) in self._SHELL_EXPORT_BUILTINS:
            j = cmd_idx + 1
            while j < len(seg):
                tok = seg[j]
                if tok == "--":
                    j += 1
                    break
                if (tok.startswith("-") or tok.startswith("+")) and len(tok) > 1:
                    j += 1
                    continue
                break
            for tok in seg[j:]:
                name = tok.partition("=")[0].rstrip("+")
                if name:
                    self._check_pip_env_name(name, "RUN")

    def _check_dockerfile_pip_env(self, image):
        for line in self._logical_dockerfile_lines(image):
            parts = line.split(None, 1)
            if not parts or len(parts) < 2:
                continue
            verb = parts[0].lower()
            if verb not in ("env", "arg"):
                continue
            try:
                tokens = shlex.split(parts[1], posix=True)
            except ValueError as exc:
                self.fail(f"could not parse Dockerfile {verb.upper()} instruction: {exc}")
            if not tokens:
                continue
            if verb == "env":
                if "=" in tokens[0]:
                    keys = [tok.partition("=")[0] for tok in tokens if "=" in tok]
                else:
                    keys = [tokens[0]]
            else:
                keys = [tok.partition("=")[0] for tok in tokens]
            for key in keys:
                self._check_pip_env_name(key, verb.upper())
        for seg in self._run_segments(image):
            self._check_run_segment_pip_env(seg)

    def _split_shell_segments(self, script):
        lex = shlex.shlex(script, posix=True, punctuation_chars="();<>|&\n")
        lex.whitespace_split = True
        lex.whitespace = " \t\r"
        try:
            tokens = list(lex)
        except ValueError as exc:
            self.fail(f"could not parse Dockerfile RUN shell command: {exc}")
        segments, current = [], []
        for tok in tokens:
            if tok in self._SHELL_OPS or all(ch in ";&|()\n" for ch in tok):
                if current:
                    segments.append(current)
                    current = []
            else:
                current.append(tok)
        if current:
            segments.append(current)
        return segments

    def _advance_non_env_prefix(self, seg, i):
        tok = seg[i]
        if self._ENV_ASSIGN_RE.fullmatch(tok) or tok in self._SHELL_CONTROL_KEYWORDS:
            return i + 1
        base = os.path.basename(tok)
        if base == "command":
            i += 1
            while i < len(seg):
                opt = seg[i]
                if opt == "--":
                    i += 1
                    break
                if opt.startswith("-") and len(opt) > 1 and not opt.startswith("--"):
                    i += 1
                    continue
                break
            return i
        if base in ("builtin", "nohup"):
            i += 1
            if i < len(seg) and seg[i] == "--":
                i += 1
            return i
        if base == "time":
            i += 1
            while i < len(seg):
                opt = seg[i]
                if opt == "--":
                    i += 1
                    break
                if opt in ("-f", "-o", "--format", "--output"):
                    i += 2
                    continue
                if opt.startswith("-") and len(opt) > 1:
                    i += 1
                    continue
                break
            return i
        if base == "exec":
            i += 1
            while i < len(seg):
                opt = seg[i]
                if opt == "--":
                    i += 1
                    break
                if opt == "-a":
                    i += 2
                    continue
                if opt.startswith("-") and len(opt) > 1 and not opt.startswith("--"):
                    body = opt[1:]
                    consumed_next = False
                    for k, ch in enumerate(body):
                        if ch == "a":
                            if k + 1 == len(body):
                                consumed_next = True
                            break
                    i += 2 if consumed_next else 1
                    continue
                break
            return i
        return None

    def _skip_env_options(self, seg, i):
        i += 1
        while i < len(seg):
            opt = seg[i]
            if opt == "--":
                i += 1
                break
            if opt in ("-u", "-C", "-P", "--unset", "--chdir"):
                i += 2
                continue
            if opt in ("-S", "--split-string"):
                i += 1
                break
            if opt.startswith((
                "--unset=", "--chdir=", "--ignore-environment", "--null",
                "--debug", "--default-signal", "--ignore-signal",
                "--block-signal", "--split-string=",
            )):
                i += 1
                continue
            if opt.startswith("-") and len(opt) > 1 and not opt.startswith("--"):
                body = opt[1:]
                consumed_next = False
                for k, ch in enumerate(body):
                    if ch in ("u", "C", "P"):
                        if k + 1 == len(body):
                            consumed_next = True
                        break
                i += 2 if consumed_next else 1
                continue
            break
        return i

    def _expand_env_split_string(self, seg):
        i = 0
        while i < len(seg):
            nxt = self._advance_non_env_prefix(seg, i)
            if nxt is not None:
                i = nxt
                continue
            if os.path.basename(seg[i]) != "env":
                return None
            j = i + 1
            while j < len(seg):
                opt = seg[j]
                if opt == "--":
                    j += 1
                    break
                if opt in ("-u", "-C", "-P", "--unset", "--chdir"):
                    j += 2
                    continue
                if opt in ("-S", "--split-string"):
                    if j + 1 >= len(seg):
                        return None
                    try:
                        split_toks = shlex.split(seg[j + 1], posix=True)
                    except ValueError as exc:
                        self.fail(f"could not parse Dockerfile RUN env -S command: {exc}")
                    return seg[:j] + split_toks + seg[j + 2:]
                if opt.startswith("--split-string="):
                    try:
                        split_toks = shlex.split(opt.partition("=")[2], posix=True)
                    except ValueError as exc:
                        self.fail(f"could not parse Dockerfile RUN env --split-string command: {exc}")
                    return seg[:j] + split_toks + seg[j + 1:]
                if opt.startswith("-") and len(opt) > 1 and not opt.startswith("--"):
                    body = opt[1:]
                    s_pos = None
                    consumed_next = False
                    for k, ch in enumerate(body):
                        if ch == "S":
                            s_pos = k + 1
                            break
                        if ch in ("u", "C", "P"):
                            if k + 1 == len(body):
                                consumed_next = True
                            break
                    if s_pos is not None:
                        prefix_flags = "-" + opt[1:s_pos] if s_pos > 1 else None
                        rest_s = opt[s_pos + 1:]
                        if rest_s:
                            raw_str = rest_s
                            tail = seg[j + 1:]
                        elif j + 1 < len(seg):
                            raw_str = seg[j + 1]
                            tail = seg[j + 2:]
                        else:
                            return None
                        try:
                            split_toks = shlex.split(raw_str, posix=True)
                        except ValueError as exc:
                            self.fail(f"could not parse Dockerfile RUN env -S command: {exc}")
                        before = seg[:j] + ([prefix_flags] if prefix_flags else [])
                        return before + split_toks + tail
                    j += 2 if consumed_next else 1
                    continue
                if opt.startswith("--"):
                    j += 1
                    continue
                break
            i = j
        return None

    def _command_head_index(self, seg):
        i = 0
        while i < len(seg):
            nxt = self._advance_non_env_prefix(seg, i)
            if nxt is not None:
                i = nxt
                continue
            if os.path.basename(seg[i]) == "env":
                i = self._skip_env_options(seg, i)
                continue
            break
        return i

    def _shell_c_script(self, args):
        j = 0
        has_c = False
        while j < len(args):
            tok = args[j]
            if tok == "--":
                j += 1
                break
            if tok in ("-o", "+o"):
                j += 2
                continue
            if tok.startswith("--"):
                j += 1
                continue
            if tok.startswith("-") and len(tok) > 1:
                body = tok[1:]
                consumed_next = False
                for k, ch in enumerate(body):
                    if ch == "c":
                        has_c = True
                    elif ch == "o":
                        if k + 1 == len(body):
                            consumed_next = True
                        break
                j += 2 if consumed_next else 1
                continue
            if tok.startswith("+") and len(tok) > 1:
                body = tok[1:]
                consumed_next = False
                for k, ch in enumerate(body):
                    if ch == "o":
                        if k + 1 == len(body):
                            consumed_next = True
                        break
                j += 2 if consumed_next else 1
                continue
            break
        if has_c and j < len(args):
            return args[j]
        return None

    def _expand_segments(self, initial_segments):
        result = []
        queue = list(initial_segments)
        steps = 0
        while queue:
            steps += 1
            if steps > 100:
                self.fail("excessive shell nesting in Dockerfile RUN command")
            seg = queue.pop(0)
            if not seg:
                continue
            expanded_env = self._expand_env_split_string(seg)
            if expanded_env is not None:
                queue.insert(0, expanded_env)
                continue
            cmd_idx = self._command_head_index(seg)
            if cmd_idx < len(seg):
                head = os.path.basename(seg[cmd_idx])
                if head in self._SHELL_BINS:
                    script = self._shell_c_script(seg[cmd_idx + 1:])
                    if script is not None:
                        prefix = seg[:cmd_idx]
                        sub_segments = self._split_shell_segments(script)
                        for sub in reversed(sub_segments):
                            queue.insert(0, prefix + sub)
                        continue
            result.append(seg)
        return result

    def _is_pip_install_segment(self, seg):
        i = self._command_head_index(seg)
        if i >= len(seg):
            return False
        head = os.path.basename(seg[i])
        tail = seg[i + 1:]
        if self._PIP_BIN_RE.fullmatch(head):
            return "install" in tail
        if self._PYTHON_BIN_RE.fullmatch(head):
            j = 0
            while j < len(tail):
                tok = tail[j]
                if tok == "--" or not tok.startswith("-") or tok == "-":
                    break
                if tok == "--check-hash-based-pycs":
                    j += 2
                    continue
                if tok.startswith("--"):
                    j += 1
                    continue
                body = tok[1:]
                stop = False
                consumed_next = False
                for k, ch in enumerate(body):
                    if ch in ("W", "X"):
                        if k + 1 == len(body):
                            consumed_next = True
                        break
                    if ch == "c":
                        stop = True
                        break
                    if ch == "m":
                        after_m = body[k + 1:]
                        if after_m:
                            mod = after_m
                            rest_args = tail[j + 1:]
                        elif j + 1 < len(tail):
                            mod = tail[j + 1]
                            rest_args = tail[j + 2:]
                        else:
                            stop = True
                            break
                        if mod == "pip" or mod.startswith("pip."):
                            return "install" in rest_args
                        stop = True
                        break
                if stop:
                    break
                j += 2 if consumed_next else 1
        return False

    def _run_segments(self, image):
        all_segments = []
        for line in self._logical_dockerfile_lines(image):
            parts = line.split(None, 1)
            if not parts or parts[0].lower() != "run" or len(parts) < 2:
                continue
            rest = parts[1]
            i, n = 0, len(rest)
            while i < n:
                while i < n and rest[i] in " \t\v\f\r":
                    i += 1
                if not rest.startswith("--", i):
                    break
                if i + 2 == n or rest[i + 2] in " \t\v\f\r":
                    i += 2
                    break
                while i < n and rest[i] not in " \t\v\f\r":
                    i += 1
            cmd = rest[i:].lstrip(" \t\v\f\r")
            if not cmd:
                continue
            segments = None
            if cmd.startswith("["):
                try:
                    parsed = json.loads(cmd)
                except json.JSONDecodeError:
                    parsed = None
                if isinstance(parsed, list) and all(isinstance(x, str) for x in parsed):
                    segments = [parsed]
            if segments is None:
                segments = self._split_shell_segments(cmd)
            all_segments.extend(self._expand_segments(segments))
        return all_segments

    def _pip_install_invocations(self, image):
        return [
            seg for seg in self._run_segments(image)
            if self._is_pip_install_segment(seg)
        ]

    def _parse_pip_install(self, tokens):
        idx = 1 if tokens and tokens[0] == "RUN" else 0
        self.assertLess(idx, len(tokens), "empty pip install invocation")
        head = os.path.basename(tokens[idx])
        if self._PIP_BIN_RE.fullmatch(head):
            self.assertGreater(len(tokens), idx + 1, "missing pip subcommand")
            self.assertEqual(
                tokens[idx + 1], "install",
                f"expected pip install without leading flags, got {tokens[idx:]!r}")
            idx += 2
        elif self._PYTHON_BIN_RE.fullmatch(head):
            self.assertGreaterEqual(
                len(tokens), idx + 4,
                f"expected python -m pip install, got {tokens[idx:]!r}")
            self.assertEqual(
                tokens[idx + 1:idx + 4], ["-m", "pip", "install"],
                f"expected python -m pip install, got {tokens[idx:]!r}")
            idx += 4
        else:
            self.fail(f"unexpected pip install invocation prefix: {tokens!r}")
        self.assertIn(
            "--require-hashes", tokens[idx:],
            "the Dockerfile's pip install must enforce --require-hashes")
        allowed_bool_flags = frozenset({"--no-cache-dir", "--require-hashes"})
        req_files, report_files = [], []
        while idx < len(tokens):
            tok = tokens[idx]
            if tok == "-r":
                self.assertLess(idx + 1, len(tokens), "missing path after -r")
                self.assertFalse(
                    tokens[idx + 1].startswith("-"),
                    f"unexpected flag after -r: {tokens[idx + 1]!r}")
                req_files.append(tokens[idx + 1])
                idx += 2
            elif tok == "--report":
                self.assertLess(idx + 1, len(tokens), "missing path after --report")
                self.assertFalse(
                    tokens[idx + 1].startswith("-"),
                    f"unexpected flag after --report: {tokens[idx + 1]!r}")
                report_files.append(tokens[idx + 1])
                idx += 2
            elif tok in allowed_bool_flags:
                idx += 1
            else:
                self.fail(
                    f"unexpected pip install flag or argument outside the "
                    f"allowlisted runtime lock install: {tok!r}")
        return req_files, report_files

    def _validate_dockerfile_pip_installs(self, image, req_dest):
        self._check_dockerfile_pip_env(image)
        invocations = self._pip_install_invocations(image)
        parsed = [self._parse_pip_install(inv) for inv in invocations]
        self.assertEqual(
            len(parsed), 1,
            "the Dockerfile must have exactly one RUN pip install invocation")
        req_files, report_files = parsed[0]
        self.assertEqual(
            req_files, [req_dest],
            "the Dockerfile's pip install must install only the copied runtime lock")
        self.assertEqual(
            report_files, ["/usr/local/share/spine-runtime-install.json"],
            "the Dockerfile's pip install must write only the expected install receipt")
        return req_files, report_files

    def test_pip_install_flag_parser_rejects_unknown_and_attached_flags(self):
        base = [
            "RUN", "pip", "install",
            "--no-cache-dir", "--require-hashes",
            "--report", "/usr/local/share/spine-runtime-install.json",
            "-r", "/tmp/spine-requirements.txt",
        ]
        req_files, report_files = self._parse_pip_install(base)
        self.assertEqual(req_files, ["/tmp/spine-requirements.txt"])
        self.assertEqual(report_files, ["/usr/local/share/spine-runtime-install.json"])
        for extra in (
            ["-r/tmp/extra.txt"],
            ["--requirement=/tmp/extra.txt"],
            ["--requirement", "/tmp/extra.txt"],
            ["--extra-index-url=https://example.invalid/simple"],
            ["--extra-index-url", "https://example.invalid/simple"],
            ["--index-url=https://example.invalid/simple"],
            ["--find-links=/tmp/wheels"],
            ["--no-deps"],
            ["--report=/tmp/other.json"],
            ["httpx==0.28.1"],
        ):
            with self.subTest(extra=extra), self.assertRaises(AssertionError):
                self._parse_pip_install(base + extra)

    def test_pip_install_scanner_catches_all_run_forms_and_chained_segments(self):
        good_args = (
            "--no-cache-dir --require-hashes "
            "--report /usr/local/share/spine-runtime-install.json "
            "-r /tmp/spine-requirements.txt"
        )
        for label, dockerfile in (
            ("pip3 valid", f"RUN pip3 install {good_args}\n"),
            ("python -m pip valid", f"RUN python -m pip install {good_args}\n"),
            ("python3 -m pip valid", f"RUN python3 -m pip install {good_args}\n"),
            ("mount flag valid",
             f"RUN --mount=type=cache,target=/root/.cache/pip pip install {good_args}\n"),
            ("exec form valid",
             'RUN ["python3", "-m", "pip", "install", "--no-cache-dir", '
             '"--require-hashes", "--report", '
             '"/usr/local/share/spine-runtime-install.json", '
             '"-r", "/tmp/spine-requirements.txt"]\n'),
        ):
            with self.subTest(valid=label):
                self._validate_dockerfile_pip_installs(
                    dockerfile, "/tmp/spine-requirements.txt")

        base_valid = f"RUN pip install {good_args}\n"
        for label, bad_dockerfile in (
            ("extra pip3 install",
             base_valid + "RUN pip3 install httpx==0.28.1\n"),
            ("extra python -m pip install",
             base_valid + "RUN python -m pip install httpx==0.28.1\n"),
            ("extra python3 -m pip install",
             base_valid + "RUN python3 -m pip install httpx==0.28.1\n"),
            ("mount flag bad pip install",
             "RUN --mount=type=cache,target=/root/.cache/pip pip install httpx==0.28.1\n"),
            ("mount flag extra arg",
             f"RUN --mount=type=cache,target=/root/.cache/pip pip install {good_args} httpx==0.28.1\n"),
            ("chained && pip3",
             f"RUN echo ok && pip3 install {good_args} httpx==0.28.1\n"),
            ("chained || python3 -m pip",
             f"RUN pip install {good_args} || python3 -m pip install httpx==0.28.1\n"),
            ("chained ; pip",
             f"RUN pip install {good_args}; pip install httpx==0.28.1\n"),
            ("newline inside sh -c",
             'RUN ["sh", "-c", "pip install ' + good_args + '\\npip3 install httpx==0.28.1"]\n'),
            ("env var prefix on pip install",
             f"RUN PIP_EXTRA_INDEX_URL=https://example.invalid/simple pip install {good_args}\n"),
            ("duplicate valid pip3 install",
             base_valid + f"RUN pip3 install {good_args}\n"),
            ("shell form sh -c pip install",
             base_valid + 'RUN sh -c "pip install httpx==0.28.1"\n'),
            ("shell form bash -ec pip install",
             base_valid + 'RUN bash -ec "pip install httpx==0.28.1"\n'),
            ("exec form sh -ec pip install",
             base_valid + 'RUN ["sh", "-ec", "pip install httpx==0.28.1"]\n'),
            ("exec form bash -ce pip install",
             base_valid + 'RUN ["bash", "-ce", "pip install httpx==0.28.1"]\n'),
            ("exec form sh -xc pip install",
             base_valid + 'RUN ["sh", "-xc", "pip install httpx==0.28.1"]\n'),
            ("python3 -Im pip install",
             base_valid + "RUN python3 -Im pip install httpx==0.28.1\n"),
            ("python3 -uIm pip install",
             base_valid + "RUN python3 -uIm pip install httpx==0.28.1\n"),
            ("python3 -BIm pip install",
             base_valid + "RUN python3 -BIm pip install httpx==0.28.1\n"),
            ("python3 -W ignore -m pip install",
             base_valid + "RUN python3 -W ignore -m pip install httpx==0.28.1\n"),
            ("python3 -m pip.__main__ install",
             base_valid + "RUN python3 -m pip.__main__ install httpx==0.28.1\n"),
            ("env -i pip install",
             base_valid + "RUN env -i pip install httpx==0.28.1\n"),
            ("env flags before pip install",
             base_valid + "RUN env -u FOO --unset=BAR --ignore-environment pip install httpx==0.28.1\n"),
            ("env -S pip install",
             base_valid + 'RUN env -S "pip install httpx==0.28.1"\n'),
            ("brace group pip install",
             base_valid + "RUN { pip install httpx==0.28.1; }\n"),
            ("subshell group pip install",
             base_valid + "RUN ( pip install httpx==0.28.1 )\n"),
            ("ENV PIP_EXTRA_INDEX_URL equals form",
             "ENV PIP_EXTRA_INDEX_URL=https://example.invalid/simple\n" + base_valid),
            ("ENV PIP_EXTRA_INDEX_URL space form",
             "ENV PIP_EXTRA_INDEX_URL https://example.invalid/simple\n" + base_valid),
            ("ENV PIP_REQUIRE_HASHES=0",
             "ENV PIP_REQUIRE_HASHES=0\n" + base_valid),
            ("ENV lowercase pip_index_url",
             "ENV pip_index_url=https://example.invalid/simple\n" + base_valid),
            ("ENV PIP_FIND_LINKS multi-pair",
             "ENV PYTHONUNBUFFERED=1 PIP_FIND_LINKS=/tmp/wheels\n" + base_valid),
            ("ENV PIP_TRUSTED_HOST",
             "ENV PIP_TRUSTED_HOST=example.invalid\n" + base_valid),
            ("ARG PIP_EXTRA_INDEX_URL",
             "ARG PIP_EXTRA_INDEX_URL=https://example.invalid/simple\n" + base_valid),
            ("ENV PIP_REQUIREMENT",
             "ENV PIP_REQUIREMENT=/app/extra.txt\n" + base_valid),
            ("ARG PIP_REQUIREMENT",
             "ARG PIP_REQUIREMENT=/app/extra.txt\n" + base_valid),
            ("ENV PIP_NO_BINARY",
             "ENV PIP_NO_BINARY=:all:\n" + base_valid),
            ("ENV PIP_CONSTRAINT",
             "ENV PIP_CONSTRAINT=/app/constraints.txt\n" + base_valid),
            ("ENV PIP_NO_DEPS",
             "ENV PIP_NO_DEPS=1\n" + base_valid),
            ("ENV PIP_PRE",
             "ENV PIP_PRE=1\n" + base_valid),
            ("ENV PIP_NO_REQUIRE_HASHES",
             "ENV PIP_NO_REQUIRE_HASHES=1\n" + base_valid),
            ("RUN export PIP_EXTRA_INDEX_URL",
             f"RUN export PIP_EXTRA_INDEX_URL=https://example.invalid/simple && pip install {good_args}\n"),
            ("RUN export PIP_REQUIRE_HASHES",
             f"RUN export PIP_REQUIRE_HASHES=0 && pip install {good_args}\n"),
            ("RUN declare -x PIP_NO_DEPS",
             f"RUN declare -x PIP_NO_DEPS=1 && pip install {good_args}\n"),
            ("RUN if/then pip install",
             base_valid + "RUN if true; then pip install httpx==0.28.1; fi\n"),
            ("RUN for/do pip install",
             base_valid + "RUN for x in 1; do pip install httpx==0.28.1; done\n"),
            ("RUN while/do pip install",
             base_valid + "RUN while false; do pip install httpx==0.28.1; done\n"),
            ("RUN negated ! pip install",
             base_valid + "RUN ! pip install httpx==0.28.1\n"),
            ("RUN time -p pip install",
             base_valid + "RUN time -p pip install httpx==0.28.1\n"),
            ("RUN nohup pip install",
             base_valid + "RUN nohup pip install httpx==0.28.1\n"),
            ("RUN python3 -BW ignore -m pip install",
             base_valid + "RUN python3 -BW ignore -m pip install httpx==0.28.1\n"),
            ("RUN python3 -BX utf8 -m pip install",
             base_valid + "RUN python3 -BX utf8 -m pip install httpx==0.28.1\n"),
            ("RUN if/then env -S pip install",
             base_valid + 'RUN if true; then env -S "pip install httpx==0.28.1"; fi\n'),
        ):
            with self.subTest(bad=label), self.assertRaises(AssertionError):
                self._validate_dockerfile_pip_installs(
                    bad_dockerfile, "/tmp/spine-requirements.txt")

    def test_the_Dockerfiles_pins_MATCH_the_declared_dependencies(self):
        pyproject = (REPO / "packages" / "spine" / "pyproject.toml"
                     ).read_text(encoding="utf-8")
        # `[project] dependencies` only — the `test` extra is deliberately
        # absent from the runtime image.
        project = tomllib.loads(pyproject)["project"]
        declared = set(project["dependencies"])
        self.assertEqual(len(declared), 4, f"expected 4 runtime deps: "
                                           f"{sorted(declared)}")
        self.assertEqual(
            {item.partition("==")[0] for item in declared},
            {"psycopg[binary]", "fastapi", "uvicorn", "procrastinate"})
        image = (REPO / "Dockerfile").read_bytes().decode("utf-8")
        copy = re.search(
            r"(?m)^COPY\s+packages/spine/requirements-runtime\.txt\s+(\S+)\s*$",
            image)
        self.assertIsNotNone(
            copy,
            "the Dockerfile must COPY packages/spine/requirements-runtime.txt "
            "so runtime pins stay bound to pyproject.toml")
        req_dest = copy.group(1)
        self._validate_dockerfile_pip_installs(image, req_dest)
        lock = (REPO / "packages" / "spine" / "requirements-runtime.txt"
                ).read_bytes().decode("utf-8").replace("\r\n", "\n")
        logical_lock = "\n".join(
            "" if line.lstrip(" \t").startswith("#") else line
            for line in lock.split("\n")
        ).replace("\\\n", "")
        locked = set(re.findall(r"(?m)^([A-Za-z0-9_.\[\]-]+==\S+)", logical_lock))
        self.assertLessEqual(
            declared, locked,
            "the Dockerfile's runtime lock pins and pyproject.toml's have "
            "drifted — the deployed image would run a different spine than "
            "every witness did. Move both, in one commit, or neither.")

    def test_the_test_only_dep_is_NOT_INSTALLED_in_the_image(self):
        """Asserted on the INSTALLED PINS, not on the file's text: the
        Dockerfile's comment names `httpx` in order to explain why it is
        absent, and a witness that read raw text would fail on the sentence
        that documents the very thing it is checking.

        **RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION WAS THE
        PIN SET ALONE, AND IT WAS VACUOUS FOR THE SAME DEP IN ANOTHER
        SHAPE.** `_pins` only matches a DOUBLE-QUOTED `name==version`, so
        `pip install ... httpx==0.28.1` written unquoted — which pip
        installs exactly the same — left the set unchanged. DRIVEN: the
        unquoted install returned **OK**, with httpx really in the image.
        The scope was the fix, not the regex: the ban is now read off EVERY
        `RUN` pip-install invocation (comments stripped), where no quoting
        convention or alternative launcher (`pip3`, `python3 -m pip`,
        `RUN --mount=...`) can hide a dep, and ALSO off the runtime lock
        file that block installs.
        """
        image = (REPO / "Dockerfile").read_bytes().decode("utf-8")
        logical_image = "\n".join(self._logical_dockerfile_lines(image))
        installed = self._pins(logical_image)
        self.assertFalse(
            [p for p in installed if p.startswith("httpx")],
            "`httpx` is `[project.optional-dependencies].test`; nothing in "
            "packages/ imports it at runtime, and a production image carrying "
            "its test tooling is attack surface wearing convenience's clothes")
        invocations = self._pip_install_invocations(image)
        self.assertTrue(invocations, "the Dockerfile declares no pip install")
        for inv in invocations:
            self.assertNotIn(
                "httpx", " ".join(inv).lower(),
                "`httpx` is installed by the runtime image's pip line — quoted "
                "or not, pinned or not, it is in the deployed image")
        lock_path = REPO / "packages" / "spine" / "requirements-runtime.txt"
        raw_lock = lock_path.read_bytes().decode("utf-8")
        self.assertNotIn("\r", raw_lock.replace("\r\n", "\n"),
                         "requirements-runtime.txt must use LF or CRLF line endings")
        lock_lines = raw_lock.replace("\r\n", "\n").split("\n")
        logical_lock = "\n".join(
            "" if line.lstrip(" \t").startswith("#") else line
            for line in lock_lines
        ).replace("\\\n", "")
        uncommented_lock = re.sub(r"(?m)(?:^|\s+)#.*$", "", logical_lock)
        self.assertNotRegex(uncommented_lock, r"(?mi)^\s*httpx(?:\[.*?\])?\s*==")
        self.assertNotIn(
            "httpx", uncommented_lock.lower(),
            "`httpx` must not appear in the runtime requirements lock")
        from road import dependencies as _deps
        self.assertNotIn(
            "httpx", _deps.locked_wheels(lock_path),
            "`httpx` must not appear in locked_wheels() for the runtime lock")

    def test_the_image_runs_as_NON_ROOT(self):
        """§III.1, verbatim: *"runs as non-root"*. Asserted on the file
        because the alternative is discovering it on a live App Runner
        service.

        **RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION —
        `assertRegex(image, "^USER spine$")` plus `rindex("USER spine") >
        rindex("COPY --from=console")` — WAS VACUOUS AGAINST THE ONE DEFECT
        THAT MATTERS.** Docker takes the LAST `USER` in the stage, and
        neither half read it: appending `USER root` before the `CMD` leaves
        `USER spine` present and still after the last COPY. DRIVEN: the
        appended `USER root` returned **OK** — an image running as root,
        green. The witness now reads the USER instructions IN ORDER and
        holds the effective one, which is the only one the runtime obeys.
        """
        image = (REPO / "Dockerfile").read_bytes().decode("utf-8")
        users = list(re.finditer(r"(?m)^USER\s+(\S+)\s*$", image))
        self.assertTrue(users, "the image declares no USER at all, so every "
                               "process in it runs as root")
        self.assertEqual(
            users[-1].group(1), "spine",
            "the EFFECTIVE user — Docker obeys the last USER in the stage — "
            f"is `{users[-1].group(1)}`, not `spine`")
        # And that effective USER must come after the last install/copy, or
        # the build steps run as root anyway.
        self.assertGreater(users[-1].start(),
                           image.rindex("COPY --from=console"))

    def test_the_THREE_commands_ride_ONE_image(self):
        """The runbook's whole reason for one image: *"what the API runs is
        byte-identical to what the workers run"*. That is a property of this
        file having no role switch in it — one CMD, and two documented
        overrides.

        **RE-GRADED (the A-pass, 2026-08-21). THE OLD EXPECTATION WAS THREE
        `assertIn(command, image)` CALLS, AND ALL THREE WERE SATISFIED BY
        THE HEADER COMMENT.** The CMD is exec-form (`["uvicorn",
        "packages.spine.api.app:app", …]`), so the space-separated string
        `uvicorn packages.spine.api.app:app` never appears in the directive
        at all — only in the prose at the top of the file. DRIVEN: replacing
        the CMD wholesale with `["python3", "-m", "http.server"]` returned
        **OK**. The default command is now read off the CMD LINE. The two
        worker commands stay comment assertions because a comment is all
        they are — they are documented overrides, not directives — and this
        docstring says so rather than letting three identical-looking
        assertions imply three identical-strength checks.
        """
        image = (REPO / "Dockerfile").read_bytes().decode("utf-8")
        cmd = re.search(r"(?m)^CMD .*$", image)
        self.assertIsNotNone(cmd, "the image declares no CMD")
        self.assertIn(
            '"uvicorn", "packages.spine.api.app:app"', cmd.group(0),
            "the DEFAULT command is not the API — the three services no "
            "longer differ by argv alone")
        # Documented overrides, and only documented: `docker run … <cmd>`.
        # The door's B1: the CMD-line read above is the teeth; the header's
        # documented commands stay asserted too, ALL THREE — the re-grade
        # had dropped the API's prose line and lost that catch.
        for command in ("uvicorn packages.spine.api.app:app",
                        "python3 -m packages.spine.worker",
                        "python3 -m packages.spine.intake.worker"):
            self.assertIn(command, image)
        self.assertEqual(len(re.findall(r"(?m)^CMD ", image)), 1)
        self.assertEqual(len(re.findall(r"(?m)^ARG ", image)), 0,
                         "a build ARG that selects a role would give three "
                         "images built alike where the runbook asked for one "
                         "image run three ways")


if __name__ == "__main__":
    unittest.main()
