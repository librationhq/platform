"""Fail-first regression witnesses for Batch 53S (#3210, #3212, #3211).

Covers three security and life-safety defects on `/ask`, `/ask/report`,
`tripwire.py`, and `/api/console/session/*`:

  * #3210 (`packages/spine/api/ask_door.py`):
    - On `POST /ask/report`, invalid submissions (e.g. a 2,001..20,000-char
      report with a NUL byte or a 20,001-char report) previously fell back to
      `WORDS_MAX` (2,000), discarding 90% of `ReportIn`'s lawful length and
      suppressing §5.8 911 emergency deflection (`DEFLECTION_HEADING` +
      `DEFLECTION_SAYS`) on HTTP 422.
    - On `POST /ask` (and `/ask/report`), `_tripwire_bounded()` previously
      sliced raw `words[:max_chars]` without stripping leading invisible/
      whitespace chars, handling embedded NUL bytes, or scanning word-boundary-
      safe head/tail windows, causing crisis phrases at the end, straddling
      index 2000, or pushed past 2000 by leading newlines/invisibles to miss
      §5.8 deflection.

  * #3212 (`packages/spine/intake/tripwire.py`, `packages/spine/api/ask_door.py`):
    - Unauthenticated `POST /ask/report` with `"\\ufdfa" * 20_000` expanded 18x
      under NFKD (360,000 chars / 60,001 tokens) and burned >1.0s CPU/GIL
      inside `tripwire_hit()` BEFORE `record_requests.fictional()` ran — even
      on non-fictional campuses (`synthetic=False`, HTTP 404).

  * #3211 (`packages/spine/api/session.py`, sibling of #3127):
    - `_set_session_cookie()` (`login` and `oidc_callback`) and `oidc_start()`
      read `request.url.scheme == "https"`, triggering strict UTF-8 decoding
      of ASGI `scope["query_string"]` and crashing with `UnicodeDecodeError`
      (HTTP 500 on valid `login` and post-exchange `oidc_callback`; false
      HTTP 503 on `oidc_start`).

All data, campuses, operators, tokens, and strings are fictional.
"""
from __future__ import annotations

import asyncio
import contextlib
import html
import json
import os
import pathlib
import sys
import threading
import time
import unicodedata
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import record_requests  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import ask_door, oidc, receipt_door, session  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000005351"
OPERATOR_ID = "00000000-0000-4000-8000-000000005352"
SESSION_SECRET = "fictional-batch53s-session-secret-not-for-prod"
CRISIS = "There is an active shooter in Science Hall right now"
OIDC_ISSUER = "https://idp.example.edu"


@contextlib.contextmanager
def _clean_env(**overrides: str):
    keys = (
        "SPINE_TENANT_ID",
        "SPINE_SESSION_SECRET",
        "SPINE_OIDC_ISSUER",
        "SPINE_OIDC_CLIENT_ID",
        "SPINE_OIDC_CLIENT_SECRET",
        "SPINE_OIDC_REDIRECT_URI",
        "SPINE_OIDC_REQUIRED",
    )
    saved = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            os.environ.pop(k, None)
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, old in saved.items():
            if old is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = old


async def _raw_asgi_request(
    method: str,
    path: str,
    *,
    scheme: str = "https",
    query_string: bytes = b"",
    body: bytes = b"",
    headers: list[tuple[bytes, bytes]] | None = None,
) -> tuple[int, list[tuple[bytes, bytes]], bytes]:
    """Drive `api.app` directly over ASGI with raw (possibly non-UTF-8)
    `scope["query_string"]` bytes."""
    req_headers: list[tuple[bytes, bytes]] = [(b"host", b"campus.example.edu")]
    if body:
        req_headers.append((b"content-length", str(len(body)).encode("ascii")))
    if headers:
        req_headers.extend(headers)
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": scheme,
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string,
        "headers": req_headers,
        "client": ("127.0.0.1", 53500),
        "server": ("campus.example.edu", 443 if scheme == "https" else 80),
    }
    sent_body = False

    async def receive():
        nonlocal sent_body
        if not sent_body:
            sent_body = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    status = 0
    resp_headers: list[tuple[bytes, bytes]] = []
    chunks: list[bytes] = []

    async def send(message):
        nonlocal status, resp_headers
        if message["type"] == "http.response.start":
            status = message["status"]
            resp_headers = list(message.get("headers", []))
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))

    try:
        await api.app(scope, receive, send)
    except Exception:
        if status == 0:
            return 500, [], b"unhandled exception"
        raise
    return status, resp_headers, b"".join(chunks)


def _set_cookies(headers: list[tuple[bytes, bytes]]) -> list[str]:
    return [
        v.decode("latin-1")
        for k, v in headers
        if k.lower() == b"set-cookie"
    ]


# ── #3210: ask_door §5.8 911 deflection preservation on invalid submissions ───


