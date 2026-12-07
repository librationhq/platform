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
        ):
            with self.subTest(variant=v):
                self.assertEqual(
                    canonicalize_subject("domain", v),
                    ("domain", "surveillance.example.edu"),
                )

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

    def test_zero_pii_in_refusal_error_and_logs(self):
        log = RefusalLog()
        # Use fictional register values only (@example.edu, 555-0199)
        fictional_email = "director.ops@example.edu"
        fictional_phone = "555-0199"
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

    def test_intake_and_dispatch_gates_hard_stop_refused_tenant_before_writes(self):
        import psycopg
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
                self.tx_entered = False
                self.info = type(
                    "_Info",
                    (),
                    {"transaction_status": psycopg.pq.TransactionStatus.IDLE},
                )()

            def cursor(self):
                return self._cursor

            def transaction(self):
                self.tx_entered = True
                raise AssertionError("refused tenant must stop before opening a write txn")

        cur = _GateCursor(session_tenant=T1, slug="meridian-ridge")
        conn = _GateConn(cur)
        rec = record_refusal_db(
            conn,
            tenant_id=T1,
            subject_kind="tenant",
            subject_ref=T1,
            reason="Gate 7 refusal: stop intake and dispatch.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )

        # Intake hard-stop: raises RefusedUseError BEFORE entering conn.transaction()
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
        self.assertFalse(conn.tx_entered)

        # Dispatch hard-stops: current_epoch and verify_hold_epoch both refuse!
        notice_id = "22222222-2222-4222-8222-222222222222"
        with self.assertRaises(RefusedUseError) as caught_epoch:
            current_epoch(conn, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(caught_epoch.exception.refusal_id, rec.refusal_id)

        with self.assertRaises(RefusedUseError) as caught_hold:
            verify_hold_epoch(conn, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(caught_hold.exception.refusal_id, rec.refusal_id)


if __name__ == "__main__":
    unittest.main()
