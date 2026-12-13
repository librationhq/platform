"""#2352 offline contract and unit witnesses (zero-DB).

Proves both halves of the correction UUID matching cure without requiring a
live database (live PostgreSQL 18 + `spine_app` + FORCE RLS witnesses live in
`test_correction_uuid_match_pg.py`, kept separate so `road/suite.py` classifies
this module as `--no-database` and runs it in `road/check-fast`):

1. `notify/correction.py::issue_correction` validates and canonicalizes
   `corrects_event_id` and `corrects_notice_id` (uppercase, mixed-case, 32-hex,
   braced, whitespace-padded, and `uuid.UUID` objects) into lowercase
   hyphenated RFC 4122 text before both the existence queries and staging into
   `spine.event_staging.payload`, and rejects non-UUID / non-ASCII / wrong-type
   inputs cleanly with a value-free `ValueError` (never `TypeError` or DB
   `22P02`).
2. `api/app.py::_NOTICE_WORDS` matches pre-existing non-canonical staged rows
   (uppercase, mixed-case, 32-hex, braced hyphenated, braced 32-hex) without
   casting untrusted JSON text via `::uuid` (so malformed rows can never raise
   PostgreSQL `22P02` under any planner order) and without matching padded or
   malformed strings (preserving `test_notice_page_content_attack_r1.py:443`).
"""
from __future__ import annotations

import contextlib
import json
import re
import unittest
import uuid

from packages.spine.api import app as spine_app
from packages.spine.notify.correction import issue_correction

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "11111111-2222-4333-8444-555555555555"
EVENT_ID = "abcdef01-2345-4678-9abc-def012345678"
NOTICE_ID = "fedcba98-7654-4321-8fed-cba987654321"
OTHER_NOTICE_ID = "12345678-90ab-4cde-8f01-234567890abc"


class _PgUuidFakeCursor:
    """Minimal DB cursor simulating PostgreSQL `uuid` comparison semantics on
    `spine.events` / `spine.notices` and recording every executed statement and
    staged payload."""

    def __init__(self, conn):
        self._conn = conn
        self._one = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    @staticmethod
    def _pg_uuid_parse(value) -> uuid.UUID:
        if isinstance(value, uuid.UUID):
            return value
        if not isinstance(value, str):
            raise TypeError(f"cannot adapt {type(value).__name__} to uuid")
        text = value.strip()
        # PG uuid accepts 8-4-4-4-12, 32-hex, and braced forms (case-insensitive)
        if not re.fullmatch(
            r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}|[0-9a-fA-F]{32}|"
            r"\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}|\{[0-9a-fA-F]{32}\})",
            text,
        ):
            raise RuntimeError("simulated PG 22P02 InvalidTextRepresentation")
        return uuid.UUID(text)

    def execute(self, sql, params=()):
        self._conn.queries.append((sql, params))
        if "FROM spine.events" in sql:
            ev = self._pg_uuid_parse(params[0])
            self._one = (1,) if ev in self._conn.events else None
        elif "FROM spine.notices" in sql:
            nt = self._pg_uuid_parse(params[0])
            self._one = (1,) if nt in self._conn.notices else None
        elif "INSERT INTO spine.event_staging" in sql:
            self._conn.staged.append(json.loads(params[2]))
            self._one = None
        else:
            raise AssertionError(f"unexpected SQL: {sql}")

    def fetchone(self):
        return self._one


class _FakeConn:
    def __init__(self, *, events=(), notices=()):
        self.events = {uuid.UUID(e) for e in events}
        self.notices = {uuid.UUID(n) for n in notices}
        self.queries = []
        self.staged = []

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return _PgUuidFakeCursor(self)


def _extract_notice_words_regex(sql: str) -> re.Pattern[str]:
    """Extract the case-insensitive POSIX regex literal from `_NOTICE_WORDS`."""
    m = re.search(r"~\*\s*'([^']+)'", sql)
    if m is None:
        raise AssertionError(
            "_NOTICE_WORDS has no case-insensitive regex guard (~*) for "
            "non-canonical corrects_notice_id spellings"
        )
    pattern = m.group(1)
    # In PostgreSQL POSIX ARE, `^` and `$` match start/end of string only (not
    # before a trailing newline); Python's `\A...\Z` models that exact rule.
    if pattern.startswith("^"):
        pattern = r"\A" + pattern[1:]
    if pattern.endswith("$"):
        pattern = pattern[:-1] + r"\Z"
    return re.compile(pattern, re.IGNORECASE | re.ASCII)


