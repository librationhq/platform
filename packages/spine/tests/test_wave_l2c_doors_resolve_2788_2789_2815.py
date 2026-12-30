"""Red-first regression witnesses for Wave L-2c (#2788, #2789, #2815).

Zero-DB tests driving real public entry points (`TestClient(app_mod.app)` and
`packages.spine.route.resolve.resolve`) with fictional data only
(`example.edu`, `555-0199`, fictional UUIDs):

  * #2788: `GET /n/{token}` (`notice_page`) and `POST /n/{token}/{word}`
    (`ride_back_answer`) refuse all 5 non-canonical UUID forms (`uppercase`,
    `mixed_case`, `compact_32_hex`, `braced`, `urn_uuid`) and malformed tokens
    before any database touch, never coercing them to HTTP 200 OK, while
    preserving the FLOOR-TEST `GET /n/invalid` -> 422 `"Invalid input."`
    contract (`test_member_words_python.py`).
  * #2789: Post-commit `psycopg.Error` during `conn.close()` across all three
    HTML door write handlers (`POST /ask`, `POST /ask/report`,
    `POST /r/{receipt}`) and post-commit `SELECT overlay` in `POST /ask/report`
    never convert a committed write into HTTP 503, preserving one-time
    `/ask/{token}` & `/r/{receipt}` links and §5.8 deflection screens +
    `_seal_deflection()` calls while keeping pre-commit outages at HTTP 503.
  * #2815: `route/resolve.py::_compute_ack_deadline()` (and `resolve()`) adds
    elapsed time in UTC rather than PEP-495 wall-clock local time, curing
    fall-back `fold=0` (+65m vs +5m), fall-back `fold=1` (-55m past deadline),
    and spring-forward SLA inversion (`deadline(65m) < deadline(30m)`), while
    keeping `datetime.max`/`datetime.min` UTC-convertible clamping intact.
"""
from __future__ import annotations

import asyncio
import contextlib
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import appeal, record_requests, ride_back  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000002788"
RECEIPT_KEY = "fictional-receipt-key-2789"
LIVE_TOKEN = "a1b2c3d4-ab12-4c3d-8e5f-1234567890ab"
DELIVERY_ID = "00000000-0000-4000-8000-000000002701"
CARD_ID = "00000000-0000-4000-8000-000000002702"
REPORT_ID = "00000000-0000-4000-8000-000000002703"
REQUEST_ID = "00000000-0000-4000-8000-000000002704"
ASK_TOKEN = "fictionalAskToken2789OneTimeLink0123456789abc"

CALM_WORDS = "Where can I check what the campus holds about my access request?"
EMERGENCY_WORDS = "There is a gas leak in Meridian Hall right now."


def _non_canonical_uuid_variants(canonical: str) -> list[tuple[str, str]]:
    """All 5 PostgreSQL/Python-accepted non-canonical spellings of `canonical`."""
    assert any("a" <= ch <= "f" for ch in canonical[:8]), canonical
    mixed = canonical[:8].upper() + canonical[8:]
    assert mixed != canonical and mixed != canonical.upper()
    return [
        ("uppercase", canonical.upper()),
        ("mixed_case", mixed),
        ("compact_32_hex", canonical.replace("-", "")),
        ("braced", f"{{{canonical}}}"),
        ("urn_uuid", f"urn:uuid:{canonical}"),
    ]


@contextlib.contextmanager
def _door_env():
    env = {
        "SPINE_TENANT_ID": TENANT_A,
        "SPINE_RECEIPT_KEY": RECEIPT_KEY,
        "SPINE_DATABASE_URL": "postgresql://fictional:5432/libration",
    }
    with mock.patch.dict(os.environ, env, clear=False):
        yield


