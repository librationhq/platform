"""Wave D-2 (#2542 & #2544) — offline zero-DB red-first witnesses.

Covers:
  1. #2542 (`packages/spine/notify/wire_transport.py`):
     - `_Reader.need(end)` rejects `end > REPLY_LIMIT` immediately with
       `Unknown(TOO_LARGE)` without calling `recv()` / `more()`.
     - `_body()` rejects declared `Content-Length` exceeding `REPLY_LIMIT`
       (including `pos + length > REPLY_LIMIT` and huge decimal lengths > 9
       digits) immediately with `Unknown(TOO_LARGE)` for BOTH stalling and
       early-closing servers, while preserving `MALFORMED` for non-numeric or
       negative lengths and exact `REPLY_LIMIT` boundary acceptance.
     - `_chunked()` rejects declared chunk sizes exceeding `REPLY_LIMIT`
       (including `pos + size + 2 > REPLY_LIMIT`, cumulative multi-chunk
       overflow, and huge hex chunk sizes > 8 hex digits) immediately with
       `Unknown(TOO_LARGE)` for BOTH stalling and early-closing servers, while
       preserving `MALFORMED` for non-hex/prefixed/negative chunk sizes and
       exact `REPLY_LIMIT` boundary acceptance.
     - Public `wire_transport.exchange()` over loopback fails immediately
       with `Unknown(TOO_LARGE)` on stalling oversized `Content-Length` and
       early-closing oversized chunked responses.
  2. #2544 (`packages/spine/notify/audience_delta.py`):
     - `evaluate()` gates `provenance_changes["status"]` on BOTH
       `reason_coverage["P"] == "declared-complete"` and
       `reason_coverage["C"] == "declared-complete"`, returning
       `not_evaluated` (`"incomplete-provenance-coverage"`) and recording
       `"incomplete-provenance-coverage"` in `limitations` for BOTH
       overlapping AND disjoint/empty `P`/`C` sets whenever reason coverage
       is incomplete or unknown.
  3. #2544 (`packages/spine/notify/living_audience.py`):
     - `observe_standing_notices()` / `_observe()` validates
       `type(artifact) is dict`, `type(artifact.get("snapshot_id")) is str`,
       and `UUID(...)` in Python before querying `spine.impact_snapshots`,
       never casting `(a.artifact->>'snapshot_id')::uuid` in SQL and
       classifying malformed/non-dict/missing/non-UUID `snapshot_id` into
       `out["unobservable"]` with `out["errors"] == []`.

No database. Fictional data only (`example.edu`, no dialable phone numbers).
"""
from __future__ import annotations

from contextlib import nullcontext
from datetime import datetime, timezone
import time
import unittest
from uuid import UUID

from packages.spine.notify import audience_delta as ad
from packages.spine.notify import wire_transport as wt
from packages.spine.tests import test_audience_delta as ad_fixture
from packages.spine.tests import test_sms_transport_parse as tp

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000002541"
NOTICE_BAD = "00000000-0000-4000-8000-000000002542"
NOTICE_OK = "00000000-0000-4000-8000-000000002543"
APPROVAL_BAD = "00000000-0000-4000-8000-000000002544"
APPROVAL_OK = "00000000-0000-4000-8000-000000002545"
SNAPSHOT_OK = "00000000-0000-4000-8000-000000002546"
FIXED_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)


class _CountingScript(tp.Script):
    """Scripted socket that counts `recv` calls so tests prove zero extra waits."""

    def __init__(self, clock, steps):
        super().__init__(clock, steps)
        self.reads = 0
        self.sent = bytearray()

    def sendall(self, data: bytes) -> None:
        self.sent += data

    def recv(self, n):
        self.reads += 1
        return super().recv(n)


def _parse_counting(steps, deadline=20.0):
    clock = tp.Clock()
    sock = _CountingScript(clock, steps)
    reader = wt._Reader(sock, deadline, clock=clock)
    return wt._reply(reader), sock


