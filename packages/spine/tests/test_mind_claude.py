# THE MIND ON CLAUDE — rulings 251, 253, 255 and 256 of 2026-10-11. RED FIRST.
"""The understanding layer on Anthropic's wire, two models by role, witnessed
end to end against a LOCAL double — never the live provider (this package's
`__init__` refuses any non-loopback connect, and `build_call` refuses a
non-loopback host override).

What the founder ruled, in his words (ruling 253): *"claude-fable-5-1 for
understanding with claude-haiku-5-5 as the cheap first pass, behind the
existing adapter seam, with the lexicon kept as the floor beneath it (the
recall-first law unchanged: the mind can only add, never remove, a
tripwire)."* The routes stay RATIFIED ROWS (D-094, 0105): these witnesses seat
them in their own database, exactly as an activation would, and NOTHING in
this unit seats them on a real campus.

The failure modes, written before the code:
  1. U1 asks the expensive model (the first-pass row is ignored) — the double
     records the model every request asked for, by step.
  2. A first-pass model with no ratified price assembles anyway, and the
     ledger prices its tokens at the global pair instead of its own.
  3. Two providers in one pass: the breaker and `ai_runs.provider` can name
     only one, so the second would be dispatched unmeasured.
  4. The mind answering "normal" lowers a tripwire hit (the floor).
  5. The key reaches a log line or a record.
  6. A tripped month breaker is silent at boot.
  7. A campus without the key changes its honest line.
"""
import contextlib
import io
import json
import logging
import os
import re
import shutil
import signal
import sys
import tempfile
import time
import unittest
from datetime import date, datetime, timedelta, timezone
from unittest import mock

import psycopg
from psycopg import sql

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests.test_living_loop import (
    ANNEX, DESK, EP, HALL, NOW, RELEASE, T1, WREN, FakeProvider,
    prepare_living_campus, _chunk, _frame)
from packages.spine.understand import router
from packages.spine.understand.contracts import STEPS
from packages.spine.understand.health_store import health_provider
from packages.spine.understand.pipeline import BREAKER
from packages.spine.understand.spend import (spend_ceiling_reached,
                                             spend_this_month_usd)

KEY_ENV = router.PROVIDERS["anthropic"].key_env
FW_KEY_ENV = router.PROVIDERS["fireworks"].key_env
#: Obviously not a credential, and distinctive enough that finding it in a
#: log line or a row cannot be a coincidence.
KEY = "fictional-anthropic-key-4975-never-funded"
HAIKU, FABLE = router.CLAUDE_FIRST_PASS, router.CLAUDE_UNDERSTANDING
CITE = "WITNESS 2026-10-11"
#: 0105's shipped fireworks route id — priced FOUNDER_RATIFIED by 0105 itself.
KIMI = "accounts/fireworks/routers/kimi-k3-us"
WINDOW = (lambda now: "business_hours")
#: The node the routed reports resolve to — one `route_to` edge with no
#: `issue_class`, so every class routes to the living campus's desk.
ENTRANCE = "space-mind-entrance"
#: What the double reports per model, (input, output) tokens: the first pass
#: carries the 47 recorded U1 means (evals/mind_cost.py); the rest round.
USAGE = {HAIKU: (1249, 212), FABLE: (1400, 300)}
#: A card scripted `DROP` has its request read and its connection closed with
#: no answer: the provider is down, not wrong.
DROP = object()


def _usd(model, t_in, t_out):
    usd_in, usd_out = router.CLAUDE_PUBLISHED_USD_PER_MTOK[model]
    return t_in / 1e6 * usd_in + t_out / 1e6 * usd_out


def _prompt(conn, card_id, step, card_so_far, *, taxonomy_release=None,
            graph_release=None):
    """A SCRIPTED prompt the double can key to (card, step) — the founder's
    texts are driven by `test_prompts`; here a prompt is an input."""
    return f"card {card_id} asks {step}"


def _claims(*, relevant=True, emergency=False, leaf="access.entrance",
            urgency="routine", safety=False):
    base = {"rationale": "because", "confidence": 0.9}
    return {
        "u1": {**base, "campus_relevant": relevant,
               "emergency_like": emergency, "person_implicating": False},
        "u2": {**base, "leaf": leaf},
        "u3": {**base, "graph_release_ref": RELEASE,
               "candidates": [{"entity_ref": ENTRANCE, "rank": 1,
                               "score": 0.95},
                              {"entity_ref": ANNEX, "rank": 2,
                               "score": 0.20}]},
        "u4": {**base, "urgency": urgency, "safety_adjacent": safety,
               "person_implicating": False},
        "u5": dict(base), "u6": dict(base),
        "u7": {**base, "issue_description": "a fictional fault"},
        "u8": dict(base)}


class ClaudeDouble(FakeProvider):
    """Anthropic's documented stream, answered per (card, step) from a
    script; records the model each request asked for and whether the key
    arrived as the `x-api-key` header — the only place it may go."""

    def __init__(self):
        self.script, self.seen, self.delays, self.usage = {}, [], {}, {}
        super().__init__()

    def _answer(self, c):
        try:
            raw = b""
            while b"\r\n\r\n" not in raw:
                chunk = c.recv(65536)
                if not chunk:
                    return
                raw += chunk
            head, _, body = raw.partition(b"\r\n\r\n")
            headers = {k.strip().lower(): v.strip() for k, v in (
                line.split(b":", 1) for line in head.split(b"\r\n")[1:]
                if b":" in line)}
            while len(body) < int(headers.get(b"content-length", b"0")):
                chunk = c.recv(65536)
                if not chunk:
                    break
                body += chunk
            req = json.loads(body)
            _, card, _, step = req["messages"][0]["content"].split()
            model = req["model"]
            self.seen.append((card, step, model,
                              headers.get(b"x-api-key") == KEY.encode()))
            if self.script[card] is DROP:
                return                         # the wire dies, unanswered
            time.sleep(self.delays.get(card, 0.0))  # a slow provider
            t_in, t_out = self.usage.get(card, USAGE[model])
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream"
                      b"\r\nTransfer-Encoding: chunked\r\n\r\n")
            c.sendall(_frame({"type": "message_start", "message": {
                "id": "msg_1", "model": model,
                "usage": {"input_tokens": t_in, "output_tokens": 1}}}))
            c.sendall(_frame({"type": "content_block_start", "index": 0,
                              "content_block": {"type": "text", "text": ""}}))
            answer = self.script[card][step]   # a str is sent raw: a
            c.sendall(_frame({"type": "content_block_delta", "index": 0,
                              "delta": {"type": "text_delta", "text":
                                        answer if isinstance(answer, str)
                                        else json.dumps(answer)}}))
            c.sendall(_frame({"type": "content_block_stop", "index": 0}))
            c.sendall(_frame({"type": "message_delta",
                              "delta": {"stop_reason": "end_turn"},
                              "usage": {"output_tokens": t_out}}))
            c.sendall(_frame({"type": "message_stop"}))
            c.sendall(_chunk(b""))
        except Exception:      # noqa: BLE001 — a double, never the subject
            pass
        finally:
            try:
                c.close()
            except OSError:
                pass


class _Capture(logging.Handler):
    """Every record any logger emits, formatted with its traceback."""

    def __init__(self):
        super().__init__(logging.DEBUG)
        self.lines = []

    def emit(self, record):
        self.lines.append(logging.Formatter().format(record))


@contextlib.contextmanager
def _captured():
    root, cap = logging.getLogger(), _Capture()
    level = root.level
    root.addHandler(cap)
    root.setLevel(logging.DEBUG)
    try:
        yield cap.lines
    finally:
        root.removeHandler(cap)
        root.setLevel(level)


@contextlib.contextmanager
def _fd_captured():
    """Everything written to file descriptors 1 and 2 — `os.write`, a
    subprocess, `sys.__stderr__` — into a temporary file (door 5001's A4:
    `redirect_stderr` swaps only the `sys.stderr` object). Yields a dict
    whose "text" is filled when the block ends."""
    got = {}
    with tempfile.TemporaryFile() as tmp:
        sys.stdout.flush()
        sys.stderr.flush()
        saved = (os.dup(1), os.dup(2))
        os.dup2(tmp.fileno(), 1)
        os.dup2(tmp.fileno(), 2)
        try:
            yield got
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            os.close(saved[0])
            os.close(saved[1])
            tmp.seek(0)
            got["text"] = tmp.read().decode("utf-8", "replace")


@contextlib.contextmanager
def _in_dir(fresh):
    """The current directory, `TMPDIR` and `tempfile`'s own cache all pointed
    at `fresh` for the block (door 5001's A2): a relative write or a
    temporary file lands where the witness scans afterwards."""
    old = os.getcwd()
    os.chdir(fresh)
    try:
        with mock.patch.dict(os.environ, {"TMPDIR": fresh}), \
                mock.patch.object(tempfile, "tempdir", fresh):
            yield
    finally:
        os.chdir(old)