def _simulate_notice_words_match(sql: str, payload, notice_id: str) -> bool:
    """Evaluate `_NOTICE_WORDS`'s `corrects_notice_id` predicate faithfully."""
    rx = _extract_notice_words_regex(sql)
    if not isinstance(payload, dict):
        return False
    val = payload.get("corrects_notice_id")
    if not isinstance(val, str):
        return False
    if rx.fullmatch(val) is None:
        return False
    normalized = val.translate(str.maketrans("", "", "-{}")).lower()
    return normalized == notice_id.replace("-", "")


class IssueCorrectionCanonicalizationTest(unittest.TestCase):
    """Side 1: `issue_correction()` must validate and canonicalize UUID refs."""

    def test_canonicalizes_all_accepted_uuid_representations(self):
        cases = [
            ("canonical", EVENT_ID, NOTICE_ID),
            ("uppercase", EVENT_ID.upper(), NOTICE_ID.upper()),
            ("mixed_case",
             "AbCdEf01-2345-4678-9aBc-DeF012345678",
             "FeDcBa98-7654-4321-8FeD-CbA987654321"),
            ("hex32_lower",
             EVENT_ID.replace("-", ""),
             NOTICE_ID.replace("-", "")),
            ("hex32_upper",
             EVENT_ID.replace("-", "").upper(),
             NOTICE_ID.replace("-", "").upper()),
            ("braced_hyphenated",
             f"{{{EVENT_ID.upper()}}}",
             f"{{{NOTICE_ID.upper()}}}"),
            ("braced_hex32",
             f"{{{EVENT_ID.replace('-', '')}}}",
             f"{{{NOTICE_ID.replace('-', '').upper()}}}"),
            ("whitespace_padded",
             f"  {EVENT_ID.upper()}  ",
             f"\t {NOTICE_ID} \n"),
            ("uuid_objects", uuid.UUID(EVENT_ID), uuid.UUID(NOTICE_ID)),
        ]
        for name, raw_ev, raw_notice in cases:
            with self.subTest(case=name):
                conn = _FakeConn(events=[EVENT_ID], notices=[NOTICE_ID])
                harm = issue_correction(
                    conn,
                    tenant_id=TENANT,
                    card_id=CARD,
                    corrects_event_id=raw_ev,
                    reason="the east stair notice sent residents the wrong way",
                    actor_ref="dean-rivera",
                    harmed_recipients=["member-okafor"],
                    corrects_notice_id=raw_notice,
                )
                self.assertTrue(harm)
                self.assertEqual(len(conn.staged), 1)
                staged = conn.staged[0]
                self.assertEqual(staged["corrects_event_id"], EVENT_ID)
                self.assertEqual(staged["corrects_notice_id"], NOTICE_ID)
                # SQL queries must also receive canonical lowercase strings
                self.assertEqual(conn.queries[0][1][0], EVENT_ID)
                self.assertEqual(conn.queries[1][1][0], NOTICE_ID)

    def test_omits_corrects_notice_id_when_none_and_canonicalizes_event(self):
        conn = _FakeConn(events=[EVENT_ID])
        harm = issue_correction(
            conn,
            tenant_id=TENANT,
            card_id=CARD,
            corrects_event_id=EVENT_ID.upper(),
            reason="typo in incident summary",
            actor_ref="ops-lead",
            corrects_notice_id=None,
        )
        self.assertFalse(harm)
        self.assertEqual(len(conn.staged), 1)
        self.assertEqual(conn.staged[0]["corrects_event_id"], EVENT_ID)
        self.assertNotIn("corrects_notice_id", conn.staged[0])
        self.assertEqual(len(conn.queries), 2)  # events SELECT + staging INSERT

    def test_rejects_invalid_uuid_inputs_with_value_free_value_error(self):
        bad_values = [
            ("empty", ""),
            ("blank", "   "),
            ("not_uuid", "not-a-uuid-at-all"),
            ("extra_suffix", f"{NOTICE_ID.replace('-', '')}extra"),
            ("unicode_digits", "\u0660" * 32),
            ("int", 12345),
            ("list", [NOTICE_ID]),
            ("dict", {"id": NOTICE_ID}),
            ("bool", True),
        ]
        for label, bad in bad_values:
            with self.subTest(field="corrects_event_id", case=label):
                conn = _FakeConn(events=[EVENT_ID], notices=[NOTICE_ID])
                with self.assertRaises(ValueError) as caught:
                    issue_correction(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrects_event_id=bad,
                        reason="correcting a record",
                        actor_ref="dean-rivera",
                    )
                if isinstance(bad, str) and bad.strip():
                    self.assertNotIn(bad.strip(), str(caught.exception))
                self.assertEqual(conn.queries, [], "must refuse before SQL")
                self.assertEqual(conn.staged, [])

            with self.subTest(field="corrects_notice_id", case=label):
                conn = _FakeConn(events=[EVENT_ID], notices=[NOTICE_ID])
                with self.assertRaises(ValueError) as caught:
                    issue_correction(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrects_event_id=EVENT_ID,
                        reason="correcting a notice",
                        actor_ref="dean-rivera",
                        corrects_notice_id=bad,
                    )
                if isinstance(bad, str) and bad.strip():
                    self.assertNotIn(bad.strip(), str(caught.exception))
                self.assertEqual(conn.queries, [], "must refuse before SQL")
                self.assertEqual(conn.staged, [])

        # None is invalid for corrects_event_id (required)
        conn = _FakeConn(events=[EVENT_ID])
        with self.assertRaises(ValueError):
            issue_correction(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                corrects_event_id=None,
                reason="correcting a record",
                actor_ref="dean-rivera",
            )
        self.assertEqual(conn.queries, [])

    def test_preserves_actor_and_reason_guard_precedence(self):
        conn = _FakeConn(events=[EVENT_ID])
        with self.assertRaises(ValueError) as caught:
            issue_correction(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                corrects_event_id="not-a-uuid",
                reason="a real reason",
                actor_ref="   ",
            )
        self.assertIn("never anonymous", str(caught.exception))
        with self.assertRaises(ValueError) as caught:
            issue_correction(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                corrects_event_id="not-a-uuid",
                reason="   ",
                actor_ref="dean-rivera",
            )
        self.assertIn("why the record is being corrected", str(caught.exception))


