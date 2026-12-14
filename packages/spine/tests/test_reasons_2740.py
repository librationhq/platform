"""Issue #2740 — zero-DB offline witnesses for `packages/spine/reasons.py` (red-first -> green).

Failure modes driven directly and through `notify/` public entry points:
  1. `require_canonical_uuid()` PII / raw-value reflection:
     - Passing an untrusted string carrying fictional PII
       (`alex.rivera@example.edu`, `+12015550142`) or a large payload must raise
       `ValueError` naming only `field` and `type(value).__name__` — never
       echoing the raw value via `{value!r}`, both directly and through
       `compose.compose_notice`, `compose.record_approval`,
       `correction.issue_correction`, `correction.reopen_for_correction`,
       `correction.correction_holds`, and `lifecycle.resolve_notice`.
     - Every other `ValueError` raised in `reasons.py` (`require_visible_single_line`,
       `normalize_db_uuid`) must likewise never reflect raw untrusted input.
  2. `uuid.UUID` / `str` subclass bypass & `normalize_db_uuid(None)` returning `"None"`:
     - A `uuid.UUID` subclass overriding `__str__` to return `"not-a-uuid-at-all"`
       must be refused with `ValueError` by both `require_canonical_uuid()` and
       `normalize_db_uuid()`.
     - A tampered exact `uuid.UUID` whose internal `int` falls outside the
       128-bit RFC-4122 range must be refused by `_STRICT_UUID_RE`.
     - A `str` subclass (even wrapping a valid UUID or sentinel) must be
       refused with `ValueError` by both `require_canonical_uuid()` and
       `normalize_db_uuid()`.
     - `normalize_db_uuid(None)` and other non-`str`/non-`uuid.UUID` values
       (`int`, `bool`, `bytes`, `list`, `object`) must raise `ValueError` —
       never silently returning `"None"` or `str(value)`.
     - Malformed / blank / control / newline / whitespace-padded / `urn:uuid:`
       strings must raise `ValueError` in both `require_canonical_uuid()` and
       `normalize_db_uuid()`, while exact plain single-line mock sentinel
       strings (e.g. `"snapshot"` used by offline cursor stubs) remain
       preserved in `normalize_db_uuid()`.
  3. `str` subclass bypass on `has_visible_character()`,
     `is_visible_single_line()`, and `require_visible_single_line()`:
     - A `str` subclass overriding `__iter__` over whitespace (`"   "`) or an
       invisible format character (`"\\u200b"`) must return `False` from
       `has_visible_character()` and `is_visible_single_line()`, and raise
       `ValueError` from `require_visible_single_line()`.
     - Any `str` subclass (even over visible text) and non-`str` iterables
       (e.g. `["x"]`, `("x",)`, `b"x"`) must likewise be refused.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import reasons  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_notice,
    reject_notice,
    resolve_notice,
    withdraw_from_approved_notice,
    withdraw_notice,
)

T1 = "00000000-0000-4000-8000-000000002740"
CARD_ID = "11111111-2222-4333-8444-555555552740"
NOTICE_ID = "aa11bb22-cc33-4dd4-8ee5-ff6677882740"
EVENT_ID = "dd44ee55-ff66-4007-8118-223344552740"

FICTIONAL_EMAIL = "alex.rivera@example.edu"
FICTIONAL_ALT_EMAIL = "morgan.lee@example.org"
FICTIONAL_PHONE = "+12015550142"

_CANONICAL_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.ASCII,
)


class _EvilUUID(uuid.UUID):
    """UUID subclass overriding `__str__` to smuggle non-UUID text."""

    def __str__(self) -> str:
        return "not-a-uuid-at-all"


class _SneakyIterStr(str):
    """`str` subclass overriding `__iter__` to impersonate visible characters."""

    def __iter__(self):
        return iter("x")


class _PlainStrSubclass(str):
    """Benign-looking `str` subclass that must still be rejected."""


class _TouchForbiddingConn:
    """Fails immediately if any caller touches the database before validation."""

    def cursor(self):
        raise AssertionError("DB cursor opened before pre-SQL validation")

    def transaction(self):
        raise AssertionError("DB transaction opened before pre-SQL validation")


class Issue2740NoValueReflectionTest(unittest.TestCase):
    """Defect 1: `require_canonical_uuid` and sibling helpers never echo raw values."""

    def test_require_canonical_uuid_never_reflects_pii_or_large_payload(self):
        payloads = (
            ("email", FICTIONAL_EMAIL),
            ("alt_email", FICTIONAL_ALT_EMAIL),
            ("phone", FICTIONAL_PHONE),
            ("large", "secret-token-marker-" + ("x" * 4096)),
        )
        for label, bad in payloads:
            with self.subTest(kind=label):
                with self.assertRaises(ValueError) as ctx:
                    reasons.require_canonical_uuid(bad, field="notice_id")
                msg = str(ctx.exception)
                self.assertIn("notice_id", msg)
                self.assertIn("str", msg)
                self.assertNotIn(bad, msg)
                self.assertNotIn("alex.rivera", msg)
                self.assertNotIn(FICTIONAL_PHONE, msg)
                self.assertNotIn(FICTIONAL_PHONE[2:], msg)
                self.assertNotIn("secret-token-marker", msg)
                self.assertLess(len(msg), 200)

    def test_require_canonical_uuid_reports_type_name_without_value_for_non_str(self):
        class _PiiCarrier:
            def __repr__(self) -> str:
                return f"<Carrier {FICTIONAL_EMAIL} {FICTIONAL_PHONE}>"

            def __str__(self) -> str:
                return FICTIONAL_EMAIL

        for bad, expected_type in (
            (None, "NoneType"),
            (123456789, "int"),
            (b"alex.rivera@example.edu", "bytes"),
            (_PiiCarrier(), "_PiiCarrier"),
            (_EvilUUID(NOTICE_ID), "_EvilUUID"),
            (_PlainStrSubclass(NOTICE_ID), "_PlainStrSubclass"),
        ):
            with self.subTest(expected_type=expected_type):
                with self.assertRaises(ValueError) as ctx:
                    reasons.require_canonical_uuid(bad, field="card_id")
                msg = str(ctx.exception)
                self.assertIn("card_id", msg)
                self.assertIn(expected_type, msg)
                self.assertNotIn("123456789", msg)
                self.assertNotIn(FICTIONAL_EMAIL, msg)
                self.assertNotIn(FICTIONAL_PHONE, msg)
                self.assertNotIn("not-a-uuid-at-all", msg)

    def test_notify_public_callers_never_reflect_pii_before_db(self):
        conn = _TouchForbiddingConn()
        calls = [
            (
                "resolve_notice.notice_id",
                lambda: resolve_notice(
                    conn,
                    tenant_id=T1,
                    notice_id=FICTIONAL_EMAIL,
                    actor_ref="ops-lead",
                    reason="incident cleared",
                ),
            ),
            (
                "expire_notice.notice_id",
                lambda: expire_notice(
                    conn,
                    tenant_id=T1,
                    notice_id=FICTIONAL_PHONE,
                    actor_ref="ops-lead",
                    reason="window elapsed",
                ),
            ),
            (
                "withdraw_notice.notice_id",
                lambda: withdraw_notice(
                    conn,
                    tenant_id=T1,
                    notice_id=FICTIONAL_ALT_EMAIL,
                    actor_ref="ops-lead",
                    reason="draft withdrawn",
                ),
            ),
            (
                "reject_notice.notice_id",
                lambda: reject_notice(
                    conn,
                    tenant_id=T1,
                    notice_id=FICTIONAL_EMAIL,
                    actor_ref="ops-lead",
                    reason="scope unconfirmed",
                ),
            ),
            (
                "withdraw_from_approved_notice.notice_id",
                lambda: withdraw_from_approved_notice(
                    conn,
                    tenant_id=T1,
                    notice_id=FICTIONAL_PHONE,
                    actor_ref="ops-lead",
                    reason="superseded before flight",
                ),
            ),
        ]
        if (
            importlib.util.find_spec("pydantic") is not None
            and importlib.util.find_spec("psycopg") is not None
        ):
            from packages.spine.notify.compose import (
                compose_notice,
                record_approval,
            )
            from packages.spine.notify.correction import (
                correction_holds,
                issue_correction,
                reopen_for_correction,
            )

            calls.extend(
                [
                    (
                        "compose_notice.card_id",
                        lambda: compose_notice(
                            conn,
                            tenant_id=T1,
                            card_id=FICTIONAL_EMAIL,
                            audience_idx=0,
                            owner_ref="ops-lead",
                            entities=["bldg-aspen"],
                        ),
                    ),
                    (
                        "record_approval.notice_id",
                        lambda: record_approval(
                            conn,
                            tenant_id=T1,
                            notice_id=FICTIONAL_EMAIL,
                            approver_ref="dean-rivera",
                            reason="verified building scope",
                        ),
                    ),
                    (
                        "issue_correction.card_id",
                        lambda: issue_correction(
                            conn,
                            tenant_id=T1,
                            card_id=FICTIONAL_EMAIL,
                            corrects_event_id=EVENT_ID,
                            reason="wrong stair named",
                            actor_ref="dean-rivera",
                        ),
                    ),
                    (
                        "issue_correction.corrects_event_id",
                        lambda: issue_correction(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_ID,
                            corrects_event_id=FICTIONAL_PHONE,
                            reason="wrong stair named",
                            actor_ref="dean-rivera",
                        ),
                    ),
                    (
                        "issue_correction.corrects_notice_id",
                        lambda: issue_correction(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_ID,
                            corrects_event_id=EVENT_ID,
                            reason="wrong stair named",
                            actor_ref="dean-rivera",
                            corrects_notice_id=FICTIONAL_ALT_EMAIL,
                        ),
                    ),
                    (
                        "reopen_for_correction.card_id",
                        lambda: reopen_for_correction(
                            conn,
                            tenant_id=T1,
                            card_id=FICTIONAL_EMAIL,
                            actor_ref="dean-rivera",
                            reason="reopening for harm confession",
                        ),
                    ),
                    (
                        "correction_holds.card_id",
                        lambda: correction_holds(
                            conn,
                            tenant_id=T1,
                            card_id=FICTIONAL_EMAIL,
                        ),
                    ),
                ]
            )
        for name, fn in calls:
            with self.subTest(caller=name):
                with self.assertRaises(ValueError) as ctx:
                    fn()
                msg = str(ctx.exception)
                self.assertNotIn(FICTIONAL_EMAIL, msg)
                self.assertNotIn(FICTIONAL_ALT_EMAIL, msg)
                self.assertNotIn(FICTIONAL_PHONE, msg)

    def test_require_visible_single_line_never_reflects_raw_value(self):
        for bad in (
            f"{FICTIONAL_EMAIL}\nsecond line",
            f"{FICTIONAL_PHONE}\u202espoof",
            _SneakyIterStr("   "),
            None,
        ):
            with self.subTest(bad_type=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    reasons.require_visible_single_line(bad, field="reason")
                msg = str(ctx.exception)
                self.assertNotIn(FICTIONAL_EMAIL, msg)
                self.assertNotIn(FICTIONAL_PHONE, msg)


class Issue2740UuidAndNormalizeHardeningTest(unittest.TestCase):
    """Defect 2: `uuid.UUID` / `str` subclass rejection and `normalize_db_uuid` hardening."""

    def test_require_canonical_uuid_rejects_uuid_and_str_subclasses(self):
        evil_uuid = _EvilUUID(NOTICE_ID)
        self.assertEqual(str(evil_uuid), "not-a-uuid-at-all")
        with self.assertRaises(ValueError) as ctx:
            reasons.require_canonical_uuid(evil_uuid, field="notice_id")
        self.assertIn("_EvilUUID", str(ctx.exception))
        self.assertNotIn("not-a-uuid-at-all", str(ctx.exception))

        for sub in (
            _PlainStrSubclass(NOTICE_ID),
            _PlainStrSubclass(NOTICE_ID.upper()),
            _SneakyIterStr(NOTICE_ID),
        ):
            with self.subTest(sub_type=type(sub).__name__):
                with self.assertRaises(ValueError) as ctx:
                    reasons.require_canonical_uuid(sub, field="notice_id")
                self.assertIn(type(sub).__name__, str(ctx.exception))

    def test_require_canonical_uuid_rejects_tampered_uuid_int(self):
        tampered = uuid.UUID(NOTICE_ID)
        object.__setattr__(tampered, "int", 1 << 130)
        with self.assertRaises(ValueError) as ctx:
            reasons.require_canonical_uuid(tampered, field="notice_id")
        msg = str(ctx.exception)
        self.assertIn("notice_id", msg)
        self.assertIn("UUID", msg)
        self.assertNotIn("00000000", msg)

    def test_require_canonical_uuid_accepts_exact_uuid_and_pg_string_forms(self):
        variants = (
            uuid.UUID(NOTICE_ID),
            NOTICE_ID,
            NOTICE_ID.upper(),
            NOTICE_ID.replace("-", ""),
            NOTICE_ID.replace("-", "").upper(),
            "{" + NOTICE_ID + "}",
            "{" + NOTICE_ID.upper() + "}",
            "{" + NOTICE_ID.replace("-", "") + "}",
            "{" + NOTICE_ID.replace("-", "").upper() + "}",
        )
        for v in variants:
            with self.subTest(variant=type(v).__name__):
                out = reasons.require_canonical_uuid(v, field="notice_id")
                self.assertEqual(out, NOTICE_ID)
                self.assertIs(type(out), str)
                self.assertIsNotNone(_CANONICAL_UUID_RE.fullmatch(out))

    def test_normalize_db_uuid_rejects_uuid_subclass_none_and_non_str(self):
        evil_uuid = _EvilUUID(NOTICE_ID)
        for bad in (
            None,
            evil_uuid,
            _PlainStrSubclass(NOTICE_ID),
            _PlainStrSubclass("snapshot"),
            _SneakyIterStr("snapshot"),
            0,
            42,
            True,
            b"snapshot",
            [NOTICE_ID],
            object(),
        ):
            with self.subTest(bad_type=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    reasons.normalize_db_uuid(bad)
                msg = str(ctx.exception)
                self.assertIn(type(bad).__name__, msg)
                self.assertNotIn("not-a-uuid-at-all", msg)

    def test_normalize_db_uuid_rejects_tampered_uuid_int(self):
        tampered = uuid.UUID(NOTICE_ID)
        object.__setattr__(tampered, "int", 1 << 130)
        with self.assertRaises(ValueError):
            reasons.normalize_db_uuid(tampered)

    def test_normalize_db_uuid_rejects_blank_control_whitespace_and_urn_strings(self):
        for bad in (
            "",
            "   ",
            "\u200b",
            f"{NOTICE_ID}\n",
            f" {NOTICE_ID}",
            f"{NOTICE_ID} ",
            f"urn:uuid:{NOTICE_ID}",
            f"URN:UUID:{NOTICE_ID}",
            "snap\x00shot",
            "snap\u202eshot",
            "snap\ud800shot",
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    reasons.normalize_db_uuid(bad)
                msg = str(ctx.exception)
                if bad:
                    self.assertNotIn(bad, msg)
                self.assertNotIn(repr(bad), msg)

    def test_normalize_db_uuid_rejects_cf_padded_and_whitespace_bearing_strings(self):
        for bad in (
            f"\ufeff{NOTICE_ID}",
            f"{NOTICE_ID.upper()}\u200b",
            f"\u200burn:uuid:{NOTICE_ID}",
            "foo bar",
            "foo\u00a0bar",
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    reasons.normalize_db_uuid(bad)
                msg = str(ctx.exception)
                self.assertNotIn(bad, msg)
                self.assertNotIn(repr(bad), msg)

    def test_normalize_db_uuid_canonicalizes_valid_uuids_and_preserves_plain_sentinels(self):
        self.assertEqual(reasons.normalize_db_uuid(uuid.UUID(NOTICE_ID)), NOTICE_ID)
        self.assertEqual(reasons.normalize_db_uuid(NOTICE_ID.upper()), NOTICE_ID)
        self.assertEqual(
            reasons.normalize_db_uuid("{" + NOTICE_ID.replace("-", "").upper() + "}"),
            NOTICE_ID,
        )
        # Offline unit cursor stubs (e.g. test_confession_approval_route) pass
        # exact plain single-line mock sentinel strings such as "snapshot".
        self.assertEqual(reasons.normalize_db_uuid("snapshot"), "snapshot")


class Issue2740StrSubclassGuardTest(unittest.TestCase):
    """Defect 3: exact `str` type enforcement on all three visibility guards."""

    def test_has_visible_character_rejects_str_subclasses_and_non_str(self):
        for bad in (
            _SneakyIterStr("   "),
            _SneakyIterStr("\u200b"),
            _SneakyIterStr(""),
            _SneakyIterStr("visible"),
            _PlainStrSubclass("visible"),
            ["x"],
            ("x",),
            b"visible",
            123,
            None,
        ):
            with self.subTest(bad_type=type(bad).__name__, raw=repr(bad)):
                self.assertFalse(reasons.has_visible_character(bad))

    def test_is_visible_single_line_rejects_str_subclasses_and_non_str(self):
        for bad in (
            _SneakyIterStr("   "),
            _SneakyIterStr("\u200b"),
            _SneakyIterStr("visible"),
            _PlainStrSubclass("visible"),
            ["x"],
            b"visible",
            123,
            None,
        ):
            with self.subTest(bad_type=type(bad).__name__, raw=repr(bad)):
                self.assertFalse(reasons.is_visible_single_line(bad))

    def test_require_visible_single_line_rejects_str_subclasses_and_non_str(self):
        for bad in (
            _SneakyIterStr("   "),
            _SneakyIterStr("\u200b"),
            _SneakyIterStr("visible"),
            _PlainStrSubclass("visible"),
            ["x"],
            b"visible",
            123,
            None,
        ):
            with self.subTest(bad_type=type(bad).__name__, raw=repr(bad)):
                with self.assertRaises(ValueError):
                    reasons.require_visible_single_line(
                        bad, empty_message="a reason is required", field="reason"
                    )

    def test_lawful_exact_str_behavior_preserved(self):
        self.assertTrue(reasons.has_visible_character("line one\nline two"))
        self.assertTrue(reasons.has_visible_character("repair done\u200b"))
        self.assertFalse(reasons.has_visible_character("   "))
        self.assertFalse(reasons.has_visible_character("\u200b"))
        self.assertTrue(reasons.is_visible_single_line("repair done\u200b"))
        self.assertFalse(reasons.is_visible_single_line("line one\nline two"))
        self.assertEqual(
            reasons.require_visible_single_line(
                "repair done\u200b", empty_message="blank", field="reason"
            ),
            "repair done\u200b",
        )


if __name__ == "__main__":
    unittest.main()
