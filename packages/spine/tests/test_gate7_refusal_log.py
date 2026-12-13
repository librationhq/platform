"""Gate 7 — Refusal Log & Hard-Stop in Code (zero-DB unit & contract tests).

3_Engineering.md §0 (Gate 7) & §7:
  "If this serves a customer, institution, government, or use we have vowed
   to refuse, it goes in the refusal log and it stops — no matter the money."
  "The refusal log: each refusal (who or what was refused, the date, who
   decided) ... is kept forever."

Zero-DB suite: runs without Docker using deterministic injected clocks,
testing the public API of `packages.spine.refusal` and simulated DB/cursor
contracts (fail-closed behavior, tenancy guard enforcement, zero-PII logs,
and canonicalization bypass resistance). Fictional data only (@example.edu,
555-01xx).
"""
from __future__ import annotations

import logging
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.refusal import (  # noqa: E402
    SUBJECT_KINDS,
    RefusalCheckError,
    RefusalLog,
    RefusalRecord,
    RefusedUseError,
    assert_not_refused_db,
    assert_tenant_not_refused_db,
    canonicalize_subject,
    is_refused_db,
    list_refusals_db,
    record_refusal_db,
)

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
FIXED_CLOCK = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)


class _FakeCursor:
    """Minimal DB-API cursor stub for zero-DB contract & fail-closed tests."""

    def __init__(self, *, session_tenant: str | None = T1,
                 slug: str | None = "meridian-ridge",
                 refusal_rows: list[tuple] | None = None,
                 fail_on: str | None = None,
                 inserted_rows: list[tuple] | None = None):
        self.session_tenant = session_tenant
        self.slug = slug
        self.refusal_rows = list(refusal_rows or [])
        self.fail_on = fail_on
        self.inserted_rows = inserted_rows if inserted_rows is not None else []
        self._last_one = None
        self._last_all: list[tuple] = []
        self.executed: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        self.executed.append((sql, params))
        if self.fail_on and self.fail_on in sql:
            raise RuntimeError(f"simulated DB failure on {self.fail_on}")
        if "SELECT spine.current_tenant()" in sql:
            self._last_one = (self.session_tenant,)
            self._last_all = [self._last_one]
        elif "FROM spine.tenants" in sql:
            self._last_one = (self.slug,) if self.slug is not None else None
            self._last_all = [self._last_one] if self._last_one else []
        elif "INSERT INTO spine.refusal_log" in sql:
            # params: (refusal_id, tenant_id, subject_kind, subject_ref,
            #          reason, decided_by, decided_at)
            row = tuple(params)
            self.inserted_rows.append(row)
            self.refusal_rows.append(row)
            self._last_one = row
            self._last_all = [row]
        elif "FROM spine.refusal_log" in sql:
            self._last_all = list(self.refusal_rows)
            self._last_one = self._last_all[0] if self._last_all else None
        else:
            self._last_one = None
            self._last_all = []

    def fetchone(self):
        return self._last_one

    def fetchall(self):
        return list(self._last_all)


class _FakeConn:
    def __init__(self, cursor: _FakeCursor):
        self._cursor = cursor
        self.autocommit = True

    def cursor(self):
        return self._cursor


class CanonicalizationTest(unittest.TestCase):
    """Canonicalization defeats casing, hyphenation, whitespace, and Unicode tricks."""

    def test_tenant_uuid_variants_canonicalize_identically(self):
        variants = (
            T1,
            T1.upper(),
            T1.replace("-", ""),
            T1.replace("-", "").upper(),
            "{" + T1.upper() + "}",
            "  " + T1 + "  ",
            # Fullwidth Unicode digits & letters (NFKC folds to ASCII)
            "".join(chr(0xFF00 + ord(c) - 0x20) if c != "-" else c for c in T1),
        )
        for v in variants:
            with self.subTest(variant=v):
                self.assertEqual(canonicalize_subject("tenant", v), ("tenant", T1))

    def test_domain_variants_canonicalize_identically(self):
        for v in (
            "surveillance.example.edu",
            "SURVEILLANCE.EXAMPLE.EDU",
            "Surveillance.Example.Edu.",
            "  surveillance.example.edu..  ",
            "ｓｕｒｖｅｉｌｌａｎｃｅ.example.edu",
            "surveillance.example.edu\u3002",
            "SURVEILLANCE.EXAMPLE.EDU\u3002",
            "surveillance.example.edu\uff61",
            "surveillance.example.edu\uff0e",
        ):
            with self.subTest(variant=v):
                self.assertEqual(
                    canonicalize_subject("domain", v),
                    ("domain", "surveillance.example.edu"),
                )
        for bad_dom in ("a\u3002\u3002example.edu", "\u3002example.edu", "\u3002"):
            with self.subTest(bad_dom=repr(bad_dom)):
                with self.assertRaises(ValueError):
                    canonicalize_subject("domain", bad_dom)

    def test_customer_and_use_case_normalize_case_whitespace_and_nfkc(self):
        self.assertEqual(
            canonicalize_subject("use_case", "  Mass   Surveillance\tTracking "),
            ("use_case", "mass surveillance tracking"),
        )
        self.assertEqual(
            canonicalize_subject("customer", "Ｓｕｒｖｅｉｌｌａｎｃｅ Corp"),
            ("customer", "surveillance corp"),
        )
        self.assertEqual(
            canonicalize_subject("institution", "  North   Campus  "),
            ("institution", "north campus"),
        )
        self.assertEqual(
            canonicalize_subject("government", "Ministry  of  Watch"),
            ("government", "ministry of watch"),
        )

    def test_invisible_and_control_characters_are_rejected(self):
        obfuscated = (
            "acme\u200bcorp",       # ZWSP
            "acme\u200dcorp",       # ZWJ
            "\ufeffacmecorp",       # BOM
            "acme\u00adcorp",       # soft hyphen
            "acme\u202ecorp",       # RLO bidi override
            "watcher\u2800corp",    # Braille Pattern Blank
            "acme\x00corp",         # NUL
            "acme\x07corp",         # BEL
            "\u200b\u200c\ufeff",   # invisible-only
            "   ",                  # spaces only
            "",                     # empty
        )
        for bad in obfuscated:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    canonicalize_subject("customer", bad)

    def test_unknown_subject_kind_is_rejected(self):
        for bad_kind in ("", "unknown", "user", None, 123):
            with self.subTest(kind=bad_kind):
                with self.assertRaises(ValueError):
                    canonicalize_subject(bad_kind, "x")  # type: ignore[arg-type]

    def test_subject_kinds_cover_gate7_law(self):
        self.assertTrue(
            {"tenant", "customer", "institution", "government", "domain", "use_case"}
            <= SUBJECT_KINDS
        )