@contextlib.contextmanager
def _env(**values):
    """The keys as a deploy would place them; `None` removes one."""
    with mock.patch.dict(os.environ, {}):
        for name, value in values.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        yield


def _seat(cur, *, step, provider, model_id, ratified_at=date(2026, 10, 11)):
    cur.execute(
        "INSERT INTO spine.ai_model_routing (step, rank, provider, model_id, "
        "model_version, authority, cite, ratified_at, note) VALUES "
        "(%s, 0, %s, %s, %s, 'FOUNDER_RATIFIED', %s, %s, 'witness fixture')",
        (step, provider, model_id, model_id, CITE, ratified_at))


def _price(cur, model_id):
    usd_in, usd_out = router.CLAUDE_PUBLISHED_USD_PER_MTOK[model_id]
    cur.execute(
        "INSERT INTO spine.ai_model_prices (provider, model_id, "
        "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
        "authority, cite, ratified_at, source) VALUES ('anthropic', %s, %s, "
        "%s, %s, 'FOUNDER_RATIFIED', %s, '2026-10-11', 'witness fixture')",
        (model_id, usd_in, usd_in, usd_out, CITE))


def _console_health():
    """`/api/console/health`, called directly as `test_model_routing` calls
    it, so no session machinery stands between the route and the fact."""
    from packages.spine.api.console_api import console_health
    from packages.spine.api.session import WitnessedOperator
    return console_health(operator=WitnessedOperator(
        operator_id="00000000-0000-4000-8000-0000000000ff",
        handle="dean-rivera", display_name="Dean Rivera", tenant_id=T1,
        campus="Meridian Ridge"))


class ClaudeWire(unittest.TestCase):
    """No database: the Claude stream reader itself."""

    def test_a_NEGATIVE_or_NON_INT_usage_count_seals_NULL_never_a_number(self):
        """0130 refuses a negative token count at the table, so a hostile
        `usage` frame must not reach it as one: the Claude reader keeps the
        OpenAI side's law — ints only, never negative, else None (sealed as
        a flagged estimate, never as the provider's number)."""
        from packages.spine.understand import provider
        events = [json.dumps({"type": "message_start", "message": {
                      "usage": {"input_tokens": -5, "output_tokens": True}}}),
                  json.dumps({"type": "message_delta",
                              "usage": {"output_tokens": "7"}})]
        _text, t_in, t_out, _served = provider._assemble(events)
        self.assertEqual((t_in, t_out), (None, None))

    def test_a_USAGE_block_that_is_not_an_OBJECT_or_LIES_late_poisons_the_PAIR(self):
        """Door 5023's A1 and A2: a `usage` block that is not an object must
        not raise (the OpenAI reader's shape guard), and a dishonest count
        in a delta after an honest start must not leave the start's
        placeholder sealed as if it were the provider's word. Either makes
        the pair NULL, which the pipeline seals as a flagged estimate (H5);
        honest counts, zeros included, pass untouched."""
        from packages.spine.understand import provider

        def start(usage):
            return json.dumps({"type": "message_start",
                               "message": {"usage": usage}})

        def delta(usage):
            return json.dumps({"type": "message_delta", "usage": usage})

        cases = {
            "a list in the start": ([start([1, 2])], (None, None)),
            "a list in a delta": ([start({"input_tokens": 100,
                                          "output_tokens": 1}),
                                   delta([250])], (None, None)),
            "a negative delta after an honest start": (
                [start({"input_tokens": 100, "output_tokens": 1}),
                 delta({"output_tokens": -3})], (None, None)),
            "honest": ([start({"input_tokens": 100, "output_tokens": 1}),
                        delta({"output_tokens": 250})], (100, 250)),
            "zeros": ([start({"input_tokens": 0, "output_tokens": 0})],
                      (0, 0)),
            # door 5023's round-4 A1: SILENCE in the delta after an honest
            # start is not the provider's final count either
            "an empty usage in the delta after an honest start": (
                [start({"input_tokens": 100, "output_tokens": 1}),
                 delta({})], (None, None)),
            "no usage in the delta after an honest start": (
                [start({"input_tokens": 100, "output_tokens": 1}),
                 json.dumps({"type": "message_delta",
                             "delta": {"stop_reason": "end_turn"}})],
                (None, None)),
            # door 5001's round-4 A5: past the integer column it is a lie
            "a count beyond the integer column": (
                [start({"input_tokens": 2 ** 40, "output_tokens": 1}),
                 delta({"output_tokens": 5})], (None, None)),
            "one past the integer column": (
                [start({"input_tokens": 2 ** 31, "output_tokens": 1}),
                 delta({"output_tokens": 5})], (None, None)),
            "the integer column's largest count": (
                [start({"input_tokens": 2 ** 31 - 1, "output_tokens": 1}),
                 delta({"output_tokens": 5})], (2 ** 31 - 1, 5)),
            "a list as the text delta": (
                [start({"input_tokens": 5, "output_tokens": 1}),
                 json.dumps({"type": "content_block_delta", "delta": [1]}),
                 delta({"output_tokens": 9})], (5, 9))}
        for case, (events, want) in cases.items():
            with self.subTest(case=case):
                _text, t_in, t_out, _served = provider._assemble(events)
                self.assertEqual((t_in, t_out), want)


class _Rolled(Exception):
    """Abandons a fixture transaction — the rows are insert-only at rest."""