class _FakeGraphCursor:
    """Minimal in-memory cursor serving `route.resolve.resolve()`."""

    REL = "meridian-ridge-graph/v0-2815"
    ONT = "libration-ontology/v0-2815"
    ASSET = "asset-meridian-2815"
    SEAT = "seat-ops-2815"
    POLICY = "policy-ops-2815"

    def __init__(self, ack_minutes: int, sla_minutes: int) -> None:
        self._ack = ack_minutes
        self._sla = sla_minutes
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=None) -> None:
        q = " ".join(sql.split())
        if "FROM graph.releases" in q:
            self._rows = [(self.REL, self.ONT)]
        elif "FROM graph.edge_expansion" in q:
            self._rows = [
                ("route_to",),
                ("backup_to",),
                ("governed_by",),
                ("scheduled_at",),
            ]
        elif "SELECT count(*) FROM graph.nodes" in q:
            self._rows = [(3,)]
        elif "SELECT node_id FROM graph.nodes" in q:
            self._rows = [(self.ASSET,)]
        elif "FROM graph.edges" in q and "edge_type = 'route_to'" in q:
            self._rows = [(self.SEAT, "access.entrance")]
        elif "FROM graph.edges" in q and (
            "edge_type = 'backup_to'" in q
            or ("edge_type = %s" in q and params and params[2] == "backup_to")
        ):
            self._rows = []
        elif "FROM graph.edges" in q and (
            "edge_type = 'governed_by'" in q
            or ("edge_type = %s" in q and params and params[2] == "governed_by")
        ):
            self._rows = [(self.POLICY,)]
        elif "edge_type = 'scheduled_at'" in q:
            self._rows = []
        elif "SELECT attrs FROM graph.nodes" in q:
            self._rows = [(
                {
                    "ack_minutes": {"urgent": self._ack},
                    "sla_minutes": {"urgent": self._sla},
                },
            )]
        else:
            raise AssertionError(f"unexpected SQL: {q} ({params!r})")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class Issue2788CanonicalNoticeAndRideBackTokenTests(unittest.TestCase):
    """#2788: `GET /n/{token}` and `POST /n/{token}/{word}` reject all 5
    non-canonical UUID forms + malformed tokens before touching the DB."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app_mod.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def _make_notice_conn(self):
        now = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
        expiry = now + timedelta(days=2)
        conn = mock.MagicMock(name="notice_conn")
        cur = conn.cursor.return_value.__enter__.return_value
        last_sql = [""]

        def _exec(query, params=None):
            last_sql[0] = " ".join(str(query).split())

        def _fetchone():
            if "FROM spine.delivery_projections" in last_sql[0]:
                return (
                    DELIVERY_ID,
                    "Campus Ops",
                    expiry,
                    "notice_active",
                    "Dean Rivera",
                    now,
                    CARD_ID,
                )
            return None

        cur.execute.side_effect = _exec
        cur.fetchone.side_effect = _fetchone
        return conn

    def test_non_canonical_and_malformed_tokens_refused_before_db_on_get_and_post(self):
        variants = _non_canonical_uuid_variants(LIVE_TOKEN) + [
            ("invalid", "invalid"),
            ("not_a_uuid", "not-a-uuid"),
            ("trailing_newline", f"{LIVE_TOKEN}%0A"),
            ("trailing_space", f"{LIVE_TOKEN}%20"),
        ]
        with _door_env():
            with (
                mock.patch.object(app_mod, "_conn") as conn_mock,
                mock.patch.object(ride_back, "page", return_value="<html>ask</html>") as page_mock,
                mock.patch.object(ride_back, "answer", return_value=True) as answer_mock,
            ):
                for label, bad in variants:
                    with self.subTest(method="GET", case=label):
                        resp = self.client.get(f"/n/{bad}")
                        self.assertEqual(resp.status_code, 422, f"{label}: {resp.text}")
                        self.assertEqual(resp.json()["detail"][0]["msg"], "Invalid input.")
                        self.assertNotIn(LIVE_TOKEN, resp.text)
                        self.assertNotIn(LIVE_TOKEN.upper(), resp.text)

                    for word in ("yes", "no", "unsure"):
                        with self.subTest(method="POST", word=word, case=label):
                            resp = self.client.post(f"/n/{bad}/{word}")
                            self.assertEqual(resp.status_code, 422, f"{label}/{word}: {resp.text}")
                            self.assertEqual(resp.json()["detail"][0]["msg"], "Invalid input.")
                            self.assertNotIn(LIVE_TOKEN, resp.text)
                            self.assertNotIn(LIVE_TOKEN.upper(), resp.text)

                conn_mock.assert_not_called()
                page_mock.assert_not_called()
                answer_mock.assert_not_called()

    def test_canonical_lowercase_token_succeeds_and_bad_word_stays_404(self):
        notice_conn = self._make_notice_conn()

        @contextlib.contextmanager
        def _fake_conn():
            yield notice_conn

        with _door_env():
            with (
                mock.patch.object(app_mod, "_conn", _fake_conn),
                mock.patch.object(
                    app_mod,
                    "_notice_words",
                    return_value=app_mod._Said(words="North exit clear.", fictional=True),
                ),
                mock.patch.object(app_mod, "_record_fetch", return_value=True),
            ):
                resp_get = self.client.get(f"/n/{LIVE_TOKEN}")
            self.assertEqual(resp_get.status_code, 200, resp_get.text)
            self.assertIn("North exit clear.", resp_get.text)

            with (
                mock.patch.object(app_mod, "_conn", _fake_conn),
                mock.patch.object(ride_back, "answer", return_value=True) as ans_mock,
            ):
                resp_post = self.client.post(f"/n/{LIVE_TOKEN}/yes")
            self.assertEqual(resp_post.status_code, 200, resp_post.text)
            self.assertIn(ride_back.THANKS, resp_post.text)
            ans_mock.assert_called_once_with(
                notice_conn, tenant_id=TENANT_A, token=LIVE_TOKEN, word="yes",
            )

            with mock.patch.object(app_mod, "_conn") as bad_word_conn:
                resp_bad_word = self.client.post(f"/n/{LIVE_TOKEN}/later")
            self.assertEqual(resp_bad_word.status_code, 404, resp_bad_word.text)
            self.assertEqual(resp_bad_word.json(), {"detail": "no such notice page"})
            bad_word_conn.assert_not_called()

    def test_direct_python_calls_also_refuse_non_canonical_tokens_before_db(self):
        with _door_env():
            with mock.patch.object(app_mod, "_conn") as conn_mock:
                for label, bad in _non_canonical_uuid_variants(LIVE_TOKEN) + [
                    ("malformed", "not-a-uuid"),
                    ("trailing_newline", f"{LIVE_TOKEN}\n"),
                ]:
                    with self.subTest(handler="notice_page", case=label):
                        with self.assertRaises(HTTPException) as ctx:
                            app_mod.notice_page(bad)
                        self.assertEqual(ctx.exception.status_code, 404)
                    with self.subTest(handler="ride_back_answer", case=label):
                        with self.assertRaises(HTTPException) as ctx:
                            asyncio.run(app_mod.ride_back_answer(bad, "yes"))
                        self.assertEqual(ctx.exception.status_code, 404)
                conn_mock.assert_not_called()


class Issue2789PostCommitDoorErrorTests(unittest.TestCase):
    """#2789: Post-commit `conn.close()` / `SELECT overlay` `psycopg.Error`
    never turns committed HTML door writes into HTTP 503."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(
            app_mod.app,
            base_url="http://example.edu",
            raise_server_exceptions=False,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def _conn_that_fails_on_close(self, *, overlay: str | None = "engaged"):
        """Mock `psycopg.Connection` whose `close()` raises `OperationalError`."""
        conn = mock.MagicMock(name="real_conn_close_fails")
        cur = conn.cursor.return_value.__enter__.return_value
        last_sql = [""]

        def _exec(query, params=None):
            last_sql[0] = " ".join(str(query).split())

        def _fetchone():
            if last_sql[0] == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "FROM spine.cards" in last_sql[0]:
                return None if overlay is None else (overlay,)
            return None

        cur.execute.side_effect = _exec
        cur.fetchone.side_effect = _fetchone
        conn.close.side_effect = psycopg.OperationalError("fictional post-commit close drop")
        return conn

    def test_post_ask_post_commit_close_error_preserves_one_time_link_and_deflection(self):
        for label, words, expect_hit in (
            ("calm", CALM_WORDS, False),
            ("emergency", EMERGENCY_WORDS, True),
        ):
            # 1) Patched `_conn` whose `__exit__` raises OperationalError (K3 pattern).
            @contextlib.contextmanager
            def _exit_fail_conn(_tid: str):
                try:
                    yield mock.MagicMock(name="conn")
                finally:
                    raise psycopg.OperationalError("fictional __exit__ close drop")

            with self.subTest(mode="patched_conn_exit", case=label), _door_env():
                with (
                    mock.patch.object(ask_door, "_conn", _exit_fail_conn),
                    mock.patch.object(record_requests, "fictional", return_value=True),
                    mock.patch.object(
                        record_requests,
                        "file_request",
                        return_value=(ASK_TOKEN, REQUEST_ID),
                    ),
                ):
                    resp = self.client.post("/ask", data={"words": words})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIn(f"/ask/{ASK_TOKEN}", resp.text)
                self.assertIn(record_requests.ref(REQUEST_ID), resp.text)
                self.assertIn(ask_door.ASK_DRAFTS["N-9"], resp.text)
                if expect_hit:
                    self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                    self.assertIn(ask_door.CONTROL, resp.text)

            # 2) Real `ask_door._conn` with `psycopg.connect` returning a conn whose `close()` fails.
            with self.subTest(mode="real_conn_close", case=label), _door_env():
                fake_conn = self._conn_that_fails_on_close()
                with (
                    mock.patch.object(psycopg, "connect", return_value=fake_conn),
                    mock.patch.object(record_requests, "fictional", return_value=True),
                    mock.patch.object(
                        record_requests,
                        "file_request",
                        return_value=(ASK_TOKEN, REQUEST_ID),
                    ),
                ):
                    resp = self.client.post("/ask", data={"words": words})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIn(f"/ask/{ASK_TOKEN}", resp.text)
                # Phase 1 short-lived `fictional()` pre-check closes before
                # `tripwire_hit` (#3212, #3129), and Phase 2 write connection
                # closes after commit (#2789).
                self.assertEqual(fake_conn.close.call_count, 2)

    def test_post_ask_report_post_commit_close_error_preserves_receipt_and_seals(self):
        admitted = {
            "disposition": "admitted",
            "card_id": CARD_ID,
            "report_id": REPORT_ID,
        }
        overflowed = {"disposition": "overflowed"}

        # 1) Admitted emergency + patched `_conn.__exit__` OperationalError -> 200 + receipt + seal!
        with self.subTest(mode="patched_conn_exit_admitted"), _door_env():
            expected_receipt = receipt_door.token(TENANT_A, REPORT_ID)
            fake_conn = self._conn_that_fails_on_close(overlay="engaged")

            @contextlib.contextmanager
            def _exit_fail_conn(_tid: str):
                try:
                    yield fake_conn
                finally:
                    raise psycopg.OperationalError("fictional __exit__ close drop")

            with (
                mock.patch.object(ask_door, "_conn", _exit_fail_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(app_mod, "submit_report", return_value=admitted),
                mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
            ):
                resp = self.client.post("/ask/report", data={"words": EMERGENCY_WORDS})
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertIn(f"/r/{expected_receipt}", resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            self.assertIn(ask_door.REPORT_SENT, resp.text)
            seal_mock.assert_called_once_with(TENANT_A, REPORT_ID)

        # 2) Admitted emergency + real `ask_door._conn` `conn.close()` OperationalError -> 200 + receipt + seal!
        with self.subTest(mode="real_conn_close_admitted"), _door_env():
            expected_receipt = receipt_door.token(TENANT_A, REPORT_ID)
            fake_conn = self._conn_that_fails_on_close(overlay="engaged")
            with (
                mock.patch.object(psycopg, "connect", return_value=fake_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(app_mod, "submit_report", return_value=admitted),
                mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
            ):
                resp = self.client.post("/ask/report", data={"words": EMERGENCY_WORDS})
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertIn(f"/r/{expected_receipt}", resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            seal_mock.assert_called_once_with(TENANT_A, REPORT_ID)
            # Phase 1 `fictional()` pre-check + Phase 2 report write (#3212, #3129).
            self.assertEqual(fake_conn.close.call_count, 2)

        # 3) Overflowed emergency + post-commit close error -> 200 + REPORT_QUEUED, no seal!
        with self.subTest(mode="patched_conn_exit_overflowed"), _door_env():
            @contextlib.contextmanager
            def _exit_fail_conn(_tid: str):
                try:
                    yield mock.MagicMock(name="conn")
                finally:
                    raise psycopg.OperationalError("fictional __exit__ close drop")

            with (
                mock.patch.object(ask_door, "_conn", _exit_fail_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(app_mod, "submit_report", return_value=overflowed),
                mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
            ):
                resp = self.client.post("/ask/report", data={"words": EMERGENCY_WORDS})
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            self.assertIn(ask_door.REPORT_QUEUED, resp.text)
            seal_mock.assert_not_called()

    def test_post_ask_report_post_commit_select_overlay_error_preserves_receipt_and_seals(self):
        admitted = {
            "disposition": "admitted",
            "card_id": CARD_ID,
            "report_id": REPORT_ID,
        }

        def _overlay_fail_conn():
            conn = mock.MagicMock(name="overlay_fail_conn")
            cur = conn.cursor.return_value.__enter__.return_value
            last_sql = [""]

            def _exec(query, params=None):
                q = " ".join(str(query).split())
                last_sql[0] = q
                if "FROM spine.cards" in q:
                    raise psycopg.OperationalError("fictional overlay read drop")

            def _fetchone():
                if last_sql[0] == "SELECT spine.current_tenant()":
                    return (TENANT_A,)
                return None

            cur.execute.side_effect = _exec
            cur.fetchone.side_effect = _fetchone
            return conn

        # Emergency report: SELECT overlay fails -> STILL HTTP 200, /r/{receipt} kept,
        # DEFLECTION_HEADING kept, AND _seal_deflection invoked!
        with self.subTest(case="emergency_overlay_select_error"), _door_env():
            expected_receipt = receipt_door.token(TENANT_A, REPORT_ID)
            fake_conn = _overlay_fail_conn()

            @contextlib.contextmanager
            def _stub_conn(_tid: str):
                yield fake_conn

            with (
                mock.patch.object(ask_door, "_conn", _stub_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(app_mod, "submit_report", return_value=admitted),
                mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
            ):
                resp = self.client.post("/ask/report", data={"words": EMERGENCY_WORDS})
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertIn(f"/r/{expected_receipt}", resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            self.assertIn(ask_door.REPORT_SENT, resp.text)
            seal_mock.assert_called_once_with(TENANT_A, REPORT_ID)

        # Calm report: SELECT overlay fails -> STILL HTTP 200, /r/{receipt} kept,
        # NO false _seal_deflection call!
        with self.subTest(case="calm_overlay_select_error"), _door_env():
            expected_receipt = receipt_door.token(TENANT_A, REPORT_ID)
            fake_conn = _overlay_fail_conn()

            @contextlib.contextmanager
            def _stub_conn(_tid: str):
                yield fake_conn

            with (
                mock.patch.object(ask_door, "_conn", _stub_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(app_mod, "submit_report", return_value=admitted),
                mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
            ):
                resp = self.client.post("/ask/report", data={"words": CALM_WORDS})
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertIn(f"/r/{expected_receipt}", resp.text)
            self.assertNotIn(receipt_door.DEFLECTION_HEADING, resp.text)
            seal_mock.assert_not_called()

        # Emergency report + SELECT overlay fails + _seal_deflection refuses with 409 or OperationalError
        # -> STILL HTTP 200 with committed /r/{receipt} + DEFLECTION_HEADING!
        for seal_label, seal_err in (
            ("seal_409", HTTPException(409, "no live deflection")),
            ("seal_db_error", psycopg.OperationalError("fictional seal outage")),
        ):
            with self.subTest(case=seal_label), _door_env():
                expected_receipt = receipt_door.token(TENANT_A, REPORT_ID)
                fake_conn = _overlay_fail_conn()

                @contextlib.contextmanager
                def _stub_conn(_tid: str):
                    yield fake_conn

                with (
                    mock.patch.object(ask_door, "_conn", _stub_conn),
                    mock.patch.object(record_requests, "fictional", return_value=True),
                    mock.patch.object(app_mod, "submit_report", return_value=admitted),
                    mock.patch.object(app_mod, "_seal_deflection", side_effect=seal_err) as seal_mock,
                ):
                    resp = self.client.post("/ask/report", data={"words": EMERGENCY_WORDS})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIn(f"/r/{expected_receipt}", resp.text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                seal_mock.assert_called_once_with(TENANT_A, REPORT_ID)

    def test_post_receipt_contest_post_commit_close_error_preserves_deflection_and_seal(self):
        fake_status = mock.MagicMock(name="receipt_status")
        fake_status.card_id = CARD_ID
        admitted_appeal = {"disposition": "appealed", "card_id": CARD_ID}
        queued_appeal = {"disposition": "queued", "card_id": CARD_ID}

        with _door_env():
            receipt = receipt_door.token(TENANT_A, REPORT_ID)

            # 1) Emergency contest (admitted) + patched `_conn.__exit__` OperationalError
            #    -> HTTP 200 deflection_page (DEFLECTION_HEADING) + `_seal_deflection` invoked!
            with self.subTest(mode="patched_conn_exit_emergency_admitted"):
                @contextlib.contextmanager
                def _exit_fail_conn():
                    try:
                        yield mock.MagicMock(name="conn")
                    finally:
                        raise psycopg.OperationalError("fictional __exit__ close drop")

                with (
                    mock.patch.object(app_mod, "_conn", _exit_fail_conn),
                    mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                    mock.patch.object(receipt_door, "status", return_value=fake_status),
                    mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": EMERGENCY_WORDS})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                self.assertEqual(resp.text, receipt_door.deflection_page(queued=False))
                seal_mock.assert_called_once_with(TENANT_A, uuid.UUID(REPORT_ID))

            # 2) Emergency contest (admitted) + real `app._conn` `conn.close()` OperationalError
            with self.subTest(mode="real_conn_close_emergency_admitted"):
                fake_conn = self._conn_that_fails_on_close()
                with (
                    mock.patch.object(psycopg, "connect", return_value=fake_conn),
                    mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                    mock.patch.object(receipt_door, "status", return_value=fake_status),
                    mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": EMERGENCY_WORDS})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                seal_mock.assert_called_once_with(TENANT_A, uuid.UUID(REPORT_ID))
                fake_conn.close.assert_called_once()

            # 3) Emergency contest (queued) + close error -> 200 queued deflection, no seal!
            with self.subTest(mode="patched_conn_exit_emergency_queued"):
                @contextlib.contextmanager
                def _exit_fail_conn():
                    try:
                        yield mock.MagicMock(name="conn")
                    finally:
                        raise psycopg.OperationalError("fictional __exit__ close drop")

                with (
                    mock.patch.object(app_mod, "_conn", _exit_fail_conn),
                    mock.patch.object(appeal, "submit_appeal", return_value=queued_appeal),
                    mock.patch.object(receipt_door, "status", return_value=fake_status),
                    mock.patch.object(app_mod, "_seal_deflection") as seal_mock,
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": EMERGENCY_WORDS})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertEqual(resp.text, receipt_door.deflection_page(queued=True))
                seal_mock.assert_not_called()

            # 4) Calm contest + close error -> 200 rendered receipt page (not 503)!
            with self.subTest(mode="patched_conn_exit_calm"):
                @contextlib.contextmanager
                def _exit_fail_conn():
                    try:
                        yield mock.MagicMock(name="conn")
                    finally:
                        raise psycopg.OperationalError("fictional __exit__ close drop")

                with (
                    mock.patch.object(app_mod, "_conn", _exit_fail_conn),
                    mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                    mock.patch.object(receipt_door, "status", return_value=fake_status),
                    mock.patch.object(receipt_door, "render", return_value="<html>contest-ok</html>"),
                    mock.patch.object(app_mod.access, "seal_page"),
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": CALM_WORDS})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertEqual(resp.text, "<html>contest-ok</html>")

            # 5) Pre-commit `submit_appeal` OperationalError returns 503
            #    deflection_unavailable_page() for emergency words (#1712)
            #    and unavailable_page() for calm words.
            with self.subTest(mode="pre_commit_submit_appeal_503"):
                @contextlib.contextmanager
                def _ok_conn():
                    yield mock.MagicMock(name="conn")

                with (
                    mock.patch.object(app_mod, "_conn", _ok_conn),
                    mock.patch.object(
                        appeal,
                        "submit_appeal",
                        side_effect=psycopg.OperationalError("fictional outage"),
                    ),
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": EMERGENCY_WORDS})
                    calm = self.client.post(f"/r/{receipt}", data={"why": CALM_WORDS})
                self.assertEqual(resp.status_code, 503, resp.text)
                self.assertEqual(resp.text, receipt_door.deflection_unavailable_page())
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                self.assertIn(receipt_door.UNAVAILABLE, resp.text)
                self.assertNotIn(receipt_door.CONTEST_RECEIVED, resp.text)
                self.assertNotIn(receipt_door.CONTEST_QUEUED, resp.text)
                self.assertEqual(calm.status_code, 503, calm.text)
                self.assertEqual(calm.text, receipt_door.unavailable_page())

            # 6) Fault during `receipt_door.status()` returns 503
            #    deflection_unavailable_page() for emergency words (#1712)
            #    and unavailable_page() for calm words.
            with self.subTest(mode="status_read_fault_503"):
                @contextlib.contextmanager
                def _ok_conn():
                    yield mock.MagicMock(name="conn")

                with (
                    mock.patch.object(app_mod, "_conn", _ok_conn),
                    mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                    mock.patch.object(
                        receipt_door,
                        "status",
                        side_effect=psycopg.OperationalError("fictional status drop"),
                    ),
                ):
                    resp = self.client.post(f"/r/{receipt}", data={"why": EMERGENCY_WORDS})
                    calm = self.client.post(f"/r/{receipt}", data={"why": CALM_WORDS})
                self.assertEqual(resp.status_code, 503, resp.text)
                self.assertEqual(resp.text, receipt_door.deflection_unavailable_page())
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                self.assertIn(receipt_door.UNAVAILABLE, resp.text)
                self.assertNotIn(receipt_door.CONTEST_RECEIVED, resp.text)
                self.assertNotIn(receipt_door.CONTEST_QUEUED, resp.text)
                self.assertEqual(calm.status_code, 503, calm.text)
                self.assertEqual(calm.text, receipt_door.unavailable_page())


class Issue2815AckDeadlineDstTests(unittest.TestCase):
    """#2815: `_compute_ack_deadline()` and `resolve()` add elapsed time in UTC
    on tz-aware `now`, eliminating PEP-495 DST wall-clock skew."""

    NY = ZoneInfo("America/New_York")

    def _run_resolve(self, now: datetime, ack_minutes: int, sla_minutes: int = 120) -> Assignment:
        cur = _FakeGraphCursor(ack_minutes=ack_minutes, sla_minutes=sla_minutes)
        got = route_resolve.resolve(
            cur,
            tenant_id=TENANT_A,
            issue_class="access.entrance",
            entities=[_FakeGraphCursor.ASSET],
            urgency="urgent",
            calendar_window="business_hours",
            now=now,
        )
        self.assertIsInstance(got, Assignment)
        return got

    def test_fall_back_fold0_adds_exact_elapsed_minutes_not_65m(self):
        """Witness 1: `2026-11-01 01:56-04:00 (fold=0)` + 5m == `01:01-05:00 (fold=1)` (`06:01Z`)."""
        now = datetime(2026, 11, 1, 1, 56, 0, tzinfo=self.NY, fold=0)
        self.assertEqual(now.utcoffset(), timedelta(hours=-4))
        expected_utc = datetime(2026, 11, 1, 6, 1, 0, tzinfo=timezone.utc)

        direct = route_resolve._compute_ack_deadline(now, timedelta(minutes=5))
        via_resolve = self._run_resolve(now, ack_minutes=5).ack_deadline
        for label, got in (("direct", direct), ("resolve", via_resolve)):
            with self.subTest(via=label):
                self.assertEqual(got.tzinfo, self.NY)
                self.assertEqual(got.fold, 1)
                self.assertEqual(got.utcoffset(), timedelta(hours=-5))
                self.assertEqual(got.astimezone(timezone.utc), expected_utc)
                self.assertEqual(
                    got.astimezone(timezone.utc) - now.astimezone(timezone.utc),
                    timedelta(minutes=5),
                )

    def test_fall_back_fold1_stays_in_future_not_55m_in_past(self):
        """Witness 2: `2026-11-01 01:30-05:00 (fold=1)` + 5m == `01:35-05:00 (fold=1)` (`06:35Z`)."""
        now = datetime(2026, 11, 1, 1, 30, 0, tzinfo=self.NY, fold=1)
        self.assertEqual(now.utcoffset(), timedelta(hours=-5))
        expected_utc = datetime(2026, 11, 1, 6, 35, 0, tzinfo=timezone.utc)

        direct = route_resolve._compute_ack_deadline(now, timedelta(minutes=5))
        via_resolve = self._run_resolve(now, ack_minutes=5).ack_deadline
        for label, got in (("direct", direct), ("resolve", via_resolve)):
            with self.subTest(via=label):
                self.assertEqual(got.tzinfo, self.NY)
                self.assertEqual(got.fold, 1)
                self.assertEqual(got.utcoffset(), timedelta(hours=-5))
                self.assertEqual(got.astimezone(timezone.utc), expected_utc)
                self.assertGreater(got.astimezone(timezone.utc), now.astimezone(timezone.utc))
                self.assertEqual(
                    got.astimezone(timezone.utc) - now.astimezone(timezone.utc),
                    timedelta(minutes=5),
                )

    def test_spring_forward_is_strictly_monotonic_and_exact_elapsed_utc(self):
        """Witness 3: `2026-03-08 01:55-05:00`: ack=30m -> `03:25-04:00` (`07:25Z`),
        ack=65m -> `04:00-04:00` (`08:00Z`), strictly monotonic (`deadline(65m) > deadline(30m)`)."""
        now = datetime(2026, 3, 8, 1, 55, 0, tzinfo=self.NY)
        self.assertEqual(now.utcoffset(), timedelta(hours=-5))

        for label, fn in (
            ("direct", lambda mins: route_resolve._compute_ack_deadline(now, timedelta(minutes=mins))),
            ("resolve", lambda mins: self._run_resolve(now, ack_minutes=mins).ack_deadline),
        ):
            with self.subTest(via=label):
                d30 = fn(30)
                d65 = fn(65)
                self.assertEqual(d30.tzinfo, self.NY)
                self.assertEqual(d65.tzinfo, self.NY)
                self.assertEqual(
                    d30.astimezone(timezone.utc),
                    datetime(2026, 3, 8, 7, 25, 0, tzinfo=timezone.utc),
                )
                self.assertEqual(
                    d65.astimezone(timezone.utc),
                    datetime(2026, 3, 8, 8, 0, 0, tzinfo=timezone.utc),
                )
                self.assertEqual(d30.hour, 3)
                self.assertEqual(d30.minute, 25)
                self.assertEqual(d65.hour, 4)
                self.assertEqual(d65.minute, 0)
                self.assertEqual(
                    d65.astimezone(timezone.utc) - d30.astimezone(timezone.utc),
                    timedelta(minutes=35),
                )

    def test_boundary_datetime_max_and_min_clamping_stays_utc_convertible(self):
        utc_max = datetime.max.replace(tzinfo=timezone.utc)
        utc_min = datetime.min.replace(tzinfo=timezone.utc)

        # Positive offset at year-1 local time whose UTC precedes datetime.min
        pos_tz = timezone(timedelta(hours=5))
        early_pos = datetime(1, 1, 1, 1, 0, 0, tzinfo=pos_tz)
        got_early = route_resolve._compute_ack_deadline(early_pos, timedelta(minutes=15))
        self.assertEqual(got_early.tzinfo, pos_tz)
        self.assertEqual(got_early.astimezone(timezone.utc), utc_min)
        self.assertGreaterEqual(got_early, early_pos)

        # Negative offset at year-9999 local time whose UTC exceeds datetime.max
        neg_tz = timezone(timedelta(hours=-5))
        late_neg = datetime(9999, 12, 31, 23, 58, 0, tzinfo=neg_tz)
        got_late_neg = route_resolve._compute_ack_deadline(late_neg, timedelta(minutes=15))
        self.assertEqual(got_late_neg.tzinfo, neg_tz)
        self.assertEqual(got_late_neg.astimezone(timezone.utc), utc_max)

        # Positive offset near local max whose UTC+delta overflows local datetime.max
        late_pos = datetime(9999, 12, 31, 23, 58, 0, tzinfo=pos_tz)
        got_late_pos = route_resolve._compute_ack_deadline(late_pos, timedelta(minutes=15))
        self.assertEqual(got_late_pos.tzinfo, pos_tz)
        self.assertEqual(got_late_pos, datetime.max.replace(tzinfo=pos_tz))
        self.assertGreaterEqual(got_late_pos, late_pos)
        got_late_pos.astimezone(timezone.utc)

        # Negative offset near datetime.min with negative delta clamps cleanly without OverflowError
        early_neg = datetime(1, 1, 1, 0, 5, 0, tzinfo=neg_tz)
        got_under = route_resolve._compute_ack_deadline(early_neg, timedelta(days=-365))
        self.assertEqual(got_under.tzinfo, neg_tz)
        self.assertEqual(got_under, datetime.min.replace(tzinfo=neg_tz))
        got_under.astimezone(timezone.utc)

        # Naive datetime near datetime.max clamps to naive datetime.max
        naive_late = datetime(9999, 12, 31, 23, 58, 0)
        got_naive = route_resolve._compute_ack_deadline(naive_late, timedelta(minutes=15))
        self.assertIsNone(got_naive.tzinfo)
        self.assertEqual(got_naive, datetime.max)


if __name__ == "__main__":
    unittest.main()