class NoticeWordsSqlContractTest(unittest.TestCase):
    """Side 2: `_NOTICE_WORDS` SQL must match non-canonical UUID shapes safely
    without ever casting untrusted JSON text via `::uuid`."""

    def test_sql_avoids_raw_text_equality_and_unsafe_uuid_cast(self):
        sql = " ".join(spine_app._NOTICE_WORDS.split())
        self.assertNotIn("= n.notice_id::text", sql)
        self.assertNotRegex(sql, r"::\s*uuid\b",
                            "_NOTICE_WORDS must never cast untrusted payload "
                            "text to ::uuid (22P02 risk under planner reorder)")
        self.assertIn("jsonb_typeof(s.payload) = 'object'", sql)
        self.assertIn("jsonb_typeof(s.payload->'corrects_notice_id') = 'string'",
                      sql)
        self.assertIn("replace(n.notice_id::text, '-', '')", sql)

    def test_sql_regex_matches_all_valid_non_canonical_uuid_shapes(self):
        sql = spine_app._NOTICE_WORDS
        positives = [
            ("canonical", NOTICE_ID),
            ("uppercase", NOTICE_ID.upper()),
            ("mixed_case", "FeDcBa98-7654-4321-8FeD-CbA987654321"),
            ("hex32_lower", NOTICE_ID.replace("-", "")),
            ("hex32_upper", NOTICE_ID.replace("-", "").upper()),
            ("braced_hyphenated_lower", f"{{{NOTICE_ID}}}"),
            ("braced_hyphenated_upper", f"{{{NOTICE_ID.upper()}}}"),
            ("braced_hex32_lower", f"{{{NOTICE_ID.replace('-', '')}}}"),
            ("braced_hex32_upper", f"{{{NOTICE_ID.replace('-', '').upper()}}}"),
        ]
        for name, raw in positives:
            with self.subTest(shape=name):
                self.assertTrue(
                    _simulate_notice_words_match(
                        sql, {"corrects_notice_id": raw}, NOTICE_ID),
                    f"expected {name} ({raw!r}) to match {NOTICE_ID}",
                )

    def test_sql_regex_rejects_padded_malformed_and_foreign_shapes(self):
        sql = spine_app._NOTICE_WORDS
        negatives = [
            ("other_notice", {"corrects_notice_id": OTHER_NOTICE_ID}),
            ("padded_spaces", {"corrects_notice_id": f" {NOTICE_ID} "}),
            ("trailing_newline", {"corrects_notice_id": f"{NOTICE_ID}\n"}),
            ("leading_newline", {"corrects_notice_id": f"\n{NOTICE_ID}"}),
            ("open_brace_only", {"corrects_notice_id": f"{{{NOTICE_ID}"}),
            ("close_brace_only", {"corrects_notice_id": f"{NOTICE_ID}}}"}),
            ("prefix_junk", {
                "corrects_notice_id": f"not-a-uuid-{NOTICE_ID.replace('-', '')}"
            }),
            ("suffix_junk", {
                "corrects_notice_id": f"{NOTICE_ID.replace('-', '')}extra"
            }),
            ("misplaced_hyphens", {
                "corrects_notice_id":
                    "fedc-ba987654-4321-8fed-cba9-87654321"
            }),
            ("sql_injection", {
                "corrects_notice_id":
                    f"x' OR s.card_id = n.card_id OR '{NOTICE_ID}'='"
            }),
            ("very_long", {"corrects_notice_id": "9" * 200000}),
            ("empty", {"corrects_notice_id": ""}),
            ("unicode_digits", {"corrects_notice_id": "\u0660" * 32}),
            ("json_array_value", {"corrects_notice_id": [NOTICE_ID]}),
            ("json_object_value", {"corrects_notice_id": {"id": NOTICE_ID}}),
            ("json_number_value", {"corrects_notice_id": 5}),
            ("json_null_value", {"corrects_notice_id": None}),
            ("wrong_key", {"notice_id": NOTICE_ID}),
            ("array_payload", ["x"]),
            ("string_payload", NOTICE_ID),
            ("number_payload", 5),
        ]
        for name, payload in negatives:
            with self.subTest(shape=name):
                self.assertFalse(
                    _simulate_notice_words_match(sql, payload, NOTICE_ID),
                    f"malformed/negative shape {name} must NOT match",
                )

    def test_notice_words_withholds_when_non_canonical_staged_row_matches(self):
        """Drive `_notice_words` through its public helper boundary using a
        fake cursor that evaluates `_NOTICE_WORDS` against staged payloads."""
        staged_rows = [
            ("st-malformed", {"corrects_notice_id": "not-a-uuid"}),
            ("st-padded", {"corrects_notice_id": f" {NOTICE_ID} "}),
            ("st-upper", {"corrects_notice_id": NOTICE_ID.upper()}),
        ]

        class _NoticeWordsCursor:
            def __init__(self):
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=()):
                if "synthetic FROM spine.tenants" in sql:
                    self._one = (True,)
                elif sql == spine_app._NOTICE_WORDS:
                    matched = [
                        sid for sid, payload in staged_rows
                        if _simulate_notice_words_match(sql, payload, NOTICE_ID)
                    ]
                    self._one = (
                        NOTICE_ID, False, {"rendered_body": "secret"},
                        b"\x00" * 32, "v1", "t1", {}, "line", matched,
                    )
                else:
                    raise AssertionError(f"unexpected SQL: {sql}")

            def fetchone(self):
                return self._one

        class _Conn:
            def cursor(self):
                return _NoticeWordsCursor()

        said = spine_app._notice_words(
            _Conn(), TENANT, "del-1", "notice_active", True)
        self.assertEqual(said.withheld, "corrected")
        self.assertIsNone(said.words)
        self.assertEqual(said.corrections, ("st-upper",))


if __name__ == "__main__":
    unittest.main()