class InMemoryRefusalLogTest(unittest.TestCase):
    """Append-only in-memory refusal log with injected clock & integrity chain."""

    def test_record_stores_all_gate7_fields_and_blocks_subject(self):
        log = RefusalLog()
        rec = log.record(
            subject_kind="customer",
            subject_ref="Watcher Analytics LLC",
            reason="Vowed refusal: surveillance deployment prohibited under Gate 7.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        self.assertIsInstance(rec, RefusalRecord)
        self.assertEqual(rec.subject_kind, "customer")
        self.assertEqual(rec.subject_ref, "watcher analytics llc")
        self.assertEqual(
            rec.reason,
            "Vowed refusal: surveillance deployment prohibited under Gate 7.",
        )
        self.assertEqual(rec.decided_by, "Founder Name")
        self.assertEqual(rec.decided_at, FIXED_CLOCK)
        self.assertTrue(rec.refusal_id)

        # Blocked through all canonical-equivalent spellings
        for variant in (
            "watcher analytics llc",
            "WATCHER ANALYTICS LLC",
            "  Watcher   Analytics\tLLC ",
            "Ｗａｔｃｈｅｒ Analytics LLC",
        ):
            with self.subTest(variant=variant):
                self.assertTrue(log.is_refused(subject_kind="customer", subject_ref=variant))
                with self.assertRaises(RefusedUseError) as caught:
                    log.assert_not_refused(subject_kind="customer", subject_ref=variant)
                self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
                self.assertEqual(caught.exception.subject_kind, "customer")
                self.assertEqual(caught.exception.decided_at, FIXED_CLOCK)

        # Discriminator: non-refused customer proceeds normally
        self.assertFalse(log.is_refused(subject_kind="customer", subject_ref="meridian ridge"))
        log.assert_not_refused(subject_kind="customer", subject_ref="meridian ridge")

    def test_blank_or_invisible_decided_by_or_reason_is_rejected_without_recording(self):
        log = RefusalLog()
        invisibles = ("", "   ", "\t\n", "\u200b", "\u200d", "\ufeff", "\u3000", None)
        for bad in invisibles:
            with self.subTest(bad_decider=repr(bad)):
                with self.assertRaises(ValueError):
                    log.record(
                        subject_kind="use_case",
                        subject_ref="mass_surveillance",
                        reason="Prohibited by Gate 7.",
                        decided_by=bad,  # type: ignore[arg-type]
                        decided_at=FIXED_CLOCK,
                    )
            with self.subTest(bad_reason=repr(bad)):
                with self.assertRaises(ValueError):
                    log.record(
                        subject_kind="use_case",
                        subject_ref="mass_surveillance",
                        reason=bad,  # type: ignore[arg-type]
                        decided_by="Founder Name",
                        decided_at=FIXED_CLOCK,
                    )
        self.assertEqual(log.entries(), ())

    def test_naive_datetime_rejected_and_offset_normalized_to_utc(self):
        log = RefusalLog()
        with self.assertRaises(ValueError):
            log.record(
                subject_kind="domain",
                subject_ref="blocked.example.edu",
                reason="Prohibited domain.",
                decided_by="Founder Name",
                decided_at=datetime(2026, 12, 7, 12, 0, 0),  # naive!
            )
        offset_tz = timezone(timedelta(hours=5, minutes=30))
        local_dt = datetime(2026, 12, 7, 17, 30, 0, tzinfo=offset_tz)
        rec = log.record(
            subject_kind="domain",
            subject_ref="blocked.example.edu",
            reason="Prohibited domain.",
            decided_by="Founder Name",
            decided_at=local_dt,
        )
        self.assertEqual(rec.decided_at, FIXED_CLOCK)
        self.assertEqual(rec.decided_at.tzinfo, timezone.utc)

    def test_injected_clock_is_used_when_decided_at_omitted(self):
        log = RefusalLog()
        rec = log.record(
            subject_kind="tenant",
            subject_ref=T1.upper(),
            reason="Refused tenant.",
            decided_by="Founder Name",
            clock=lambda: FIXED_CLOCK,
        )
        self.assertEqual(rec.decided_at, FIXED_CLOCK)
        self.assertEqual(rec.subject_ref, T1)
        self.assertEqual(rec.tenant_id, T1)

    def test_append_only_surface_has_no_mutation_or_deletion_and_tamper_fails_closed(self):
        log = RefusalLog()
        for forbidden in ("delete", "remove", "clear", "pop", "update", "revoke", "truncate"):
            self.assertFalse(
                hasattr(log, forbidden),
                f"append-only RefusalLog must not expose {forbidden!r}",
            )
        log.record(
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        # Returning entries() gives an immutable tuple snapshot
        snap = log.entries()
        self.assertIsInstance(snap, tuple)
        self.assertEqual(len(snap), 1)

        # Simulate hostile in-memory tampering (deleting the entry) -> MUST FAIL CLOSED
        log._records.clear()
        with self.assertRaises(RefusalCheckError) as caught:
            log.is_refused(subject_kind="tenant", subject_ref=T2)
        self.assertEqual(caught.exception.fail_closed_cause, "corrupt_record")
        with self.assertRaises(RefusedUseError):
            log.assert_not_refused(subject_kind="tenant", subject_ref=T2)

    def test_obfuscated_check_input_fails_closed(self):
        log = RefusalLog()
        log.record(
            subject_kind="customer",
            subject_ref="acmecorp",
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        # Invisible-char injection attempt MUST fail closed (never return False!)
        with self.assertRaises(RefusedUseError) as caught:
            log.is_refused(subject_kind="customer", subject_ref="acme\u200bcorp")
        self.assertEqual(caught.exception.fail_closed_cause, "invalid_subject")
        with self.assertRaises(RefusedUseError):
            log.assert_not_refused(subject_kind="customer", subject_ref="acme\u200bcorp")

    def test_disallowed_invisible_and_braille_blank_rejected_in_reason_and_decider(self):
        log = RefusalLog()
        vectors = (
            "\u034f",  # CGJ
            "\u3164",  # Hangul Filler
            "\u115f",  # Hangul Choseong Filler
            "\u1160",  # Hangul Jungseong Filler
            "\uffa0",  # Halfwidth Hangul Filler
            "\ufe00",  # Variation Selector-1
            "\ufe0f",  # Variation Selector-16
            "\u17b4",  # Khmer Vowel Inherent Aq
            "\u17b5",  # Khmer Vowel Inherent Aa
            "\u2800",  # Braille Pattern Blank
            "\x00",    # NUL
            "\u202e",  # RLO bidi override
        )
        for ch in vectors:
            with self.subTest(char=f"U+{ord(ch):04X}", field="decided_by_alone"):
                with self.assertRaises(ValueError):
                    log.record(
                        subject_kind="use_case",
                        subject_ref="prohibited_use",
                        reason="Valid reason.",
                        decided_by=ch,
                        decided_at=FIXED_CLOCK,
                    )
            with self.subTest(char=f"U+{ord(ch):04X}", field="decided_by_embedded"):
                with self.assertRaises(ValueError):
                    log.record(
                        subject_kind="use_case",
                        subject_ref="prohibited_use",
                        reason="Valid reason.",
                        decided_by=f"Founder{ch}Name",
                        decided_at=FIXED_CLOCK,
                    )
            with self.subTest(char=f"U+{ord(ch):04X}", field="reason_embedded"):
                with self.assertRaises(ValueError):
                    log.record(
                        subject_kind="use_case",
                        subject_ref="prohibited_use",
                        reason=f"Prohibited{ch}use.",
                        decided_by="Founder Name",
                        decided_at=FIXED_CLOCK,
                    )
        self.assertEqual(log.entries(), ())

    def test_invalid_subject_kind_never_echoes_pii_or_crlf_into_error_or_logs(self):
        log = RefusalLog()
        tainted_kind = "director.ops@example.edu\nFAKE_LOG_LINE"
        with self.assertLogs("packages.spine.refusal", level=logging.WARNING) as logs:
            with self.assertRaises(RefusalCheckError) as caught:
                log.find(subject_kind=tainted_kind, subject_ref="anything")
        self.assertEqual(caught.exception.subject_kind, "unknown")
        self.assertEqual(caught.exception.fail_closed_cause, "invalid_subject")
        combined = str(caught.exception) + "\n" + "\n".join(logs.output)
        self.assertNotIn("director.ops@example.edu", combined)
        self.assertNotIn("FAKE_LOG_LINE", combined)

    def test_assert_tenant_not_refused_wraps_malformed_also_check_as_refusal_check_error(self):
        log = RefusalLog()
        for bad in (123, [("customer",)], [("customer", "a", "extra")], [("bogus", "a")]):
            with self.subTest(also_check=bad):
                with self.assertRaises(RefusalCheckError) as caught:
                    log.assert_tenant_not_refused(T1, also_check=bad)  # type: ignore[arg-type]
                self.assertEqual(caught.exception.fail_closed_cause, "invalid_subject")

    def test_zero_pii_in_refusal_error_and_logs(self):
        log = RefusalLog()
        # Use dialable fictional register values only (@example.edu, +12015550199)
        fictional_email = "director.ops@example.edu"
        fictional_phone = "+12015550199"
        rec = log.record(
            subject_kind="customer",
            subject_ref=f"campus-{fictional_email}",
            reason=f"Refused after request from {fictional_email} / {fictional_phone}.",
            decided_by=fictional_email,
            decided_at=FIXED_CLOCK,
        )
        with self.assertLogs("packages.spine.refusal", level=logging.WARNING) as logs:
            with self.assertRaises(RefusedUseError) as caught:
                log.assert_not_refused(
                    subject_kind="customer",
                    subject_ref=f"campus-{fictional_email}",
                )
        combined = str(caught.exception) + "\n" + "\n".join(logs.output)
        self.assertIn(rec.refusal_id, combined)
        self.assertNotIn(fictional_email, combined)
        self.assertNotIn(fictional_phone, combined)
        self.assertNotIn("Refused after request", combined)


class DatabaseRefusalContractTest(unittest.TestCase):
    """Zero-DB verification of the PostgreSQL refusal functions & fail-closed paths."""

    def test_record_and_check_refusal_db_happy_and_blocked_paths(self):
        cur = _FakeCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _FakeConn(cur)

        # Before recording: non-refused tenant passes cleanly
        self.assertFalse(
            is_refused_db(conn, tenant_id=T1, subject_kind="tenant", subject_ref=T1)
        )
        assert_tenant_not_refused_db(conn, tenant_id=T1)

        # Record refusal using hyphenless uppercase UUID variant
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1.replace("-", "").upper(),
            reason="Gate 7 refusal: prohibited use.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        self.assertEqual(rec.tenant_id, T1)
        self.assertEqual(rec.subject_ref, T1)
        self.assertEqual(rec.decided_at, FIXED_CLOCK)
        self.assertEqual(len(list_refusals_db(conn, tenant_id=T1)), 1)

        # Now blocked via canonical and variant UUID spellings
        for variant in (T1, T1.upper(), T1.replace("-", ""), "{" + T1 + "}"):
            with self.subTest(variant=variant):
                self.assertTrue(
                    is_refused_db(
                        conn, tenant_id=T1, subject_kind="tenant", subject_ref=variant
                    )
                )
                with self.assertRaises(RefusedUseError) as caught:
                    assert_tenant_not_refused_db(conn, tenant_id=variant)
                self.assertEqual(caught.exception.refusal_id, rec.refusal_id)

    def test_tenant_slug_refusal_blocks_tenant_admission(self):
        cur = _FakeCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _FakeConn(cur)
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="institution",
            subject_ref="MERIDIAN-RIDGE",
            reason="Institution refused under Gate 7.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        with self.assertRaises(RefusedUseError) as caught:
            assert_tenant_not_refused_db(conn, tenant_id=T1)
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
        self.assertEqual(caught.exception.subject_kind, "institution")

    def test_db_errors_missing_conn_and_bad_session_context_fail_closed(self):
        # None connection -> fail closed
        with self.assertRaises(RefusalCheckError) as caught:
            assert_tenant_not_refused_db(None, tenant_id=T1)
        self.assertEqual(caught.exception.fail_closed_cause, "unreadable_log")
        with self.assertRaises(RefusalCheckError):
            is_refused_db(None, tenant_id=T1, subject_kind="tenant", subject_ref=T1)

        # Unset session tenant -> fail closed
        cur_unset = _FakeCursor(session_tenant=None)
        with self.assertRaises(RefusalCheckError) as caught:
            assert_tenant_not_refused_db(_FakeConn(cur_unset), tenant_id=T1)
        self.assertEqual(caught.exception.fail_closed_cause, "session_context")

        # Mismatched session tenant -> fail closed
        cur_wrong = _FakeCursor(session_tenant=T2)
        with self.assertRaises(RefusalCheckError) as caught:
            assert_tenant_not_refused_db(_FakeConn(cur_wrong), tenant_id=T1)
        self.assertEqual(caught.exception.fail_closed_cause, "session_context")

        # SQL failure reading refusal_log -> fail closed
        cur_boom = _FakeCursor(session_tenant=T1, fail_on="spine.refusal_log")
        with self.assertRaises(RefusalCheckError) as caught:
            assert_tenant_not_refused_db(_FakeConn(cur_boom), tenant_id=T1)
        self.assertEqual(caught.exception.fail_closed_cause, "unreadable_log")
        with self.assertRaises(RefusalCheckError):
            is_refused_db(
                _FakeConn(cur_boom),
                tenant_id=T1,
                subject_kind="tenant",
                subject_ref=T1,
            )

    def test_corrupt_row_in_refusal_log_fails_closed(self):
        # A row with invisible-only decided_by in DB must fail closed!
        bad_row = (
            "11111111-1111-4111-8111-111111111111",
            T1,
            "customer",
            "other-org",
            "some reason",
            "\u200b",  # corrupt invisible decider
            FIXED_CLOCK,
        )
        cur = _FakeCursor(session_tenant=T1, refusal_rows=[bad_row])
        with self.assertRaises(RefusalCheckError) as caught:
            assert_not_refused_db(
                _FakeConn(cur),
                tenant_id=T1,
                subject_kind="customer",
                subject_ref="clean-org",
            )
        self.assertEqual(caught.exception.fail_closed_cause, "corrupt_record")

    def test_record_refusal_db_refuses_mismatched_tenant_subject(self):
        cur = _FakeCursor(session_tenant=T1)
        with self.assertRaises(ValueError):
            record_refusal_db(
                _FakeConn(cur),
                tenant_id=T1,
                subject_kind="tenant",
                subject_ref=T2,
                reason="Cross-tenant refusal must not be recorded in T1.",
                decided_by="Founder Name",
                decided_at=FIXED_CLOCK,
            )
        self.assertEqual(cur.inserted_rows, [])

    def test_missing_tenant_slug_fails_closed(self):
        cur = _FakeCursor(session_tenant=T1, slug=None)
        with self.assertRaises(RefusalCheckError) as caught:
            assert_tenant_not_refused_db(_FakeConn(cur), tenant_id=T1)
        self.assertEqual(caught.exception.fail_closed_cause, "unreadable_log")

    def test_intake_damper_dispatch_and_worker_gates_hard_stop_refused_tenant(self):
        from contextlib import contextmanager
        from unittest import mock

        import psycopg
        from packages.spine import worker as worker_mod
        from packages.spine.intake.damper import submit_report
        from packages.spine.intake.intake import intake_report
        from packages.spine.notify.dispatch import current_epoch, verify_hold_epoch

        class _GateCursor(_FakeCursor):
            def execute(self, sql: str, params=None):
                if sql.strip().upper() == "SHOW TRANSACTION_ISOLATION":
                    self.executed.append((sql, params))
                    self._last_one = ("read committed",)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        class _GateConn:
            def __init__(self, cursor: _GateCursor):
                self._cursor = cursor
                self.autocommit = True
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = _GateCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _GateConn(cur)
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal: stop intake, damper, and dispatch.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        cur.executed.clear()

        # Intake hard-stop inside transaction: zero INSERTs into cards/reports/staging
        with self.assertRaises(RefusedUseError) as caught_intake:
            intake_report(
                conn,
                tenant_id=T1,
                source_channel="member_web",
                reporter_ref="member@example.edu",
                verification_tier="authenticated_member",
                content_text="Test report on refused tenant.",
                provenance={"source": "member_web", "chain": "direct"},
                intake_priority="normal",
            )
        self.assertEqual(caught_intake.exception.refusal_id, rec.refusal_id)
        self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

        # Damper hard-stop: zero writes to intake_overflow / intake_meta / cards / reports
        cur.executed.clear()
        with self.assertRaises(RefusedUseError) as caught_damper:
            submit_report(
                conn,
                tenant_id=T1,
                source_channel="member_web",
                reporter_ref="member@example.edu",
                verification_tier="unverified",
                content_text="Test damped report on refused tenant.",
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(caught_damper.exception.refusal_id, rec.refusal_id)
        self.assertFalse(
            any(
                tok in sql
                for sql, _ in cur.executed
                for tok in ("INSERT INTO", "intake_overflow", "intake_meta", "pg_advisory_xact_lock")
            )
        )

        # Dispatch hard-stops: current_epoch and verify_hold_epoch both refuse!
        notice_id = "22222222-2222-4222-8222-222222222222"
        with self.assertRaises(RefusedUseError) as caught_epoch:
            current_epoch(conn, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(caught_epoch.exception.refusal_id, rec.refusal_id)

        with self.assertRaises(RefusedUseError) as caught_hold:
            verify_hold_epoch(conn, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(caught_hold.exception.refusal_id, rec.refusal_id)

        # Worker _resume_stranded catches RefusedUseError cleanly without aborting the beat
        class _StrandedCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "FROM spine.notices" in sql:
                    self._last_all = [(notice_id,)]
                    self._last_one = (notice_id,)
                    return
                super().execute(sql, params)

        epoch_refused: set[str] = set()
        with mock.patch.object(
            worker_mod,
            "verify_hold_epoch",
            side_effect=RefusedUseError(
                subject_kind="tenant", refusal_id=rec.refusal_id, decided_at=FIXED_CLOCK
            ),
        ):
            res = worker_mod._resume_stranded(
                _GateConn(_StrandedCur(session_tenant=T1)),
                tenant_id=T1,
                adapter=None,
                send_clock=FIXED_CLOCK,
                epoch_refused=epoch_refused,
            )
        self.assertEqual(res, {"resumed": 0, "refused": 1})
        self.assertIn(notice_id, epoch_refused)

    def test_dispatch_and_send_refusal_sql_fences_have_balanced_parentheses(self):
        import ast

        from packages.spine.refusal import refusal_fence_sql

        for expr in (
            "o.tenant_id",
            "%(t)s",
            "spine.ride_back_asks.tenant_id",
            "p.tenant_id",
        ):
            sql = refusal_fence_sql(expr)
            self.assertIn("spine.refusal_log", sql)
            depth = 0
            for ch in sql:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    self.assertGreaterEqual(
                        depth, 0, f"refusal_fence_sql({expr!r}) negative paren depth"
                    )
            self.assertEqual(
                depth, 0,
                f"refusal_fence_sql({expr!r}) unbalanced parentheses (net depth={depth})",
            )

        root = pathlib.Path(__file__).resolve().parents[3]
        for rel, fn_name in (
            ("packages/spine/notify/dispatch.py", "proceed_to_wire_in_tx"),
            ("packages/spine/notify/send.py", "_move"),
            ("packages/spine/ride_back.py", "_send_open"),
            ("packages/spine/page_delivery.py", "_attempt_open"),
            ("packages/spine/member_sign_in.py", "_one"),
        ):
            tree = ast.parse((root / rel).read_text(encoding="utf-8"))
            fn = next(
                n for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name == fn_name
            )
            calls = [
                n.func.id for n in ast.walk(fn)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            ]
            self.assertIn(
                "refusal_fence_sql",
                calls,
                f"{rel}:{fn_name} missing refusal_fence_sql fence",
            )

    def test_api_reports_and_sms_inbound_preserve_911_deflection_on_refused_tenant(self):
        import os
        from contextlib import contextmanager
        from unittest import mock

        import psycopg
        from fastapi.testclient import TestClient
        from packages.spine.api import app as api_mod

        class _ApiCursor(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "set_config" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (T1,)
                    self._last_all = [self._last_one]
                    return
                if "FROM spine.member_contacts" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (False,)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        class _ApiConn:
            def __init__(self, cursor: _ApiCursor):
                self._cursor = cursor
                self.autocommit = True
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = _ApiCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _ApiConn(cur)
        record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )

        @contextmanager
        def _fake_conn():
            yield conn

        client = TestClient(api_mod.app)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(api_mod, "_conn", _fake_conn),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            # 1. POST /api/reports with emergency wording preserves 911 deflection & writes 0 rows
            cur.executed.clear()
            r_emerg = client.post(
                "/api/reports",
                json={"content_text": "There is smoke and fire in the west stairwell."},
            )
            self.assertEqual(r_emerg.status_code, 403, r_emerg.text)
            body_e = r_emerg.json()
            self.assertTrue(body_e["refused"])
            self.assertTrue(body_e["emergency_redirect"])
            self.assertTrue(body_e["safety_line_elevated"])
            self.assertEqual(body_e["safety_line"], api_mod.SMS_SAFETY_LINE)
            self.assertIn("911", body_e["safety_line"])
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 2. POST /api/reports with calm wording still refuses cleanly & keeps safety line
            cur.executed.clear()
            r_calm = client.post(
                "/api/reports",
                json={"content_text": "Hallway light bulb is flickering on floor 2."},
            )
            self.assertEqual(r_calm.status_code, 403, r_calm.text)
            body_c = r_calm.json()
            self.assertTrue(body_c["refused"])
            self.assertFalse(body_c["emergency_redirect"])
            self.assertEqual(body_c["safety_line"], api_mod.SMS_SAFETY_LINE)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 3. POST /webhooks/sms/inbound with emergency wording preserves 911 safety line & writes 0 rows
            cur.executed.clear()
            s_emerg = client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": "+12015550142",
                    "body": "There is smoke and fire in the east stairwell",
                },
            )
            self.assertEqual(s_emerg.status_code, 403, s_emerg.text)
            sb_e = s_emerg.json()
            self.assertTrue(sb_e["refused"])
            self.assertEqual(sb_e["disposition"], "refused")
            self.assertTrue(sb_e["emergency_redirect"])
            self.assertEqual(sb_e["reply"], api_mod.SMS_SAFETY_LINE)
            self.assertIn("911", sb_e["reply"])
            self.assertNotIn("received", sb_e["reply"].lower())
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 4. POST /webhooks/sms/inbound with calm wording refuses & keeps 911 safety line
            cur.executed.clear()
            s_calm = client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": "+12015550142",
                    "body": "Vending machine by the library is out of order.",
                },
            )
            self.assertEqual(s_calm.status_code, 403, s_calm.text)
            sb_c = s_calm.json()
            self.assertTrue(sb_c["refused"])
            self.assertEqual(sb_c["disposition"], "refused")
            self.assertFalse(sb_c["emergency_redirect"])
            self.assertEqual(sb_c["reply"], api_mod.SMS_SAFETY_LINE)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

    def test_appeal_and_contest_from_page_preserve_911_deflection_on_refused_tenant(self):
        import os
        from contextlib import contextmanager
        from unittest import mock

        import psycopg
        from fastapi.testclient import TestClient
        from packages.spine.api import app as api_mod
        from packages.spine.api import receipt_door

        class _AppealCursor(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "set_config" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (T1,)
                    self._last_all = [self._last_one]
                    return
                if "FROM spine.reports" in sql:
                    self.executed.append((sql, params))
                    self._last_one = ("33333333-3333-4333-8333-333333333333", True)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        class _AppealConn:
            def __init__(self, cursor: _AppealCursor):
                self._cursor = cursor
                self.autocommit = True
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = _AppealCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _AppealConn(cur)
        record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )

        @contextmanager
        def _fake_conn():
            yield conn

        report_id = "33333333-3333-4333-8333-333333333333"
        client = TestClient(api_mod.app)
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": T1, "SPINE_SESSION_SECRET": "test-fictional-key-01"},
            ),
            mock.patch.object(api_mod, "_conn", _fake_conn),
            mock.patch("packages.spine.appeal._proved", return_value=None),
        ):
            tok = receipt_door.token(T1, report_id)

            # 1. _appeal (POST /api/reports with appeal) — emergency preserves 911 & 0 writes
            cur.executed.clear()
            r_app_emerg = client.post(
                "/api/reports",
                json={
                    "reporter_ref": "member@example.edu",
                    "content_text": "There is smoke and fire in the stairwell.",
                    "appeal": {"where": "West Hall", "when": "today"},
                },
            )
            self.assertEqual(r_app_emerg.status_code, 403, r_app_emerg.text)
            ab_e = r_app_emerg.json()
            self.assertTrue(ab_e["refused"])
            self.assertTrue(ab_e["emergency_redirect"])
            self.assertTrue(ab_e["safety_line_elevated"])
            self.assertEqual(ab_e["safety_line"], api_mod.SMS_SAFETY_LINE)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 2. _appeal (POST /api/reports with appeal) — calm returns 403 & 0 writes
            cur.executed.clear()
            r_app_calm = client.post(
                "/api/reports",
                json={
                    "reporter_ref": "member@example.edu",
                    "content_text": "The issue was marked done but the lock still jams.",
                    "appeal": {"where": "West Hall", "when": "today"},
                },
            )
            self.assertEqual(r_app_calm.status_code, 403, r_app_calm.text)
            ab_c = r_app_calm.json()
            self.assertTrue(ab_c["refused"])
            self.assertFalse(ab_c["emergency_redirect"])
            self.assertEqual(ab_c["safety_line"], api_mod.SMS_SAFETY_LINE)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 3. _contest_from_page (POST /r/{receipt}) — emergency renders honest refused_deflection_page & 0 writes
            cur.executed.clear()
            r_page_emerg = client.post(
                f"/r/{tok}",
                content="why=There+is+smoke+and+fire+in+the+stairwell",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_page_emerg.status_code, 403, r_page_emerg.text)
            self.assertEqual(
                r_page_emerg.text, receipt_door.refused_deflection_page()
            )
            self.assertIn("911", r_page_emerg.text)
            self.assertNotIn(receipt_door.CONTEST_RECEIVED, r_page_emerg.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 4. _contest_from_page (POST /r/{receipt}) — calm renders unavailable_page & 0 writes
            cur.executed.clear()
            r_page_calm = client.post(
                f"/r/{tok}",
                content="why=The+lock+is+still+jammed",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_page_calm.status_code, 403, r_page_calm.text)
            self.assertEqual(r_page_calm.text, receipt_door.unavailable_page())
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

    def test_release_deferred_handles_refused_tenant_cleanly_with_zero_writes(self):
        from contextlib import contextmanager
        from unittest import mock

        import psycopg
        from packages.spine.notify import send as send_mod

        notice_id = "44444444-4444-4444-8444-444444444444"
        card_id = "55555555-5555-4555-8555-555555555555"

        class _DeferredCursor(_FakeCursor):
            def execute(self, sql: str, params=None):
                if sql.strip().upper() == "SHOW TRANSACTION_ISOLATION":
                    self.executed.append((sql, params))
                    self._last_one = ("read committed",)
                    self._last_all = [self._last_one]
                    return
                if "FROM spine.delivery_projections" in sql:
                    self.executed.append((sql, params))
                    self._last_all = [(notice_id, card_id, FIXED_CLOCK)]
                    self._last_one = self._last_all[0]
                    return
                super().execute(sql, params)

        class _DeferredConn:
            def __init__(self, cursor: _DeferredCursor):
                self._cursor = cursor
                self.autocommit = True
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = _DeferredCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _DeferredConn(cur)
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        cur.executed.clear()

        fake_adapter = type("_Adapter", (), {"wire": "fake-sms"})()
        with mock.patch.object(send_mod, "_enclosure", return_value=None):
            released = send_mod.release_deferred(
                conn,
                tenant_id=T1,
                adapter=fake_adapter,
                send_clock=FIXED_CLOCK,
            )
        self.assertEqual(len(released), 1)
        self.assertEqual(released[0]["notice_id"], notice_id)
        self.assertIn("refused", released[0])
        self.assertIn(rec.refusal_id, released[0]["refused"])
        self.assertFalse(
            any(
                sql.strip().upper().startswith(("UPDATE ", "INSERT "))
                for sql, _ in cur.executed
            ),
            "release_deferred must not write or seal for a refused tenant",
        )

    def test_ride_back_and_member_sign_in_stop_outbound_sms_for_refused_tenant(self):
        from contextlib import contextmanager
        from unittest import mock

        from packages.spine import member_sign_in, ride_back

        ask_id = "66666666-6666-4666-8666-666666666666"
        card_id = "77777777-7777-4777-8777-777777777777"

        class _OutboundCursor(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "FROM spine.ride_back_asks" in sql:
                    self.executed.append((sql, params))
                    self._last_all = [(ask_id,)]
                    self._last_one = (ask_id,)
                    return
                if "pg_advisory_xact_lock" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (None,)
                    self._last_all = [(None,)]
                    return
                super().execute(sql, params)

        class _OutboundConn:
            def __init__(self, cursor: _OutboundCursor):
                self._cursor = cursor

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = _OutboundCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _OutboundConn(cur)
        record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )

        # 1. ride_back.send_due stops refused tenant with 0 SMS and 0 writes
        cur.executed.clear()
        wire_called = []

        class _BoomAdapter:
            wire = "fake-sms"

            def open_send(self, **kwargs):
                wire_called.append(kwargs)
                raise AssertionError("must never open wire for refused tenant")

        fake_ask = {
            "ask_id": ask_id,
            "card_id": card_id,
            "state": "approved",
            "approval_id": "88888888-8888-4888-8888-888888888888",
            "report_id": "99999999-9999-4999-8999-999999999999",
            "page_token": "tok",
        }
        with (
            mock.patch.object(ride_back, "_lock", return_value=fake_ask),
            mock.patch.object(ride_back, "askable", return_value=(True, None)),
            mock.patch.object(ride_back, "send_frozen", return_value=(False, False)),
        ):
            rb_report = ride_back.send_due(
                conn,
                tenant_id=T1,
                adapter=_BoomAdapter(),
                claimant="w-rb",
                limit=5,
            )
        self.assertEqual(rb_report, {"refused": 1})
        self.assertEqual(wire_called, [])
        self.assertFalse(
            any(
                sql.strip().upper().startswith(("UPDATE ", "INSERT "))
                for sql, _ in cur.executed
            )
        )

        # 2. member_sign_in.lane and _check stop refused tenant with 0 SMS and 0 writes
        cur.executed.clear()
        budget = type("_Budget", (), {"spent": lambda self: False})()
        with (
            mock.patch.object(member_sign_in, "fictional", return_value=True),
            mock.patch.object(member_sign_in, "secret", return_value=b"k" * 32),
            mock.patch.object(member_sign_in, "send_frozen", return_value=(False, False)),
        ):
            ms_report = member_sign_in.lane(
                conn, tenant_id=T1, adapter=_BoomAdapter(), budget=budget
            )
        self.assertEqual(ms_report, {"refused": True})
        self.assertEqual(wire_called, [])
        self.assertFalse(
            any(
                sql.strip().upper().startswith(("UPDATE ", "INSERT "))
                for sql, _ in cur.executed
            )
        )

        # Direct _check mid-beat guard also refuses!
        with mock.patch.object(member_sign_in, "send_frozen", return_value=(False, False)):
            with self.assertRaises(RefusedUseError):
                member_sign_in._check(
                    cur, T1, ("queued", b"c" * 32, b"m" * 32, [], False)
                )


class Round2RegressionWitnessTest(unittest.TestCase):
    """Red-first witnesses for PR #2395 Round 2 findings D1–D9."""

    def _refused_conn(self, *, cursor_cls=_FakeCursor, slug="meridian-ridge"):
        import psycopg
        from contextlib import contextmanager

        class _TxConn:
            def __init__(self, cursor):
                self._cursor = cursor
                self.autocommit = True
                self.closed = False
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            @contextmanager
            def transaction(self):
                yield self

        cur = cursor_cls(session_tenant=T1, slug=slug)
        conn = _TxConn(cur)
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal (round 2 witness).",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        cur.executed.clear()
        return conn, cur, rec

    def test_d1_contest_from_page_refusal_deflection_is_honest(self):
        import os
        from contextlib import contextmanager
        from unittest import mock

        from fastapi.testclient import TestClient
        from packages.spine.api import app as api_mod
        from packages.spine.api import receipt_door

        class _PageCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "set_config" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (T1,)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        conn, cur, _rec = self._refused_conn(cursor_cls=_PageCur)

        @contextmanager
        def _fake_conn():
            yield conn

        self.assertTrue(
            hasattr(receipt_door, "refused_deflection_page"),
            "receipt_door must expose refused_deflection_page() for honest Gate 7 deflection",
        )
        report_id = "33333333-3333-4333-8333-333333333333"
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": T1, "SPINE_SESSION_SECRET": "test-gate7-secret-key"},
            ),
            mock.patch.object(api_mod, "_conn", _fake_conn),
        ):
            tok = receipt_door.token(T1, report_id)
            client = TestClient(api_mod.app)
            resp = client.post(
                f"/r/{tok}",
                content="why=There+is+smoke+and+fire+in+the+stairwell",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(resp.status_code, 403, resp.text)
            self.assertEqual(resp.text, receipt_door.refused_deflection_page())
            self.assertIn("911", resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            self.assertIn("555-0199", resp.text)
            self.assertNotIn(receipt_door.CONTEST_RECEIVED, resp.text)
            self.assertNotIn(receipt_door.CONTEST_QUEUED, resp.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

    def test_d2_ask_door_file_and_report_gate7_hard_stop_with_truthful_911(self):
        import os
        from contextlib import contextmanager
        from unittest import mock

        from fastapi.testclient import TestClient
        from packages.spine import record_requests
        from packages.spine.api import app as api_mod
        from packages.spine.api import ask_door, receipt_door

        class _AskCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "set_config" in sql or "pg_advisory_xact_lock" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (T1,)
                    self._last_all = [self._last_one]
                    return
                if "SELECT synthetic FROM spine.tenants" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (True,)
                    self._last_all = [self._last_one]
                    return
                if "SELECT count(*) FROM spine.record_requests" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (0,)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        conn, cur, rec = self._refused_conn(cursor_cls=_AskCur)

        # 1. Direct record_requests.file_request must refuse with 0 writes
        with self.assertRaises(RefusedUseError) as caught:
            record_requests.file_request(
                conn,
                tenant_id=T1,
                words="What records does the campus hold?",
                tripwire=False,
            )
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
        self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

        @contextmanager
        def _fake_conn(_tid=None):
            yield conn

        client = TestClient(api_mod.app)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(ask_door, "_conn", _fake_conn),
            mock.patch.object(api_mod, "_conn", _fake_conn),
        ):
            # 2. POST /ask emergency -> 403 + 911 deflection, no N-9 receipt, no control, 0 writes
            cur.executed.clear()
            r_ask_e = client.post(
                "/ask",
                content="words=There+is+smoke+and+fire+in+the+stairwell",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_ask_e.status_code, 403, r_ask_e.text)
            self.assertIn("911", r_ask_e.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, r_ask_e.text)
            self.assertNotIn(ask_door.ASK_DRAFTS["N-9"], r_ask_e.text)
            self.assertNotIn(ask_door.CONTROL, r_ask_e.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 3. POST /ask calm -> 403 + UNAVAILABLE, no N-9 receipt, 0 writes
            cur.executed.clear()
            r_ask_c = client.post(
                "/ask",
                content="words=What+records+does+the+campus+hold",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_ask_c.status_code, 403, r_ask_c.text)
            self.assertIn(receipt_door.UNAVAILABLE, r_ask_c.text)
            self.assertNotIn(ask_door.ASK_DRAFTS["N-9"], r_ask_c.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 4. POST /ask/report emergency -> 403 (NEVER 500!) + 911 deflection, 0 writes
            cur.executed.clear()
            r_rep_e = client.post(
                "/ask/report",
                content="words=There+is+smoke+and+fire+in+the+stairwell",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_rep_e.status_code, 403, r_rep_e.text)
            self.assertIn("911", r_rep_e.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, r_rep_e.text)
            self.assertNotIn(ask_door.REPORT_SENT, r_rep_e.text)
            self.assertNotIn(ask_door.REPORT_QUEUED, r_rep_e.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

            # 5. POST /ask/report calm -> 403 + UNAVAILABLE, 0 writes
            cur.executed.clear()
            r_rep_c = client.post(
                "/ask/report",
                content="words=The+hallway+light+is+out",
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_rep_c.status_code, 403, r_rep_c.text)
            self.assertIn(receipt_door.UNAVAILABLE, r_rep_c.text)
            self.assertNotIn(ask_door.REPORT_SENT, r_rep_c.text)
            self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

    def test_d3_page_delivery_beat_deliver_due_and_atomic_sql_fence_stop_refused_tenant(self):
        from unittest import mock
        from packages.spine import page_delivery

        class _PageDelCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "SELECT synthetic FROM spine.tenants" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (True,)
                    self._last_all = [self._last_one]
                    return
                if "INSERT INTO spine.page_delivery_attempts" in sql:
                    self.executed.append((sql, params))
                    # Simulate atomic SQL NOT EXISTS (refusal_log) fence returning 0 rows
                    self._last_one = None
                    self._last_all = []
                    return
                super().execute(sql, params)

        conn, cur, rec = self._refused_conn(cursor_cls=_PageDelCur)
        wire_called = []

        class _BoomWire:
            wire = "fake-sms"

            def open_send(self, **kwargs):
                wire_called.append(kwargs)
                raise AssertionError("must never open wire for refused tenant")

        # 1. page_delivery.beat() stops refused tenant immediately
        with self.assertRaises(RefusedUseError) as caught_beat:
            page_delivery.beat(conn, tenant_id=T1, wire=_BoomWire())
        self.assertEqual(caught_beat.exception.refusal_id, rec.refusal_id)
        self.assertEqual(wire_called, [])

        # 2. page_delivery.deliver_due() stops refused tenant immediately
        cur.executed.clear()
        with self.assertRaises(RefusedUseError) as caught_due:
            page_delivery.deliver_due(conn, tenant_id=T1, wire=_BoomWire())
        self.assertEqual(caught_due.exception.refusal_id, rec.refusal_id)
        self.assertEqual(wire_called, [])

        # 3. page_delivery._frozen() checks Gate 7 BEFORE send_frozen, and
        #    deliver_due() stops mid-pass BEFORE opening the wire
        cur.executed.clear()
        with mock.patch.object(
            page_delivery, "send_frozen", side_effect=AssertionError("must not check freeze before Gate 7")
        ):
            with self.assertRaises(RefusedUseError):
                page_delivery._frozen(cur, T1, page_delivery._counts())
        self.assertEqual(wire_called, [])

        # 4. page_delivery._attempt_open() carries atomic SQL refusal_log fence & raises on refusal
        cur.executed.clear()
        sent = []

        class _OpenWire:
            def send(self):
                sent.append(True)
                raise AssertionError("must never send when SQL refusal fence blocks claim")

            def close(self):
                pass

        with (
            mock.patch.object(page_delivery, "_lock_page", return_value=True),
            mock.patch.object(page_delivery, "_frozen", return_value=False),
        ):
            with self.assertRaises(RefusedUseError):
                page_delivery._attempt_open(
                    conn,
                    page_delivery._counts(),
                    tenant_id=T1,
                    wire_open=_OpenWire(),
                    wire_name="fake-sms",
                    page_id="77777777-7777-4777-8777-777777777777",
                    slot="primary",
                    try_no=1,
                    revision=1,
                    client_ref="88888888-8888-4888-8888-888888888888",
                    attempt_id="99999999-9999-4999-8999-999999999999",
                    lease_token="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
                    judgment=page_delivery.Judgment(clock=lambda: 0.0),
                    opened_for=0.0,
                    refusal=None,
                )
        self.assertEqual(sent, [])
        inserts = [sql for sql, _ in cur.executed if "INSERT INTO spine.page_delivery_attempts" in sql]
        self.assertEqual(len(inserts), 1)
        self.assertIn("spine.refusal_log", inserts[0])
        self.assertIn("normalize(", inserts[0])

    def test_d4_damper_drain_overflow_preserves_rows_on_refusal_and_world_errors(self):
        from unittest import mock
        import psycopg
        from packages.spine.intake import damper, worker as intake_worker

        # 1. RefusedUseError & RefusalCheckError are in NOT_THE_ROW
        self.assertTrue(issubclass(RefusedUseError, damper.NOT_THE_ROW))
        self.assertTrue(issubclass(RefusalCheckError, damper.NOT_THE_ROW))

        # 2. drain_overflow stops BEFORE claiming any row on refused tenant
        conn, cur, rec = self._refused_conn()
        with self.assertRaises(RefusedUseError) as caught:
            damper.drain_overflow(conn, tenant_id=T1, source_channel="member_web", limit=5)
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
        self.assertFalse(
            any("intake_overflow" in sql or "staging_quarantine" in sql for sql, _ in cur.executed)
        )

        # 3. Mid-batch RefusedUseError or WORLD-caused RefusalCheckError NEVER quarantines row
        row_payload = {
            "source_channel": "member_web",
            "reporter_ref": "member@example.edu",
            "verification_tier": "unverified",
            "content_text": "Non-refused member report.",
            "provenance": {"source": "member_web", "chain": "direct"},
        }
        overflow_id = "12121212-1212-4121-8121-121212121212"

        class _ClaimCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "FROM spine.intake_overflow" in sql and "FOR UPDATE SKIP LOCKED" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (overflow_id, row_payload, "normal", FIXED_CLOCK)
                    self._last_all = [self._last_one]
                    return
                super().execute(sql, params)

        world_err = psycopg.OperationalError("simulated db restart")
        wrapped_world = RefusalCheckError(subject_kind="tenant", fail_closed_cause="unreadable_log")
        wrapped_world.__cause__ = world_err

        for err_to_raise in (
            RefusedUseError(subject_kind="tenant", refusal_id=rec.refusal_id, decided_at=FIXED_CLOCK),
            wrapped_world,
        ):
            cur2 = _ClaimCur(session_tenant=T1, slug="meridian-ridge")
            conn2 = type(conn)(cur2)
            with (
                mock.patch.object(damper, "assert_tenant_not_refused_db", return_value=None),
                mock.patch.object(damper, "intake_report", side_effect=err_to_raise),
            ):
                with self.assertRaises(type(err_to_raise)):
                    damper._drain_locked(
                        conn2, tenant_id=T1, source_channel="member_web", limit=1
                    )
            self.assertFalse(
                any("staging_quarantine" in sql or "UPDATE spine.intake_overflow" in sql
                    for sql, _ in cur2.executed),
                f"{type(err_to_raise).__name__} must never scrub or quarantine intake_overflow",
            )

        # 4. intake/worker.py::run_forever reconnects on WORLD-caused RefusalCheckError,
        #    and does NOT swallow a recorded RefusedUseError.
        class _StopLoop(BaseException):
            pass

        fake_conn_obj = mock.MagicMock()
        connects = []

        def _fake_connect(dsn, tid):
            connects.append((dsn, tid))
            return fake_conn_obj

        sleeps = []

        def _fake_sleep(secs):
            sleeps.append(secs)
            if len(sleeps) >= 1:
                raise _StopLoop()

        with (
            mock.patch.object(intake_worker, "_connect", side_effect=_fake_connect),
            mock.patch.object(intake_worker, "drain_tick", side_effect=wrapped_world),
            mock.patch.object(intake_worker.time, "sleep", side_effect=_fake_sleep),
        ):
            with self.assertRaises(_StopLoop):
                intake_worker.run_forever("dsn://fictional", tenant_id=T1, interval=1)
        self.assertEqual(sleeps, [intake_worker.BACKOFF_SECONDS])
        fake_conn_obj.close.assert_called_once()

        # Recorded refusal (not WORLD) must NOT be caught by run_forever
        recorded_err = RefusedUseError(
            subject_kind="tenant", refusal_id=rec.refusal_id, decided_at=FIXED_CLOCK
        )
        with (
            mock.patch.object(intake_worker, "_connect", side_effect=_fake_connect),
            mock.patch.object(intake_worker, "drain_tick", side_effect=recorded_err),
        ):
            with self.assertRaises(RefusedUseError):
                intake_worker.run_forever("dsn://fictional", tenant_id=T1, interval=1)

    def test_d5_appeal_open_appeal_and_queued_appeal_drain_stop_refused_tenant(self):
        import os
        from unittest import mock
        from packages.spine import appeal
        from packages.spine.api import receipt_door
        from packages.spine.intake import damper

        conn, cur, rec = self._refused_conn()

        # 1. Direct appeal.open_appeal stops inside its transaction with 0 writes
        with self.assertRaises(RefusedUseError) as caught:
            appeal.open_appeal(
                conn,
                tenant_id=T1,
                by="member@example.edu",
                words="This was marked closed without fixing the door.",
                where="North Hall",
                when="today",
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
        self.assertFalse(
            any(
                tok in sql
                for sql, _ in cur.executed
                for tok in ("INSERT INTO", "UPDATE ", "pg_advisory_xact_lock")
            )
        )

        # 2. Queued appeal drain via damper._open_queued_appeal stops with 0 writes
        cur.executed.clear()
        with self.assertRaises(RefusedUseError):
            damper._open_queued_appeal(
                conn,
                T1,
                {
                    "reporter_ref": "member@example.edu",
                    "content_text": "Queued appeal on refused tenant.",
                    "provenance": {"source": "member_web", "chain": "direct"},
                    "appeal": {"where": "North Hall", "when": "today"},
                },
                FIXED_CLOCK,
            )
        self.assertFalse(any("INSERT INTO" in sql for sql, _ in cur.executed))

        # 3. submit_appeal with anchored emergency receipt checks Gate 7 BEFORE _proved
        cur.executed.clear()
        report_id = "33333333-3333-4333-8333-333333333333"
        with (
            mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": "test-gate7-secret-key"}),
            mock.patch.object(appeal, "_proved", side_effect=AssertionError("_proved must not run before Gate 7")),
        ):
            tok = receipt_door.token(T1, report_id)
            with self.assertRaises(RefusedUseError):
                appeal.submit_appeal(
                    conn,
                    tenant_id=T1,
                    by=None,
                    words="There is smoke and fire in the stairwell.",
                    provenance={"source": "member_web", "chain": "direct"},
                    receipt=tok,
                )

    def test_d6_canonicalized_sql_wire_fences_and_wire_ordering(self):
        import ast
        from unittest import mock
        from packages.spine import member_sign_in, refusal as refusal_mod, ride_back
        from packages.spine.notify import send as send_mod

        # 1. Shared refusal_fence_sql canonicalizes BOTH sides identically with NFKC + whitespace collapse
        self.assertTrue(hasattr(refusal_mod, "refusal_fence_sql"))
        for expr in (
            "o.tenant_id",
            "%(t)s",
            "spine.ride_back_asks.tenant_id",
            "p.tenant_id",
            "spine.member_sign_ins.tenant_id",
        ):
            sql = refusal_mod.refusal_fence_sql(expr)
            self.assertIn('casefold(normalize(r.subject_ref, NFKC) COLLATE "unicode")', sql)
            self.assertIn('casefold(normalize(t.slug, NFKC) COLLATE "unicode")', sql)
            self.assertIn(r"U&'[[:space:]\1680\2028\2029]+'", sql)
            self.assertIn("btrim(", sql)
            depth = 0
            for ch in sql:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    self.assertGreaterEqual(depth, 0)
            self.assertEqual(depth, 0)

        # All four wire-fence modules call refusal_fence_sql
        root = pathlib.Path(__file__).resolve().parents[3]
        for rel, fn_name in (
            ("packages/spine/notify/dispatch.py", "proceed_to_wire_in_tx"),
            ("packages/spine/notify/send.py", "_move"),
            ("packages/spine/ride_back.py", "_send_open"),
            ("packages/spine/page_delivery.py", "_attempt_open"),
            ("packages/spine/member_sign_in.py", "_one"),
        ):
            tree = ast.parse((root / rel).read_text(encoding="utf-8"))
            fn = next(
                n for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name == fn_name
            )
            calls = [
                n.func.id for n in ast.walk(fn)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            ]
            self.assertIn("refusal_fence_sql", calls, f"{rel}:{fn_name} must call refusal_fence_sql")

        # 2. ride_back._send_one checks Gate 7 BEFORE opening the wire
        conn, cur, _rec = self._refused_conn()
        wire_opened = []

        class _BoomWire:
            wire = "fake-sms"

            def open_send(self, **kwargs):
                wire_opened.append(kwargs)
                raise AssertionError("ride_back._send_one must not open wire for refused tenant")

        fake_ask = {
            "ask_id": "66666666-6666-4666-8666-666666666666",
            "card_id": "77777777-7777-4777-8777-777777777777",
            "state": "approved",
            "approval_id": "88888888-8888-4888-8888-888888888888",
            "report_id": "99999999-9999-4999-8999-999999999999",
            "page_token": "tok",
        }
        with mock.patch.object(ride_back, "_lock", return_value=fake_ask):
            with self.assertRaises(RefusedUseError):
                ride_back._send_one(
                    conn,
                    T1,
                    "66666666-6666-4666-8666-666666666666",
                    _BoomWire(),
                    "w-rb",
                )
        self.assertEqual(wire_opened, [])

        # 3. member_sign_in._check checks Gate 7 BEFORE send_frozen
        cur.executed.clear()
        with mock.patch.object(member_sign_in, "send_frozen", return_value=(True, False)):
            with self.assertRaises(RefusedUseError):
                member_sign_in._check(
                    cur, T1, ("queued", b"c" * 32, b"m" * 32, [], False)
                )

        # 4. send._drive_queued checks Gate 7 BEFORE suppression writes AND before opening wire
        notice_id = "44444444-4444-4444-8444-444444444444"
        card_id = "55555555-5555-4555-8555-555555555555"
        delivery_id = "66666666-6666-4666-8666-666666666667"

        class _DriveCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "FROM spine.delivery_projections" in sql:
                    self.executed.append((sql, params))
                    self._last_all = [
                        (delivery_id, "member@example.edu", "+12025550101", "tok", "sms", FIXED_CLOCK)
                    ]
                    self._last_one = self._last_all[0]
                    return
                if "FROM spine.notices n" in sql and "spine.refusal_log" in sql:
                    self.executed.append((sql, params))
                    # Atomic SQL refusal_fence_sql("n.tenant_id") blocks turn before wire open
                    self._last_one = None
                    self._last_all = []
                    return
                super().execute(sql, params)

        dconn, dcur, _drec = self._refused_conn(cursor_cls=_DriveCur)
        with (
            mock.patch.object(send_mod, "_enclosure", return_value=None),
            mock.patch.object(
                send_mod, "_signed_head", return_value=("Rendered notice", "routine", False, False, [])
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=([], [], [])),
            mock.patch.object(
                send_mod, "_consent_why", return_value={("member@example.edu", "sms"): (None, "opted_out")}
            ),
            mock.patch.object(send_mod, "_seal", side_effect=AssertionError("must not seal for refused tenant")),
        ):
            with self.assertRaises(RefusedUseError):
                send_mod._drive_queued(
                    dconn,
                    tenant_id=T1,
                    notice_id=notice_id,
                    card_id=card_id,
                    adapters={"sms": _BoomWire()},
                    send_clock=FIXED_CLOCK,
                )
        self.assertFalse(
            any("endpoint_suppressed" in sql for sql, _ in dcur.executed),
            "_drive_queued must not write endpoint_suppressed for a refused tenant",
        )

        # Open-consent recipient: _turn_is_open SQL refusal fence refuses BEFORE opening wire!
        dcur.executed.clear()
        with (
            mock.patch.object(send_mod, "_enclosure", return_value=None),
            mock.patch.object(
                send_mod, "_signed_head", return_value=("Rendered notice", "routine", False, False, [])
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=([], [], [])),
            mock.patch.object(
                send_mod, "_consent_why", return_value={("member@example.edu", "sms"): (None, None)}
            ),
        ):
            with self.assertRaises(RefusedUseError):
                send_mod._drive_queued(
                    dconn,
                    tenant_id=T1,
                    notice_id=notice_id,
                    card_id=card_id,
                    adapters={"sms": _BoomWire()},
                    send_clock=FIXED_CLOCK,
                )
        self.assertEqual(wire_opened, [])
        self.assertTrue(
            any("FROM spine.notices n" in sql and "spine.refusal_log" in sql for sql, _ in dcur.executed),
            "_turn_is_open must apply refusal_fence_sql('n.tenant_id') before opening wire",
        )

    def test_d7_record_refusal_db_refuses_autocommit_false_idle_connection(self):
        import psycopg

        def _make_conn(*, autocommit: bool, status, closed: bool = False):
            cur = _FakeCursor(session_tenant=T1, slug="meridian-ridge")
            conn = type(
                "_Conn",
                (),
                {
                    "autocommit": autocommit,
                    "closed": closed,
                    "info": type("_Info", (), {"transaction_status": status})(),
                    "cursor": lambda self: cur,
                },
            )()
            return conn, cur

        # autocommit=False + IDLE -> ValueError, 0 SQL executed
        bad_conn, bad_cur = _make_conn(
            autocommit=False, status=psycopg.pq.TransactionStatus.IDLE
        )
        with self.assertRaises(ValueError):
            record_refusal_db(
                bad_conn,
                tenant_id=T1,
                subject_kind="tenant",
                subject_ref=T1,
                reason="Must not silently vanish.",
                decided_by="Founder Name",
                decided_at=FIXED_CLOCK,
            )
        self.assertEqual(bad_cur.executed, [])

        # closed=True -> ValueError
        closed_conn, closed_cur = _make_conn(
            autocommit=True, status=psycopg.pq.TransactionStatus.IDLE, closed=True
        )
        with self.assertRaises(ValueError):
            record_refusal_db(
                closed_conn,
                tenant_id=T1,
                subject_kind="tenant",
                subject_ref=T1,
                reason="Closed conn.",
                decided_by="Founder Name",
                decided_at=FIXED_CLOCK,
            )
        self.assertEqual(closed_cur.executed, [])

        # autocommit=False + INTRANS (active transaction) -> allowed!
        tx_conn, tx_cur = _make_conn(
            autocommit=False, status=psycopg.pq.TransactionStatus.INTRANS
        )
        rec_tx = record_refusal_db(
            tx_conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Active transaction.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        self.assertEqual(rec_tx.subject_ref, T1)
        self.assertEqual(len(tx_cur.inserted_rows), 1)

        # autocommit=True + IDLE -> allowed!
        ac_conn, ac_cur = _make_conn(
            autocommit=True, status=psycopg.pq.TransactionStatus.IDLE
        )
        rec_ac = record_refusal_db(
            ac_conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Autocommit.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        self.assertEqual(rec_ac.subject_ref, T1)
        self.assertEqual(len(ac_cur.inserted_rows), 1)

    def test_d8_second_doors_sms_start_member_sign_in_request_worker_beat_console_readmit(self):
        import os
        import uuid as _uuid
        from contextlib import contextmanager
        from unittest import mock

        import psycopg
        from fastapi import HTTPException
        from fastapi.testclient import TestClient
        from packages.spine import member_sign_in, page_delivery, worker
        from packages.spine.api import app as api_mod
        from packages.spine.api import console_api

        class _ConsentCur(_FakeCursor):
            def execute(self, sql: str, params=None):
                if "set_config" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (T1,)
                    self._last_all = [self._last_one]
                    return
                if "UPDATE spine.member_contacts" in sql:
                    self.executed.append((sql, params))
                    self._last_all = []
                    self._last_one = None
                    return
                super().execute(sql, params)

        conn, cur, rec = self._refused_conn(cursor_cls=_ConsentCur)

        @contextmanager
        def _fake_conn():
            yield conn

        # 1. SMS START/UNSTOP/YES -> 403 refused, 0 writes; STOP stays lawful (200)
        client = TestClient(api_mod.app)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(api_mod, "_conn", _fake_conn),
            mock.patch.object(api_mod, "record_endpoint_suppression") as rec_supp,
        ):
            for kw in ("START", "UNSTOP", "YES"):
                cur.executed.clear()
                rec_supp.reset_mock()
                r = client.post(
                    "/webhooks/sms/inbound",
                    json={"from_number": "+12025550142", "body": kw},
                )
                self.assertEqual(r.status_code, 403, f"{kw}: {r.text}")
                self.assertTrue(r.json()["refused"])
                self.assertEqual(r.json()["disposition"], "refused")
                rec_supp.assert_not_called()
                self.assertFalse(
                    any("member_contacts" in sql for sql, _ in cur.executed)
                )

            # STOP stays lawful even on refused tenant!
            cur.executed.clear()
            rec_supp.reset_mock()
            r_stop = client.post(
                "/webhooks/sms/inbound",
                json={"from_number": "+12025550142", "body": "STOP"},
            )
            self.assertEqual(r_stop.status_code, 200, r_stop.text)
            self.assertEqual(r_stop.json()["reply"], api_mod.SMS_STOP_REPLY)
            rec_supp.assert_called_once()

        # 2. member_sign_in.request() stops refused tenant with 0 INSERTs
        cur.executed.clear()
        with mock.patch.object(member_sign_in, "secret", return_value=b"k" * 32):
            with self.assertRaises(RefusedUseError):
                member_sign_in.request(
                    conn,
                    tenant_id=T1,
                    challenge_hash=b"c" * 32,
                    endpoint="+12025550142",
                )
        self.assertFalse(
            any("INSERT INTO spine.member_sign_ins" in sql for sql, _ in cur.executed)
        )

        # 3. worker.beat() stops refused tenant at top before ANY organ runs
        cur.executed.clear()
        with (
            mock.patch.object(worker, "_handoff", side_effect=AssertionError("handoff must not run")),
            mock.patch.object(page_delivery, "beat", side_effect=AssertionError("page_delivery must not run")),
            mock.patch.object(worker, "_understand", side_effect=AssertionError("understand must not run")),
            mock.patch.object(worker, "_expire", side_effect=AssertionError("expire must not run")),
            mock.patch.object(worker, "_dispatch", side_effect=AssertionError("dispatch must not run")),
            mock.patch.object(worker, "_sweep", side_effect=AssertionError("sweep must not run")),
            mock.patch.object(worker, "_seal", side_effect=AssertionError("seal must not run")),
            mock.patch.object(worker, "_mark_beat", side_effect=AssertionError("mark_beat must not run")),
        ):
            beat_out = worker.beat(conn, tenant_id=T1, now=FIXED_CLOCK)
        self.assertIn("refused", beat_out)
        self.assertIn("gate7", beat_out["errors"])
        self.assertIn(rec.refusal_id, beat_out["refused"])

        # worker.beat() still propagates OperationalError when connection is dead
        dead_cur = _FakeCursor(session_tenant=T1, slug="meridian-ridge", fail_on="FROM spine.refusal_log")
        dead_conn = type(conn)(dead_cur)
        dead_conn.closed = True
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(dead_conn, tenant_id=T1, now=FIXED_CLOCK)

        # 4. console_api readmit returns HTTP 403 (not 500) on refused tenant with 0 writes
        cur.executed.clear()
        op = type("_Op", (), {"handle": "operator@example.edu"})()
        body = console_api.ReadmitIn(reason="Defect cured in intake parser.")
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(console_api, "_conn", _fake_conn),
        ):
            with self.assertRaises(HTTPException) as caught_http:
                console_api.console_readmit_quarantined(
                    _uuid.UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"),
                    body,
                    op,
                )
        self.assertEqual(caught_http.exception.status_code, 403)
        self.assertFalse(
            any("UPDATE spine.staging_quarantine" in sql for sql, _ in cur.executed)
        )

    def test_d9_non_iterable_also_check_and_migration_search_path(self):
        from packages.spine.refusal import assert_tenant_not_refused_cur

        cur = _FakeCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _FakeConn(cur)
        for bad in (123, None, "domain", [("only_one",)]):
            with self.subTest(bad=bad):
                with self.assertRaises(RefusalCheckError) as c1:
                    assert_tenant_not_refused_cur(cur, tenant_id=T1, also_check=bad)
                self.assertEqual(c1.exception.fail_closed_cause, "invalid_subject")
                with self.assertRaises(RefusalCheckError) as c2:
                    assert_tenant_not_refused_db(conn, tenant_id=T1, also_check=bad)
                self.assertEqual(c2.exception.fail_closed_cause, "invalid_subject")

        mig = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db/migrations/0153_gate7_refusal_log.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("SET search_path = pg_catalog, pg_temp", mig)

    def test_f2_refusal_fence_sql_uses_pg18_unicode_casefold_and_nfkc_spaces(self):
        from packages.spine.refusal import refusal_fence_sql

        # Reject bare unqualified tenant_id so inner r.tenant_id / t.tenant_id can never shadow it
        with self.assertRaises(ValueError):
            refusal_fence_sql("tenant_id")

        for expr in (
            "o.tenant_id",
            "%(t)s",
            "spine.ride_back_asks.tenant_id",
            "p.tenant_id",
            "spine.member_sign_ins.tenant_id",
        ):
            sql = refusal_fence_sql(expr)
            self.assertIn('casefold(normalize(r.subject_ref, NFKC) COLLATE "unicode")', sql)
            self.assertIn('casefold(normalize(t.slug, NFKC) COLLATE "unicode")', sql)
            self.assertNotIn("lower(normalize(", sql)
            self.assertIn(r"U&'[[:space:]\1680\2028\2029]+'", sql)
            depth = 0
            for ch in sql:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    self.assertGreaterEqual(depth, 0)
            self.assertEqual(depth, 0)

        # Python canonicalize_subject matches PG18 casefold + Unicode space collapse
        self.assertEqual(
            canonicalize_subject("customer", "straße\u1680campus"),
            ("customer", "strasse campus"),
        )
        self.assertEqual(
            canonicalize_subject("customer", "CAMPUS\u2028ς\u2029NORTH"),
            ("customer", "campus σ north"),
        )

    def test_f3_member_sign_in_one_atomic_sql_fence_stops_toctou_refusal(self):
        import ast
        from unittest import mock

        from packages.spine import member_sign_in

        # 1. AST witness: member_sign_in._one must call refusal_fence_sql
        root = pathlib.Path(__file__).resolve().parents[3]
        tree = ast.parse((root / "packages/spine/member_sign_in.py").read_text(encoding="utf-8"))
        fn = next(
            n for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_one"
        )
        calls = [
            n.func.id for n in ast.walk(fn)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        ]
        self.assertIn("refusal_fence_sql", calls, "member_sign_in._one missing refusal_fence_sql")

        # 2. Behavior witness: refusal landing after _check() blocks UPDATE (rowcount=0)
        #    and raises RefusedUseError before moved.append or wire_open.send()!
        sign_in_id = "11111111-2222-4333-8444-555555555555"

        class _ToctouCur(_FakeCursor):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.rowcount = 0

            def execute(self, sql: str, params=None):
                if "FOR UPDATE SKIP LOCKED" in sql:
                    self.executed.append((sql, params))
                    self._last_one = (sign_in_id,)
                    self._last_all = [self._last_one]
                    return
                if "FROM spine.member_sign_ins s" in sql and "FOR UPDATE" in sql:
                    self.executed.append((sql, params))
                    self._last_one = ("queued", b"c" * 32, b"m" * 32, [1], False)
                    self._last_all = [self._last_one]
                    return
                if "UPDATE spine.member_sign_ins SET state = 'sending'" in sql:
                    self.executed.append((sql, params))
                    # Atomic SQL NOT EXISTS (spine.refusal_log ...) fence blocks row
                    self.rowcount = 0
                    return
                super().execute(sql, params)

        conn, cur, rec = self._refused_conn(cursor_cls=_ToctouCur)
        sent = []

        class _OpenWire:
            def send(self):
                sent.append(True)
                raise AssertionError("must never send SMS when SQL refusal fence returns rowcount=0")

            def close(self):
                pass

        class _Adapter:
            wire = "fake-sms"

            def open_send(self, **kwargs):
                return _OpenWire()

        tried: list[str] = []
        moved: list[str] = []
        with mock.patch.object(
            member_sign_in, "_check", return_value=(None, "+12025550142")
        ):
            with self.assertRaises(RefusedUseError) as caught:
                member_sign_in._one(conn, T1, b"k" * 32, _Adapter(), tried, moved)
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)
        self.assertEqual(sent, [])
        self.assertEqual(moved, [])
        updates = [
            sql for sql, _ in cur.executed
            if "UPDATE spine.member_sign_ins SET state = 'sending'" in sql
        ]
        self.assertEqual(len(updates), 1)
        self.assertIn("spine.refusal_log", updates[0])
        self.assertIn("spine.member_sign_ins.tenant_id", updates[0])


if __name__ == "__main__":
    unittest.main()
