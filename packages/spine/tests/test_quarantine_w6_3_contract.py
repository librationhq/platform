"""#2108 · W6-3 quarantine existence-scoping and uniform 404 contract (zero-DB).

Drives the public entry points — `GET /api/console/quarantine`,
`POST /api/console/quarantine/{id}/readmit`, `console.quarantine_read.read_quarantine`,
and `intake.damper.readmit_quarantined` — without a database to witness:

  1. `GET /api/console/quarantine` forwards the witnessed operator handle to
     `read_quarantine` for W6-3 `implicated_refs` existence-scoping;
  2. `read_quarantine` refuses a blank/whitespace `operator_ref`, resolves
     canonicalized operator refs (trimmed, lowercased, plus directory UUID),
     honors `app.reader_seat` when `operator_ref` is omitted, and executes an
     explicitly tenant-scoped W6-3 `implicated_refs` exclusion over every
     quarantine-to-card linkage (`card_id`, `report_id`/`queued_report_id`/
     `overflow_id`/`appeal.report_id`, `staging_id`/`quarantine.readmitted`,
     `event_id`/`quarantine.readmitted`, `appeal_id`);
  3. `readmit_quarantined` locks the quarantine row (`FOR UPDATE`) and every
     linked card row (`ORDER BY c.card_id FOR UPDATE OF c`) BEFORE inspecting
     `reconciled_at`, `source`, or payload, and raises the identical
     `LookupError` (HTTP 404 `_FLAT_MISS_QUARANTINE`) when the operator is
     implicated — eliminating every `409` existence oracle (open fold event,
     already-reconciled row, malformed payload, or valid open report);
  4. Non-implicated operators keep exact existing 409 conflict semantics on
     fold-shaped and already-reconciled rows.

Real live-PG18 behavior (including concurrent `FOR UPDATE` implication races
and restricted `spine_app` role execution) is witnessed in
`test_quarantine_w6_3.py`. Fictional data only (`example.edu`).
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timezone
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator, require_operator)
from packages.spine.console import quarantine_read  # noqa: E402
from packages.spine.console.quarantine_read import (  # noqa: E402
    OpenQuarantine, read_quarantine)
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    INTAKE_SOURCE, readmit_quarantined, resolve_operator_refs)

T1 = "00000000-0000-4000-8000-000000000001"
OP_UUID = "00000000-0000-4000-8000-0000000000a1"
OTHER_UUID = "00000000-0000-4000-8000-0000000000a2"
CARD_ID = "00000000-0000-4000-8000-0000000000b1"
FIXED_NOW = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=handle,
        tenant_id=T1,
        campus="meridian",
    )


class _RecordingCursor:
    """Minimal psycopg cursor double that records executed statements and
    serves deterministic rows keyed on query shape."""

    def __init__(self, handler):
        self._handler = handler
        self._rows: list = []
        self.executed: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        self._rows = list(self._handler(sql, params))

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows.clear()
        return out


class _RecordingConn:
    """Minimal autocommit psycopg connection double."""

    def __init__(self, handler, *, autocommit: bool = True):
        self.autocommit = autocommit
        self._handler = handler
        self.executed: list[tuple[str, object]] = []
        self.tx_started = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _RecordingCursor(self._handler)
        cur.executed = self.executed
        return cur

    @contextlib.contextmanager
    def transaction(self):
        self.tx_started += 1
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        else:
            self.tx_committed += 1


class QuarantineW63Contract(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self._orig_overrides = dict(app.dependency_overrides)

    def tearDown(self):
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self._orig_overrides)
        self.client.close()

    def test_console_quarantine_route_passes_witnessed_operator_ref(self):
        """GET /api/console/quarantine must pass the witnessed operator handle
        to read_quarantine so W6-3 existence-scoping binds on the seat."""
        app.dependency_overrides[require_operator] = lambda: _witnessed(
            "dean-rivera", OP_UUID)
        captured: dict = {}

        def fake_read(conn, *, tenant_id, operator_ref=None):
            captured["tenant_id"] = tenant_id
            captured["operator_ref"] = operator_ref
            return OpenQuarantine(quarantined=[])

        @contextlib.contextmanager
        def fake_conn():
            yield object()

        with (mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
              mock.patch.object(console_api, "_conn", fake_conn),
              mock.patch.object(console_api, "read_quarantine", fake_read)):
            r = self.client.get("/api/console/quarantine")

        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(captured.get("tenant_id"), T1)
        self.assertEqual(
            captured.get("operator_ref"), "dean-rivera",
            "GET /api/console/quarantine did not pass operator.handle to "
            "read_quarantine — W6-3 existence-scoping is bypassed")

    def test_read_quarantine_rejects_blank_operator_ref(self):
        """A caller explicitly supplying a blank/whitespace operator_ref must
        be refused rather than silently dropping W6-3 filtering."""
        conn = _RecordingConn(lambda sql, params: [(T1,)])
        for blank in ("", "   ", "\t\n"):
            with self.subTest(blank=blank):
                with self.assertRaises(ValueError):
                    read_quarantine(conn, tenant_id=T1, operator_ref=blank)

    def test_read_quarantine_canonicalizes_seat_and_queries_w6_3_links(self):
        """read_quarantine canonicalizes operator_ref (case + whitespace +
        directory UUID) and executes the W6-3 implicated_refs filter covering
        card_id, report_id/overflow_id/queued_report_id/appeal.report_id,
        staging_id, event_id, and appeal_id."""
        def handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                return [("Dean-Rivera", OP_UUID)]
            if "from spine.staging_quarantine" in low:
                return []
            return []

        conn = _RecordingConn(handler)
        out = read_quarantine(conn, tenant_id=T1,
                              operator_ref="  DEAN-RIVERA  ")
        self.assertEqual(out.quarantined, [])

        q_stmts = [(s, p) for s, p in conn.executed
                   if "from spine.staging_quarantine" in s.lower()]
        self.assertEqual(len(q_stmts), 1)
        sql, params = q_stmts[0]
        self.assertIn("implicated_refs", sql)
        self.assertIn("spine.cards", sql)
        self.assertIn("spine.reports", sql)
        self.assertIn("spine.event_staging", sql)
        self.assertIn("spine.events", sql)
        self.assertIn("spine.appeals", sql)
        self.assertIn("quarantine.readmitted", sql)
        self.assertEqual(
            params["seat_refs"], sorted(["dean-rivera", OP_UUID.lower()]),
            "seat_refs did not canonicalize both handle and directory UUID")

    def test_read_quarantine_honors_reader_seat_guc_when_arg_omitted(self):
        """When operator_ref is omitted, read_quarantine falls back to
        app.reader_seat so seat-scoped DB sessions stay shielded."""
        def handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "current_setting('app.reader_seat'" in low:
                return [("  Seat-Facilities-Lead  ",)]
            if "from spine.operators" in low:
                return []
            return []

        conn = _RecordingConn(handler)
        read_quarantine(conn, tenant_id=T1)
        q_stmts = [(s, p) for s, p in conn.executed
                   if "from spine.staging_quarantine" in s.lower()]
        self.assertEqual(len(q_stmts), 1)
        self.assertEqual(q_stmts[0][1]["seat_refs"], ["seat-facilities-lead"])

    def _make_readmit_conn(self, *, quarantine_row, linked_cards,
                           operator_rows=()):
        """Build a connection double for readmit_quarantined that handles
        both the old (base 47db9384) and fixed SQL shapes so the red-first
        test genuinely observes the 409 existence oracle on 47db9384."""
        writes: list[str] = []

        def handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                return list(operator_rows)
            if low.strip().startswith("update spine.staging_quarantine"):
                writes.append(sql)
                if quarantine_row is None:
                    return []
                staging_row, created_at, reason, rec_at, _rec_by = quarantine_row
                if rec_at is not None:
                    return []
                if "returning reconciled_at" in low and "staging_row" not in low:
                    return [(FIXED_NOW,)]
                return [(staging_row, created_at, FIXED_NOW, reason)]
            if "pg_advisory_xact_lock" in low:
                return [(None,)]
            if "from spine.staging_quarantine" in low:
                if quarantine_row is None:
                    return []
                staging_row, created_at, reason, rec_at, rec_by = quarantine_row
                if "reconciled_at, reconciled_by" in low and "staging_row" not in low:
                    return [(rec_at, rec_by)]
                if "staging_row->>'source'" in low and "for update" not in low:
                    row_d = staging_row if isinstance(staging_row, dict) else {}
                    p_d = row_d.get("payload")
                    ch = p_d.get("source_channel") if isinstance(p_d, dict) else None
                    return [(row_d.get("source"), ch)]
                if "quarantine_id::text" in low:
                    raw_qid = params[1] if isinstance(params, tuple) else params["qid"]
                    canonical = str(uuid.UUID(str(raw_qid)))
                    return [(canonical, staging_row, created_at, reason, rec_at, rec_by)]
                return [(staging_row, created_at, reason, rec_at, rec_by)]
            if "from spine.cards" in low:
                return [
                    (c[0], c[1], c[2] if len(c) > 2 else True)
                    for c in linked_cards
                ]
            if low.strip().startswith(("update ", "insert ")):
                writes.append(sql)
                return [(FIXED_NOW,)]
            return []

        conn = _RecordingConn(handler, autocommit=True)
        return conn, writes

    def test_readmit_implicated_returns_uniform_not_found_never_409(self):
        """An implicated operator attempting to readmit ANY linked quarantine
        row (open fold event, already-reconciled row, malformed payload, or
        valid report-shaped row) receives the exact same LookupError / HTTP
        404 _FLAT_MISS_QUARANTINE as a nonexistent ID — zero 409 oracle and
        zero writes."""
        qid = str(uuid.uuid4())
        cases = [
            ("nonexistent", None, []),
            ("open_fold_event",
             ({"staging_id": str(uuid.uuid4()), "card_id": CARD_ID,
               "literal": "assign.assigned", "payload": {}},
              FIXED_NOW, "unfoldable staging row: DataError", None, None),
             [(CARD_ID, ["  Dean-Rivera  "])]),
            ("already_reconciled",
             ({"source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
               "payload": {"source_channel": "member_web"}},
              FIXED_NOW, "undrainable intake_overflow row: ValueError",
              FIXED_NOW, "ops-lead"),
             [(CARD_ID, [OP_UUID.upper()])]),
            ("open_valid_report",
             ({"source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
               "payload": {
                   "source_channel": "member_web",
                   "reporter_ref": "r-a@example.edu",
                   "verification_tier": "unverified",
                   "content_text": "Fictional stairwell report.",
                   "provenance": {"source": "member_web", "chain": "direct"},
                   "queued_report_id": str(uuid.uuid4()),
               }},
              FIXED_NOW, "undrainable intake_overflow row: ValueError",
              None, None),
             [(CARD_ID, ["dean-rivera"])]),
        ]

        # Direct Python entry: identical LookupError message, zero writes,
        # FOR UPDATE taken on quarantine row and linked cards in order.
        expected_msg = None
        for label, q_row, cards in cases:
            with self.subTest(layer="direct", case=label):
                conn, writes = self._make_readmit_conn(
                    quarantine_row=q_row,
                    linked_cards=cards,
                    operator_rows=[("dean-rivera", OP_UUID)],
                )
                with self.assertRaises(LookupError) as ctx:
                    readmit_quarantined(
                        conn, tenant_id=T1, quarantine_id=qid,
                        operator_ref="  DEAN-RIVERA ",
                        reason="checking w6-3 uniform refusal")
                self.assertEqual(
                    writes, [],
                    f"{label}: readmit_quarantined mutated state before W6-3 check")
                self.assertEqual(conn.tx_rolled_back, 1)
                if expected_msg is None:
                    expected_msg = str(ctx.exception)
                else:
                    self.assertEqual(
                        str(ctx.exception), expected_msg,
                        f"{label}: LookupError message diverged from nonexistent")

                if q_row is not None:
                    sqls = [s.lower() for s, _ in conn.executed]
                    q_lock_idx = next(
                        (i for i, s in enumerate(sqls)
                         if "from spine.staging_quarantine" in s
                         and "for update" in s), None)
                    c_lock_idx = next(
                        (i for i, s in enumerate(sqls)
                         if "from spine.cards" in s
                         and "order by c.card_id" in s
                         and "for update" in s), None)
                    self.assertIsNotNone(
                        q_lock_idx,
                        "readmit_quarantined did not lock staging_quarantine FOR UPDATE")
                    self.assertIsNotNone(
                        c_lock_idx,
                        "readmit_quarantined did not lock linked spine.cards ORDER BY card_id FOR UPDATE")
                    self.assertLess(q_lock_idx, c_lock_idx)

        # HTTP route entry: byte-for-byte identical 404 detail across all four
        app.dependency_overrides[require_operator] = lambda: _witnessed(
            "dean-rivera", OP_UUID)
        for label, q_row, cards in cases:
            with self.subTest(layer="http", case=label):
                conn, writes = self._make_readmit_conn(
                    quarantine_row=q_row,
                    linked_cards=cards,
                    operator_rows=[("dean-rivera", OP_UUID)],
                )

                @contextlib.contextmanager
                def fake_conn(_c=conn):
                    yield _c

                with (mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                      mock.patch.object(console_api, "_conn", fake_conn)):
                    r = self.client.post(
                        f"/api/console/quarantine/{qid}/readmit",
                        json={"reason": "attempting readmit"})
                self.assertEqual(
                    r.status_code, 404,
                    f"{label}: implicated operator got {r.status_code} ({r.text}) instead of flat 404")
                self.assertEqual(
                    r.json(), {"detail": console_api._FLAT_MISS_QUARANTINE})
                self.assertEqual(writes, [])

    def test_non_implicated_operator_keeps_409_conflict_semantics(self):
        """Unimplicated seats still receive honest 409 conflicts for fold
        events and already-reconciled rows."""
        qid = str(uuid.uuid4())
        app.dependency_overrides[require_operator] = lambda: _witnessed(
            "ops-lead", OTHER_UUID)

        # (a) already-reconciled -> 409 naming the colleague
        conn_done, writes_done = self._make_readmit_conn(
            quarantine_row=(
                {"source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                 "payload": {"source_channel": "member_web"}},
                FIXED_NOW, "undrainable intake_overflow row: ValueError",
                FIXED_NOW, "r-okafor"),
            linked_cards=[(CARD_ID, ["dean-rivera"])],
            operator_rows=[("ops-lead", OTHER_UUID)],
        )

        @contextlib.contextmanager
        def fake_done():
            yield conn_done

        with (mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
              mock.patch.object(console_api, "_conn", fake_done)):
            r1 = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "second try"})
        self.assertEqual(r1.status_code, 409, r1.text)
        self.assertIn("r-okafor", r1.json()["detail"])
        self.assertEqual(writes_done, [])

        # (b) open fold-shaped event -> 409 naming shape
        conn_fold, _ = self._make_readmit_conn(
            quarantine_row=(
                {"staging_id": str(uuid.uuid4()), "card_id": CARD_ID,
                 "literal": "assign.assigned", "payload": {}},
                FIXED_NOW, "unfoldable staging row: DataError", None, None),
            linked_cards=[(CARD_ID, ["dean-rivera"])],
            operator_rows=[("ops-lead", OTHER_UUID)],
        )

        @contextlib.contextmanager
        def fake_fold():
            yield conn_fold

        with (mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
              mock.patch.object(console_api, "_conn", fake_fold)):
            r2 = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "fold event try"})
        self.assertEqual(r2.status_code, 409, r2.text)
        self.assertIn("not a queued report", r2.json()["detail"])

    def test_readmit_canonicalizes_non_canonical_quarantine_id(self):
        """Passing a 32-hex or braced UUID to `readmit_quarantined` must
        still pass canonical lowercase hyphenated `qid_text` to the W6-3
        card-lock query AND write canonical `quarantine_id` into both the
        `quarantine.readmitted` event payload and return dict."""
        canonical_qid = str(uuid.uuid4())
        non_canonical = [
            ("32_hex", canonical_qid.replace("-", "")),
            ("braced_upper", "{" + canonical_qid.upper() + "}"),
        ]

        # (a) Reconciled row + implicated seat -> canonical qid_text + LookupError
        for label, raw_qid in non_canonical:
            with self.subTest(arm="reconciled_implicated", form=label):
                conn, writes = self._make_readmit_conn(
                    quarantine_row=(
                        {"source": INTAKE_SOURCE,
                         "overflow_id": str(uuid.uuid4()),
                         "payload": {"source_channel": "member_sms"}},
                        FIXED_NOW,
                        "undrainable intake_overflow row: ValueError",
                        FIXED_NOW,
                        "ops-lead",
                    ),
                    linked_cards=[(CARD_ID, ["dean-rivera"])],
                    operator_rows=[("dean-rivera", OP_UUID)],
                )
                with self.assertRaises(LookupError):
                    readmit_quarantined(
                        conn, tenant_id=T1, quarantine_id=raw_qid,
                        operator_ref="dean-rivera",
                        reason="testing canonical qid lookup")
                self.assertEqual(writes, [])
                card_stmts = [(s, p) for s, p in conn.executed
                              if "from spine.cards" in s.lower()]
                self.assertEqual(len(card_stmts), 1)
                self.assertEqual(
                    card_stmts[0][1]["qid_text"], canonical_qid,
                    f"{label}: qid_text was not canonicalized before W6-3 lookup")

        # (b) Valid open row + unimplicated seat -> canonical quarantine_id in
        #     `quarantine.readmitted` staging payload AND return dict.
        for label, raw_qid in non_canonical:
            with self.subTest(arm="direct_readmit_seal", form=label):
                staged_payloads: list[str] = []

                def handler(sql, params):
                    low = sql.lower()
                    if "spine.current_tenant()" in low:
                        return [(T1,)]
                    if "from spine.operators" in low:
                        return [("ops-lead", OTHER_UUID)]
                    if "pg_advisory_xact_lock" in low:
                        return [(None,)]
                    if "from spine.staging_quarantine" in low:
                        if "staging_row->>'source'" in low and "for update" not in low:
                            return [(INTAKE_SOURCE, "member_web")]
                        raw = params[1]
                        return [(str(uuid.UUID(str(raw))),
                                 {"source": INTAKE_SOURCE,
                                  "overflow_id": str(uuid.uuid4()),
                                  "payload": {
                                      "source_channel": "member_web",
                                      "reporter_ref": "r-c@example.edu",
                                      "verification_tier": "unverified",
                                      "content_text": "Fictional stairs report.",
                                      "provenance": {"source": "member_web",
                                                     "chain": "direct",
                                                     "time": FIXED_NOW.isoformat()},
                                  }},
                                 FIXED_NOW,
                                 "undrainable intake_overflow row: ValueError",
                                 None, None)]
                    if "from spine.cards" in low:
                        return []
                    if low.strip().startswith("update spine.staging_quarantine"):
                        return [(FIXED_NOW,)]
                    if "insert into spine.event_staging" in low:
                        staged_payloads.append(params[2])
                        return []
                    return []

                conn = _RecordingConn(handler, autocommit=True)
                fake_out = {
                    "disposition": "admitted",
                    "card_id": CARD_ID,
                    "report_id": str(uuid.uuid4()),
                }
                with mock.patch.object(damper, "submit_report",
                                       return_value=fake_out):
                    out = readmit_quarantined(
                        conn, tenant_id=T1, quarantine_id=raw_qid,
                        operator_ref="ops-lead",
                        reason="valid direct readmit")
                self.assertEqual(out["quarantine_id"], canonical_qid)
                self.assertEqual(len(staged_payloads), 1)
                import json as _json
                sealed = _json.loads(staged_payloads[0])
                self.assertEqual(
                    sealed["quarantine_id"], canonical_qid,
                    f"{label}: quarantine.readmitted sealed non-canonical UUID")

    def test_resolve_operator_refs_canonicalizes_non_canonical_uuid(self):
        """32-hex and braced UUID operator_refs must include canonical
        lowercase hyphenated UUID so `spine.operators` and `implicated_refs`
        match uniformly."""
        for label, raw_ref in (
            ("32_hex", OP_UUID.replace("-", "")),
            ("braced_upper", "{" + OP_UUID.upper() + "}"),
            ("urn_uuid", f"URN:UUID:{OP_UUID.upper()}"),
            ("braced_urn_uuid", "{" + f"urn:uuid:{OP_UUID}" + "}"),
            ("bare_uuid_prefix", f"uuid:{OP_UUID}"),
            ("bare_urn_prefix", f"urn:{OP_UUID}"),
            ("double_urn_uuid", f"urn:uuid:urn:uuid:{OP_UUID}"),
            ("nbsp_handle", "\u00a0DEAN-RIVERA\u00a0"),
            ("us_x1f_handle", "\x1fDEAN-RIVERA\x1f"),
        ):
            with self.subTest(form=label):
                seen_params: list = []

                def handler(sql, params):
                    if "from spine.operators" in sql.lower():
                        seen_params.append(params)
                        return [("dean-rivera", OP_UUID)]
                    return []

                conn = _RecordingConn(handler)
                with conn.cursor() as cur:
                    refs = resolve_operator_refs(
                        cur, tenant_id=T1, operator_ref=raw_ref)
                self.assertIn(OP_UUID.lower(), refs)
                self.assertIn("dean-rivera", refs)
                self.assertEqual(len(seen_params), 1)
                rs = seen_params[0].get("rs")
                self.assertIsNotNone(
                    rs, "resolve_operator_refs did not pass candidate ref list")
                if label in ("nbsp_handle", "us_x1f_handle"):
                    self.assertIn("dean-rivera", rs)
                else:
                    self.assertIn(OP_UUID.lower(), rs)

    def test_sql_normalizes_unicode_whitespace_uuids_and_appeal_id(self):
        """Side-Kick R2 [P0-2]/[P2] contract:
        - Exact 29 Python `str.isspace()` code points (including U+001C..U+001F
          and NBSP U+00A0) trimmed identically in Python and SQL;
        - Strict UUID canonicalizer handles `{urn:uuid:...}`, `uuid:...`,
          `urn:...`, `urn:uuid:urn:uuid:...`, `{...}`, 32-hex, and rejects
          `+`/`_` malformed hex identically in Python and SQL;
        - `_OPEN` passes both `seat_refs` and `seat_uuid_hex` (UUID 32-hex
          only — never collapsing hyphens in handles like `dean-rivera`);
        - Both `_OPEN` and `_extract_quarantine_links` cover
          `payload.appeal.appeal_id`, `payload.subjects.card` (list),
          `payload.emergency.{card_id,report_id}`, and
          `payload.provenance.contest.{appeal_id,report_id}`."""
        import re

        # 1. All 29 Python str.isspace() code points trimmed identically
        all_ws = [chr(i) for i in range(0x110000) if chr(i).isspace()]
        self.assertEqual(len(all_ws), 29)
        for ch in all_ws:
            self.assertEqual(
                damper._trim_ws(f"{ch}dean-rivera{ch}"), "dean-rivera",
                f"U+{ord(ch):04X} was not trimmed by _trim_ws")

        # 2. Strict UUID canonicalizer parity (accepts all 7 forms, rejects +/_)
        for form in (
            OP_UUID,
            OP_UUID.replace("-", ""),
            "{" + OP_UUID.upper() + "}",
            "{" + f"urn:uuid:{OP_UUID.upper()}" + "}",
            f"uuid:{OP_UUID}",
            f"urn:{OP_UUID}",
            f"urn:uuid:urn:uuid:{OP_UUID}",
            f"\x1f\u00a0{{URN:UUID:{OP_UUID.upper()}}}\x1c\u3000",
        ):
            self.assertEqual(damper._canonical_uuid(form), OP_UUID.lower(), form)
        for bad in (
            "+0000000000004000800000000000001",
            "0000_000000004000800000000000001",
            "dean-rivera",
            "not-a-uuid",
        ):
            self.assertIsNone(damper._canonical_uuid(bad), bad)

        # 3. `uuid_hex_refs` extracts 32-hex UUIDs only, never mangling handles
        hex_refs = damper.uuid_hex_refs(["dean-rivera", OP_UUID, "ops-lead"])
        self.assertEqual(hex_refs, [OP_UUID.replace("-", "").lower()])
        self.assertNotIn("deanrivera", hex_refs)

        # 4. `_extract_quarantine_links` covers primary + P2 secondary links
        appeal_uuid = str(uuid.uuid4())
        subj_card = str(uuid.uuid4())
        em_card = str(uuid.uuid4())
        em_report = str(uuid.uuid4())
        ct_appeal = str(uuid.uuid4())
        ct_report = str(uuid.uuid4())
        links = damper._extract_quarantine_links({
            "card_id": f"\x1f{CARD_ID.replace('-', '')}\u00a0",
            "payload": {
                "queued_report_id": "{urn:uuid:" + OP_UUID.upper() + "}",
                "appeal": {"appeal_id": f"uuid:{appeal_uuid.upper()}"},
                "subjects": {"card": [f"urn:{subj_card}", "not-a-uuid"]},
                "emergency": {"card_id": em_card, "report_id": em_report},
                "provenance": {"contest": {"appeal_id": ct_appeal,
                                           "report_id": ct_report}},
            },
        })
        self.assertIn(CARD_ID, links["card_ids"])
        self.assertIn(subj_card, links["card_ids"])
        self.assertIn(em_card, links["card_ids"])
        self.assertIn(OP_UUID, links["report_ids"])
        self.assertIn(em_report, links["report_ids"])
        self.assertIn(ct_report, links["report_ids"])
        self.assertIn(appeal_uuid, links["appeal_ids"])
        self.assertIn(ct_appeal, links["appeal_ids"])

        # 5. `read_quarantine` passes `seat_uuid_hex` alongside `seat_refs`
        def read_handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                return [("dean-rivera", OP_UUID)]
            return []

        rconn = _RecordingConn(read_handler)
        read_quarantine(rconn, tenant_id=T1, operator_ref="dean-rivera")
        q_stmts = [(s, p) for s, p in rconn.executed
                   if "from spine.staging_quarantine" in s.lower()]
        self.assertEqual(len(q_stmts), 1)
        q_sql, q_params = q_stmts[0]
        self.assertEqual(q_params.get("seat_uuid_hex"),
                         [OP_UUID.replace("-", "").lower()])
        self.assertIn(r"\u001c-\u001f", q_sql)
        self.assertIn("pg_catalog.normalize(", q_sql)
        self.assertIn("pg_catalog.casefold(", q_sql)
        self.assertIn('pg_catalog."pg_unicode_fast"', q_sql)
        self.assertIn("OPERATOR(pg_catalog.~)", q_sql)
        self.assertIn("payload'->'appeal'->>'appeal_id'", q_sql)
        self.assertIn("payload'->'subjects'->'card'", q_sql)
        self.assertIn("payload'->'subjects'->'report'", q_sql)
        self.assertIn("payload'->'subjects'->'appeal'", q_sql)
        self.assertIn("payload'->'emergency'->>'card_id'", q_sql)
        self.assertIn("payload'->'emergency'->>'report_id'", q_sql)
        self.assertIn("payload'->'provenance'->'contest'->>'appeal_id'", q_sql)
        self.assertIn("payload'->'provenance'->'contest'->>'report_id'", q_sql)
        self.assertIn("pg_catalog.replace(q.quarantine_id::text, '-', '')", q_sql)

        # 6. `_LOCK_LINKED_CARDS_SQL` uses unified 170-Cf + NFKC + casefold + 29-ws
        lock_sql = damper._LOCK_LINKED_CARDS_SQL
        self.assertIn(r"\u001c-\u001f", lock_sql)
        self.assertIn("pg_catalog.normalize(", lock_sql)
        self.assertIn("pg_catalog.casefold(", lock_sql)
        self.assertIn("pg_catalog.replace(%(qid_text)s::text, '-', '')", lock_sql)
        self.assertIn("is_elevated", lock_sql)

        # 7. `resolve_operator_refs` uses unified 170-Cf + NFKC + casefold + 29-ws
        oconn = _RecordingConn(lambda sql, params: [])
        with oconn.cursor() as cur:
            resolve_operator_refs(cur, tenant_id=T1, operator_ref="dean-rivera")
        op_sql = oconn.executed[0][0]
        self.assertIn(r"\u001c-\u001f", op_sql)
        self.assertIn("pg_catalog.casefold(", op_sql)

        # 8. Zero `btrim(` calls anywhere in W6-3 SQL (replaced by regex)
        for name, sql in (
            ("quarantine_read._OPEN", q_sql),
            ("damper._LOCK_LINKED_CARDS_SQL", lock_sql),
            ("damper.resolve_operator_refs", op_sql),
        ):
            with self.subTest(sql=name):
                self.assertEqual(
                    re.findall(r"btrim\(", sql), [],
                    f"{name}: unexpected btrim() call")

    def test_readmit_acquires_advisory_lock_before_quarantine_and_card_locks(self):
        """Side-Kick R2 [P0-1]: `readmit_quarantined` must preserve global
        lock order `advisory_lock(T:channel) -> staging_quarantine FOR UPDATE
        -> spine.cards FOR UPDATE` to prevent AB-BA deadlocks with
        `appeal.submit_appeal` and `damper.submit_report`."""
        qid = str(uuid.uuid4())
        conn, _ = self._make_readmit_conn(
            quarantine_row=(
                {"source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                 "payload": {
                     "source_channel": "member_web",
                     "reporter_ref": "r-lock@example.edu",
                     "verification_tier": "unverified",
                     "content_text": "Fictional lock order report.",
                     "provenance": {"source": "member_web", "chain": "direct",
                                    "time": FIXED_NOW.isoformat()},
                     "appeal": {"report_id": str(uuid.uuid4())},
                 }},
                FIXED_NOW, "undrainable intake_overflow row: ValueError",
                None, None,
            ),
            linked_cards=[(CARD_ID, ["dean-rivera"], True)],
            operator_rows=[("dean-rivera", OP_UUID)],
        )
        with self.assertRaises(LookupError):
            readmit_quarantined(
                conn, tenant_id=T1, quarantine_id=qid,
                operator_ref="dean-rivera", reason="lock order check")

        sqls = [s.lower() for s, _ in conn.executed]
        adv_idx = next(
            (i for i, s in enumerate(sqls) if "pg_advisory_xact_lock" in s),
            None)
        q_idx = next(
            (i for i, s in enumerate(sqls)
             if "from spine.staging_quarantine" in s and "for update" in s),
            None)
        c_idx = next(
            (i for i, s in enumerate(sqls)
             if "from spine.cards" in s and "for update" in s),
            None)
        self.assertIsNotNone(adv_idx, "advisory lock not acquired up front")
        self.assertIsNotNone(q_idx, "staging_quarantine FOR UPDATE missing")
        self.assertIsNotNone(c_idx, "spine.cards FOR UPDATE missing")
        self.assertLess(adv_idx, q_idx,
                        "advisory lock must precede staging_quarantine FOR UPDATE")
        self.assertLess(q_idx, c_idx,
                        "staging_quarantine FOR UPDATE must precede spine.cards FOR UPDATE")
        self.assertEqual(conn.executed[adv_idx][1], (f"{T1}:member_web",))

    def test_readmit_propagates_implicated_refs_and_elevated_shield_to_new_card(self):
        """Side-Kick R2 [P1-1]: When a bystander readmits an open intake row
        linked to an elevated+implicated card, `readmit_quarantined` must
        propagate the `implicated_refs` union onto `C_new` and set
        `shield_level = 'elevated'` on `R_new` inside the same transaction."""
        qid = str(uuid.uuid4())
        new_card_id = str(uuid.uuid4())
        new_report_id = str(uuid.uuid4())
        updates: list[tuple[str, object]] = []

        def handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                if "ops-lead" in (params or {}).get("rs", []):
                    return [("ops-lead", OTHER_UUID)]
                return []
            if "pg_advisory_xact_lock" in low:
                return [(None,)]
            if "from spine.staging_quarantine" in low:
                if "staging_row->>'source'" in low and "for update" not in low:
                    return [(INTAKE_SOURCE, "member_web")]
                return [(qid,
                         {"source": INTAKE_SOURCE,
                          "overflow_id": str(uuid.uuid4()),
                          "payload": {
                              "source_channel": "member_web",
                              "reporter_ref": "r-prop@example.edu",
                              "verification_tier": "unverified",
                              "content_text": "Fictional anchored appeal.",
                              "provenance": {"source": "member_web",
                                             "chain": "direct",
                                             "time": FIXED_NOW.isoformat()},
                              "appeal": {"report_id": str(uuid.uuid4())},
                          }},
                         FIXED_NOW,
                         "undrainable intake_overflow row: ValueError",
                         None, None)]
            if "from spine.cards" in low:
                return [(CARD_ID, ["dean-rivera", "r-okafor"], True)]
            if low.strip().startswith("update spine.staging_quarantine"):
                updates.append((sql, params))
                return [(FIXED_NOW,)]
            if low.strip().startswith(("update spine.cards", "update spine.reports")):
                updates.append((sql, params))
                return []
            return []

        conn = _RecordingConn(handler, autocommit=True)
        fake_out = {
            "disposition": "admitted",
            "card_id": new_card_id,
            "report_id": new_report_id,
        }
        with mock.patch.object(damper, "submit_report", return_value=fake_out):
            out = readmit_quarantined(
                conn, tenant_id=T1, quarantine_id=qid,
                operator_ref="ops-lead", reason="bystander readmit")

        self.assertEqual(out["card_id"], new_card_id)
        card_updates = [(s, p) for s, p in updates
                        if s.lower().strip().startswith("update spine.cards")]
        report_updates = [(s, p) for s, p in updates
                          if s.lower().strip().startswith("update spine.reports")]
        self.assertEqual(len(card_updates), 1,
                         "implicated_refs were not propagated to C_new")
        self.assertEqual(set(card_updates[0][1][0]), {"dean-rivera", "r-okafor"})
        self.assertEqual(card_updates[0][1][1:], (T1, new_card_id))
        self.assertEqual(len(report_updates), 1,
                         "shield_level='elevated' was not propagated to R_new")
        self.assertEqual(report_updates[0][1], (T1, new_report_id))

    def test_overflowed_readmit_persists_w6_3_shield_and_drain_propagates_without_leak(
            self):
        """Side-Kick R3 [P0-1]:
        1. When `readmit_quarantined` returns `disposition == 'overflowed'` on
           a row linked to an elevated/implicated card (or any linked card for
           late-implication re-check), it persists `_w6_3_shield` on
           `spine.intake_overflow.payload` (never inside `provenance`) inside
           the same transaction.
        2. When `drain_overflow()` drains that row, it strips `_w6_3_shield`
           before calling `intake_report`, re-checks live `linked_card_ids`
           with `ORDER BY c.card_id FOR SHARE OF c`, and propagates the
           monotonic `implicated_refs` union + `shield_level = 'elevated'`
           onto `C_new`/`R_new` inside the same transaction.
        3. Normal non-readmit overflow rows without `_w6_3_shield` drain with
           zero card/report updates."""
        import json as _json

        qid = str(uuid.uuid4())
        overflow_id = str(uuid.uuid4())
        overflow_updates: list[tuple[str, object]] = []

        # (a) overflowed readmit persists `_w6_3_shield` on intake_overflow
        def readmit_handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                if "ops-lead" in (params or {}).get("rs", []):
                    return [("ops-lead", OTHER_UUID)]
                return []
            if "pg_advisory_xact_lock" in low:
                return [(None,)]
            if "from spine.staging_quarantine" in low:
                if "staging_row->>'source'" in low and "for update" not in low:
                    return [(INTAKE_SOURCE, "member_web")]
                return [(qid,
                         {"source": INTAKE_SOURCE,
                          "overflow_id": str(uuid.uuid4()),
                          "payload": {
                              "source_channel": "member_web",
                              "reporter_ref": "r-ovf@example.edu",
                              "verification_tier": "unverified",
                              "content_text": "Fictional overflowed appeal.",
                              "provenance": {"source": "member_web",
                                             "chain": "direct",
                                             "time": FIXED_NOW.isoformat()},
                              "appeal": {"report_id": str(uuid.uuid4())},
                          }},
                         FIXED_NOW,
                         "undrainable intake_overflow row: ValueError",
                         None, None)]
            if "from spine.cards" in low:
                return [(CARD_ID, ["dean-rivera"], True)]
            if low.strip().startswith("update spine.staging_quarantine"):
                return [(FIXED_NOW,)]
            if low.strip().startswith("update spine.intake_overflow"):
                overflow_updates.append((sql, params))
                return []
            return []

        conn_r = _RecordingConn(readmit_handler, autocommit=True)
        with mock.patch.object(
            damper, "submit_report",
            return_value={"disposition": "overflowed", "overflow_id": overflow_id},
        ):
            out = readmit_quarantined(
                conn_r, tenant_id=T1, quarantine_id=qid,
                operator_ref="ops-lead", reason="saturated window readmit")

        self.assertEqual(out["disposition"], "overflowed")
        self.assertEqual(
            len(overflow_updates), 1,
            "overflowed readmit did not persist _w6_3_shield on spine.intake_overflow")
        self.assertIn(
            "jsonb_build_object(%s::text, %s::jsonb)", overflow_updates[0][0],
            "jsonb_build_object key parameter must be explicitly typed ::text for PG")
        key_name, meta_json, t_arg, ovf_arg = overflow_updates[0][1]
        self.assertEqual(key_name, damper._W6_3_SHIELD_KEY)
        self.assertEqual((t_arg, ovf_arg), (T1, overflow_id))
        meta = _json.loads(meta_json)
        self.assertEqual(meta["implicated_refs"], ["dean-rivera"])
        self.assertTrue(meta["any_elevated"])
        self.assertEqual(meta["linked_card_ids"], [CARD_ID])

        # (b) drain_overflow strips `_w6_3_shield`, re-checks live linked cards
        #     under `ORDER BY c.card_id FOR SHARE OF c` (picking up late
        #     implications!), and propagates onto C_new / R_new.
        new_card_id = str(uuid.uuid4())
        new_report_id = str(uuid.uuid4())
        late_card_id = str(uuid.uuid4())
        drain_updates: list[tuple[str, object]] = []
        claim_rows = [
            (overflow_id,
             {"source_channel": "member_web",
              "reporter_ref": "r-ovf@example.edu",
              "verification_tier": "unverified",
              "content_text": "Fictional overflowed appeal.",
              "provenance": {"source": "member_web", "chain": "direct",
                             "time": FIXED_NOW.isoformat()},
              damper._W6_3_SHIELD_KEY: {
                  "implicated_refs": [],
                  "any_elevated": False,
                  "linked_card_ids": [late_card_id],
              }},
             "normal",
             FIXED_NOW),
        ]

        def drain_handler(sql, params):
            low = sql.lower()
            if "from spine.intake_overflow" in low and "for update skip locked" in low:
                return [claim_rows.pop(0)] if claim_rows else []
            if "from spine.cards" in low and "for share" in low:
                return [(late_card_id, ["dean-rivera"], True)]
            if low.strip().startswith(("update spine.cards", "update spine.reports")):
                drain_updates.append((sql, params))
                return []
            if low.strip().startswith("update spine.intake_overflow"):
                return [(overflow_id,)]
            return []

        seen_intake_kwargs: list[dict] = []

        def fake_intake(conn, **kw):
            seen_intake_kwargs.append(kw)
            return {"card_id": new_card_id, "report_id": new_report_id}

        conn_d = _RecordingConn(drain_handler, autocommit=True)
        with mock.patch.object(damper, "intake_report", side_effect=fake_intake):
            drained = damper.drain_overflow(
                conn_d, tenant_id=T1, source_channel="member_web", limit=5)

        self.assertEqual(len(drained), 1)
        self.assertEqual(len(seen_intake_kwargs), 1)
        self.assertNotIn(damper._W6_3_SHIELD_KEY,
                         seen_intake_kwargs[0]["provenance"])
        card_share_stmts = [
            s for s, _ in conn_d.executed
            if "from spine.cards" in s.lower()
            and "order by c.card_id" in s.lower()
            and "for share" in s.lower()
        ]
        self.assertEqual(len(card_share_stmts), 1,
                         "drain_overflow did not re-check linked cards ORDER BY card_id FOR SHARE")
        card_upds = [p for s, p in drain_updates
                     if s.lower().strip().startswith("update spine.cards")]
        rep_upds = [p for s, p in drain_updates
                    if s.lower().strip().startswith("update spine.reports")]
        self.assertEqual(len(card_upds), 1)
        self.assertEqual(card_upds[0], (["dean-rivera"], T1, new_card_id))
        self.assertEqual(len(rep_upds), 1)
        self.assertEqual(rep_upds[0], (T1, new_report_id))

        # (c) Normal non-readmit overflow row without `_w6_3_shield`: zero card/report updates
        normal_updates: list[tuple[str, object]] = []
        normal_rows = [
            (str(uuid.uuid4()),
             {"source_channel": "member_web",
              "reporter_ref": "r-norm@example.edu",
              "verification_tier": "unverified",
              "content_text": "Ordinary hallway report.",
              "provenance": {"source": "member_web", "chain": "direct",
                             "time": FIXED_NOW.isoformat()}},
             "normal",
             FIXED_NOW),
        ]

        def normal_handler(sql, params):
            low = sql.lower()
            if "from spine.intake_overflow" in low and "for update skip locked" in low:
                return [normal_rows.pop(0)] if normal_rows else []
            if low.strip().startswith(("update spine.cards", "update spine.reports")):
                normal_updates.append((sql, params))
                return []
            if low.strip().startswith("update spine.intake_overflow"):
                return [(overflow_id,)]
            return []

        conn_n = _RecordingConn(normal_handler, autocommit=True)
        with mock.patch.object(damper, "intake_report", side_effect=fake_intake):
            damper.drain_overflow(
                conn_n, tenant_id=T1, source_channel="member_web", limit=5)
        self.assertEqual(normal_updates, [])

    def test_pr2233_r1_all_8_cures_contract(self):
        """PR #2233 Round-1 contract witnessing ALL 8 Side-Kick findings:
        [P0-1] Unhashable list/dict source_channel & verification_tier never
               raise TypeError before W6-3 or in _validate;
        [P0-2] All 170 Unicode 16.0 Cf chars stripped globally + NFKC +
               post-wrapper whitespace trim (`{ <uuid> }`, fullwidth, ZWSP,
               BOM, SHY, ZWJ, RLO, LRI);
        [P0-3] Unicode 16.0 casefold parity (`İ-seat` vs `i-seat`, `AΣ` vs `aς`);
        [P0-4] Propagating `['  DEAN-RIVERA  ', 'dean-rivera']` never drops
               exact `'dean-rivera'`;
        [P1-1] `readmit_quarantined` passes `_drain=False` to `submit_report`;
        [P1-2] Card-free `access.member_view` `payload.subjects.report` and
               `payload.subjects.appeal` extracted in `_extract_quarantine_links`;
        [P1-3] Overflowed `member_sms` readmit persists `source_quarantine_id`
               and `drain_overflow()` backlinks `readmitted_card_id` onto Q1;
        [P2-1] Braced-UUID `spine.operators.handle` canonicalized in
               `resolve_operator_refs`."""
        import json as _json
        import unicodedata

        # [P0-1] Unhashable list/dict source_channel -> LookupError (not TypeError)
        qid = str(uuid.uuid4())
        conn_unhash, writes_u = self._make_readmit_conn(
            quarantine_row=(
                {"source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                 "payload": {"source_channel": ["member_web"],
                             "verification_tier": {"k": "v"},
                             "appeal": {"report_id": str(uuid.uuid4())}}},
                FIXED_NOW, "queue row names no usable source_channel",
                None, None),
            linked_cards=[(CARD_ID, ["dean-rivera"], True)],
            operator_rows=[("dean-rivera", OP_UUID)],
        )
        with self.assertRaises(LookupError):
            readmit_quarantined(
                conn_unhash, tenant_id=T1, quarantine_id=qid,
                operator_ref="dean-rivera", reason="unhashable channel probe")
        self.assertEqual(writes_u, [])
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel=["member_web"], verification_tier="unverified",
                content_text="Fictional text.",
                provenance={"source": "member_web", "chain": "direct"})
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel="member_web", verification_tier={"tier": "x"},
                content_text="Fictional text.",
                provenance={"source": "member_web", "chain": "direct"})

        # [P0-2] All 170 Cf chars stripped globally + NFKC + spaced wrappers
        cfs = [chr(i) for i in range(0x110000)
               if unicodedata.category(chr(i)) == "Cf"]
        self.assertEqual(len(cfs), 170)
        for ch in cfs:
            self.assertEqual(
                damper._norm_ref(f"{ch}dean{ch}-rivera{ch}"), "dean-rivera",
                f"Cf U+{ord(ch):04X} not stripped by _norm_ref")
        for sample in (
            "\u200bdean-rivera", "\ufeffdean-rivera", "dean\u200b-rivera",
            "dean\u00ad-rivera", "dean\u200d-rivera", "\u202edean-rivera",
            "\u2066dean-rivera", "ｄｅａｎ－ｒｉｖｅｒａ",
        ):
            self.assertEqual(damper._norm_ref(sample), "dean-rivera", sample)
        for uuid_sample in (
            f"{{ {OP_UUID} }}",
            f"{{  urn:  uuid:  {OP_UUID}  }}",
            f"\u200b{OP_UUID}\ufeff",
            "".join(chr(ord(c) + 0xFEE0) if 0x21 <= ord(c) <= 0x7E else c
                    for c in OP_UUID),
        ):
            self.assertEqual(damper._canonical_uuid(uuid_sample), OP_UUID,
                             uuid_sample)

        # [P0-3] Full Unicode 16.0 casefold parity
        self.assertEqual(damper._norm_ref("AΣ"), damper._norm_ref("aς"))
        self.assertNotEqual(damper._norm_ref("İ-seat"), damper._norm_ref("i-seat"))
        self.assertEqual(damper._norm_ref("İ-seat"), "i\u0307-seat")

        # [P0-4] Propagating ['  DEAN-RIVERA  ', 'dean-rivera'] keeps exact handle
        def prop_handler(sql, params):
            low = sql.lower()
            if "from spine.operators" in low:
                return [("dean-rivera", OP_UUID)]
            return []

        pconn = _RecordingConn(prop_handler)
        with pconn.cursor() as cur:
            expanded = damper._expand_propagated_refs(
                cur, tenant_id=T1,
                raw_refs=["  DEAN-RIVERA  ", "dean-rivera"])
        self.assertIn("  DEAN-RIVERA  ", expanded)
        self.assertIn("dean-rivera", expanded)
        self.assertIn(OP_UUID, expanded)

        # [P1-1] `readmit_quarantined` disables opportunistic drain (`_drain=False`)
        captured_submit_kw: list[dict] = []

        def fake_submit(conn, **kw):
            captured_submit_kw.append(kw)
            return {"disposition": "overflowed", "overflow_id": str(uuid.uuid4())}

        def sms_handler(sql, params):
            low = sql.lower()
            if "spine.current_tenant()" in low:
                return [(T1,)]
            if "from spine.operators" in low:
                if "ops-lead" in (params or {}).get("rs", []):
                    return [("ops-lead", OTHER_UUID)]
                return []
            if "pg_advisory_xact_lock" in low:
                return [(None,)]
            if "from spine.staging_quarantine" in low:
                if "staging_row->>'source'" in low and "for update" not in low:
                    return [(INTAKE_SOURCE, "member_sms")]
                return [(qid,
                         {"source": INTAKE_SOURCE,
                          "overflow_id": str(uuid.uuid4()),
                          "payload": {
                              "source_channel": "member_sms",
                              "reporter_ref": "r-sms-contract@example.edu",
                              "verification_tier": "unverified",
                              "content_text": "Fictional SMS report.",
                              "provenance": {"source": "member_sms",
                                             "chain": "twilio",
                                             "time": FIXED_NOW.isoformat()},
                          }},
                         FIXED_NOW, "undrainable intake_overflow row: ValueError",
                         None, None)]
            if "from spine.cards" in low:
                return []
            if low.strip().startswith("update spine.staging_quarantine"):
                return [(FIXED_NOW,)]
            return []

        sconn = _RecordingConn(sms_handler, autocommit=True)
        with mock.patch.object(damper, "submit_report", side_effect=fake_submit):
            readmit_quarantined(
                sconn, tenant_id=T1, quarantine_id=qid,
                operator_ref="ops-lead", reason="p1-1 and p1-3 check")
        self.assertEqual(len(captured_submit_kw), 1)
        self.assertIs(captured_submit_kw[0].get("_drain"), False,
                      "readmit_quarantined must pass _drain=False to submit_report")

        # [P1-3] Overflowed unlinked SMS readmit persists source_quarantine_id
        ovf_upds = [(s, p) for s, p in sconn.executed
                    if s.lower().strip().startswith("update spine.intake_overflow")]
        self.assertEqual(len(ovf_upds), 1,
                         "unlinked overflowed SMS readmit must persist source_quarantine_id")
        meta = _json.loads(ovf_upds[0][1][1])
        self.assertEqual(meta["source_quarantine_id"], qid)

        # Verify drain_overflow locks source_quarantine_id BEFORE cards and
        # writes `readmitted_card_id` back onto Q1 without cutting its payload.
        sms_ovf_id = str(uuid.uuid4())
        sms_new_card = str(uuid.uuid4())
        sms_new_rep = str(uuid.uuid4())
        sms_claim = [
            (sms_ovf_id,
             {"source_channel": "member_sms",
              "reporter_ref": "r-sms-contract@example.edu",
              "verification_tier": "unverified",
              "content_text": "Fictional SMS report.",
              "provenance": {"source": "member_sms", "chain": "twilio",
                             "time": FIXED_NOW.isoformat()},
              damper._W6_3_SHIELD_KEY: {
                  "implicated_refs": [],
                  "any_elevated": False,
                  "linked_card_ids": [CARD_ID],
                  "source_quarantine_id": qid,
              }},
             "normal", FIXED_NOW),
        ]

        def sms_drain_handler(sql, params):
            low = sql.lower()
            if "from spine.intake_overflow" in low and "for update skip locked" in low:
                return [sms_claim.pop(0)] if sms_claim else []
            if "from spine.cards" in low and "for share" in low:
                return []
            if low.strip().startswith("update spine.intake_overflow"):
                return [(sms_ovf_id,)]
            return []

        sdconn = _RecordingConn(sms_drain_handler, autocommit=True)
        with mock.patch.object(
            damper, "intake_report",
            return_value={"card_id": sms_new_card, "report_id": sms_new_rep},
        ):
            damper.drain_overflow(
                sdconn, tenant_id=T1, source_channel="member_sms", limit=5)
        q_lock_idx = next(
            i for i, (s, _) in enumerate(sdconn.executed)
            if "from spine.staging_quarantine" in s.lower()
            and "for update" in s.lower()
        )
        c_lock_idx = next(
            i for i, (s, _) in enumerate(sdconn.executed)
            if "from spine.cards" in s.lower()
            and "for share" in s.lower()
        )
        self.assertLess(
            q_lock_idx, c_lock_idx,
            "drain_overflow must lock staging_quarantine FOR UPDATE before spine.cards FOR SHARE")
        backlink_upds = [
            (s, p) for s, p in sdconn.executed
            if s.lower().strip().startswith("update spine.staging_quarantine")
            and "readmitted_card_id" in s
        ]
        self.assertEqual(len(backlink_upds), 1)
        self.assertEqual(backlink_upds[0][1], (sms_new_card, T1, qid))

        # [P1-2] Card-free access.member_view subjects.report / subjects.appeal
        rep_id = str(uuid.uuid4())
        app_id = str(uuid.uuid4())
        links = damper._extract_quarantine_links({
            "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {"report": [rep_id], "appeal": [app_id]}},
            "readmitted_card_id": CARD_ID,
        })
        self.assertIn(rep_id, links["report_ids"])
        self.assertIn(app_id, links["appeal_ids"])
        self.assertIn(CARD_ID, links["card_ids"])

        # [P2-1] Braced-UUID handle in spine.operators canonicalized
        def braced_op_handler(sql, params):
            if "from spine.operators" in sql.lower():
                return [("{" + OP_UUID.upper() + "}", OTHER_UUID)]
            return []

        bconn = _RecordingConn(braced_op_handler)
        with bconn.cursor() as cur:
            brefs = resolve_operator_refs(
                cur, tenant_id=T1, operator_ref="{" + OP_UUID.upper() + "}")
        self.assertIn(OP_UUID.lower(), brefs)


if __name__ == "__main__":
    unittest.main()