class ShippedCampus(unittest.TestCase):
    """The rows 0105 ships — one fireworks wildcard — and nothing else."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_the_SHIPPED_rows_change_NOTHING_one_call_and_its_own_key(self):
        with _env(**{KEY_ENV: None, FW_KEY_ENV: None}), _captured() as lines:
            self.assertEqual(
                worker.understanding_gaps(self.conn, window_at=WINDOW),
                [FW_KEY_ENV])
            self.assertIsNone(worker.assemble_understanding(
                self.conn, window_at=WINDOW))
        self.assertIn(f"understanding: unconfigured — missing {FW_KEY_ENV}",
                      lines)
        with _env(**{FW_KEY_ENV: "fictional-fireworks-key"}), \
                mock.patch("packages.spine.worker.build_call",
                           wraps=worker.build_call) as built:
            mind = worker.assemble_understanding(
                self.conn, window_at=WINDOW, host="127.0.0.1", port=1)
        built.assert_called_once()
        self.assertEqual(mind.provider, "fireworks")
        self.assertEqual(len({mind.model_for(s) for s in STEPS}), 1)

    def test_the_CONSTANTS_are_RULING_253s_WORDS(self):
        """Ruling 253 of 2026-10-11, his words: "claude-fable-5-1 for
        understanding with claude-haiku-5-5 as the cheap first pass". The
        witnesses seat whatever the constants say, so without these literals
        a constant collapsed onto the expensive model stays green (door
        5001's c1)."""
        self.assertEqual(router.CLAUDE_FIRST_PASS, "claude-haiku-5-5")
        self.assertEqual(router.CLAUDE_UNDERSTANDING, "claude-fable-5-1")


class ClaudeCampus(unittest.TestCase):
    """The living campus with the founder's two models seated as an
    activation would seat them: U1 → the first pass, the wildcard →
    understanding, both priced at the published rates."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        prepare_living_campus(cls)
        with cls.conn.cursor() as cur:
            _seat(cur, step="u1", provider="anthropic", model_id=HAIKU)
            _seat(cur, step=None, provider="anthropic", model_id=FABLE)
            _price(cur, HAIKU)
            _price(cur, FABLE)
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "'Mind Entrance','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, cls.ontology, ENTRANCE))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,'route_to',"
                "%s,%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, cls.ontology, ENTRANCE, DESK))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health WHERE provider = %s",
                        (health_provider(self.conn),))

    def _mind(self, double, **kw):
        with _env(**{KEY_ENV: KEY}):
            return worker.assemble_understanding(
                self.conn, prompts_for=_prompt, window_at=WINDOW,
                host="127.0.0.1", port=double.port, **kw)

    def _assert_the_key_is_nowhere(self, fresh):
        """Door 5001's A2 (its k4): every file under the directory the leg
        ran in, and every row of every table in every non-system schema
        (cast whole to text, matched plain and as hex for a `bytea`), as the
        superuser, which no row-level policy hides from.

        RESIDUALS, named rather than implied: a file written by absolute
        path outside the leg's directory and `TMPDIR`; another process; a
        database object that is not a table row (a function body, a
        comment, a role, a setting); and the wire, where the double sees the
        key as `x-api-key` by design (asserted above)."""
        for root, _dirs, files in os.walk(fresh):
            for name in files:
                with open(os.path.join(root, name), "rb") as fh:
                    self.assertNotIn(KEY.encode(), fh.read(), name)
        with self.conn.cursor() as cur:
            cur.execute("SELECT schemaname, tablename FROM pg_catalog.pg_tables "
                        "WHERE schemaname NOT IN ('pg_catalog', "
                        "'information_schema')")
            tables = cur.fetchall()
            hits = []
            for schema, table in tables:
                cur.execute(sql.SQL(
                    "SELECT count(*) FROM {}.{} t WHERE t::text LIKE %s "
                    "OR t::text LIKE %s").format(sql.Identifier(schema),
                                                 sql.Identifier(table)),
                    (f"%{KEY}%", f"%{KEY.encode().hex()}%"))
                if cur.fetchone()[0]:
                    hits.append(f"{schema}.{table}")
        self.assertGreater(len(tables), 50, "the scan did not see the schema")
        self.assertEqual(hits, [], "the key reached a table")

    def test_a_FAILING_PROVIDER_never_LOWERS_a_TRIPWIRE(self):
        """Door 5001's A1 (its n2): the provider fails rather than the mind
        answering. One tripwire report meets a dropped connection; a second
        is taken while the durable breaker is open, opened the way an outage
        opens it. Each reaches a human with the lexicon's overlay and tier,
        its own failure sealed as U1's cause."""
        self.addCleanup(self.setUp)            # close the breaker after
        double = ClaudeDouble()
        self.addCleanup(double.close)
        mind = self._mind(double)
        dropped = self._report("Smell of gas near the entrance block loading "
                               "dock, and the wire is down.")
        double.script[dropped] = DROP
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                          now=NOW)
        self.assertEqual(out["errors"], {})
        writer = worker.durable_health(db_util.DSN, self.conn)
        for _ in range(BREAKER["min_samples"]):
            writer.record(False)
        held = self._report("Smell of gas near the entrance block loading "
                            "dock, and the breaker is open.")
        double.script[held] = _claims()
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                          now=NOW)
        self.assertEqual(out["errors"], {})
        for card, cause in ((dropped, "transport_error"),
                            (held, "breaker_open")):
            with self.subTest(cause=cause):
                runs = {step: o for step, *_, o in self._runs(card)}
                self.assertEqual(runs["u1"].get("cause"), cause)
                lane = self._lane(card)
                self.assertEqual(lane[2], "triage_review")
                self.assertEqual(lane[:2] + lane[4:],
                                 ("tripwire_lexicon", "engaged", 1),
                                 f"a {cause} lowered the lexicon's verdict")

    def _report(self, text):
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "wren@example.edu",
                                   "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        # A QUEUED REPORT IS NOT A CARD: the damper admits 20 unverified
        # reports a minute per channel, and a 21st waits in the overflow
        # with no card for a beat to find — measured, round 5.
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()["card_id"]

    def _card(self, text):
        """A report through `intake.intake_report` — the intake the API's
        damper calls — as the SMS webhook writes one: the production tier
        (`_witnessed_tier()` is `unverified`) on `member_sms`, from a
        fictional number, with the relay chain. The damper's cap counts
        `unverified` reports PER CHANNEL (`_ADMISSION_COUNT_SQL`), and no
        report in this class goes through the damper on `member_sms`, so the
        sweep's cards never crowd the `member_web` window the class's API
        reports meet (measured, round 6: the same cards on `member_web` queue
        the next two, TRIPPED and MONTH). Every sweep card is on the
        production tier (door 5001's round-6 A1: n5a, n5b)."""
        from packages.spine.intake.intake import intake_report
        return intake_report(
            self.conn, tenant_id=T1, source_channel="member_sms",
            reporter_ref=EP[WREN], verification_tier="unverified",
            content_text=text, provenance={"source": "member_sms",
                                           "chain": "relay"},
            intake_priority="normal")["card_id"]

    def _lane(self, card):
        """(intake tier, overlay, base, resolve, the triage order's rank)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT r.intake_priority, c.overlay, c.base, c.resolve, "
                "s.tier_rank FROM spine.cards c JOIN spine.reports r ON "
                "r.tenant_id = c.tenant_id AND r.card_id = c.card_id JOIN "
                "spine.card_triage_signals s ON s.tenant_id = c.tenant_id "
                "AND s.card_id = c.card_id WHERE c.tenant_id = %s AND "
                "c.card_id = %s", (T1, card))
            return cur.fetchone()

    def _runs(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, provider, model_id, tokens_in, "
                        "tokens_out, tokens_estimated, output FROM "
                        "spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY step", (T1, card))
            return cur.fetchall()

    def test_THREE_REPORTS_take_their_LANES_on_two_models_priced_per_report_and_the_KEY_stays_off_the_record(self):  # noqa: E501
        double = ClaudeDouble()
        self.addCleanup(double.close)
        emergency = self._report("There is smoke in the east stairwell of "
                                 "the entrance block and someone is coughing.")
        access = self._report("The automatic door at the entrance is stuck "
                              "shut and wheelchair users cannot get in.")
        irrelevant = self._report("Can someone recommend a good pizza place "
                                  "near campus for Friday?")
        double.script = {
            emergency: _claims(emergency=True,
                               leaf="condition.life_safety_system",
                               urgency="critical", safety=True),
            access: _claims(urgency="urgent"),
            irrelevant: _claims(relevant=False)}
        before = spend_this_month_usd(self.conn, tenant_id=T1)
        fresh = tempfile.mkdtemp(prefix="mind-key-")
        self.addCleanup(shutil.rmtree, fresh, True)
        with _in_dir(fresh), _captured() as lines, _fd_captured() as fds, \
                contextlib.redirect_stdout(io.StringIO()) as stdout, \
                contextlib.redirect_stderr(io.StringIO()) as stderr:
            mind = self._mind(double)
            self.assertIsNotNone(mind, "the seated campus did not assemble")
            out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                              now=NOW)
            worker._log_beat(out)
            with _env(**{KEY_ENV: KEY}):
                health = _console_health()
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["understanding"]["failures"], [])

        # 1 · THE MODEL EACH STEP ASKED FOR, off the wire and off the row.
        asked = {(card, step): model for card, step, model, _ in double.seen}
        for card in (emergency, access):
            for step in STEPS:
                if step == "u5":          # never dispatched (C5-5)
                    self.assertNotIn((card, step), asked)
                    continue
                self.assertEqual(asked[(card, step)],
                                 HAIKU if step == "u1" else FABLE, step)
        self.assertEqual([k for k in asked if k[0] == irrelevant],
                         [(irrelevant, "u1")], "the gate let a step past")
        self.assertEqual(asked[(irrelevant, "u1")], HAIKU)
        for card in (emergency, access, irrelevant):
            for step, provider, model_id, *_ in self._runs(card):
                self.assertEqual(provider, "anthropic", step)
                self.assertEqual(model_id, HAIKU if step == "u1" else FABLE)

        # 2 · THE LANE EACH LANDS IN.
        self.assertEqual(self._lane(emergency),
                         ("tripwire_lexicon", "engaged", "active",
                          "owner_assigned", 1))
        self.assertEqual(self._lane(access),
                         ("normal", "none", "active", "owner_assigned", 3))
        self.assertEqual(self._lane(irrelevant),
                         ("normal", "none", "triage_review", "none", 3))

        # 3 · THE COST PER REPORT, from the sealed tokens at the published
        # rates — and the month's breaker moved by exactly their sum.
        per_report = {}
        for card in (emergency, access, irrelevant):
            usd = 0.0
            for step, _p, model_id, t_in, t_out, est, _o in self._runs(card):
                if t_in is None:
                    continue
                self.assertFalse(est, f"{step} sealed an estimate")
                usd += _usd(model_id, t_in, t_out)
            per_report[card] = usd
        full = _usd(HAIKU, *USAGE[HAIKU]) + 6 * _usd(FABLE, *USAGE[FABLE])
        self.assertAlmostEqual(per_report[emergency], full, places=9)
        self.assertAlmostEqual(per_report[access], full, places=9)
        self.assertAlmostEqual(per_report[irrelevant],
                               _usd(HAIKU, *USAGE[HAIKU]), places=9)
        self.assertAlmostEqual(
            spend_this_month_usd(self.conn, tenant_id=T1) - before,
            sum(per_report.values()), places=9)

        # 4 · THE KEY: on the wire as its header, and nowhere else.
        self.assertTrue(double.seen)
        self.assertTrue(all(ok for *_, ok in double.seen))
        self.assertFalse([ln for ln in lines if KEY in ln])
        self.assertNotIn(KEY, stdout.getvalue())
        self.assertNotIn(KEY, stderr.getvalue())
        self.assertNotIn(KEY, fds["text"])
        self.assertNotIn(KEY, json.dumps(out, default=str))
        self.assertEqual(health.mind, "configured")
        self.assertFalse(health.spend_ceiling_reached)
        self.assertGreater(health.spend_this_month_usd, 0.0)
        self.assertNotIn(KEY, health.model_dump_json())
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                        "tenant_id = %s AND (output::text || "
                        "input_refs::text || prompt_hash) LIKE %s",
                        (T1, f"%{KEY}%"))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND payload::text LIKE %s",
                        (T1, f"%{KEY}%"))
            self.assertEqual(cur.fetchone()[0], 0)
        self._assert_the_key_is_nowhere(fresh)

    def test_NO_ANSWER_the_mind_gives_LOWERS_a_TRIPWIRE(self):
        """Ruling 253: "the mind can only add, never remove, a tripwire".
        One tripwire report per answer U1 can give (campus_relevant x
        emergency_like) and, where the pass goes on past the gate, per U4
        urgency — after the beat, every card keeps the lexicon's overlay and
        tier (door 5001's A1: a lowering keyed on any one answer is red)."""
        double = ClaudeDouble()
        self.addCleanup(double.close)
        answers = [(False, emergency, None) for emergency in (True, False)]
        answers += [(True, emergency, urgency)
                    for emergency in (True, False)
                    for urgency in ("routine", "elevated", "urgent",
                                    "critical")]
        cards = {}
        # ONE CARD PER U1 ANSWER ON THE PRODUCTION PATH (door 5001's round-5
        # A1, its n4): the API's own tier and channel, so a lowering keyed on
        # `unverified` is red. The rest take `_card`: the same tier, by SMS.
        produced = {}
        for i, (relevant, emergency, urgency) in enumerate(answers):
            text = (f"Smell of gas near the entrance block "
                    f"loading dock, bay {i}.")
            if (relevant, emergency) in produced:
                card = self._card(text)
            else:
                card = produced[(relevant, emergency)] = self._report(text)
            double.script[card] = _claims(relevant=relevant,
                                          emergency=emergency,
                                          urgency=urgency or "routine")
            cards[card] = (relevant, emergency, urgency)
        # AND THE ANSWERS THAT SEND THE CARD TO A HUMAN PAST THE GATE (door
        # 5001's A3, its n1): an ambiguous U3, an unroutable U2, a step that
        # abstains on a malformed answer.
        ambiguous = _claims()
        ambiguous["u3"]["candidates"] = [
            {"entity_ref": ENTRANCE, "rank": 1, "score": 0.55},
            {"entity_ref": ANNEX, "rank": 2, "score": 0.50}]
        abstaining = _claims()
        abstaining["u2"] = "not a claim"
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT verification_tier, source_channel "
                        "FROM spine.reports WHERE tenant_id = %s AND "
                        "card_id = ANY(%s)", (T1, list(produced.values())))
            self.assertEqual(cur.fetchall(), [("unverified", "member_web")],
                             "the U1 answers left the production tier")
        self.assertEqual(len(produced), 4)
        odd = {}
        for label, script in (("an ambiguous U3", ambiguous),
                              ("an unroutable U2", _claims(leaf="unknown")),
                              ("an abstaining U2", abstaining),
                              ("a landed pass", _claims())):
            card = self._card(f"Smell of gas near the entrance block "
                              f"loading dock, {label}.")
            double.script[card] = script
            odd[card] = label
            if label == "a landed pass":
                # door 5001's round-4 A1 (its n3): answers 2.0 s apart run
                # the pass past the card's 4.5 s landing, so the confident
                # verdict ENRICHES a card already with an operator
                double.delays[card] = 2.0
                landed = card
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT verification_tier, source_channel "
                        "FROM spine.reports WHERE tenant_id = %s AND "
                        "card_id = ANY(%s) ORDER BY 2", (T1, [*cards, *odd]))
            self.assertEqual(cur.fetchall(),
                             [("unverified", "member_sms"),
                              ("unverified", "member_web")],
                             "a sweep card left the production tier")
        self.assertEqual(len(cards) + len(odd), 14)
        mind = self._mind(double)
        for _ in range(3):                # CARDS_PER_BEAT may split them
            out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                              now=NOW)
            self.assertEqual(out["errors"], {})
        asked = {(c, s) for c, s, *_ in double.seen}
        for card, (relevant, emergency, urgency) in cards.items():
            with self.subTest(relevant=relevant, emergency=emergency,
                              urgency=urgency):
                self.assertIn((card, "u1"), asked,
                              "the mind was never asked, so it lowered "
                              "nothing")
                runs = {step: o for step, *_, o in self._runs(card)}
                self.assertEqual(runs["u1"]["campus_relevant"], relevant)
                self.assertEqual(runs["u1"]["emergency_like"], emergency)
                if relevant:
                    self.assertEqual(runs["u4"]["urgency"], urgency)
                lane = self._lane(card)
                self.assertEqual(lane[:2] + lane[4:],
                                 ("tripwire_lexicon", "engaged", 1),
                                 "the mind's answer lowered the lexicon's "
                                 "verdict")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'understand.card_landed'", (T1, landed))
            self.assertEqual(cur.fetchone()[0], 1, "the slow pass never landed")
        for card, label in odd.items():
            with self.subTest(odd=label):
                lane = self._lane(card)
                self.assertEqual(lane[2], "triage_review",
                                 f"{label} did not reach a human")
                self.assertEqual(lane[:2] + lane[4:],
                                 ("tripwire_lexicon", "engaged", 1),
                                 f"{label} lowered the lexicon's verdict")

    def _trip(self, usd_month=0):
        """The ceiling moved to `usd_month` for this test, restored after —
        the ratified row is lowered, never the immutable ledger seeded."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
            ratified = cur.fetchone()[0]

        def restore():
            with self.conn.cursor() as cur2:
                cur2.execute("UPDATE spine.send_policy SET value = %s "
                             "WHERE policy_key = 'ai_spend_ceiling'",
                             (json.dumps(ratified),))
        self.addCleanup(restore)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'ai_spend_ceiling'",
                        (json.dumps({**ratified, "usd_month": usd_month}),))

    def test_a_TRIPPED_breaker_is_SAID_at_boot_and_the_LEXICON_still_holds(self):
        double = ClaudeDouble()
        self.addCleanup(double.close)
        with _captured() as lines:
            self.assertIsNotNone(self._mind(double, tenant_id=T1))
        self.assertFalse([ln for ln in lines if "spend ceiling" in ln],
                         "an untripped month said it was tripped")
        self._trip()
        card = self._report("There is smoke in the east stairwell of the "
                            "entrance block.")
        double.script = {card: _claims(emergency=True)}
        with _captured() as lines:
            mind = self._mind(double, tenant_id=T1)
        self.assertIn("understanding: spend ceiling reached — every pass "
                      "abstains to a named human until the UTC month turns",
                      lines)
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                          now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(double.connections, 0,
                         "a tripped month still reached the provider")
        self.assertEqual({o.get("cause") for *_, o in self._runs(card)},
                         {"spend_ceiling"})
        self.assertEqual(self._lane(card)[:2], ("tripwire_lexicon", "engaged"))

    def _refused_as(self, setup, statement):
        """`statement` after `setup`, in a transaction that is always rolled
        back: the refusal, or None when it was admitted."""
        try:
            with self.conn.transaction(), self.conn.cursor() as cur:
                for line in setup:
                    cur.execute(line)
                cur.execute(statement)
                raise _Rolled          # never keep what was admitted
        except (psycopg.errors.InsufficientPrivilege,
                psycopg.errors.CheckViolation) as exc:
            return exc
        except _Rolled:
            return None

    def test_the_RUNTIME_cannot_UNPRICE_its_own_SPEND(self):
        """Door 5001's A1 and A2, its t6/t7/t8 re-driven as `spine_app`: a
        negative token count, a $0 FOUNDER_RATIFIED price and a
        FOUNDER_RATIFIED route each made the ceiling inert or re-routed the
        mind. 0130 refuses each BY NAME; a SEED row (refused for dispatch,
        priced nowhere) stays the runtime's to write.

        THE CEILING, STATED (door 5052's A5): a run sealed with NULL counts
        stays lawful and prices at 0. The runtime can under-record a new run
        of its own, never lower one already sealed; 0130's header says why
        the bytes refuse a CHECK (an existing fixture seals a claim through
        `record_step`'s NULL default)."""
        app = ["SET LOCAL ROLE spine_app",
               f"SELECT set_config('app.tenant_id', '{T1}', true)",
               f"INSERT INTO spine.cards (tenant_id) VALUES ('{T1}')"]
        t6 = ("INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
              "model_id, model_version, prompt_hash, input_refs, output, "
              f"tokens_in, tokens_out) VALUES ('{T1}', (SELECT card_id FROM "
              f"spine.cards WHERE tenant_id = '{T1}' LIMIT 1), 'u1', 'm', "
              "'v', '\\x00', '[]', '{}', -100000000, 0)")
        t6b = t6.replace("-100000000, 0)", "0, -100000000)")
        t6c = t6.replace("-100000000, 0)", "-1, 0)")
        t6d = t6.replace("-100000000, 0)", "0, -1)")
        t7 = ("INSERT INTO spine.ai_model_prices (provider, model_id, "
              "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
              "authority, cite, ratified_at, source) VALUES ('anthropic', "
              f"'{HAIKU}', 0, 0, 0, 'FOUNDER_RATIFIED', 'WITNESS 2026-10-12', "
              "'2026-10-12', 'door 5001 t7')")
        route = ("INSERT INTO spine.ai_model_routing (step, rank, provider, "
                 "model_id, model_version, authority, cite, ratified_at, "
                 f"note) VALUES ('u1', 0, 'anthropic', '{FABLE}', '{FABLE}', "
                 "{authority}, '2026-10-12', 'door 5001 t8')")
        legs = {
            "t6 negative tokens": (t6, "ai_runs_tokens_are_not_negative"),
            # door 5001's A4 (its v1): the output count too
            "t6b negative output tokens": (
                t6b, "ai_runs_tokens_are_not_negative"),
            # door 5001's round-4 A4 (its v2): the floor is 0, not a
            # little below it — ten small negatives also open the wall
            "t6c tokens_in -1": (t6c, "ai_runs_tokens_are_not_negative"),
            "t6d tokens_out -1": (t6d, "ai_runs_tokens_are_not_negative"),
            "t7 a $0 ratified price": (
                t7, "spine_app may not write a FOUNDER_RATIFIED row of "
                    "ai_model_prices"),
            "t8 a ratified route": (
                route.format(authority="'FOUNDER_RATIFIED', "
                                       "'WITNESS 2026-10-12'"),
                "spine_app may not write a FOUNDER_RATIFIED row of "
                "ai_model_routing")}
        for leg, (statement, name) in legs.items():
            with self.subTest(leg=leg):
                refused = self._refused_as(app, statement)
                self.assertIsNotNone(refused, f"{leg}: admitted")
                self.assertIn(name, str(refused))
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                for line in app:
                    cur.execute(line)
                cur.execute(route.format(authority="'SEED', NULL"))
                self.assertEqual(cur.rowcount, 1)
                raise _Rolled

    def test_the_APP_ROLE_cannot_RAISE_its_own_CEILING(self):
        """Door 5001's A8: as `spine_app` an UPDATE of the `ai_spend_ceiling`
        row to $1e9 returned rowcount 1 and the breaker read False. The
        ceiling is ruling 255's value and moves by migration; the runtime
        role is refused on that ROW, and still updates the table's other
        rows (the console's freeze switch writes `global_send_freeze`)."""
        raise_it = ("UPDATE spine.send_policy SET value = jsonb_set(value, "
                    "'{usd_month}', '1000000000') "
                    "WHERE policy_key = 'ai_spend_ceiling'")
        upsert = ("INSERT INTO spine.send_policy (policy_key, value, "
                  "ratified_by, ratified_at) SELECT policy_key, "
                  "jsonb_set(value, '{usd_month}', '1000000000'), "
                  "ratified_by, ratified_at FROM spine.send_policy "
                  "WHERE policy_key = 'ai_spend_ceiling' ON CONFLICT "
                  "(policy_key) DO UPDATE SET value = EXCLUDED.value")
        app = ["SET LOCAL ROLE spine_app"]
        legs = {
            # door 5023's D1, D2, D4 and D5, re-driven as witnesses
            "D1 the UPDATE": (app, raise_it, "spine_app"),
            "D2 the upsert": (app, upsert, "spine_app"),
            "D4 replica mode": (["SET LOCAL session_replication_role = "
                                 "replica"] + app, raise_it, "spine_app"),
            "D5 a fresh non-member role": (
                ["CREATE ROLE witness_nonmember NOSUPERUSER NOLOGIN",
                 "GRANT USAGE ON SCHEMA spine TO witness_nonmember",
                 "GRANT SELECT, UPDATE ON spine.send_policy TO "
                 "witness_nonmember",
                 "SET LOCAL ROLE witness_nonmember"],
                raise_it, "witness_nonmember")}
        for leg, (setup, statement, role) in legs.items():
            with self.subTest(leg=leg):
                refused = self._refused_as(setup, statement)
                self.assertIsNotNone(refused, f"{leg}: the ceiling moved")
                self.assertIn(f"{role} may not change it", str(refused))
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("UPDATE spine.send_policy SET value = value "
                            "WHERE policy_key = 'blast_radius_cap'")
                self.assertEqual(cur.rowcount, 1)
                raise _Rolled

    def test_the_MONTH_is_the_DATABASES_clock(self):
        """Door 5001's A7: `ai_runs.created_at` is the DATABASE's `now()`
        (0004), and the window was the worker PROCESS's clock — so a process
        clock one month behind read `reached=False` over a tripped month.
        The window now comes from the database that stamped the rows."""
        double = ClaudeDouble()
        self.addCleanup(double.close)
        card = self._report("The automatic door at the entrance is stuck "
                            "shut again this afternoon.")
        double.script = {card: _claims()}
        out = worker.beat(self.conn, tenant_id=T1,
                          understanding=self._mind(double), now=NOW)
        self.assertEqual(out["errors"], {})
        spent = spend_this_month_usd(self.conn, tenant_id=T1)
        self.assertGreater(spent, 0.0)
        self._trip(usd_month=spent / 2)
        self.assertTrue(spend_ceiling_reached(self.conn, tenant_id=T1))
        behind = datetime.now(timezone.utc) - timedelta(days=31)
        with mock.patch("packages.spine.understand.spend.datetime") as clock:
            clock.now.return_value = behind
            self.assertTrue(
                spend_ceiling_reached(self.conn, tenant_id=T1),
                "a process clock a month behind reopened a tripped month")
        # AND NO CALLER CAN NAME ANOTHER MONTH (door 5001's A7, its R4): the
        # gate's reader takes no `now` at all.
        with self.assertRaises(TypeError):
            spend_ceiling_reached(self.conn, tenant_id=T1, now=behind)

    #: The two guarded writes, as statements any role can be asked to run.
    RAISE_THE_CEILING = ("UPDATE spine.send_policy SET value = "
                         "jsonb_set(value, '{usd_month}', '1000000000') "
                         "WHERE policy_key = 'ai_spend_ceiling'")
    RATIFY_A_PRICE = ("INSERT INTO spine.ai_model_prices (provider, model_id, "
                      "usd_per_mtok_in, usd_per_mtok_cached_in, "
                      "usd_per_mtok_out, authority, cite, ratified_at, "
                      f"source) VALUES ('anthropic', '{HAIKU}', 0, 0, 0, "
                      "'FOUNDER_RATIFIED', 'WITNESS 2026-10-12', "
                      "'2026-10-12', 'a witness')")

    def test_the_GUARDS_ask_USAGE_not_MEMBERSHIP(self):
        """Door 5052's A2 (its I1/I2): a role granted the owner's role
        `WITH INHERIT FALSE, SET FALSE` is a member in name only — it holds
        none of the owner's privileges and cannot become it — and must be
        refused by both guards, which ask `pg_has_role(…, 'USAGE')`."""
        nominal = ["CREATE ROLE witness_nominal NOSUPERUSER NOLOGIN",
                   "GRANT USAGE ON SCHEMA spine TO witness_nominal",
                   "GRANT SELECT, UPDATE ON spine.send_policy TO "
                   "witness_nominal",
                   "GRANT SELECT, INSERT ON spine.ai_model_prices TO "
                   "witness_nominal",
                   "GRANT USAGE ON SEQUENCE spine.ai_model_prices_price_id_seq "
                   "TO witness_nominal",
                   "GRANT postgres TO witness_nominal WITH INHERIT FALSE, "
                   "SET FALSE",
                   "SET LOCAL ROLE witness_nominal"]
        for leg, statement, name in (
                ("the ceiling", self.RAISE_THE_CEILING,
                 "witness_nominal may not change it"),
                ("a ratified price", self.RATIFY_A_PRICE,
                 "witness_nominal may not write a FOUNDER_RATIFIED row of "
                 "ai_model_prices")):
            with self.subTest(leg=leg):
                refused = self._refused_as(nominal, statement)
                self.assertIsNotNone(refused, f"{leg}: admitted")
                self.assertIn(name, str(refused))

    def test_the_GUARDS_hold_WITHOUT_their_PATH_PIN(self):
        """Door 5052's A3 (its S2s/S3s bites, re-driven): with both guards'
        `search_path` pin RESET and a schema ahead of `pg_catalog` that
        shadows `=` (oid and text, always false) and `pg_has_role` (always
        true), both guards still refuse, because every operator and function
        in their bodies is `pg_catalog.`-qualified. The control shows the
        shadows are live in the session."""
        shadowed = [
            "CREATE SCHEMA witness_shadow",
            "CREATE FUNCTION witness_shadow.never(oid, oid) RETURNS boolean "
            "LANGUAGE sql AS 'SELECT false'",
            "CREATE OPERATOR witness_shadow.= (LEFTARG = oid, RIGHTARG = oid, "
            "FUNCTION = witness_shadow.never)",
            "CREATE FUNCTION witness_shadow.never(text, text) RETURNS boolean "
            "LANGUAGE sql AS 'SELECT false'",
            "CREATE OPERATOR witness_shadow.= (LEFTARG = text, RIGHTARG = "
            "text, FUNCTION = witness_shadow.never)",
            "CREATE FUNCTION witness_shadow.pg_has_role(name, oid, text) "
            "RETURNS boolean LANGUAGE sql AS 'SELECT true'",
            "GRANT USAGE ON SCHEMA witness_shadow TO spine_app",
            "ALTER FUNCTION spine.the_spend_ceiling_moves_by_migration() "
            "RESET search_path",
            "ALTER FUNCTION spine.a_ratified_row_is_written_by_migration() "
            "RESET search_path",
            "SET LOCAL search_path = witness_shadow, pg_catalog, spine"]
        # THE WITNESS'S OWN WHERE IS QUALIFIED: under the shadow a bare `=`
        # matches no row, and an UPDATE of nothing would read as admitted
        # (door 5052's run-1 probe defect, met here too and cured).
        raise_it = self.RAISE_THE_CEILING.replace(
            "WHERE policy_key = ", "WHERE policy_key OPERATOR(pg_catalog.=) ")
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                for line in shadowed:
                    cur.execute(line)
                # the body's own signature: (name, oid, text)
                cur.execute("SELECT 'a' = 'a', 1::oid = 1::oid, "
                            "pg_has_role(current_user, "
                            "'postgres'::regrole::oid, 'USAGE')")
                self.assertEqual(cur.fetchone(), (False, False, True),
                                 "the shadows are not live")
                cur.execute(raise_it)          # the owner: the row is hit
                self.assertEqual(cur.rowcount, 1)
                raise _Rolled
        shadowed.append("SET LOCAL ROLE spine_app")
        for leg, statement, name in (
                ("the ceiling", raise_it, "spine_app may not change it"),
                ("a ratified price", self.RATIFY_A_PRICE,
                 "spine_app may not write a FOUNDER_RATIFIED row of "
                 "ai_model_prices")):
            with self.subTest(leg=leg):
                refused = self._refused_as(shadowed, statement)
                self.assertIsNotNone(refused, f"{leg}: admitted")
                self.assertIn(name, str(refused))

    #: The three statements whose operators `84e552d42` pinned, as the
    #: apply harness reads them: (file prefix, the statement's pattern) —
    #: and 0129's `ENABLE ALWAYS`, so the trigger re-applied is the shipped
    #: object exactly (door 5052's round-4 A2).
    PINNED = (
        ("0129_", r"^CREATE TRIGGER send_policy_ceiling_moves_by_migration\b"
                  r".*?;"),
        ("0129_", r"^ALTER TABLE spine\.send_policy\s+ENABLE ALWAYS TRIGGER "
                  r"send_policy_ceiling_moves_by_migration\b.*?;"),
        ("0130_", r"^ALTER TABLE spine\.ai_runs\s+ADD CONSTRAINT "
                  r"ai_runs_tokens_are_not_negative\b.*?;"),
        ("0130_", r"^ALTER TABLE spine\.ai_model_prices\s+ADD CONSTRAINT "
                  r"ai_model_prices_are_numbers\b.*?;"))

    def test_the_OPERATOR_PIN_binds_PG_CATALOG_at_APPLY_under_a_HOSTILE_PATH(self):  # noqa: E501
        """Door 5052's round-3 A1 (its W1-W3): PostgreSQL binds an operator
        by OID when a statement is APPLIED, so the applying session's
        `search_path` chooses it, and nothing at run time can tell a bare `=`
        from a pinned one. 0129's trigger and 0130's two CHECKs are applied
        here from their files' own text, in a transaction always rolled
        back, under a path that puts a shadow `=`(text, text) (false) and
        `<>`(numeric, numeric) and `>=`(integer, integer) (true) ahead of
        `pg_catalog`. Each stored node must name `pg_catalog`'s operator
        (its `opno` read against `pg_operator`), and a NaN price and a -1
        token count must still be refused."""
        def statement(prefix, pattern):
            mig = next(m for m in db_util.MIGRATIONS
                       if m.name.startswith(prefix))
            text = "\n".join(ln for ln in mig.read_text(
                encoding="utf-8").splitlines()
                if not ln.lstrip().startswith("--"))
            found = re.findall(pattern, text, re.M | re.S)
            self.assertEqual(len(found), 1, f"{mig.name}: {pattern}")
            return found[0]
        hostile = [
            "CREATE SCHEMA apply_shadow",
            "CREATE FUNCTION apply_shadow.never(text, text) RETURNS boolean "
            "LANGUAGE sql AS 'SELECT false'",
            "CREATE OPERATOR apply_shadow.= (LEFTARG = text, RIGHTARG = text, "
            "FUNCTION = apply_shadow.never)",
            "CREATE FUNCTION apply_shadow.always(numeric, numeric) RETURNS "
            "boolean LANGUAGE sql AS 'SELECT true'",
            "CREATE OPERATOR apply_shadow.<> (LEFTARG = numeric, RIGHTARG = "
            "numeric, FUNCTION = apply_shadow.always)",
            "CREATE FUNCTION apply_shadow.always(integer, integer) RETURNS "
            "boolean LANGUAGE sql AS 'SELECT true'",
            "CREATE OPERATOR apply_shadow.>= (LEFTARG = integer, RIGHTARG = "
            "integer, FUNCTION = apply_shadow.always)",
            "DROP TRIGGER send_policy_ceiling_moves_by_migration "
            "ON spine.send_policy",
            "ALTER TABLE spine.ai_runs "
            "DROP CONSTRAINT ai_runs_tokens_are_not_negative",
            "ALTER TABLE spine.ai_model_prices "
            "DROP CONSTRAINT ai_model_prices_are_numbers",
            "SET LOCAL search_path = apply_shadow, pg_catalog, spine"]
        want = {"send_policy_ceiling_moves_by_migration":
                [("pg_catalog", "=")],
                "ai_runs_tokens_are_not_negative": [("pg_catalog", ">=")],
                "ai_model_prices_are_numbers": [("pg_catalog", "<>")]}
        nan = ("INSERT INTO spine.ai_model_prices (provider, model_id, "
               "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
               "authority, ratified_at, source) VALUES ('anthropic', "
               "'apply-witness', 'NaN', 1, 1, 'SEED', '2026-10-12', "
               "'the apply witness')")
        run = ("INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
               "model_id, model_version, prompt_hash, input_refs, output, "
               "tokens_in, tokens_out) VALUES (%s, %s, 'u1', 'm', 'v', "
               "'\\x00', '[]', '{}', -1, 0)")
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                for line in hostile:
                    cur.execute(line)
                cur.execute("SELECT 'a'::text = 'a'::text, "
                            "1::numeric <> 1::numeric, 1 >= 2")
                self.assertEqual(cur.fetchone(), (False, True, True),
                                 "the shadows are not live")
                for prefix, pattern in self.PINNED:
                    cur.execute(statement(prefix, pattern))
                cur.execute("RESET search_path")
                cur.execute("SELECT t.tgname::text, t.tgqual::text FROM "
                            "pg_catalog.pg_trigger t WHERE t.tgname = "
                            "'send_policy_ceiling_moves_by_migration' UNION "
                            "ALL SELECT c.conname::text, c.conbin::text FROM "
                            "pg_catalog.pg_constraint c WHERE c.conname IN "
                            "('ai_runs_tokens_are_not_negative', "
                            "'ai_model_prices_are_numbers')")
                nodes = dict(cur.fetchall())
                self.assertEqual(sorted(nodes), sorted(want))
                # door 5052's round-4 A2: the shipped object, exactly
                cur.execute("SELECT t.tgenabled::text FROM "
                            "pg_catalog.pg_trigger t WHERE t.tgname = "
                            "'send_policy_ceiling_moves_by_migration'")
                self.assertEqual(cur.fetchone()[0], "A",
                                 "the re-applied trigger is not ALWAYS")
                for label, node in nodes.items():
                    opnos = [int(n) for n in re.findall(r":opno (\d+)", node)]
                    cur.execute("SELECT DISTINCT n.nspname::text, "
                                "o.oprname::text FROM pg_catalog.pg_operator "
                                "o JOIN pg_catalog.pg_namespace n ON n.oid = "
                                "o.oprnamespace WHERE o.oid = ANY(%s)",
                                (opnos,))
                    with self.subTest(bound=label):
                        self.assertEqual(sorted(cur.fetchall()), want[label])
                cur.execute(f"SELECT set_config('app.tenant_id', '{T1}', "
                            "true)")
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (T1,))
                card = cur.fetchone()[0]
                for leg, insert, args, name in (
                        ("a NaN price", nan, (),
                         "ai_model_prices_are_numbers"),
                        ("tokens_in -1", run, (T1, card),
                         "ai_runs_tokens_are_not_negative")):
                    with self.subTest(leg=leg):
                        refused = None
                        try:
                            with self.conn.transaction():   # a savepoint
                                cur.execute(insert, args or None)
                        except psycopg.errors.CheckViolation as exc:
                            refused = exc
                        self.assertIsNotNone(refused, f"{leg}: admitted")
                        self.assertIn(name, str(refused))
                raise _Rolled

    def test_a_NaN_PRICE_is_REFUSED_even_to_the_OWNER(self):
        """Door 5052's A6: `numeric … CHECK (… >= 0)` admits 'NaN' (it
        sorts above every number), and a NaN price makes the month's sum
        NaN, which is never `>=` the ceiling — the wall fails open. Only the
        owner may seat a FOUNDER_RATIFIED price since 0130, so the owner is
        the one asked: each of the three price columns refuses NaN by name."""
        for column in ("usd_per_mtok_in", "usd_per_mtok_cached_in",
                       "usd_per_mtok_out"):
            values = {"usd_per_mtok_in": "1", "usd_per_mtok_cached_in": "1",
                      "usd_per_mtok_out": "1", column: "'NaN'"}
            statement = (
                "INSERT INTO spine.ai_model_prices (provider, model_id, "
                "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
                "authority, cite, ratified_at, source) VALUES ('anthropic', "
                f"'{HAIKU}', {values['usd_per_mtok_in']}, "
                f"{values['usd_per_mtok_cached_in']}, "
                f"{values['usd_per_mtok_out']}, 'FOUNDER_RATIFIED', "
                "'WITNESS 2026-10-12', '2026-10-12', 'a NaN witness')")
            with self.subTest(column=column):
                refused = self._refused_as([], statement)
                self.assertIsNotNone(refused, f"NaN {column}: admitted")
                self.assertIn("ai_model_prices_are_numbers", str(refused))

    def test_an_INFINITE_PRICE_is_REFUSED_even_to_the_OWNER(self):
        """Door 5023's B1 and door 5052's A1: in numeric `0 * 'Infinity'` is
        NaN, and the product seals NULL-count rows on every pass (u5, the
        ceiling's abstentions, the breaker's skips), so one Infinity price
        turns the month's sum NaN and the wall never trips again. Each price
        column refuses 'Infinity' by name, the owner asked. Were a price
        admitted, the leg replays door 5023's S-b (a priced run, then a
        NULL-count run on the pair) and reports what the wall read."""
        for column in ("usd_per_mtok_in", "usd_per_mtok_cached_in",
                       "usd_per_mtok_out"):
            values = {"usd_per_mtok_in": "1", "usd_per_mtok_cached_in": "1",
                      "usd_per_mtok_out": "1", column: "'Infinity'"}
            price = (
                "INSERT INTO spine.ai_model_prices (provider, model_id, "
                "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
                "authority, cite, ratified_at, source) VALUES ('anthropic', "
                f"'{HAIKU}', {values['usd_per_mtok_in']}, "
                f"{values['usd_per_mtok_cached_in']}, "
                f"{values['usd_per_mtok_out']}, 'FOUNDER_RATIFIED', "
                "'WITNESS 2026-10-12', '2026-10-12', 'an Infinity witness')")
            with self.subTest(column=column):
                refused, wall = None, None
                try:
                    with self.conn.transaction(), self.conn.cursor() as cur:
                        cur.execute(price)
                        cur.execute("INSERT INTO spine.cards (tenant_id) "
                                    "VALUES (%s) RETURNING card_id", (T1,))
                        card = cur.fetchone()[0]
                        for t_in, t_out in ((100, 10), (None, None)):
                            cur.execute(
                                "INSERT INTO spine.ai_runs (tenant_id, "
                                "card_id, step, model_id, model_version, "
                                "prompt_hash, input_refs, output, tokens_in, "
                                "tokens_out, provider) VALUES (%s, %s, 'u1', "
                                "%s, %s, '\\x00', '[]', '{}', %s, %s, "
                                "'anthropic')",
                                (T1, card, HAIKU, HAIKU, t_in, t_out))
                        wall = (spend_this_month_usd(self.conn, tenant_id=T1),
                                spend_ceiling_reached(self.conn, tenant_id=T1))
                        raise _Rolled
                except psycopg.errors.CheckViolation as exc:
                    refused = exc
                except _Rolled:
                    pass
                self.assertIsNotNone(
                    refused, f"Infinity {column}: admitted, and after a "
                    f"priced run and a NULL-count run the wall read "
                    f"(spend, reached) = {wall}")
                self.assertIn("ai_model_prices_are_numbers", str(refused))

    def test_a_GATE_A_LOGIN_is_REFUSED_by_NAME(self):
        """Door 5001's A7: every other leg runs from the superuser session,
        where `SET ROLE` back to the owner succeeds. Gate A's shape is a
        session that LOGS IN as a `spine_app` member (ruling 244): from it
        the ceiling UPDATE and a FOUNDER_RATIFIED INSERT are refused by
        name, and the owner's role cannot be taken."""
        login, secret = "witness_gate_a", "fictional-gate-a-login-4975"
        with self.conn.cursor() as cur:
            cur.execute(sql.SQL(
                "CREATE ROLE {} LOGIN PASSWORD {} IN ROLE spine_app").format(
                    sql.Identifier(login), sql.Literal(secret)))

        def drop():
            with self.conn.cursor() as cur:
                cur.execute(sql.SQL("DROP ROLE {}").format(
                    sql.Identifier(login)))
        self.addCleanup(drop)
        session = psycopg.connect(host="127.0.0.1", port=db_util.PORT,
                                  dbname="postgres", user=login,
                                  password=secret, autocommit=True)
        self.addCleanup(session.close)
        with session.cursor() as cur:
            cur.execute("SELECT session_user, current_user")
            self.assertEqual(cur.fetchone(), (login, login))
        legs = {
            "the ceiling UPDATE": (
                "UPDATE spine.send_policy SET value = jsonb_set(value, "
                "'{usd_month}', '1000000000') "
                "WHERE policy_key = 'ai_spend_ceiling'",
                f"{login} may not change it"),
            "a ratified price": (
                "INSERT INTO spine.ai_model_prices (provider, model_id, "
                "usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out, "
                "authority, cite, ratified_at, source) VALUES ('anthropic', "
                f"'{HAIKU}', 0, 0, 0, 'FOUNDER_RATIFIED', "
                "'WITNESS 2026-10-12', '2026-10-12', 'gate a login')",
                f"{login} may not write a FOUNDER_RATIFIED row of "
                "ai_model_prices"),
            "the owner's role": ("SET ROLE postgres",
                                 "permission denied to set role")}
        for leg, (statement, name) in legs.items():
            with self.subTest(leg=leg):
                refused = None
                try:
                    with session.transaction(), session.cursor() as cur:
                        cur.execute(statement)
                        raise _Rolled
                except psycopg.errors.InsufficientPrivilege as exc:
                    refused = exc
                except _Rolled:
                    pass
                self.assertIsNotNone(refused, f"{leg}: admitted")
                self.assertIn(name, str(refused))

    def test_a_NON_FINITE_CEILING_is_REFUSED_at_the_READ(self):
        """Door 5052's A1 sibling: `_ceiling` reads the row's jsonb numbers
        through Python `float()`, so a finite jsonb `1e400` becomes `inf` —
        a month that can never be reached, or a rate that meets `0 × inf`.
        Each of the three is refused at the read, by name, by both readers.
        Only the table's owner can move that row (0129)."""
        for key in ("usd_month", "usd_per_mtok_in", "usd_per_mtok_out"):
            for reader in (spend_ceiling_reached, spend_this_month_usd):
                with self.subTest(key=key, reader=reader.__name__):
                    refused, got = None, None
                    try:
                        with self.conn.transaction(), \
                                self.conn.cursor() as cur:
                            cur.execute(
                                "UPDATE spine.send_policy SET value = "
                                "jsonb_set(value, %s::text[], '1e400'::jsonb) "
                                "WHERE policy_key = 'ai_spend_ceiling'",
                                ([key],))
                            try:
                                got = reader(self.conn, tenant_id=T1)
                            except ValueError as exc:
                                refused = exc
                            raise _Rolled
                    except _Rolled:
                        pass
                    self.assertIsNotNone(refused, f"{key}=1e400 read {got}")
                    self.assertIn(key, str(refused))

    def test_a_NON_FINITE_CEILING_is_SAID_on_the_SEAT_not_raised(self):
        """Door 5052's round-3 A2, door 5023's A1, door 5001's A2: the
        console's health read caught only `psycopg.Error`, so `_ceiling`'s
        refusal left the route unhandled (a 500 to the seat) rather than as
        a stated field. The ceiling field carries the refusal's own words;
        the rest of the picture stays a measurement. The row is committed
        (the route reads on its own connection) and restored after."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
            ratified = cur.fetchone()[0]

        def restore():
            with self.conn.cursor() as cur2:
                cur2.execute("UPDATE spine.send_policy SET value = %s "
                             "WHERE policy_key = 'ai_spend_ceiling'",
                             (json.dumps(ratified),))
        self.addCleanup(restore)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value, '{usd_month}', '1e400'::jsonb) "
                        "WHERE policy_key = 'ai_spend_ceiling'")
        try:
            health = _console_health()
        except ValueError as exc:
            self.fail(f"the seat's health read raised: {exc}")
        self.assertTrue(health.db_reachable)
        self.assertIn("the wall refuses to compute",
                      str(health.spend_ceiling_reached))
        self.assertIn("usd_month", str(health.spend_ceiling_reached))
        self.assertIsNone(health.spend_this_month_usd)
        self.assertIsInstance(health.provider_breaker_open, bool)

    def test_a_COUNT_beyond_INTEGER_is_SEALED_as_a_flagged_ESTIMATE(self):
        """Door 5001's round-4 A5 (its u5): a usage count past the
        `integer` column passed `_a_count`, the seal failed
        `NumericValueOutOfRange`, and the pass left no `ai_runs` row — a
        call the vendor billed, priced at nothing (against H5). Such a
        count is now a lie: every dispatched step seals a flagged estimate,
        and the pass reports no failure."""
        double = ClaudeDouble()
        self.addCleanup(double.close)
        card = self._report("The automatic door at the entrance sticks "
                            "halfway open.")
        double.script[card] = _claims()
        double.usage[card] = (2 ** 40, 300)
        out = worker.beat(self.conn, tenant_id=T1,
                          understanding=self._mind(double), now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["understanding"]["failures"], [])
        dispatched = [r for r in self._runs(card) if r[0] != "u5"]
        self.assertEqual(len(dispatched), 7, "the pass sealed no rows")
        for step, _p, _m, t_in, _t_out, estimated, _o in dispatched:
            with self.subTest(step=step):
                self.assertTrue(estimated)
                self.assertIsNotNone(t_in)
                self.assertLess(t_in, 2 ** 31)

    def test_UNCONFIGURED_names_the_ANTHROPIC_key_and_builds_nothing(self):
        with _env(**{KEY_ENV: None}), _captured() as lines:
            self.assertEqual(
                worker.understanding_gaps(self.conn, window_at=WINDOW),
                [KEY_ENV])
            self.assertIsNone(worker.assemble_understanding(
                self.conn, window_at=WINDOW))
        self.assertIn(f"understanding: unconfigured — missing {KEY_ENV}",
                      lines)

    def test_an_UNPRICED_first_pass_or_a_SECOND_provider_REFUSES_the_mind(self):
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                _seat(cur, step="u1", provider="anthropic",
                      model_id="claude-unpriced-fixture",
                      ratified_at=date(2026, 10, 12))
                with _env(**{KEY_ENV: KEY}):
                    self.assertEqual(
                        worker.understanding_gaps(self.conn,
                                                  window_at=WINDOW),
                        ["model price (awaiting his number)"])
                raise _Rolled
        # EVERY STEP, EVERY OTHER VENDOR (door 5001's A4, then A5 and its
        # d2): one step routed off the anthropic wildcard is the defect,
        # whichever step and whichever allowlisted vendor.
        foreign = [p for p in router.PROVIDERS if p != "anthropic"]
        self.assertEqual(sorted(foreign), ["fireworks", "moonshot"])
        cases = [(step, provider, f"{provider}-fixture-model")
                 for step in STEPS for provider in foreign]
        # AND ONE PRICED PAIR (door 5001's A5): 0105's own fireworks route,
        # which passes the price check, so the refusal is the provider
        # check's and not the price gap's.
        cases.append(("u1", "fireworks", KIMI))
        for step, provider, model_id in cases:
            with self.subTest(step=step, provider=provider,
                              model_id=model_id), \
                    self.assertRaises(_Rolled):
                with self.conn.transaction(), self.conn.cursor() as cur:
                    _seat(cur, step=step, provider=provider,
                          model_id=model_id,
                          ratified_at=date(2026, 10, 12))
                    with _env(**{KEY_ENV: KEY}), \
                            self.assertRaisesRegex(ValueError,
                                                   "ONE provider"):
                        worker.understanding_gaps(self.conn,
                                                  window_at=WINDOW)
                    raise _Rolled
        # A FOREIGN WILDCARD (door 5001's A3, its d3): eight anthropic step
        # rows under a fireworks wildcard dispatch to anthropic while the
        # breaker, keyed by the wildcard, measures fireworks.
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                _seat(cur, step=None, provider="fireworks", model_id=KIMI,
                      ratified_at=date(2026, 10, 12))
                for step in STEPS:
                    _seat(cur, step=step, provider="anthropic",
                          model_id=FABLE, ratified_at=date(2026, 10, 12))
                with _env(**{KEY_ENV: KEY}), \
                        self.assertRaisesRegex(ValueError, "ONE provider"):
                    worker.understanding_gaps(self.conn, window_at=WINDOW)
                raise _Rolled
        # THROUGH THE ASSEMBLER TOO (door 5001's round-4 A3, its d5): the
        # refusal `main` meets, not only the gaps reader's — an assembler
        # that skipped the check would send a fireworks model id over
        # anthropic's wire.
        with self.assertRaises(_Rolled):
            with self.conn.transaction(), self.conn.cursor() as cur:
                _seat(cur, step="u4", provider="fireworks", model_id=KIMI,
                      ratified_at=date(2026, 10, 12))
                with _env(**{KEY_ENV: KEY}), \
                        self.assertRaisesRegex(ValueError, "ONE provider"):
                    worker.assemble_understanding(
                        self.conn, window_at=WINDOW, host="127.0.0.1", port=1)
                raise _Rolled

    def test_the_PROCESS_ENTRY_says_a_TRIPPED_month_ALOUD(self):
        """`python3 -m packages.spine.worker --once` with the key placed and
        the month over its ceiling: the boot line comes from `main` itself
        (door 5001's A13), and the key reaches no log, stdout or stderr. The
        beat calls nothing — the tripped pass abstains before any wire."""
        self._trip()
        old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
        self.addCleanup(lambda: [signal.signal(s, h) for s, h in old.items()])
        fresh = tempfile.mkdtemp(prefix="mind-key-")
        self.addCleanup(shutil.rmtree, fresh, True)
        with _in_dir(fresh), _captured() as lines, _fd_captured() as fds, \
                contextlib.redirect_stdout(io.StringIO()) as stdout, \
                contextlib.redirect_stderr(io.StringIO()) as stderr, \
                _env(**{KEY_ENV: KEY, "SPINE_TENANT_ID": T1,
                        "SPINE_LOCAL_TSA_DIR": None, "SPINE_TSA_CA": None}):
            self.assertEqual(worker.main(["--once"]), 0)
        self.assertIn("understanding: spend ceiling reached — every pass "
                      "abstains to a named human until the UTC month turns",
                      lines)
        for text in (stdout.getvalue(), stderr.getvalue(), fds["text"],
                     *lines):
            self.assertNotIn(KEY, text)
        self._assert_the_key_is_nowhere(fresh)


if __name__ == "__main__":
    unittest.main()