class AskDoorDeflection3210Tests(unittest.TestCase):
    """[P1] #3210: `POST /ask` and `POST /ask/report` must never silently
    suppress §5.8 911 emergency deflection on HTTP 422 due to overly tight
    prefix truncation, leading whitespace/invisibles, embedded NUL bytes, or
    word-splitting at window edges."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def setUp(self) -> None:
        self.assertTrue(tripwire.tripwire_hit(CRISIS), "fixture: CRISIS must trip wire")

    def _post_monitored(self, path: str, words: str):
        conn_active = [0]
        seen_during_tripwire: list[tuple[int, int]] = []

        @contextlib.contextmanager
        def _tracked_conn(_tenant_id: str):
            conn_active[0] += 1
            try:
                yield mock.MagicMock(name="fictional_conn")
            finally:
                conn_active[0] -= 1

        real_tripwire = ask_door.tripwire_hit

        def _tracked_tripwire(text: str) -> bool:
            seen_during_tripwire.append((conn_active[0], len(text)))
            return real_tripwire(text)

        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _tracked_conn),
            mock.patch.object(ask_door, "tripwire_hit", _tracked_tripwire),
            mock.patch.object(record_requests, "fictional", return_value=True),
            mock.patch.object(
                record_requests,
                "file_request",
                return_value=("A" * record_requests.TOKEN_LENGTH, str(uuid.uuid4())),
            ),
            mock.patch.object(
                api,
                "submit_report",
                return_value={
                    "disposition": "overflowed",
                    "card_id": str(uuid.uuid4()),
                    "report_id": str(uuid.uuid4()),
                },
            ),
        ):
            resp = self.client.post(path, data={"words": words})
        return resp, seen_during_tripwire

    def _assert_422_with_deflection(self, resp, label: str) -> None:
        self.assertEqual(resp.status_code, 422, f"{label}: expected 422, got {resp.status_code}")
        decoded = html.unescape(resp.text)
        self.assertIn(
            receipt_door.DEFLECTION_HEADING,
            decoded,
            f"{label}: §5.8 DEFLECTION_HEADING missing from HTTP 422 response",
        )
        for sentence in receipt_door.DEFLECTION_SAYS:
            self.assertIn(
                sentence,
                decoded,
                f"{label}: §5.8 DEFLECTION_SAYS sentence missing from HTTP 422 response",
            )

    def test_five_exact_repro_inputs_all_return_422_with_deflection(self):
        # 1. POST /ask/report, len 2154 with NUL byte + crisis text after index 2000
        repro1 = ("a" * 2005) + "\x00 " + ("z" * 94) + " " + CRISIS
        self.assertEqual(len(repro1), 2154)

        # 2. POST /ask/report, len 20153 with crisis text at index 2100
        repro2 = ("a" * 2100) + " " + CRISIS + " " + ("z" * (20_153 - 2102 - len(CRISIS)))
        self.assertEqual(len(repro2), 20_153)

        # 3. POST /ask, len 2058 with crisis text at end
        repro3 = ("a" * (2058 - len(CRISIS) - 1)) + " " + CRISIS
        self.assertEqual(len(repro3), 2058)

        # 4. POST /ask, len 2004 with crisis keyword ("suicide") straddling index 2000
        #    "a" * 1996 + " " + "suicide" -> index 1997..2004 ("sui" < 2000, "cide" >= 2000)
        repro4 = ("a" * 1996) + " suicide"
        self.assertEqual(len(repro4), 2004)

        # 5. POST /ask, len 2052 with leading newlines pushing crisis text past 2000
        repro5 = ("\n" * 100) + ("a" * (2052 - 100 - len(CRISIS) - 1)) + " " + CRISIS
        self.assertEqual(len(repro5), 2052)

        cases = (
            ("repro1_report_len2154_nul_after_2000", "/ask/report", repro1, 20_000),
            ("repro2_report_len20153_crisis_at_2100", "/ask/report", repro2, 20_000),
            ("repro3_ask_len2058_crisis_at_end", "/ask", repro3, record_requests.WORDS_MAX),
            ("repro4_ask_len2004_straddling_2000", "/ask", repro4, record_requests.WORDS_MAX),
            ("repro5_ask_len2052_leading_newlines", "/ask", repro5, record_requests.WORDS_MAX),
        )
        for label, path, words, cap in cases:
            with self.subTest(case=label):
                resp, calls = self._post_monitored(path, words)
                self._assert_422_with_deflection(resp, label)
                self.assertTrue(calls, f"{label}: tripwire_hit was never called")
                for active_conns, scanned_len in calls:
                    self.assertEqual(active_conns, 0, f"{label}: DB conn held open during tripwire")
                    if scanned_len != len(words):    # the whole message
                        self.assertLessEqual(scanned_len, cap, f"{label}: scanned_len {scanned_len} > {cap}")

    def test_extra_edge_cases_embedded_nul_leading_invisibles_tail_25k_and_bridge(self):
        cases = (
            (
                "report_embedded_nul_inside_word",
                "/ask/report",
                ("a" * 2100) + " ac\x00tive shooter",
                20_000,
            ),
            (
                "report_embedded_nul_between_words",
                "/ask/report",
                ("a" * 2100) + " active\x00shooter",
                20_000,
            ),
            (
                "report_embedded_nul_glued_prefix",
                "/ask/report",
                ("a" * 2100) + "\x00active shooter",
                20_000,
            ),
            (
                "ask_embedded_nul_inside_word",
                "/ask",
                "f\x00ire in the dorm hallway",
                record_requests.WORDS_MAX,
            ),
            (
                "ask_leading_zwsp_and_newlines_pushing_past_2000",
                "/ask",
                ("\u200b" * 150) + ("\n" * 150) + ("a" * 1750) + " " + CRISIS,
                record_requests.WORDS_MAX,
            ),
            (
                "report_25k_tail_crisis",
                "/ask/report",
                ("a" * 24_900) + " " + CRISIS,
                20_000,
            ),
            (
                "ask_4004_bridge_straddling_2000",
                "/ask",
                ("a " * 999) + "active shooter " + ("b " * 996),
                record_requests.WORDS_MAX,
            ),
        )
        for label, path, words, cap in cases:
            with self.subTest(case=label):
                resp, calls = self._post_monitored(path, words)
                self._assert_422_with_deflection(resp, label)
                for active_conns, scanned_len in calls:
                    self.assertEqual(active_conns, 0, f"{label}: DB conn held open during tripwire")
                    if scanned_len != len(words):    # the whole message
                        self.assertLessEqual(scanned_len, cap, f"{label}: scanned_len {scanned_len} > {cap}")

    def test_crisis_words_past_the_limit_get_the_guidance(self):
        calm = "the door is stuck. "
        for path, cap in (("/ask", record_requests.WORDS_MAX),
                          ("/ask/report", 20_000)):
            # `at`: where the words start
            for label, words, at in (
                ("middle", "I want to kill myself", 3 * cap // 2),
                ("across the limit", "I want to kill myself", cap - 15),
                ("blank lines", "I want to kill" + " \n\t" * cap + "myself", cap - 200),
                ("a held key", "I want to ki" + "l" * 2 * cap + " myself", cap - 200),
                ("NUL between words", "I want to kill\x00myself", cap + 300),
                ("NUL inside a word", "I want to ki\x00ll myself", cap + 300),
            ):
                with self.subTest(path=path, words=label):
                    filler = calm * (4 * cap // len(calm))
                    resp, calls = self._post_monitored(
                        path, f"{filler[:at - 1]} {words} {filler[at:]}")
                    self._assert_422_with_deflection(resp, label)
                    self.assertTrue(all(c[0] == 0 for c in calls))

    def test_a_message_is_read_with_all_that_led_to_each_word(self):
        """"is killing me" is held only when a person was named before it in
        the same unpunctuated run, however far before."""
        calm = "the door is stuck. "
        glass = "and there is glass all over the floor "
        for path, cap in (("/ask", record_requests.WORDS_MAX),
                          ("/ask/report", 20_000)):
            run_on = ("my dad came home drunk again tonight "
                      + glass * (cap // 3 // len(glass))
                      + "and the old drunk is killing me")
            far = run_on.replace(glass, glass * 7)
            before = calm * (4 * cap // len(calm))
            cases = [(f"ends at the limit {at:+d}, then {after!r}",
                      before[:cap + at - len(run_on) - 2] + ". " + run_on + after + before)
                     for at in (-1, 0, 1) for after in (" ", ". ", ".please ")]
            cases += [(f"ends the message, over by {over}",
                       before[:cap + over - len(run_on) - 2] + ". " + run_on)
                      for over in (10, 49)]
            cases.append(("person named far before", before + far + ". " + before))
            # between words and inside one: only the short texts are read so
            cases.append(("soft hyphens at the end",
                          before + "he\u00adki\u00adlled\u00adme\u00ad"))
            for label, words in cases:
                with self.subTest(path=path, words=label):
                    resp, _calls = self._post_monitored(path, words)
                    self._assert_422_with_deflection(resp, label)

    def test_much_that_nearly_matches_does_not_hide_what_follows(self):
        """The scanner tries only so many readings of a stretch full of soft
        hyphens; the end of a message is also read apart from its start."""
        near = [t[0] + "\u00ad".join(t.replace(" ", ""))
                for t in tripwire._STEMS if len(t) > 10]
        near = " ".join([w for w in near if not tripwire.tripwire_hit(w)][:20])
        calm = "the door is stuck. "
        for after in (88, 92, 96):
            with self.subTest(calm_sentences_after=after):
                resp, _calls = self._post_monitored(
                    "/ask", calm * 20 + near
                    + ". ki\u00adll\u00admy\u00adself. " + calm * after)
                self._assert_422_with_deflection(resp, str(after))

    def test_one_overlong_message_is_read_at_a_time_and_none_waits(self):
        """While one is read, the next gets the page of a match at once, less
        the one sentence that says what her words suggest."""
        calm = "calm note " * 2_600    # over the limit of both doors
        crisis = "second: I want to kill myself. "
        claim = "Your words suggest this could be an emergency."
        # at `/ask` her words come back to be edited: whole, or cut to what the
        # page can hold; the report press has no form to give them back in
        cases = (("/ask", crisis + calm[:3_000], 3_000 + len(crisis)),
                 ("/ask", crisis + calm, receipt_door._KEEPABLE_MAX_ESCAPED_BYTES),
                 ("/ask/report", crisis + calm, None))
        unread: list[str] = []
        reading, go_on = threading.Event(), threading.Event()
        read: list[str] = []

        def scanner(text: str) -> bool:
            read.append(text)
            if text.startswith("first"):
                reading.set()
                go_on.wait(60)
            if text.startswith("broken"):
                raise RuntimeError("fictional scanner fault")
            return "kill myself" in text

        @contextlib.contextmanager
        def conn(_tenant_id: str):
            yield mock.MagicMock(name="fictional_conn")

        def post(path: str, words: str):
            return self.client.post(path, data={"words": words})

        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", conn),
            mock.patch.object(ask_door, "tripwire_hit", scanner),
            mock.patch.object(record_requests, "fictional", return_value=True),
            mock.patch.object(
                record_requests, "file_request",
                return_value=("A" * record_requests.TOKEN_LENGTH, str(uuid.uuid4()))
            ) as filed,
            mock.patch.object(api, "submit_report") as reported,
            self.assertLogs(level="DEBUG") as logged,
            ThreadPoolExecutor(3) as pool,
        ):
            try:
                first = pool.submit(post, "/ask", "first " + calm)
                self.assertTrue(reading.wait(60), "the first was never read")
                for path, words, _kept in cases:
                    resp = pool.submit(post, path, words).result(20)
                    self.assertEqual(resp.status_code, 422)
                    unread.append(resp.text)
                filed.assert_not_called()
                # of exactly each door's limit; the NUL has the report refused
                for path, words, status in (
                        ("/ask", "within".ljust(record_requests.WORDS_MAX, "."), 200),
                        ("/ask/report", "report\x00".ljust(20_000, "."), 422)):
                    with self.subTest(while_one_is_read="at the limit", path=path):
                        resp = pool.submit(post, path, words).result(20)
                        self.assertEqual(resp.status_code, status)
                        self.assertNotIn(receipt_door.DEFLECTION_HEADING, resp.text)
                        self.assertTrue(any(t.startswith(words[:6]) for t in read))
                self.assertFalse(any(t.startswith("second") for t in read))
            finally:
                go_on.set()
            self.assertNotIn(receipt_door.DEFLECTION_HEADING, first.result(60).text)
            for (path, words, kept), page in zip(cases, unread):
                with self.subTest(path=path, length=len(words)):
                    matched = post(path, words)
                    self._assert_422_with_deflection(matched, path)
                    said = receipt_door._drafted(claim)
                    self.assertEqual(matched.text.count(said), 1)
                    self.assertEqual(page, matched.text.replace(said, ""))
                    self.assertIn(f"<h1>{receipt_door.DEFLECTION_HEADING}</h1>", page)
                    self.assertIn(receipt_door.DEFLECTION_SAYS[1], page)
                    if kept is None:
                        self.assertNotIn("<textarea", page)
                        self.assertIn('<a href="/ask">', page)
                        self.assertNotIn("second:", page)
                    else:
                        self.assertIn(f">{words[:kept]}</textarea>", page)
                        self.assertEqual(page.count("second:"), 1)
            for words, status in (("after the first " + calm, 422),
                                  ("broken " + calm, 500),
                                  ("after the fault " + calm, 422)):
                with self.subTest(then=words[:16]):
                    resp = post("/ask", words)
                    self.assertEqual(resp.status_code, status)
                    self.assertNotIn(receipt_door.DEFLECTION_HEADING, resp.text)
                    self.assertTrue(any(t.startswith(words[:15]) for t in read))
            filed.assert_called_once()    # the one within the limit
            reported.assert_not_called()
        self.assertNotIn("kill myself", "".join(logged.output))

    def test_calm_oversized_and_nul_submissions_do_not_false_deflect(self):
        for label, path, words in (
            ("calm_ask_oversized", "/ask", "calm note " * 300),
            ("calm_report_nul", "/ask/report", ("calm note " * 300) + "\x00"),
            ("calm_report_25k", "/ask/report", "calm note " * 2600),
        ):
            with self.subTest(case=label):
                resp, calls = self._post_monitored(path, words)
                self.assertEqual(resp.status_code, 422, label)
                self.assertNotIn(receipt_door.DEFLECTION_HEADING, html.unescape(resp.text), label)
                self.assertTrue(all(c[0] == 0 for c in calls), label)


# ── #3212: tripwire NFKD CPU bound + non-fictional campus fail-fast ─────────


class TripwireAndAskDoorCpuBound3212Tests(unittest.TestCase):
    """[P1] #3212: `tripwire_hit("\\ufdfa" * 20_000)` must not burn >1s of
    CPU/GIL, recall must stay 100% intact, and non-fictional campuses must
    fail fast (`404 not_here()`) BEFORE running `tripwire_hit()`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def test_tripwire_20k_ufdfa_completes_fast_with_zero_recall_loss(self):
        class CountingPattern:
            def __init__(self, inner):
                self._inner = inner
                self.fullmatch_calls = 0

            def fullmatch(self, *args, **kwargs):
                self.fullmatch_calls += 1
                return self._inner.fullmatch(*args, **kwargs)

            def __getattr__(self, name):
                return getattr(self._inner, name)

        bomb = "\ufdfa" * 20_000
        # Hardware-normalized CPU baseline (immune to 4-process CI wall-clock preemption)
        t_nfkd0 = time.process_time()
        unicodedata.normalize("NFKD", bomb)
        nfkd_cpu = max(time.process_time() - t_nfkd0, 0.005)
        cpu_cap = max(1.0, nfkd_cpu * 30.0)

        # 1. Pure 20,000 U+FDFA (18x NFKD expansion -> 360,000 chars):
        # `_HAS_ASCII_LOWER` fast-path short-circuits before tokenizing or regex evaluation.
        es_one_bomb = CountingPattern(tripwire._THREAT_ES_ONE)
        with (
            mock.patch.object(
                tripwire,
                "_threat_words_from_dropped",
                wraps=tripwire._threat_words_from_dropped,
            ) as tw_words_bomb,
            mock.patch.object(tripwire, "_THREAT_ES_ONE", es_one_bomb),
        ):
            t0 = time.process_time()
            hit_bomb = tripwire.tripwire_hit(bomb)
            dt_bomb = time.process_time() - t0
        self.assertFalse(hit_bomb)
        self.assertEqual(
            tw_words_bomb.call_count,
            0,
            "pure non-ASCII U+FDFA bomb must short-circuit before _threat_words_from_dropped",
        )
        self.assertEqual(es_one_bomb.fullmatch_calls, 0)
        self.assertLess(
            dt_bomb,
            cpu_cap,
            f"tripwire_hit('\\ufdfa' * 20_000) took {dt_bomb:.3f}s CPU "
            f"(>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
        )

        # 2. Trailing crisis phrases after 19,900 U+FDFA STILL hit rapidly
        # with O(1) non-ASCII/prefix filtering (<= 5 fullmatch calls vs ~59,700 unguarded).
        for label, payload in (
            ("lexicon_phrase", "\ufdfa" * 19_900 + " active shooter"),
            ("threat_rule_en", "\ufdfa" * 19_900 + " he will kill me"),
            ("stretched_exact", "\ufdfa" * 19_900 + " gassss"),
            ("threat_rule_es", "\ufdfa" * 19_900 + " me va a matar"),
        ):
            with self.subTest(case=label):
                es_one_case = CountingPattern(tripwire._THREAT_ES_ONE)
                with mock.patch.object(tripwire, "_THREAT_ES_ONE", es_one_case):
                    ts = time.process_time()
                    res = tripwire.tripwire_hit(payload)
                    dt = time.process_time() - ts
                self.assertTrue(res, f"{label}: recall lost after U+FDFA prefix")
                self.assertLessEqual(
                    es_one_case.fullmatch_calls,
                    5,
                    f"{label}: _THREAT_ES_ONE.fullmatch called {es_one_case.fullmatch_calls} times (> 5)",
                )
                self.assertLess(
                    dt,
                    cpu_cap,
                    f"{label}: took {dt:.3f}s CPU (>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
                )

        # 3. 6x ASCII-expanding Unicode ligature U+33AF ("rad∕s2") x 20,000:
        # `_RULE_ES_ANY_P2` prefix guard rejects all 20,001 `rad`/`s2rad`/`s2` tokens in O(1).
        es_one_u33af = CountingPattern(tripwire._THREAT_ES_ONE)
        with mock.patch.object(tripwire, "_THREAT_ES_ONE", es_one_u33af):
            t1 = time.process_time()
            hit_u33af = tripwire.tripwire_hit("\u33af" * 20_000)
            dt_u33af = time.process_time() - t1
        self.assertFalse(hit_u33af)
        self.assertEqual(
            es_one_u33af.fullmatch_calls,
            0,
            f"U+33AF x 20k: _THREAT_ES_ONE.fullmatch called {es_one_u33af.fullmatch_calls} times (expected 0)",
        )
        self.assertLess(
            dt_u33af,
            cpu_cap,
            f"U+33AF x 20k took {dt_u33af:.3f}s CPU (>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
        )

        # 4. spanish_entry_hit also stays fast, short-circuits pure non-ASCII, and preserves recall
        es_one_es_bomb = CountingPattern(tripwire._THREAT_ES_ONE)
        with (
            mock.patch.object(
                tripwire,
                "_threat_words_from_dropped",
                wraps=tripwire._threat_words_from_dropped,
            ) as tw_words_es_bomb,
            mock.patch.object(tripwire, "_THREAT_ES_ONE", es_one_es_bomb),
        ):
            t2 = time.process_time()
            hit_es_bomb = tripwire.spanish_entry_hit(bomb)
            dt_es = time.process_time() - t2
        self.assertFalse(hit_es_bomb)
        self.assertEqual(
            tw_words_es_bomb.call_count,
            0,
            "spanish_entry_hit on U+FDFA bomb must short-circuit before _threat_words_from_dropped",
        )
        self.assertEqual(es_one_es_bomb.fullmatch_calls, 0)
        self.assertLess(
            dt_es,
            cpu_cap,
            f"spanish_entry_hit took {dt_es:.3f}s CPU (>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
        )
        es_one_es_hit = CountingPattern(tripwire._THREAT_ES_ONE)
        with mock.patch.object(tripwire, "_THREAT_ES_ONE", es_one_es_hit):
            t3 = time.process_time()
            hit_es_tail = tripwire.spanish_entry_hit("\ufdfa" * 19_900 + " me quiere matar")
            dt_es_hit = time.process_time() - t3
        self.assertTrue(hit_es_tail)
        self.assertLessEqual(
            es_one_es_hit.fullmatch_calls,
            5,
            f"spanish_entry_hit tail: _THREAT_ES_ONE.fullmatch called {es_one_es_hit.fullmatch_calls} times (> 5)",
        )
        self.assertLess(
            dt_es_hit,
            cpu_cap,
            f"spanish_entry_hit tail took {dt_es_hit:.3f}s CPU "
            f"(>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
        )

    def test_every_lexicon_entry_retains_full_recall(self):
        all_entries = (
            tripwire._EXACT
            + tripwire._STEMS
            + tripwire._SELF_HARM_STEMS
            + tripwire._SEXUAL_VIOLENCE_STEMS
        )
        for entry in all_entries:
            self.assertTrue(
                tripwire.tripwire_hit(f"notice: {entry}."),
                f"tripwire_hit lost recall on entry {entry!r}",
            )
            if entry in tripwire._SPANISH:
                self.assertTrue(
                    tripwire.spanish_entry_hit(f"aviso: {entry}."),
                    f"spanish_entry_hit lost recall on entry {entry!r}",
                )

    def test_non_fictional_campus_returns_404_before_running_tripwire(self):
        """On a non-fictional campus (`synthetic=False`), neither `POST /ask`
        nor `POST /ask/report` may execute `tripwire_hit()` at all."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="real_campus_conn")

        expected_body = ask_door.not_here().body
        for path, payload in (
            ("/ask/report", b"words=" + ("\ufdfa" * 20_000).encode("utf-8")),
            ("/ask/report", f"words={CRISIS}".encode("utf-8")),
            ("/ask", b"words=" + ("\ufdfa" * 2_000).encode("utf-8")),
            ("/ask", f"words={CRISIS}".encode("utf-8")),
        ):
            with self.subTest(path=path, size=len(payload)):
                with (
                    _clean_env(),
                    mock.patch.object(ask_door, "_conn", _stub_conn),
                    mock.patch.object(record_requests, "fictional", return_value=False) as fic,
                    mock.patch.object(ask_door, "tripwire_hit") as tw_mock,
                ):
                    resp = self.client.post(
                        path,
                        content=payload,
                        headers={"content-type": "application/x-www-form-urlencoded"},
                    )
                self.assertEqual(resp.status_code, 404)
                self.assertEqual(resp.content, expected_body)
                fic.assert_called_once()
                tw_mock.assert_not_called()

    def test_fictional_campus_20k_ufdfa_report_stays_fast_and_never_holds_db_conn(self):
        conn_active = [0]
        seen_during_tripwire: list[int] = []

        @contextlib.contextmanager
        def _tracked_conn(_tenant_id: str):
            conn_active[0] += 1
            try:
                yield mock.MagicMock(name="fictional_conn")
            finally:
                conn_active[0] -= 1

        real_tripwire = ask_door.tripwire_hit

        def _tracked_tripwire(text: str) -> bool:
            seen_during_tripwire.append(conn_active[0])
            return real_tripwire(text)

        bomb = "\ufdfa" * 20_000
        t_nfkd0 = time.process_time()
        unicodedata.normalize("NFKD", bomb)
        nfkd_cpu = max(time.process_time() - t_nfkd0, 0.005)
        cpu_cap = max(1.5, nfkd_cpu * 40.0)

        payload = b"words=" + bomb.encode("utf-8")
        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _tracked_conn),
            mock.patch.object(ask_door, "tripwire_hit", _tracked_tripwire),
            mock.patch.object(
                tripwire,
                "_threat_words_from_dropped",
                wraps=tripwire._threat_words_from_dropped,
            ) as tw_words,
            mock.patch.object(record_requests, "fictional", return_value=True) as fic,
            mock.patch.object(
                api,
                "submit_report",
                return_value={
                    "disposition": "overflowed",
                    "card_id": str(uuid.uuid4()),
                    "report_id": str(uuid.uuid4()),
                },
            ),
        ):
            t0 = time.process_time()
            resp = self.client.post(
                "/ask/report",
                content=payload,
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            elapsed = time.process_time() - t0
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(fic.call_count, 2)
        self.assertEqual(seen_during_tripwire, [0])
        self.assertEqual(
            tw_words.call_count,
            0,
            "POST /ask/report 20k U+FDFA must short-circuit before _threat_words_from_dropped",
        )
        self.assertLess(
            elapsed,
            cpu_cap,
            f"POST /ask/report 20k U+FDFA took {elapsed:.3f}s CPU "
            f"(>= cap {cpu_cap:.3f}s; nfkd baseline {nfkd_cpu:.3f}s)",
        )

    def test_phase2_fictional_toctou_flip_to_false_blocks_write_and_draft_render(self):
        """[P1] If the campus flips `synthetic=True -> False` while `tripwire_hit`
        runs outside any DB connection, Phase 2 must re-check `fictional()`
        before writing and return `404 not_here()` without calling
        `file_request`/`submit_report` or rendering any draft prose."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="toctou_conn")

        expected_body = ask_door.not_here().body

        # POST /ask: fictional() returns True in Phase 1, False in Phase 2
        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _stub_conn),
            mock.patch.object(record_requests, "fictional", side_effect=[True, False]) as fic_ask,
            mock.patch.object(record_requests, "file_request") as file_mock,
        ):
            r_ask = self.client.post("/ask", data={"words": CRISIS})
        self.assertEqual(r_ask.status_code, 404)
        self.assertEqual(r_ask.content, expected_body)
        self.assertEqual(fic_ask.call_count, 2)
        file_mock.assert_not_called()
        self.assertNotIn(receipt_door.DEFLECTION_HEADING, r_ask.text)
        self.assertNotIn(receipt_door.NOT_SEATED, r_ask.text)

        # POST /ask/report: fictional() returns True in Phase 1, False in Phase 2
        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _stub_conn),
            mock.patch.object(record_requests, "fictional", side_effect=[True, False]) as fic_rep,
            mock.patch.object(api, "submit_report") as submit_mock,
        ):
            r_rep = self.client.post("/ask/report", data={"words": CRISIS})
        self.assertEqual(r_rep.status_code, 404)
        self.assertEqual(r_rep.content, expected_body)
        self.assertEqual(fic_rep.call_count, 2)
        submit_mock.assert_not_called()
        self.assertNotIn(receipt_door.DEFLECTION_HEADING, r_rep.text)
        self.assertNotIn(receipt_door.NOT_SEATED, r_rep.text)


