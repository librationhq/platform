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
            if "from spine.staging_quarantine" in low:
                if quarantine_row is None:
                    return []
                staging_row, created_at, reason, rec_at, rec_by = quarantine_row
                if "reconciled_at, reconciled_by" in low and "staging_row" not in low:
                    return [(rec_at, rec_by)]
                if "quarantine_id::text" in low:
                    raw_qid = params[1] if isinstance(params, tuple) else params["qid"]
                    canonical = str(uuid.UUID(str(raw_qid)))
                    return [(canonical, staging_row, created_at, reason, rec_at, rec_by)]
                return [(staging_row, created_at, reason, rec_at, rec_by)]
            if "from spine.cards" in low:
                return list(linked_cards)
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
                    if "from spine.staging_quarantine" in low:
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
            ("nbsp_handle", "\u00a0DEAN-RIVERA\u00a0"),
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
                if label == "nbsp_handle":
                    self.assertIn("dean-rivera", rs)
                else:
                    self.assertIn(OP_UUID.lower(), rs)

    def test_sql_normalizes_unicode_whitespace_uuids_and_appeal_id(self):
        """Side-Kick R1 [P0-1]/[P0-2] contract:
        - Every SQL trim uses Unicode-aware whitespace stripping (including
          NBSP U+00A0, tabs, newlines) rather than 1-arg or ASCII-only btrim;
        - `_OPEN` passes both `seat_refs` and `seat_uuid_hex` (UUID 32-hex
          only — never collapsing hyphens in handles like `dean-rivera`);
        - `_OPEN` and `_LOCK_LINKED_CARDS_SQL` normalize UUID linkage IDs
          (including `urn:uuid:`, `{braced}`, 32-hex, NBSP) and
          `quarantine.readmitted` `payload->>'quarantine_id'` against
          `replace(...::text, '-', '')` without unsafe `::uuid` casts;
        - Both `_OPEN` and `_extract_quarantine_links` cover
          `payload->'appeal'->>'appeal_id'`."""
        import re

        # 1. `uuid_hex_refs` extracts 32-hex UUIDs only, never mangling handles
        hex_refs = damper.uuid_hex_refs(["dean-rivera", OP_UUID, "ops-lead"])
        self.assertEqual(hex_refs, [OP_UUID.replace("-", "").lower()])
        self.assertNotIn("deanrivera", hex_refs)

        # 2. `_extract_quarantine_links` covers `payload.appeal.appeal_id`
        #    and canonicalizes 32-hex / braced / urn:uuid / NBSP values.
        appeal_uuid = str(uuid.uuid4())
        links = damper._extract_quarantine_links({
            "card_id": f"\u00a0{CARD_ID.replace('-', '')}\u00a0",
            "payload": {
                "queued_report_id": "{" + OP_UUID.upper() + "}",
                "appeal": {"appeal_id": f"URN:UUID:{appeal_uuid.upper()}"},
            },
        })
        self.assertEqual(links["q_card_id"], CARD_ID)
        self.assertEqual(links["p_queued_report_id"], OP_UUID)
        self.assertEqual(links["a_appeal_id"], appeal_uuid)

        # 3. `read_quarantine` passes `seat_uuid_hex` alongside `seat_refs`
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
        self.assertIn("payload'->'appeal'->>'appeal_id'", q_sql)
        self.assertIn("replace(q.quarantine_id::text, '-', '')", q_sql)
        self.assertIn("replace(c.card_id::text, '-', '')", q_sql)
        self.assertIn("replace(r.report_id::text, '-', '')", q_sql)
        self.assertIn("replace(s.staging_id::text, '-', '')", q_sql)
        self.assertIn("replace(e.event_id::text, '-', '')", q_sql)
        self.assertIn("replace(a.appeal_id::text, '-', '')", q_sql)
        self.assertIn("urn:uuid:", q_sql)
        self.assertIn(r"\u00a0", q_sql)
        # Never cast untrusted JSONB text to ::uuid (22P02 hazard)
        self.assertNotIn("staging_row->>'card_id')::uuid", q_sql)

        # 4. `_LOCK_LINKED_CARDS_SQL` covers `a_appeal_id` and normalizes
        #    pre-existing `quarantine.readmitted` `payload->>'quarantine_id'`
        lock_sql = damper._LOCK_LINKED_CARDS_SQL
        self.assertIn("%(a_appeal_id)s::text", lock_sql)
        self.assertIn("replace(%(qid_text)s::text, '-', '')", lock_sql)
        self.assertIn("urn:uuid:", lock_sql)
        self.assertIn(r"\u00a0", lock_sql)

        # 5. `resolve_operator_refs` strips Unicode whitespace (incl. NBSP)
        oconn = _RecordingConn(lambda sql, params: [])
        with oconn.cursor() as cur:
            resolve_operator_refs(cur, tenant_id=T1, operator_ref="dean-rivera")
        op_sql = oconn.executed[0][0]
        self.assertIn(r"\u00a0", op_sql)

        # 6. Zero ASCII-only or 1-arg whitespace btrim() in any W6-3 SQL
        for name, sql in (
            ("quarantine_read._OPEN", q_sql),
            ("damper._LOCK_LINKED_CARDS_SQL", lock_sql),
            ("damper.resolve_operator_refs", op_sql),
        ):
            with self.subTest(sql=name):
                self.assertNotIn(
                    r"E' \t\n\r\f\v'", sql,
                    f"{name}: still uses ASCII-only btrim instead of Unicode whitespace trim")
                # Only outer-brace stripping `btrim(..., '{}')` is allowed
                for m in re.finditer(r"btrim\(", sql):
                    depth, idx = 1, m.end()
                    while idx < len(sql) and depth > 0:
                        if sql[idx] == "(":
                            depth += 1
                        elif sql[idx] == ")":
                            depth -= 1
                        idx += 1
                    call = sql[m.start():idx]
                    self.assertTrue(
                        call.endswith(", '{}')"),
                        f"{name}: unexpected whitespace btrim() call {call!r}")


if __name__ == "__main__":
    unittest.main()