class WireTransportEarlyLimitTests(unittest.TestCase):
    """#2542: `_Reader.need`, `_body`, and `_chunked` reject > REPLY_LIMIT upfront."""

    def test_reader_need_rejects_end_above_reply_limit_without_reading(self):
        for end in (wt.REPLY_LIMIT + 1, wt.REPLY_LIMIT + 100, 10**18):
            with self.subTest(end=end):
                clock = tp.Clock()
                sock = _CountingScript(clock, [(tp.NOTHING, 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    reader.need(end)
                self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
                self.assertEqual(sock.reads, 0, "need(end > REPLY_LIMIT) must not call recv()")

    def test_reader_need_exact_reply_limit_boundary_control(self):
        clock = tp.Clock()
        half = wt.REPLY_LIMIT // 2
        sock = _CountingScript(clock, [(b"a" * half, 0.0), (b"b" * (wt.REPLY_LIMIT - half), 0.0)])
        reader = wt._Reader(sock, 20.0, clock=clock)
        reader.need(wt.REPLY_LIMIT)
        self.assertEqual(len(reader.buf), wt.REPLY_LIMIT)
        self.assertEqual(sock.reads, 2)

        # Short close at exact REPLY_LIMIT still raises ENDED, never TOO_LARGE.
        clock2 = tp.Clock()
        sock2 = _CountingScript(clock2, [(b"a" * (wt.REPLY_LIMIT - 1), 0.0), (b"", 0.0)])
        reader2 = wt._Reader(sock2, 20.0, clock=clock2)
        with self.assertRaises(wt.Unknown) as caught:
            reader2.need(wt.REPLY_LIMIT)
        self.assertEqual(caught.exception.reason, wt.ENDED)

    def test_content_length_oversized_stalling_fails_immediately_with_too_large(self):
        prefix = b"HTTP/1.1 201 Created\r\nContent-Length: "
        # Compute exact off-by-one length so pos + length == REPLY_LIMIT + 1.
        probe = prefix + b"65500\r\n\r\n"
        off_by_one = wt.REPLY_LIMIT - len(probe) + 1
        assert len(str(off_by_one)) == 5

        lengths = (
            str(off_by_one).encode(),
            str(wt.REPLY_LIMIT).encode(),
            b"100000",
            b"999999999",
            b"9" * 20,
            b"9" * 5000,
        )
        for length_bytes in lengths:
            with self.subTest(length_len=len(length_bytes), sample=length_bytes[:16]):
                head = prefix + length_bytes + b"\r\n\r\n"
                clock = tp.Clock()
                sock = _CountingScript(clock, [(head, 0.0), (tp.NOTHING, 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
                self.assertEqual(sock.reads, 1, "must reject oversized Content-Length before waiting")

    def test_content_length_oversized_early_close_raises_too_large_not_ended(self):
        prefix = b"HTTP/1.1 201 Created\r\nContent-Length: "
        probe = prefix + b"65500\r\n\r\n"
        off_by_one = wt.REPLY_LIMIT - len(probe) + 1
        for length_bytes in (str(off_by_one).encode(), b"100000", b"999999999", b"9" * 20):
            with self.subTest(length=length_bytes):
                head = prefix + length_bytes + b"\r\n\r\n"
                clock = tp.Clock()
                sock = _CountingScript(clock, [(head, 0.0), (b"", 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
                self.assertEqual(sock.reads, 1)

    def test_content_length_negative_and_malformed_remain_malformed(self):
        for bad in (b"-1", b"-99999", b"+10", b"abc", b""):
            with self.subTest(bad=bad):
                head = b"HTTP/1.1 201 Created\r\nContent-Length: " + bad + b"\r\n\r\n"
                clock = tp.Clock()
                sock = _CountingScript(clock, [(head, 0.0), (tp.NOTHING, 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.MALFORMED)
                self.assertEqual(sock.reads, 1)

    def test_content_length_exact_reply_limit_boundary_control(self):
        prefix = b"HTTP/1.1 201 Created\r\nContent-Length: "
        probe = prefix + b"65500\r\n\r\n"
        exact_body_len = wt.REPLY_LIMIT - len(probe)
        assert len(str(exact_body_len)) == 5
        head = prefix + str(exact_body_len).encode() + b"\r\n\r\n"
        self.assertEqual(len(head) + exact_body_len, wt.REPLY_LIMIT)
        body = b"x" * exact_body_len

        reply, sock = _parse_counting([(head + body[:100], 0.0), (body[100:], 0.0), (tp.NOTHING, 0.0)])
        self.assertEqual(reply.status, 201)
        self.assertEqual(reply.body, body)
        self.assertEqual(sock.reads, 2)

        # Closing 1 byte short at exact REPLY_LIMIT raises ENDED, not TOO_LARGE.
        clock = tp.Clock()
        sock_short = _CountingScript(clock, [(head + body[:-1], 0.0), (b"", 0.0)])
        with self.assertRaises(wt.Unknown) as caught:
            wt._reply(wt._Reader(sock_short, 20.0, clock=clock))
        self.assertEqual(caught.exception.reason, wt.ENDED)

        # Leading zeros representing a small valid length succeed cleanly.
        reply_lz, _ = _parse_counting(
            [(b"HTTP/1.1 201 Created\r\nContent-Length: " + (b"0" * 10) + b"2\r\n\r\n{}", 0.0)]
        )
        self.assertEqual(reply_lz, wt.Reply(201, b"{}"))

    def test_chunked_oversized_stalling_fails_immediately_with_too_large(self):
        head = tp.HEAD_CHUNKED
        # Compute exact off-by-one chunk size where chunk + terminating 0\r\n\r\n
        # exceeds REPLY_LIMIT (pos + size + 2 + 5 == REPLY_LIMIT + 1), plus
        # pos + size + 2 == REPLY_LIMIT + 1.
        # 4-hex-digit size line is `xxxx\r\n` (6 bytes).
        pos_after_line = len(head) + 6
        off_by_one_with_term = wt.REPLY_LIMIT - pos_after_line - 2 - 5 + 1
        off_by_one_chunk = wt.REPLY_LIMIT - pos_after_line - 2 + 1
        off_term_hex = f"{off_by_one_with_term:04x}".encode()
        off_hex = f"{off_by_one_chunk:04x}".encode()
        assert len(off_term_hex) == 4 and len(off_hex) == 4

        for size_hex in (off_term_hex, off_hex, b"10000", b"20000", b"ffffffff", b"100000000", b"ffffffffffffffff"):
            with self.subTest(size_hex=size_hex):
                clock = tp.Clock()
                sock = _CountingScript(clock, [(head + size_hex + b"\r\n", 0.0), (tp.NOTHING, 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
                self.assertEqual(sock.reads, 1, "must reject oversized chunk before waiting")

    def test_chunked_oversized_early_close_raises_too_large_not_ended(self):
        head = tp.HEAD_CHUNKED
        for size_hex in (b"20000", b"ffffffff", b"ffffffffffffffff"):
            with self.subTest(size_hex=size_hex):
                clock = tp.Clock()
                sock = _CountingScript(clock, [(head + size_hex + b"\r\n", 0.0), (b"", 0.0)])
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
                self.assertEqual(sock.reads, 1)

    def test_chunked_second_chunk_cumulative_overflow_fails_immediately(self):
        first = b"4000\r\n" + (b"a" * 0x4000) + b"\r\n"
        # Second chunk asks for 0xd000 (> remaining room inside 64 KiB).
        second_head = b"d000\r\n"
        clock = tp.Clock()
        sock = _CountingScript(
            clock, [(tp.HEAD_CHUNKED + first + second_head, 0.0), (tp.NOTHING, 0.0)]
        )
        reader = wt._Reader(sock, 20.0, clock=clock)
        with self.assertRaises(wt.Unknown) as caught:
            wt._reply(reader)
        self.assertEqual(caught.exception.reason, wt.TOO_LARGE)
        self.assertEqual(sock.reads, 1)

    def test_chunked_malformed_sizes_remain_malformed(self):
        for bad in (b"0xffffffffffffffff", b"-1", b"-20000", b"xyz", b""):
            with self.subTest(bad=bad):
                clock = tp.Clock()
                sock = _CountingScript(
                    clock, [(tp.HEAD_CHUNKED + bad + b"\r\n", 0.0), (tp.NOTHING, 0.0)]
                )
                reader = wt._Reader(sock, 20.0, clock=clock)
                with self.assertRaises(wt.Unknown) as caught:
                    wt._reply(reader)
                self.assertEqual(caught.exception.reason, wt.MALFORMED)
                self.assertEqual(sock.reads, 1)

    def test_chunked_exact_reply_limit_boundary_control(self):
        head = tp.HEAD_CHUNKED
        # Total bytes = len(head) + len(size_line) + size + len(b"\r\n0\r\n\r\n") == REPLY_LIMIT.
        # 4 hex digits + "\r\n" = 6 bytes; trailing "\r\n0\r\n\r\n" = 7 bytes.
        payload_len = wt.REPLY_LIMIT - len(head) - 6 - 7
        size_hex = f"{payload_len:04x}".encode()
        assert len(size_hex) == 4
        payload = b"z" * payload_len
        wire = head + size_hex + b"\r\n" + payload + b"\r\n0\r\n\r\n"
        self.assertEqual(len(wire), wt.REPLY_LIMIT)

        reply, sock = _parse_counting([(wire[:500], 0.0), (wire[500:], 0.0), (tp.NOTHING, 0.0)])
        self.assertEqual(reply.status, 201)
        self.assertEqual(reply.body, payload)
        self.assertEqual(sock.reads, 2)

        # Leading zeros in chunk size parse cleanly.
        reply_lz, _ = _parse_counting([(head + (b"0" * 10) + b"2\r\n{}\r\n0\r\n\r\n", 0.0)])
        self.assertEqual(reply_lz, wt.Reply(201, b"{}"))

    def test_public_connection_exchange_fails_fast_on_stalling_and_closing_oversized_replies(self):
        req = b"POST /messages HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"

        # Case 1: stalling peer declaring Content-Length: 999999999 with a 20s deadline.
        clock1 = tp.Clock()
        sock1 = _CountingScript(
            clock1,
            [(b"HTTP/1.1 201 Created\r\nContent-Length: 999999999\r\n\r\n", 0.0), (tp.NOTHING, 0.0)],
        )
        started = time.monotonic()
        with self.assertRaises(wt.Unknown) as caught1:
            wt.Connection(sock1, started + 20.0).exchange(req)
        self.assertEqual(caught1.exception.reason, wt.TOO_LARGE)
        self.assertEqual(bytes(sock1.sent), req)
        self.assertEqual(sock1.reads, 1)

        # Case 2: early-closing peer declaring chunk ffffffff.
        clock2 = tp.Clock()
        sock2 = _CountingScript(
            clock2,
            [(b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\nffffffff\r\n", 0.0), (b"", 0.0)],
        )
        with self.assertRaises(wt.Unknown) as caught2:
            wt.Connection(sock2, time.monotonic() + 20.0).exchange(req)
        self.assertEqual(caught2.exception.reason, wt.TOO_LARGE)
        self.assertEqual(bytes(sock2.sent), req)
        self.assertEqual(sock2.reads, 1)


class AudienceDeltaProvenanceCoverageTests(unittest.TestCase):
    """#2544: `audience_delta` gates `provenance_changes` status and limitations on `reason_coverage`."""

    def _request_with_coverage(self, p_members, c_members, p_cov, c_cov, *,
                               p_complete="complete", c_complete="complete"):
        req = ad_fixture.fixture(0)
        all_members = sorted(set(p_members) | set(c_members))
        ad_fixture.put_set(req, "H", all_members)
        ad_fixture.put_set(req, "B", all_members)
        ad_fixture.put_set(req, "P", p_members, completeness=p_complete, coverage=p_cov)
        ad_fixture.put_set(req, "C", c_members, completeness=c_complete, coverage=c_cov)
        return req

    def test_complete_sets_with_incomplete_or_unknown_reason_coverage_overlapping(self):
        bad_pairs = (
            ("unknown", "declared-complete"),
            ("declared-complete", "unknown"),
            ("declared-partial", "declared-complete"),
            ("declared-complete", "declared-partial"),
            ("declared-partial", "declared-partial"),
            ("unknown", "unknown"),
        )
        for p_cov, c_cov in bad_pairs:
            with self.subTest(p_cov=p_cov, c_cov=c_cov):
                req = self._request_with_coverage(["f0001", "f0002"], ["f0002", "f0003"], p_cov, c_cov)
                res = ad.evaluate(req)
                self.assertEqual(res["delta"]["status"], "known")
                self.assertEqual(res["provenance_changes"]["status"], "not_evaluated")
                self.assertEqual(
                    tuple(res["provenance_changes"]["reasons"]),
                    ("incomplete-provenance-coverage",),
                )
                self.assertIn("incomplete-provenance-coverage", res["limitations"])

    def test_complete_sets_with_incomplete_or_unknown_reason_coverage_disjoint_and_empty(self):
        member_pairs = (
            (["f0001"], ["f0002"]),  # disjoint non-empty P and C
            ([], []),                # both empty
            (["f0001"], []),         # empty C
        )
        bad_pairs = (
            ("unknown", "declared-complete"),
            ("declared-complete", "unknown"),
            ("declared-partial", "declared-complete"),
            ("unknown", "unknown"),
        )
        for p_members, c_members in member_pairs:
            for p_cov, c_cov in bad_pairs:
                with self.subTest(p=p_members, c=c_members, p_cov=p_cov, c_cov=c_cov):
                    req = self._request_with_coverage(p_members, c_members, p_cov, c_cov)
                    res = ad.evaluate(req)
                    self.assertEqual(res["delta"]["status"], "known")
                    self.assertEqual(res["provenance_changes"]["status"], "not_evaluated")
                    self.assertEqual(
                        tuple(res["provenance_changes"]["reasons"]),
                        ("incomplete-provenance-coverage",),
                    )
                    self.assertIn("incomplete-provenance-coverage", res["limitations"])

    def test_declared_complete_coverage_still_returns_known_overlapping_and_disjoint(self):
        # Overlapping control.
        req_overlap = self._request_with_coverage(
            ["f0001", "f0002"], ["f0002", "f0003"], "declared-complete", "declared-complete"
        )
        res_overlap = ad.evaluate(req_overlap)
        self.assertEqual(res_overlap["provenance_changes"]["status"], "known")
        self.assertEqual(res_overlap["provenance_changes"]["members"]["f0002"]["value"], "equal")
        self.assertNotIn("incomplete-provenance-coverage", res_overlap["limitations"])

        # Disjoint control: declared-complete coverage with empty intersection IS known.
        req_disjoint = self._request_with_coverage(
            ["f0001"], ["f0002"], "declared-complete", "declared-complete"
        )
        res_disjoint = ad.evaluate(req_disjoint)
        self.assertEqual(res_disjoint["provenance_changes"]["status"], "known")
        self.assertEqual(dict(res_disjoint["provenance_changes"]["members"]), {})
        self.assertNotIn("incomplete-provenance-coverage", res_disjoint["limitations"])

    def test_partial_and_unknown_sets_preserve_honest_provenance_status(self):
        # Partial set C (coverage declared-partial) -> not_evaluated + limitation.
        for p_members, c_members in ((["f0001"], ["f0001"]), (["f0001"], ["f0002"])):
            with self.subTest(p=p_members, c=c_members):
                req = self._request_with_coverage(
                    p_members, c_members, "declared-complete", "declared-partial", c_complete="partial"
                )
                res = ad.evaluate(req)
                self.assertEqual(res["provenance_changes"]["status"], "not_evaluated")
                self.assertEqual(
                    tuple(res["provenance_changes"]["reasons"]),
                    ("incomplete-provenance-coverage",),
                )
                self.assertIn("incomplete-provenance-coverage", res["limitations"])
                self.assertIn("set-C-partial", res["limitations"])

        # Unknown set C -> unknown-provenance-universe preserved.
        req_unk = ad_fixture.fixture(2)
        ad_fixture.put_set(req_unk, "C", completeness="unknown")
        res_unk = ad.evaluate(req_unk)
        self.assertEqual(res_unk["provenance_changes"]["status"], "not_evaluated")
        self.assertEqual(
            tuple(res_unk["provenance_changes"]["reasons"]),
            ("unknown-provenance-universe",),
        )
        self.assertIn("unknown-provenance-universe", res_unk["limitations"])


class _SimulatedInvalidTextRepresentation(Exception):
    """Offline stand-in for psycopg.errors.InvalidTextRepresentation on ::uuid casts."""


class _LivingAudienceFakeConn:
    """In-memory connection double exercising `observe_standing_notices` without DB."""

    def __init__(self, notices: dict[str, tuple[str, str, object]],
                 snapshots: dict[str, tuple[str, object, str]] | None = None):
        self.notices = notices
        self.snapshots = snapshots or {}
        self.executed: list[tuple[str, tuple]] = []
        self.snapshot_queries: list[tuple[str, tuple]] = []
        self._rows: list[tuple] = []

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql, args=()):
        self.executed.append((sql, args))
        self._rows = []
        if sql == "SELECT spine.current_tenant()":
            self._rows = [(TENANT,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
        elif sql.startswith("SELECT notice_id FROM spine.notices"):
            self._rows = [(nid,) for nid in self.notices]
        elif "::uuid" in sql and "artifact->>'snapshot_id'" in sql:
            # Mirror PostgreSQL's cast behavior on the buggy SQL join.
            nid = args[1]
            card_id, approval_id, artifact = self.notices[nid]
            if isinstance(artifact, dict) and "snapshot_id" in artifact and artifact["snapshot_id"] is not None:
                raw_text = str(artifact["snapshot_id"])
                try:
                    norm = str(UUID(raw_text))
                except ValueError:
                    raise _SimulatedInvalidTextRepresentation(
                        f"invalid input syntax for type uuid: {raw_text!r}"
                    ) from None
                if norm in self.snapshots:
                    snap_id, seeds, criteria = self.snapshots[norm]
                    self._rows = [(card_id, approval_id, snap_id, seeds, criteria)]
            else:
                self._rows = []
        elif "FROM spine.notices n" in sql and "JOIN spine.approvals a" in sql:
            nid = args[1]
            if nid in self.notices:
                self._rows = [self.notices[nid]]
        elif "FROM spine.impact_snapshots" in sql:
            self.snapshot_queries.append((sql, args))
            snap_id = args[2]
            if snap_id in self.snapshots:
                self._rows = [self.snapshots[snap_id]]
        else:
            raise AssertionError(f"unexpected SQL in double: {sql}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class LivingAudienceUuidValidationTests(unittest.TestCase):
    """#2544: `living_audience._observe` validates `artifact['snapshot_id']` in Python."""

    def test_malformed_missing_and_non_dict_artifacts_classify_unobservable_without_sql_cast(self):
        from packages.spine.notify import living_audience as la

        bad_artifacts = (
            ("malformed_str", {"snapshot_id": "not-a-uuid"}),
            ("empty_str", {"snapshot_id": ""}),
            ("spaces_str", {"snapshot_id": "   "}),
            ("bad_hex", {"snapshot_id": "00000000-0000-4000-8000-00000000000g"}),
            ("missing_key", {}),
            ("null_value", {"snapshot_id": None}),
            ("int_value", {"snapshot_id": 12345}),
            ("bool_value", {"snapshot_id": True}),
            ("list_value", {"snapshot_id": [SNAPSHOT_OK]}),
            ("dict_value", {"snapshot_id": {"id": SNAPSHOT_OK}}),
            ("artifact_none", None),
            ("artifact_list", ["not-a-dict"]),
            ("artifact_str", "not-a-dict"),
            ("artifact_int", 42),
        )
        for label, artifact in bad_artifacts:
            with self.subTest(label=label):
                conn = _LivingAudienceFakeConn({NOTICE_BAD: (CARD, APPROVAL_BAD, artifact)})
                out = la.observe_standing_notices(conn, tenant_id=TENANT, now=FIXED_NOW)
                self.assertEqual(out["errors"], [], f"{label} fell into transient errors: {out}")
                self.assertEqual(
                    out["unobservable"],
                    [{"notice_id": NOTICE_BAD, "code": "invalid_snapshot_id"}],
                )
                self.assertEqual(
                    conn.snapshot_queries,
                    [],
                    f"{label} must not query spine.impact_snapshots before UUID validation",
                )
                for sql, _args in conn.executed:
                    self.assertNotIn("(a.artifact->>'snapshot_id')::uuid", sql)

    def test_valid_uuid_queries_snapshot_with_normalized_uuid_and_isolates_siblings(self):
        from packages.spine.notify import living_audience as la

        upper_uuid = SNAPSHOT_OK.upper()
        conn = _LivingAudienceFakeConn(
            notices={
                NOTICE_BAD: (CARD, APPROVAL_BAD, {"snapshot_id": "not-a-uuid"}),
                NOTICE_OK: (CARD, APPROVAL_OK, {"snapshot_id": upper_uuid}),
            },
            snapshots={
                SNAPSHOT_OK: (SNAPSHOT_OK, None, "v1"),
            },
        )
        out = la.observe_standing_notices(conn, tenant_id=TENANT, now=FIXED_NOW)
        self.assertEqual(out["observed"], 2)
        self.assertEqual(out["errors"], [])
        self.assertEqual(
            out["unobservable"],
            [
                {"notice_id": NOTICE_BAD, "code": "invalid_snapshot_id"},
                {"notice_id": NOTICE_OK, "code": "seeds_unrecorded"},
            ],
        )
        self.assertEqual(len(conn.snapshot_queries), 1)
        self.assertEqual(conn.snapshot_queries[0][1], (TENANT, CARD, SNAPSHOT_OK))


if __name__ == "__main__":
    unittest.main()