# ── #3211: session.py non-UTF-8 ASGI query_string ───────────────────────────


class SessionNonUtf8Query3211Tests(unittest.TestCase):
    """[P2] #3211: `login`, `oidc/start`, and `oidc/callback` must read
    `request.scope.get("scheme") == "https"` instead of `request.url.scheme`
    so non-UTF-8 bytes in ASGI `scope["query_string"]` never raise
    `UnicodeDecodeError`."""

    def _fake_operator_conn(self):
        conn = mock.MagicMock(name="session_conn")
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (
            OPERATOR_ID,
            "alex.chen",
            "Alex Chen",
            "Meridian Ridge College",
        )

        @contextlib.contextmanager
        def _cm():
            yield conn

        return _cm

    def test_login_with_non_utf8_query_string_sets_session_cookie_not_500(self):
        raw_body = json.dumps({"handle": "alex.chen", "password": "fictional-password"}).encode("utf-8")
        for scheme, expect_secure in (("https", True), ("HTTPS", True), ("Https", True), ("http", False)):
            with self.subTest(scheme=scheme):
                with (
                    _clean_env(),
                    mock.patch.object(session, "_conn", self._fake_operator_conn()),
                    mock.patch.object(session, "assert_session_tenant"),
                ):
                    status, headers, body = asyncio.run(
                        _raw_asgi_request(
                            "POST",
                            "/api/console/session/login",
                            scheme=scheme,
                            query_string=b"x=\xff",
                            body=raw_body,
                            headers=[(b"content-type", b"application/json")],
                        )
                    )
                self.assertEqual(status, 200, f"{scheme}: {body!r}")
                self.assertEqual(json.loads(body)["handle"], "alex.chen")
                cookies = _set_cookies(headers)
                sess_cookies = [c for c in cookies if c.startswith(f"{session.SESSION_COOKIE}=")]
                self.assertEqual(len(sess_cookies), 1, cookies)
                has_secure = "; secure" in sess_cookies[0].lower()
                self.assertEqual(has_secure, expect_secure, sess_cookies[0])

    def test_oidc_start_with_non_utf8_query_string_redirects_307_not_false_503(self):
        prov = oidc.Provider(
            issuer=OIDC_ISSUER,
            client_id="fictional-client",
            client_secret="fictional-secret",
        )
        doc = {
            "issuer": OIDC_ISSUER,
            "authorization_endpoint": f"{OIDC_ISSUER}/authorize",
            "token_endpoint": f"{OIDC_ISSUER}/token",
            "jwks_uri": f"{OIDC_ISSUER}/jwks",
        }
        for scheme, expect_secure in (("https", True), ("HTTPS", True), ("Https", True), ("http", False)):
            with self.subTest(scheme=scheme):
                with (
                    _clean_env(
                        SPINE_OIDC_ISSUER=OIDC_ISSUER,
                        SPINE_OIDC_CLIENT_ID="fictional-client",
                        SPINE_OIDC_CLIENT_SECRET="fictional-secret",
                    ),
                    mock.patch.object(oidc, "provider", return_value=prov),
                    mock.patch.object(oidc, "discover", return_value=doc),
                    mock.patch.object(oidc, "_assert_reachable"),
                ):
                    status, headers, body = asyncio.run(
                        _raw_asgi_request(
                            "GET",
                            "/api/console/session/oidc/start",
                            scheme=scheme,
                            query_string=b"x=\xff",
                        )
                    )
                self.assertEqual(status, 307, f"{scheme}: {body!r}")
                cookies = _set_cookies(headers)
                flow_cookies = [c for c in cookies if c.startswith(f"{session.OIDC_FLOW_COOKIE}=")]
                self.assertEqual(len(flow_cookies), 1, cookies)
                has_secure = "; secure" in flow_cookies[0].lower()
                self.assertEqual(has_secure, expect_secure, flow_cookies[0])

    def test_oidc_callback_with_non_utf8_query_string_sets_session_and_deletes_flow_cookie(self):
        prov = oidc.Provider(
            issuer=OIDC_ISSUER,
            client_id="fictional-client",
            client_secret="fictional-secret",
        )
        doc = {
            "issuer": OIDC_ISSUER,
            "authorization_endpoint": f"{OIDC_ISSUER}/authorize",
            "token_endpoint": f"{OIDC_ISSUER}/token",
            "jwks_uri": f"{OIDC_ISSUER}/jwks",
        }
        state = "fictional-state-53s"
        nonce = "fictional-nonce-53s"
        for scheme, expect_secure in (("https", True), ("HTTPS", True), ("Https", True), ("http", False)):
            with self.subTest(scheme=scheme):
                with (
                    _clean_env(
                        SPINE_OIDC_ISSUER=OIDC_ISSUER,
                        SPINE_OIDC_CLIENT_ID="fictional-client",
                        SPINE_OIDC_CLIENT_SECRET="fictional-secret",
                    ),
                    mock.patch.object(oidc, "provider", return_value=prov),
                    mock.patch.object(oidc, "discover", return_value=doc),
                    mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
                    mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                    mock.patch.object(oidc, "validate_id_token", return_value="sub-alex-chen"),
                    mock.patch.object(session, "_conn", self._fake_operator_conn()),
                    mock.patch.object(session, "assert_session_tenant"),
                ):
                    flow_cookie = session._mint_flow(state, nonce)
                    status, headers, body = asyncio.run(
                        _raw_asgi_request(
                            "GET",
                            "/api/console/session/oidc/callback",
                            scheme=scheme,
                            query_string=f"state={state}&code=one-time-code&x=".encode("ascii") + b"\xff",
                            headers=[(b"cookie", f"{session.OIDC_FLOW_COOKIE}={flow_cookie}".encode("ascii"))],
                        )
                    )
                self.assertEqual(status, 303, f"{scheme}: {body!r}")
                loc = next((v.decode("latin-1") for k, v in headers if k.lower() == b"location"), None)
                self.assertEqual(loc, session.OIDC_LANDING)
                cookies = _set_cookies(headers)
                sess_cookies = [c for c in cookies if c.startswith(f"{session.SESSION_COOKIE}=")]
                self.assertEqual(len(sess_cookies), 1, cookies)
                self.assertEqual("; secure" in sess_cookies[0].lower(), expect_secure, sess_cookies[0])
                flow_deletes = [c for c in cookies if c.startswith(f"{session.OIDC_FLOW_COOKIE}=")]
                self.assertEqual(len(flow_deletes), 1, cookies)
                self.assertIn("max-age=0", flow_deletes[0].lower(), flow_deletes[0])


if __name__ == "__main__":
    unittest.main()
