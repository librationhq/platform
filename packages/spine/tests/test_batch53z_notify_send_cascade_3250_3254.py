"""Fail-first offline regression suite for Batch 53Z (#3250, #3251, #3252, #3253, #3254).

Zero database, zero sleeps, fictional data only (`@example.edu`, `555-01xx`).

Covers all 5 issues:
  - #3250 [P0]: `CrossTenantStr` tenancy/SQL/wire/token split-brain bypass,
    10 raw `urn:uuid:` PG 22P02 paths, 5 pre-tenancy validation inversions,
    and 4 unvalidated secondary UUID 22P02 paths in `notify/send.py`.
  - #3251 [P1]: `verified_signed_words()` admitting CRLF/NUL/C0/C1/bidi/surrogates
    and `_drive_queued()` forwarding unsanitized `rendered_body` into email `Subject`.
  - #3252 [P1]: `release_deferred()` silent fail-open drop of invalid/foreign/
    wrong-kind singular `dual_control_request_id` AND post-#3149 `run_send()` vs
    `ride_back.approve()` `cards <-> operator_roles` 3-way 40P01 deadlock lock order.
  - #3253 [P1]: `dict`/`str`/`datetime`/`bool` subclass smuggling bypassing D-086
    signed words, quiet hours, cap aging, 15m reconciliation window, #3149 DC map
    binding, `fictional_only` cutover fence, and DLR status allowlist.
  - #3254 [P2]: `read_email_stop_token()` admitting 15 non-canonical RFC 4648 §3.5
    base64url pad-bit variants and `str`-subclass `__len__`/`__add__` bypass.
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import cascade as cascade_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402
from packages.spine.notify.locking import LockedNotice  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000053a1"
TENANT_B = "00000000-0000-4000-8000-0000000053b2"
CARD_A = "00000000-0000-4000-8000-0000000053c1"
NOTICE_A = "00000000-0000-4000-8000-0000000053d1"
NOTICE_B = "00000000-0000-4000-8000-0000000053d2"
APPROVAL_A = "00000000-0000-4000-8000-0000000053e1"
SNAPSHOT_A = "00000000-0000-4000-8000-0000000053f1"
OUTBOX_A = "00000000-0000-4000-8000-000000005301"
DELIV_A = "00000000-0000-4000-8000-000000005311"
DELIV_B = "00000000-0000-4000-8000-000000005312"
DC_VALID = "00000000-0000-4000-8000-000000005321"
DC_BAD = "00000000-0000-4000-8000-000000005329"
DC_WRONG_KIND = "00000000-0000-4000-8000-000000005328"
DC_FOREIGN = "00000000-0000-4000-8000-000000005327"
DC_BAD_TARGET = "00000000-0000-4000-8000-000000005326"
MEMBER_A = "00000000-0000-4000-8000-000000005331"
PAGE_TOKEN_A = "00000000-0000-4000-8000-000000005341"

PHONE_FICTIONAL = "+12015550171"
EMAIL_FICTIONAL = "resident-53z@example.edu"
STOP_SECRET = "fictional-batch53z-stop-secret"
NOW_UTC = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)  # 02:14 AM PDT
QUIET = {"start": "21:00", "end": "08:00"}
TZ_LA = "America/Los_Angeles"
B64URL_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


class CrossTenantStr(str):
    """`str` subclass whose C PyUnicode buffer is `real_val` (bound by psycopg3
    StrDumper) while Python `str(self)` returns `spoofed_val` (checked by
    `assert_session_tenant`)."""

    def __new__(cls, real_val: str, spoofed_val: str):
        obj = super().__new__(cls, real_val)
        obj._spoofed = spoofed_val
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _EvilStatusStr(str):
    """`str` subclass matching an allowlisted key via __eq__/__hash__ while
    formatting arbitrary CRLF/NUL payload via __str__."""

    def __new__(cls, payload: str, spoof: str):
        obj = super().__new__(cls, payload)
        obj._spoof = spoof
        return obj

    def __eq__(self, other: object) -> bool:
        return self._spoof == other

    def __hash__(self) -> int:
        return hash(self._spoof)

    def __str__(self) -> str:
        return super().__str__()


class _FlipDict(dict):
    """`dict` subclass returning signed rendered_body on read #1 (artifact_hash)
    and unsigned phishing prose on read #2."""

    def __init__(self, base: dict, phishing: str):
        super().__init__(base)
        self._phishing = phishing
        self._reads = 0

    def __getitem__(self, key):
        if key == "rendered_body":
            self._reads += 1
            if self._reads >= 2:
                return self._phishing
        return super().__getitem__(key)

    def get(self, key, default=None):
        if key == "rendered_body":
            return super().__getitem__(key)
        return super().get(key, default)


class _SpoofEncodeStr(str):
    """`str` subclass whose `.encode()` returns signed UTF-8 bytes while its
    string value carries unsigned phishing prose."""

    def __new__(cls, phishing: str, signed: str):
        obj = super().__new__(cls, phishing)
        obj._signed = signed
        return obj

    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        return self._signed.encode(encoding, errors)


class _SpoofDatetime(datetime):
    """`datetime` subclass overriding `.astimezone()` to forge a different instant."""

    def __new__(cls, real_dt: datetime, forged_dt: datetime):
        obj = super().__new__(
            cls,
            real_dt.year, real_dt.month, real_dt.day,
            real_dt.hour, real_dt.minute, real_dt.second,
            real_dt.microsecond, tzinfo=real_dt.tzinfo,
        )
        obj._forged = forged_dt
        return obj

    def astimezone(self, tz=None):
        return self._forged.astimezone(tz) if tz is not None else self._forged


class _FlipTzInfo(tzinfo):
    """Custom `tzinfo` subclass flipping UTC offset across calls."""

    def __init__(self) -> None:
        self._calls = 0

    def utcoffset(self, dt):
        self._calls += 1
        # Call 1-2: UTC-0; later calls: UTC+12 to jump out of quiet hours.
        return timedelta(0) if self._calls <= 2 else timedelta(hours=12)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _FlipBool:
    """Truthy on read #1, falsy on read #2."""

    def __init__(self) -> None:
        self._n = 0

    def __bool__(self) -> bool:
        self._n += 1
        return self._n == 1


class _EvilTokenStr(str):
    """`str` subclass overriding `__len__` and `__add__` to spoof a valid token."""

    def __new__(cls, junk: str, valid_token: str):
        obj = super().__new__(cls, junk)
        obj._valid = valid_token
        return obj

    def __len__(self) -> int:
        return 86

    def __add__(self, other: str) -> str:
        return self._valid + other


class _FakeAdapter:
    wire = "fake"

    def __init__(self, *, fictional_only: bool = False):
        self.fictional_only = fictional_only
        self.sent: list[dict] = []

    def send(self, **kwargs) -> str:
        self.sent.append(kwargs)
        return "MSG-53Z-001"


class _StrictCursor:
    """Cursor double that records every SQL call and enforces session tenant."""

    def __init__(self, conn: "_StrictConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if self._conn.forbid_domain_sql:
            raise AssertionError(
                f"Domain SQL executed despite invalid input / tenant mismatch: {norm} params={params!r}"
            )
        if self._conn.handler is not None:
            res = self._conn.handler(norm, params)
            if isinstance(res, tuple) and len(res) == 2 and isinstance(res[0], list):
                self._rows, self.rowcount = res
            elif isinstance(res, list):
                self._rows = res

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StrictConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        forbid_domain_sql: bool = True,
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.forbid_domain_sql = forbid_domain_sql
        self.handler = handler
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _StrictCursor(self)

    @contextmanager
    def transaction(self):
        yield


def _valid_artifact(rendered_body: str = "Campus alert: avoid Alder Hall east entry.") -> tuple[dict, bytes, list]:
    own_content = [
        "notice-templates/v2",
        "t-evac",
        {"place": "Alder Hall"},
        "Avoid Alder Hall east entry until cleared.",
    ]
    art = {
        "recipient_count": 1,
        "criteria_version": "v1",
        "snapshot_id": SNAPSHOT_A,
        "criteria_trace": {},
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": own_content[0],
        "template_id": own_content[1],
        "template_slots": own_content[2],
        "instruction": own_content[3],
        "rendered_body": rendered_body,
        "link_rule": "append:{base}/n/{page_token}",
    }
    return art, artifact_hash(art), own_content


class TestIssue3250TenancyAndUUIDHardening(unittest.TestCase):
    """Issue #3250 [P0]: CrossTenantStr, urn:uuid:, pre-tenancy inversions, secondary UUIDs."""

    def test_3250_cross_tenant_str_rejected_across_all_db_entry_points(self) -> None:
        spoof = CrossTenantStr(TENANT_B, TENANT_A)
        fictional_wire = _FakeAdapter(fictional_only=True)
        plain_wire = _FakeAdapter(fictional_only=False)

        cases = [
            ("_enclosure", lambda c: send_mod._enclosure(c, tenant_id=spoof, adapters={"sms": fictional_wire})),
            ("run_send", lambda c: send_mod.run_send(c, tenant_id=spoof, outbox_id=OUTBOX_A, claimant="w1", adapter=plain_wire, send_clock=NOW_UTC)),
            ("resume_send", lambda c: send_mod.resume_send(c, tenant_id=spoof, notice_id=NOTICE_A, adapter=plain_wire, send_clock=NOW_UTC)),
            ("release_deferred", lambda c: send_mod.release_deferred(c, tenant_id=spoof, adapter=plain_wire, send_clock=NOW_UTC)),
            ("record_dlr", lambda c: send_mod.record_dlr(c, tenant_id=spoof, provider_ref="SM-1", status="delivered", channel="sms")),
            ("mark_ambiguous", lambda c: send_mod.mark_ambiguous(c, tenant_id=spoof, older_than_seconds=60, send_clock=NOW_UTC)),
            ("reconcile_ambiguous", lambda c: send_mod.reconcile_ambiguous(c, tenant_id=spoof, adapter=plain_wire, now=NOW_UTC)),
            ("check_sendable", lambda c: send_mod.check_sendable(c, tenant_id=spoof, notice_id=NOTICE_A)),
            ("record_unsendable", lambda c: send_mod.record_unsendable(c, tenant_id=spoof, notice_id=NOTICE_A, refused=send_mod.LegacySeal("legacy"))),
            ("stop_email_by_link", lambda c: send_mod.stop_email_by_link(c.cursor(), tenant_id=spoof, delivery_id=DELIV_A, record=True)),
            ("record_endpoint_suppression", lambda c: send_mod.record_endpoint_suppression(c.cursor(), tenant_id=spoof, channel="email", endpoint=EMAIL_FICTIONAL, suppressed=True, source="complaint")),
            ("_drive_queued", lambda c: send_mod._drive_queued(c, tenant_id=spoof, card_id=CARD_A, notice_id=NOTICE_A, adapters={"sms": plain_wire}, send_clock=NOW_UTC)),
            ("_move", lambda c: send_mod._move(c, tenant_id=spoof, card_id=CARD_A, delivery_id=DELIV_A, expect="queued", to="sending", notice_id=NOTICE_A, send_clock=NOW_UTC)),
        ]
        for label, fn in cases:
            with self.subTest(entry=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError, msg=f"{label} accepted CrossTenantStr!"):
                    fn(conn)
                self.assertEqual(
                    [s for s, _ in conn.executed if s != "SELECT spine.current_tenant()"],
                    [],
                    f"{label} executed domain SQL on CrossTenantStr: {conn.executed}",
                )

    def test_3250_email_stop_token_and_read_reject_cross_tenant_str_and_urn_uuid(self) -> None:
        spoof = CrossTenantStr(TENANT_B, TENANT_A)
        spoof_deliv = CrossTenantStr(DELIV_B, DELIV_A)
        urn_a = f"urn:uuid:{TENANT_A}"
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": STOP_SECRET}):
            good_tok = send_mod.email_stop_token(TENANT_A, DELIV_A)
            self.assertEqual(send_mod.read_email_stop_token(good_tok, TENANT_A), DELIV_A)
            # Exact uuid.UUID delivery_id still works in email_stop_token
            self.assertEqual(send_mod.email_stop_token(TENANT_A, uuid.UUID(DELIV_A)), good_tok)

            # CrossTenantStr and urn:uuid: MUST be refused on both sign and verify
            for bad_t in (spoof, urn_a, uuid.UUID(TENANT_A)):
                with self.subTest(fn="email_stop_token", tenant_id=repr(bad_t)):
                    with self.assertRaises(ValueError):
                        send_mod.email_stop_token(bad_t, DELIV_A)
                with self.subTest(fn="read_email_stop_token", tenant_id=repr(bad_t)):
                    with self.assertRaises(ValueError):
                        send_mod.read_email_stop_token(good_tok, bad_t)
            with self.assertRaises(ValueError):
                send_mod.email_stop_token(TENANT_A, spoof_deliv)
            with self.assertRaises(ValueError):
                send_mod.email_stop_token(TENANT_A, f"urn:uuid:{DELIV_A}")

    def test_3250_raw_urn_uuid_tenant_id_rejected_before_sql_on_all_10_paths(self) -> None:
        urn_a = f"urn:uuid:{TENANT_A}"
        fictional_wire = _FakeAdapter(fictional_only=True)
        plain_wire = _FakeAdapter(fictional_only=False)

        paths = [
            ("_enclosure", lambda c: send_mod._enclosure(c, tenant_id=urn_a, adapters={"sms": fictional_wire})),
            ("resume_send", lambda c: send_mod.resume_send(c, tenant_id=urn_a, notice_id=NOTICE_A, adapter=plain_wire, send_clock=NOW_UTC)),
            ("release_deferred", lambda c: send_mod.release_deferred(c, tenant_id=urn_a, adapter=plain_wire, send_clock=NOW_UTC)),
            ("record_dlr", lambda c: send_mod.record_dlr(c, tenant_id=urn_a, provider_ref="SM-1", status="delivered", channel="sms")),
            ("mark_ambiguous", lambda c: send_mod.mark_ambiguous(c, tenant_id=urn_a, older_than_seconds=60, send_clock=NOW_UTC)),
            ("reconcile_ambiguous", lambda c: send_mod.reconcile_ambiguous(c, tenant_id=urn_a, adapter=plain_wire, now=NOW_UTC)),
            ("check_sendable", lambda c: send_mod.check_sendable(c, tenant_id=urn_a, notice_id=NOTICE_A)),
            ("record_unsendable", lambda c: send_mod.record_unsendable(c, tenant_id=urn_a, notice_id=NOTICE_A, refused=send_mod.LegacySeal("legacy"))),
            ("stop_email_by_link", lambda c: send_mod.stop_email_by_link(c.cursor(), tenant_id=urn_a, delivery_id=DELIV_A, record=False)),
            ("record_endpoint_suppression", lambda c: send_mod.record_endpoint_suppression(c.cursor(), tenant_id=urn_a, channel="email", endpoint=EMAIL_FICTIONAL, suppressed=True, source="complaint")),
            ("run_send", lambda c: send_mod.run_send(c, tenant_id=urn_a, outbox_id=OUTBOX_A, claimant="w1", adapter=plain_wire, send_clock=NOW_UTC)),
        ]
        for label, fn in paths:
            with self.subTest(path=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    fn(conn)
                self.assertEqual(conn.executed, [], f"{label} touched DB with raw urn:uuid: tenant_id")

    def test_3250_five_pre_tenancy_inversions_enforce_session_tenant_first(self) -> None:
        naive_dt = datetime(2026, 8, 7, 12, 0, 0)
        bare_wire = object()

        cases = [
            (
                "run_send",
                lambda c: send_mod.run_send(
                    c, tenant_id=TENANT_A, outbox_id="not-a-uuid", claimant="w1",
                    adapter=bare_wire, send_clock=NOW_UTC, dual_control_now=naive_dt,
                ),
            ),
            (
                "resume_send",
                lambda c: send_mod.resume_send(
                    c, tenant_id=TENANT_A, notice_id="not-a-uuid",
                    adapter=bare_wire, send_clock=NOW_UTC, dual_control_now=naive_dt,
                ),
            ),
            (
                "release_deferred",
                lambda c: send_mod.release_deferred(
                    c, tenant_id=TENANT_A, adapter=bare_wire, send_clock=NOW_UTC,
                    dual_control_request_id="not-a-uuid", dual_control_now=naive_dt,
                ),
            ),
            (
                "record_dlr",
                lambda c: send_mod.record_dlr(
                    c, tenant_id=TENANT_A, provider_ref="SM-1",
                    status="not-a-status", channel="sms",
                ),
            ),
            (
                "reconcile_ambiguous",
                lambda c: send_mod.reconcile_ambiguous(
                    c, tenant_id=TENANT_A, adapter=bare_wire, now=naive_dt,
                ),
            ),
        ]
        for label, fn in cases:
            with self.subTest(entry=label):
                conn = _StrictConn(session_tenant=TENANT_B, forbid_domain_sql=True)
                with self.assertRaises(ValueError) as ctx:
                    fn(conn)
                self.assertIn(
                    "session's tenant",
                    str(ctx.exception),
                    f"{label} validated secondary arguments before assert_session_tenant: {ctx.exception}",
                )

    def test_3250_four_secondary_uuid_22p02_paths_rejected_before_sql(self) -> None:
        plain_wire = _FakeAdapter(fictional_only=False)
        bad_uuids = (
            "not-a-uuid",
            f"urn:uuid:{NOTICE_A}",
            CrossTenantStr(NOTICE_B, NOTICE_A),
        )
        for bad in bad_uuids:
            for label, fn in (
                ("resume_send", lambda c, b=bad: send_mod.resume_send(c, tenant_id=TENANT_A, notice_id=b, adapter=plain_wire, send_clock=NOW_UTC)),
                ("check_sendable", lambda c, b=bad: send_mod.check_sendable(c, tenant_id=TENANT_A, notice_id=b)),
                ("record_unsendable", lambda c, b=bad: send_mod.record_unsendable(c, tenant_id=TENANT_A, notice_id=b, refused=send_mod.LegacySeal("legacy"))),
                ("stop_email_by_link", lambda c, b=bad: send_mod.stop_email_by_link(c.cursor(), tenant_id=TENANT_A, delivery_id=b, record=False)),
            ):
                with self.subTest(entry=label, bad=repr(bad)):
                    conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                    with self.assertRaises(ValueError):
                        fn(conn)
                    non_tenant_sql = [s for s, _ in conn.executed if s != "SELECT spine.current_tenant()"]
                    self.assertEqual(non_tenant_sql, [], f"{label} sent malformed UUID to SQL: {non_tenant_sql}")


class TestIssue3251ControlCharsAndEmailSubjectInjection(unittest.TestCase):
    """Issue #3251 [P1]: CRLF/NUL/C0/C1/bidi/surrogates in verified_signed_words & _drive_queued."""

    def test_3251_verified_signed_words_rejects_crlf_nul_controls_bidi_surrogates(self) -> None:
        # Positive control: clean single-line text passes
        clean_art, clean_hash, own = _valid_artifact("Campus alert: Alder Hall water shutoff.")
        self.assertEqual(
            send_mod.verified_signed_words(NOTICE_A, clean_art, clean_hash, own),
            "Campus alert: Alder Hall water shutoff.",
        )

        poison_bodies = {
            "crlf_bcc_injection": "Campus alert: Alder Hall\r\nBcc: shadow@example.edu",
            "lf_header_injection": "Campus alert: Alder Hall\nSubject: Spoofed",
            "cr_only": "Campus alert: Alder Hall\rSpoofed",
            "nul_byte": "Campus alert: Alder Hall\x00truncated",
            "c0_tab": "Campus alert:\tAlder Hall",
            "c0_ansi_esc": "Campus alert: \x1b[31mAlder Hall",
            "del_0x7f": "Campus alert: Alder\x7fHall",
            "c1_nel_0x85": "Campus alert: Alder\x85Hall",
            "line_sep_2028": "Campus alert: Alder\u2028Hall",
            "para_sep_2029": "Campus alert: Alder\u2029Hall",
            "bidi_lre_202a": "Campus alert: \u202aAlder Hall",
            "bidi_rle_202b": "Campus alert: \u202bAlder Hall",
            "bidi_pdf_202c": "Campus alert: \u202cAlder Hall",
            "bidi_lro_202d": "Campus alert: \u202dAlder Hall",
            "bidi_rlo_202e": "Campus alert: \u202eAlder Hall",
            "bidi_lri_2066": "Campus alert: \u2066Alder Hall",
            "bidi_rli_2067": "Campus alert: \u2067Alder Hall",
            "bidi_fsi_2068": "Campus alert: \u2068Alder Hall",
            "bidi_pdi_2069": "Campus alert: \u2069Alder Hall",
        }
        for name, body in poison_bodies.items():
            with self.subTest(vector=name):
                art, digest, own_c = _valid_artifact(body)
                with self.assertRaises(send_mod.Unsendable) as ctx:
                    send_mod.verified_signed_words(NOTICE_A, art, digest, own_c)
                self.assertIsInstance(ctx.exception, send_mod.SignedWordsRefused)

        # Lone surrogate (cannot even UTF-8 encode in artifact_hash -> MalformedSeal)
        surrogate_art = dict(clean_art, rendered_body="Campus alert: \ud800 Alder Hall")
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, surrogate_art, clean_hash, own)

    def test_3251_drive_queued_fails_closed_before_email_adapter_on_dirty_subject(self) -> None:
        for vector in (
            "Campus alert: Alder Hall\r\nBcc: shadow@example.edu",
            "Campus alert: Alder Hall\nCc: shadow@example.edu",
            "Campus alert: Alder Hall\x00hidden",
            "Campus alert: \u202eAlder Hall",
        ):
            with self.subTest(vector=repr(vector)):
                email_wire = _FakeAdapter()
                conn = _StrictConn(
                    session_tenant=TENANT_A,
                    forbid_domain_sql=False,
                    handler=lambda sql, params: [(DELIV_A, MEMBER_A, EMAIL_FICTIONAL, PAGE_TOKEN_A, "email", NOW_UTC)]
                    if "FROM spine.delivery_projections" in sql
                    else [],
                )
                with (
                    mock.patch.object(send_mod, "_enclosure"),
                    mock.patch.object(send_mod, "_signed_head", return_value=(vector, "urgent", False, False, ())),
                    mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
                    mock.patch.object(send_mod, "_consent_why", return_value={(MEMBER_A, "email"): (EMAIL_FICTIONAL, None)}),
                    mock.patch.object(send_mod, "_turn_is_open"),
                    mock.patch.object(send_mod, "_move") as m_move,
                ):
                    with self.assertRaises(ValueError):
                        send_mod._drive_queued(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_A,
                            notice_id=NOTICE_A,
                            adapters={"sms": None, "email": email_wire},
                            send_clock=NOW_UTC,
                        )
                self.assertEqual(email_wire.sent, [], "email adapter received unsanitized Subject!")
                m_move.assert_not_called()


class TestIssue3252ReleaseDeferredFailClosedAndLockOrder(unittest.TestCase):
    """Issue #3252 [P1]: release_deferred invalid DC fail-closed + run_send lock order."""

    def test_3252_release_deferred_fails_closed_on_invalid_foreign_or_wrong_kind_singular_dc(self) -> None:
        dc_table = {
            DC_VALID: (TENANT_A, "over_cap_send", NOTICE_A),
            DC_WRONG_KIND: (TENANT_A, "send_freeze_lift", NOTICE_A),
            DC_FOREIGN: (TENANT_B, "over_cap_send", NOTICE_A),
            DC_BAD_TARGET: (TENANT_A, "over_cap_send", "not-a-notice-uuid"),
        }

        def make_conn(due_rows):
            def handler(sql, params):
                if "FROM spine.delivery_projections d" in sql:
                    return list(due_rows)
                if "SELECT target_ref FROM spine.dual_control_requests" in sql:
                    t_id, req_id = params
                    rec = dc_table.get(req_id)
                    if rec and rec[0] == t_id and rec[1] == "over_cap_send":
                        return [(rec[2],)]
                    return []
                return []
            return _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=False, handler=handler)

        for label, bad_dc in (
            ("non_existent", DC_BAD),
            ("wrong_power_kind", DC_WRONG_KIND),
            ("foreign_tenant", DC_FOREIGN),
            ("malformed_target_ref", DC_BAD_TARGET),
        ):
            with self.subTest(case=label):
                seen_verify: list[dict] = []
                with (
                    mock.patch.object(send_mod, "_enclosure"),
                    mock.patch.object(send_mod, "verify_hold_epoch", side_effect=lambda *a, **kw: seen_verify.append(kw)),
                    mock.patch.object(send_mod, "check_sendable"),
                    mock.patch.object(send_mod, "_drive_queued") as m_drive,
                ):
                    with self.assertRaises(ValueError):
                        send_mod.release_deferred(
                            make_conn([(NOTICE_A, CARD_A, NOW_UTC)]),
                            tenant_id=TENANT_A,
                            adapter=_FakeAdapter(),
                            send_clock=NOW_UTC,
                            dual_control_request_id=bad_dc,
                        )
                self.assertEqual(seen_verify, [], f"{label}: fell back to Beat-2 verify_hold_epoch!")
                m_drive.assert_not_called()

        # Positive control: valid over_cap_send DC bound to NOTICE_A still works
        # and does not leak onto unrelated sibling NOTICE_B.
        seen_verify = []
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", side_effect=lambda *a, **kw: seen_verify.append(kw)),
            mock.patch.object(send_mod, "check_sendable"),
            mock.patch.object(send_mod, "_drive_queued", return_value={"accepted": 1}),
            mock.patch.object(send_mod, "_release_thaw_lease"),
        ):
            out = send_mod.release_deferred(
                make_conn([(NOTICE_A, CARD_A, NOW_UTC), (NOTICE_B, CARD_A, NOW_UTC)]),
                tenant_id=TENANT_A,
                adapter=_FakeAdapter(),
                send_clock=NOW_UTC,
                dual_control_request_id=DC_VALID,
            )
        self.assertEqual(len(out), 2)
        by_n = {c["notice_id"]: c for c in seen_verify}
        self.assertEqual(by_n[NOTICE_A].get("dual_control_request_id"), DC_VALID)
        self.assertNotIn("dual_control_request_id", by_n[NOTICE_B])

    def test_3252_run_send_calls_proceed_to_wire_in_tx_before_lock_notice_parent(self) -> None:
        """Align lock order with `ride_back.approve()` (`operators -> operator_roles -> cards`):
        `run_send()` MUST acquire `proceed_to_wire_in_tx()` (advisory_lock ->
        dual_control_requests -> operators -> operator_roles -> outbox) BEFORE
        `lock_notice_parent()` (`cards -> notices`) for BOTH DC and non-DC sends."""
        for pinned_dc in (None, DC_VALID):
            with self.subTest(pinned_dc=pinned_dc):
                events: list[str] = []

                def handler(sql, params):
                    if "SELECT payload_ref FROM spine.outbox" in sql:
                        return [({"notice_id": NOTICE_A},)]
                    if "SELECT n.card_id, s.inclusion_traces" in sql:
                        return [(CARD_A, [{"reason_refs": [MEMBER_A]}], "urgent", False, False)]
                    if "SELECT policy_key, value FROM spine.send_policy" in sql:
                        return [
                            ("quiet_hours", QUIET),
                            ("fallback_cascade_window", {"minutes": 15}),
                        ]
                    if "SELECT timezone FROM spine.tenants" in sql:
                        return [(TZ_LA,)]
                    if sql.startswith("UPDATE spine.notices SET state = 'dispatching'"):
                        events.append("update_notice_dispatching")
                        return ([(NOW_UTC + timedelta(days=7),)], 1)
                    if "SELECT count(*)" in sql:
                        return [(0,)]
                    return []

                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=False, handler=handler)

                def fake_proceed(cur, **kw):
                    events.append("proceed_to_wire_in_tx")
                    return None

                def fake_lock_parent(cur, **kw):
                    events.append("lock_notice_parent")
                    return LockedNotice(
                        card_id=CARD_A, audience_idx=0, harm_correction=False,
                        state="approved", approval_id=APPROVAL_A,
                        base="active", protect="alerting",
                    )

                pinned_epoch = {
                    "approval": {"approval_id": APPROVAL_A},
                    "policy_cap": ({"dual_control_request_id": pinned_dc} if pinned_dc else {}),
                }
                with (
                    mock.patch.object(send_mod, "claim_for_send"),
                    mock.patch.object(send_mod, "prepare_proceed_to_wire", return_value=(NOTICE_A, pinned_epoch)),
                    mock.patch.object(send_mod, "proceed_to_wire_in_tx", side_effect=fake_proceed),
                    mock.patch.object(send_mod, "lock_notice_parent", side_effect=fake_lock_parent),
                    mock.patch.object(send_mod, "_signed_audience", return_value=([MEMBER_A], [MEMBER_A], [])),
                    mock.patch.object(send_mod, "_consent_why", return_value={(MEMBER_A, "sms"): (PHONE_FICTIONAL, None)}),
                    mock.patch.object(send_mod, "_drive_queued", return_value={"accepted": 1, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0}),
                    mock.patch.object(send_mod, "_activate"),
                    mock.patch("packages.spine.notify.serious_event._active_mode_for_notice_on_cursor", return_value=None),
                ):
                    send_mod.run_send(
                        conn,
                        tenant_id=TENANT_A,
                        outbox_id=OUTBOX_A,
                        claimant="worker-53z",
                        adapter=_FakeAdapter(),
                        send_clock=NOW_UTC,
                        dual_control_request_id=pinned_dc,
                    )

                self.assertEqual(
                    events,
                    ["proceed_to_wire_in_tx", "lock_notice_parent", "update_notice_dispatching"],
                    f"Lock order inversion! Expected proceed_to_wire_in_tx before lock_notice_parent, got {events}",
                )


class TestIssue3253SubclassSmuggling(unittest.TestCase):
    """Issue #3253 [P1]: dict/str/datetime/bool subclass smuggling across send.py & cascade.py."""

    def test_3253_verified_signed_words_and_signed_words_reject_dict_and_str_subclasses(self) -> None:
        art, good_hash, own = _valid_artifact("Campus alert: stay clear of Alder Hall.")

        # 1. Stateful dict subclass
        flip = _FlipDict(art, "PHISHING: click evil.example.edu/steal")
        self.assertIsNone(send_mod.signed_words(flip))
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, flip, good_hash, own)

        # 2. str subclass overriding .encode()
        spoof_body = _SpoofEncodeStr(
            "PHISHING: click evil.example.edu/steal",
            "Campus alert: stay clear of Alder Hall.",
        )
        art_spoof = dict(art, rendered_body=spoof_body)
        self.assertIsNone(send_mod.signed_words(art_spoof))
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art_spoof, good_hash, own)

        # 3. Nested str/dict subclass inside template_slots
        class _SubStr(str):
            pass

        art_nested = dict(art, template_slots={"place": _SubStr("Alder Hall")})
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art_nested, good_hash, own)

    def test_3253_datetime_subclass_rejected_in_cascade_move_and_reconcile(self) -> None:
        # 1. cascade.plan_channels quiet-hours bypass via datetime subclass
        noon_utc = datetime(2026, 8, 7, 19, 0, tzinfo=timezone.utc)  # 12:00 PDT
        spoof_night = _SpoofDatetime(NOW_UTC, noon_utc)
        with self.assertRaises(ValueError):
            cascade_mod.plan_channels(
                urgency="routine",
                safety_adjacent=False,
                channels=("sms", "email"),
                tenant_timezone=TZ_LA,
                quiet_hours=QUIET,
                cascade_window_minutes=15,
                now=spoof_night,
            )

        # Custom stateful tzinfo subclass on plain datetime cannot flip quiet hours
        flip_dt = datetime(2026, 8, 7, 9, 14, tzinfo=_FlipTzInfo())
        plans = {
            p.channel: p
            for p in cascade_mod.plan_channels(
                urgency="routine",
                safety_adjacent=False,
                channels=("sms",),
                tenant_timezone=TZ_LA,
                quiet_hours=QUIET,
                cascade_window_minutes=15,
                now=flip_dt,
            )
        }
        self.assertIsNotNone(plans["sms"].deferred_until, "stateful tzinfo bypassed quiet hours!")

        # 2. _move attempted_at cap-aging forgery via datetime subclass
        old_dt = NOW_UTC - timedelta(days=30)
        spoof_old = _SpoofDatetime(NOW_UTC, old_dt)
        conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
        with self.assertRaises(ValueError):
            send_mod._move(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                delivery_id=DELIV_A,
                expect="queued",
                to="sending",
                notice_id=NOTICE_A,
                send_clock=spoof_old,
            )

        # 3. reconcile_ambiguous 15m window bypass via datetime subclass
        future_dt = NOW_UTC + timedelta(minutes=20)
        spoof_future = _SpoofDatetime(NOW_UTC + timedelta(seconds=1), future_dt)
        with self.assertRaises(ValueError):
            send_mod.reconcile_ambiguous(
                _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True),
                tenant_id=TENANT_A,
                adapter=_FakeAdapter(),
                now=spoof_future,
            )

        # 4. run_send / resume_send / release_deferred / mark_ambiguous reject datetime subclass
        for label, fn in (
            ("run_send.send_clock", lambda c: send_mod.run_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="w1", adapter=_FakeAdapter(), send_clock=spoof_old)),
            ("run_send.dc_now", lambda c: send_mod.run_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="w1", adapter=_FakeAdapter(), send_clock=NOW_UTC, dual_control_now=spoof_old)),
            ("resume_send.send_clock", lambda c: send_mod.resume_send(c, tenant_id=TENANT_A, notice_id=NOTICE_A, adapter=_FakeAdapter(), send_clock=spoof_old)),
            ("release_deferred.send_clock", lambda c: send_mod.release_deferred(c, tenant_id=TENANT_A, adapter=_FakeAdapter(), send_clock=spoof_old)),
            ("mark_ambiguous.send_clock", lambda c: send_mod.mark_ambiguous(c, tenant_id=TENANT_A, older_than_seconds=60, send_clock=spoof_old)),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    fn(_StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True))

    def test_3253_release_deferred_rejects_str_subclass_key_in_dual_control_request_ids(self) -> None:
        spoof_key = CrossTenantStr(NOTICE_B, NOTICE_A)
        spoof_val = CrossTenantStr(DC_BAD, DC_VALID)
        for mapping in (
            {spoof_key: DC_VALID},
            {NOTICE_A: spoof_val},
        ):
            with self.subTest(mapping=mapping):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    send_mod.release_deferred(
                        conn,
                        tenant_id=TENANT_A,
                        adapter=_FakeAdapter(),
                        send_clock=NOW_UTC,
                        dual_control_request_ids=mapping,
                    )
        # Also reject UUID subclass key
        class _SubUUID(uuid.UUID):
            pass

        with self.assertRaises(ValueError):
            send_mod.release_deferred(
                _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True),
                tenant_id=TENANT_A,
                adapter=_FakeAdapter(),
                send_clock=NOW_UTC,
                dual_control_request_ids={_SubUUID(NOTICE_A): DC_VALID},
            )

    def test_3253_fictional_only_rejects_flip_bool_and_non_bool_strings(self) -> None:
        for bad_bool in (_FlipBool(), "false", "true", 1, 0):
            for label, fn in (
                ("mark_ambiguous", lambda c, b=bad_bool: send_mod.mark_ambiguous(c, tenant_id=TENANT_A, older_than_seconds=60, send_clock=NOW_UTC, fictional_only=b)),
                ("_move", lambda c, b=bad_bool: send_mod._move(c, tenant_id=TENANT_A, card_id=CARD_A, delivery_id=DELIV_A, expect="queued", to="sending", notice_id=NOTICE_A, send_clock=NOW_UTC, fictional_only=b)),
                ("record_unsendable", lambda c, b=bad_bool: send_mod.record_unsendable(c, tenant_id=TENANT_A, notice_id=NOTICE_A, refused=send_mod.LegacySeal("legacy"), fictional_only=b)),
                ("_activate", lambda c, b=bad_bool: send_mod._activate(c, tenant_id=TENANT_A, notice_id=NOTICE_A, fictional_only=b)),
                ("_resend_on_ambiguity", lambda c, b=bad_bool: send_mod._resend_on_ambiguity(c, tenant_id=TENANT_A, card_id=CARD_A, notice_id=NOTICE_A, delivery_id=DELIV_A, channel="sms", read_attempts=1, read_since=NOW_UTC - timedelta(minutes=20), send_clock=NOW_UTC, fictional_only=b)),
            ):
                with self.subTest(entry=label, bad_bool=repr(bad_bool)):
                    conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                    with self.assertRaises(ValueError):
                        fn(conn)

    def test_3253_record_dlr_rejects_str_subclass_status_channel_provider_ref(self) -> None:
        evil_status = _EvilStatusStr("delivered\r\nINJECTED\x00", "delivered")
        evil_channel = _EvilStatusStr("sms", "sms")
        evil_ref = _EvilStatusStr("SM-1", "SM-1")

        for label, kw in (
            ("status_subclass", {"provider_ref": "SM-1", "status": evil_status, "channel": "sms"}),
            ("channel_subclass", {"provider_ref": "SM-1", "status": "delivered", "channel": evil_channel}),
            ("provider_ref_subclass", {"provider_ref": evil_ref, "status": "delivered", "channel": "sms"}),
        ):
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    send_mod.record_dlr(conn, tenant_id=TENANT_A, **kw)


class TestIssue3254EmailStopTokenCanonicalBase64URL(unittest.TestCase):
    """Issue #3254 [P2]: RFC 4648 §3.5 canonical pad bits & exact-str token enforcement."""

    def test_3254_read_email_stop_token_rejects_15_non_canonical_pad_bit_variants_and_str_subclass(self) -> None:
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": STOP_SECRET}):
            tok = send_mod.email_stop_token(TENANT_A, DELIV_A)
            self.assertEqual(len(tok), 86)
            self.assertEqual(send_mod.read_email_stop_token(tok, TENANT_A), DELIV_A)

            # Last char encodes 2 payload bits (high) + 4 pad bits (low).
            last_idx = B64URL_ALPHABET.index(tok[85])
            high_bits = last_idx & 0b110000
            self.assertEqual(last_idx & 0b001111, 0, "canonical token must have zero pad bits")

            accepted = []
            for pad_bits in range(16):
                variant = tok[:85] + B64URL_ALPHABET[high_bits | pad_bits]
                res = send_mod.read_email_stop_token(variant, TENANT_A)
                if res is not None:
                    accepted.append((pad_bits, variant, res))
            self.assertEqual(
                accepted,
                [(0, tok, DELIV_A)],
                f"Non-canonical RFC 4648 §3.5 pad-bit variants accepted: {accepted}",
            )

            # str-subclass __len__/__add__ bypass must return None
            evil_tok = _EvilTokenStr("not-even-a-token", tok)
            self.assertIsNone(
                send_mod.read_email_stop_token(evil_tok, TENANT_A),
                "str-subclass overriding __len__/__add__ bypassed read_email_stop_token!",
            )


class _Psycopg3TxInfo:
    def __init__(self, status: TransactionStatus = TransactionStatus.IDLE):
        self.transaction_status = status


class _Psycopg3TxStateConn:
    """Faithful psycopg3 `autocommit=False` transaction state-machine double.

    Models real psycopg3 semantics:
      - Executing any SQL outside `with conn.transaction():` when `autocommit=False`
        and `IDLE` implicitly begins a transaction (`IDLE -> INTRANS`) that stays
        open until commit/rollback!
      - Opening `with conn.transaction():` when `IDLE` begins a top-level tx
        (`top_level_txs += 1`) and returns to `IDLE` on exit (commit or rollback).
      - Opening `with conn.transaction():` when ALREADY `INTRANS` creates only a
        `SAVEPOINT` (`savepoints += 1`) and leaves `conn` in `INTRANS` on exit!
    """

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = _Psycopg3TxInfo(initial_status)
        self.handler = handler
        self.top_level_txs = 0
        self.savepoints = 0
        self.read_only_txs = 0
        self.committed_updates = 0
        self._pending_updates = 0
        self.executed: list[str] = []

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.IDLE:
            self.top_level_txs += 1
            self.info.transaction_status = TransactionStatus.INTRANS
            try:
                yield
            except BaseException:
                self._pending_updates = 0
                self.info.transaction_status = TransactionStatus.IDLE
                raise
            else:
                self.committed_updates += self._pending_updates
                self._pending_updates = 0
                self.info.transaction_status = TransactionStatus.IDLE
        else:
            # Already INTRANS -> SAVEPOINT only (never commits top-level tx!)
            self.savepoints += 1
            saved_pending = self._pending_updates
            try:
                yield
            except BaseException:
                self._pending_updates = saved_pending
                raise

    def cursor(self):
        parent = self

        class _Cur:
            def __init__(self_c):
                self_c._rows = []
                self_c.rowcount = 0

            def __enter__(self_c):
                return self_c

            def __exit__(self_c, *exc):
                return False

            def execute(self_c, sql, params=None):
                norm = " ".join(sql.split())
                parent.executed.append(norm)
                if not parent.autocommit and parent.info.transaction_status == TransactionStatus.IDLE:
                    # Implicit psycopg3 transaction start!
                    parent.info.transaction_status = TransactionStatus.INTRANS
                if norm == "SET TRANSACTION READ ONLY":
                    parent.read_only_txs += 1
                    self_c._rows = []
                    return
                if norm == "SELECT spine.current_tenant()":
                    self_c._rows = [(parent.session_tenant,)]
                    return
                if norm.startswith("UPDATE spine.delivery_projections SET detail"):
                    parent._pending_updates += 1
                    self_c.rowcount = 1
                    self_c._rows = []
                    return
                if parent.handler is not None:
                    res = parent.handler(norm, params)
                    if isinstance(res, list):
                        self_c._rows = res
                        return
                self_c._rows = []

            def fetchone(self_c):
                return self_c._rows[0] if self_c._rows else None

            def fetchall(self_c):
                return list(self_c._rows)

        return _Cur()


class _FlipOn2Tz(tzinfo):
    """Call #1 returns UTC+0 (night: 02:14 AM PDT); call #2 returns UTC-12 (afternoon)."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0) if self.calls == 1 else timedelta(hours=-12)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP2"


class _FlipToNoneTz(tzinfo):
    """Call #1 returns UTC+0; call #2 returns None (triggers host-OS local TZ in astimezone!)."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0) if self.calls == 1 else None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIPNONE"


class _ExplodeSecondTz(tzinfo):
    """Call #1 returns UTC+0; call #2 raises RuntimeError."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls >= 2:
            raise RuntimeError("second utcoffset() call must never occur")
        return timedelta(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM2"


class _SubTimedelta(timedelta):
    pass


class _SubTdTz(tzinfo):
    def utcoffset(self, dt):
        return _SubTimedelta(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "SUBTD"


class _FalsyDT(datetime):
    """`datetime` subclass whose `__bool__` returns False."""

    def __bool__(self) -> bool:
        return False


class _BoomBoolDT(datetime):
    """`datetime` subclass whose `__bool__` raises RuntimeError."""

    def __bool__(self) -> bool:
        raise RuntimeError("__bool__ must never run before tenancy check")


class _FlipQuietDict(dict):
    """`dict` subclass flipping quiet_hours across reads."""

    def __init__(self):
        super().__init__(start="21:00", end="08:00")
        self._reads = 0

    def __getitem__(self, key):
        if key == "end":
            self._reads += 1
            if self._reads >= 2:
                return "02:15"
        return super().__getitem__(key)


class TestAttackerFindingsBatch53Z(unittest.TestCase):
    """Fail-first regression tests for Attacker 456d385d findings 1-4."""

    def test_finding1_p0_no_idle_to_intrans_leak_across_all_8_entry_points(self) -> None:
        naive_dt = datetime(2026, 8, 7, 12, 0)
        bare_wire = object()

        def dc_missing_handler(sql, params):
            if "FROM spine.delivery_projections d" in sql:
                return [(NOTICE_A, CARD_A, NOW_UTC)]
            if "SELECT target_ref FROM spine.dual_control_requests" in sql:
                return []
            return []

        cases = [
            ("run_send", lambda c: send_mod.run_send(c, tenant_id=TENANT_A, outbox_id="bad", claimant="w", adapter=bare_wire, send_clock=NOW_UTC, dual_control_now=naive_dt), None),
            ("check_sendable", lambda c: send_mod.check_sendable(c, tenant_id=TENANT_A, notice_id="bad"), None),
            ("record_unsendable_err", lambda c: send_mod.record_unsendable(c, tenant_id=TENANT_A, notice_id="bad", refused=send_mod.LegacySeal("legacy")), None),
            ("resume_send", lambda c: send_mod.resume_send(c, tenant_id=TENANT_A, notice_id="bad", adapter=bare_wire, send_clock=NOW_UTC), None),
            ("release_deferred_precheck", lambda c: send_mod.release_deferred(c, tenant_id=TENANT_A, adapter=bare_wire, send_clock=NOW_UTC, dual_control_request_id="bad"), None),
            ("release_deferred_missing_dc", lambda c: send_mod.release_deferred(c, tenant_id=TENANT_A, adapter=_FakeAdapter(), send_clock=NOW_UTC, dual_control_request_id=DC_BAD), dc_missing_handler),
            ("record_dlr", lambda c: send_mod.record_dlr(c, tenant_id=TENANT_A, provider_ref="SM-1", status="bogus", channel="sms"), None),
            ("mark_ambiguous", lambda c: send_mod.mark_ambiguous(c, tenant_id=TENANT_A, older_than_seconds=60, send_clock=NOW_UTC, fictional_only="false"), None),
            ("reconcile_ambiguous", lambda c: send_mod.reconcile_ambiguous(c, tenant_id=TENANT_A, adapter=bare_wire, now=naive_dt), None),
        ]
        for label, fn, h in cases:
            with self.subTest(entry=label):
                conn = _Psycopg3TxStateConn(session_tenant=TENANT_A, autocommit=False, handler=h)
                with self.assertRaises(ValueError):
                    fn(conn)
                self.assertEqual(
                    conn.info.transaction_status,
                    TransactionStatus.IDLE,
                    f"{label} leaked IDLE -> INTRANS on autocommit=False!",
                )
                self.assertGreaterEqual(conn.read_only_txs, 1, f"{label} did not use READ ONLY tx")

        # Also verify wrong-tenant error leaves conn IDLE!
        conn_wrong = _Psycopg3TxStateConn(session_tenant=TENANT_B, autocommit=False)
        with self.assertRaises(ValueError):
            send_mod.record_dlr(conn_wrong, tenant_id=TENANT_A, provider_ref="SM-1", status="delivered", channel="sms")
        self.assertEqual(conn_wrong.info.transaction_status, TransactionStatus.IDLE)

    def test_finding1_p0_record_unsendable_fictional_only_commits_top_level_tx_not_savepoint(self) -> None:
        def handler(sql, params):
            if "SELECT synthetic FROM spine.tenants" in sql:
                return [(True,)]
            return []

        conn = _Psycopg3TxStateConn(session_tenant=TENANT_A, autocommit=False, handler=handler)
        with mock.patch.object(
            send_mod,
            "lock_notice_parent",
            return_value=LockedNotice(
                card_id=CARD_A, audience_idx=0, harm_correction=False,
                state="notice_active", approval_id=APPROVAL_A,
                base="active", protect="alerting",
            ),
        ):
            wrote = send_mod.record_unsendable(
                conn, tenant_id=TENANT_A, notice_id=NOTICE_A,
                refused=send_mod.LegacySeal("legacy"), fictional_only=True,
            )
        self.assertTrue(wrote)
        self.assertEqual(conn.savepoints, 0, "record_unsendable(fictional_only=True) demoted tx into SAVEPOINT!")
        self.assertEqual(conn.committed_updates, 1, "record_unsendable(fictional_only=True) failed to commit UPDATE!")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Already-INTRANS caller transaction must NOT be disturbed
        conn_in = _Psycopg3TxStateConn(
            session_tenant=TENANT_A, autocommit=False, initial_status=TransactionStatus.INTRANS
        )
        with self.assertRaises(ValueError):
            send_mod.check_sendable(conn_in, tenant_id=TENANT_A, notice_id="bad")
        self.assertEqual(conn_in.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_in.read_only_txs, 0)

    def test_finding2_p1_single_utcoffset_no_toctou_in_send_and_cascade(self) -> None:
        # 1. FlipOn2Tz: quiet hours MUST hold AND utcoffset() called ONCE
        tz_flip2 = _FlipOn2Tz()
        dt_flip2 = datetime(2026, 8, 7, 9, 14, tzinfo=tz_flip2)
        plans = {
            p.channel: p
            for p in cascade_mod.plan_channels(
                urgency="routine", safety_adjacent=False, channels=("sms",),
                tenant_timezone=TZ_LA, quiet_hours=QUIET,
                cascade_window_minutes=15, now=dt_flip2,
            )
        }
        self.assertEqual(tz_flip2.calls, 1, "cascade called utcoffset() more than once!")
        self.assertIsNotNone(plans["sms"].deferred_until, "FlipOn2Tz bypassed quiet hours!")

        # 2. FlipToNoneTz: must NOT fall back to host OS local TZ; utcoffset() called ONCE
        tz_none = _FlipToNoneTz()
        dt_none = datetime(2026, 8, 7, 9, 14, tzinfo=tz_none)
        out_dt = send_mod._validate_exact_clock(dt_none, label="send_clock")
        self.assertEqual(tz_none.calls, 1, "send._validate_exact_clock called utcoffset() more than once!")
        self.assertEqual(out_dt, NOW_UTC)
        self.assertIs(out_dt.tzinfo, timezone.utc)

        # 3. ExplodeSecondTz: must NOT trigger second utcoffset() RuntimeError
        for label, fn in (
            ("send", lambda d: send_mod._validate_exact_clock(d, label="send_clock")),
            (
                "cascade",
                lambda d: cascade_mod.plan_channels(
                    urgency="routine", safety_adjacent=False, channels=("sms",),
                    tenant_timezone=TZ_LA, quiet_hours=QUIET,
                    cascade_window_minutes=15, now=d,
                ),
            ),
        ):
            with self.subTest(module=label):
                tz_boom = _ExplodeSecondTz()
                dt_boom = datetime(2026, 8, 7, 9, 14, tzinfo=tz_boom)
                fn(dt_boom)
                self.assertEqual(tz_boom.calls, 1)

        # 4. timedelta subclass offset rejected with ValueError
        dt_subtd = datetime(2026, 8, 7, 9, 14, tzinfo=_SubTdTz())
        with self.assertRaises(ValueError):
            send_mod._validate_exact_clock(dt_subtd, label="send_clock")
        with self.assertRaises(ValueError):
            cascade_mod.plan_channels(
                urgency="routine", safety_adjacent=False, channels=("sms",),
                tenant_timezone=TZ_LA, quiet_hours=QUIET,
                cascade_window_minutes=15, now=dt_subtd,
            )

    def test_finding3_p1_falsy_send_clock_and_pre_tenancy_bool_blocked(self) -> None:
        falsy_dt = _FalsyDT(2026, 8, 7, 9, 14, tzinfo=timezone.utc)
        boom_dt = _BoomBoolDT(2026, 8, 7, 9, 14, tzinfo=timezone.utc)
        wire = _FakeAdapter()

        # Falsy values MUST raise ValueError (never silently replaced by wall_clock())
        for bad_clock in (falsy_dt, False, "", 0):
            for label, fn in (
                ("run_send", lambda c, clk=bad_clock: send_mod.run_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="w", adapter=wire, send_clock=clk)),
                ("_drive_queued", lambda c, clk=bad_clock: send_mod._drive_queued(c, tenant_id=TENANT_A, card_id=CARD_A, notice_id=NOTICE_A, adapters={"sms": wire}, send_clock=clk)),
                ("resume_send", lambda c, clk=bad_clock: send_mod.resume_send(c, tenant_id=TENANT_A, notice_id=NOTICE_A, adapter=wire, send_clock=clk)),
                ("release_deferred", lambda c, clk=bad_clock: send_mod.release_deferred(c, tenant_id=TENANT_A, adapter=wire, send_clock=clk)),
                ("mark_ambiguous", lambda c, clk=bad_clock: send_mod.mark_ambiguous(c, tenant_id=TENANT_A, older_than_seconds=60, send_clock=clk)),
                ("reconcile_ambiguous", lambda c, clk=bad_clock: send_mod.reconcile_ambiguous(c, tenant_id=TENANT_A, adapter=wire, now=clk)),
            ):
                with self.subTest(entry=label, clock=repr(bad_clock)):
                    conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                    with self.assertRaises(ValueError):
                        fn(conn)

        # BoomBoolDT with mismatched tenant MUST fail on session tenant FIRST (never invoke __bool__)
        for label, fn in (
            ("run_send", lambda c: send_mod.run_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="w", adapter=wire, send_clock=boom_dt)),
            ("resume_send", lambda c: send_mod.resume_send(c, tenant_id=TENANT_A, notice_id=NOTICE_A, adapter=wire, send_clock=boom_dt)),
            ("release_deferred", lambda c: send_mod.release_deferred(c, tenant_id=TENANT_A, adapter=wire, send_clock=boom_dt)),
            ("mark_ambiguous", lambda c: send_mod.mark_ambiguous(c, tenant_id=TENANT_A, older_than_seconds=60, send_clock=boom_dt)),
            ("reconcile_ambiguous", lambda c: send_mod.reconcile_ambiguous(c, tenant_id=TENANT_A, adapter=wire, now=boom_dt)),
        ):
            with self.subTest(boom_entry=label):
                conn = _StrictConn(session_tenant=TENANT_B, forbid_domain_sql=True)
                with self.assertRaises(ValueError) as ctx:
                    fn(conn)
                self.assertIn("session's tenant", str(ctx.exception))

    def test_finding4_p2_cascade_exact_types_for_quiet_window_tz_and_channels(self) -> None:
        class _SubStr(str):
            pass

        class _SubInt(int):
            pass

        base = dict(
            urgency="routine",
            safety_adjacent=False,
            channels=("sms", "email"),
            tenant_timezone=TZ_LA,
            quiet_hours=QUIET,
            cascade_window_minutes=15,
            now=NOW_UTC,
        )
        bad_overrides = [
            ("FlipQuietDict", {"quiet_hours": _FlipQuietDict()}),
            ("quiet_start_substr", {"quiet_hours": {"start": _SubStr("21:00"), "end": "08:00"}}),
            ("quiet_end_substr", {"quiet_hours": {"start": "21:00", "end": _SubStr("08:00")}}),
            ("cascade_window_bool_true", {"cascade_window_minutes": True}),
            ("cascade_window_bool_false", {"cascade_window_minutes": False}),
            ("cascade_window_subint", {"cascade_window_minutes": _SubInt(15)}),
            ("cascade_window_negative", {"cascade_window_minutes": -1}),
            ("tenant_tz_substr", {"tenant_timezone": _SubStr(TZ_LA)}),
            ("channel_substr", {"channels": (_SubStr("sms"), "email")}),
        ]
        for label, override in bad_overrides:
            with self.subTest(case=label):
                kw = dict(base, **override)
                with self.assertRaises(ValueError, msg=f"{label} was accepted by plan_channels!"):
                    cascade_mod.plan_channels(**kw)


class _BadTzRaisesTypeError(tzinfo):
    def utcoffset(self, dt):
        raise TypeError("broken tzinfo implementation")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BADTZ"


class _BadTzReturnsWrongType(tzinfo):
    def utcoffset(self, dt):
        return "not-a-timedelta"

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BADTYPE"


class TestSideKickRound1Findings(unittest.TestCase):
    """Fail-first regression tests for PR #3275 Side-Kick Round 1 findings."""

    def test_r1_p1_2_deeply_nested_artifact_raises_malformed_seal_not_recursion_error(self) -> None:
        # Build 1,200-deep nested dict iteratively (exceeds default Python recursion limit 1,000)
        deep: dict = {"leaf": "ok"}
        for _ in range(1200):
            deep = {"nested": deep}
        art, good_hash, own = _valid_artifact("Campus alert: stay clear of Alder Hall.")
        art_deep = dict(art, criteria_trace=deep)

        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art_deep, good_hash, own)

        # Must also classify cleanly as words_refused inside release_deferred without starving sibling
        clean_art, clean_hash, clean_own = _valid_artifact("Campus alert: sibling notice is clean.")

        def handler(sql, params):
            if "FROM spine.delivery_projections d" in sql:
                return [(NOTICE_A, CARD_A, NOW_UTC), (NOTICE_B, CARD_A, NOW_UTC)]
            if "FROM spine.notices n JOIN spine.approvals a" in sql:
                nid = params[1]
                if nid == NOTICE_A:
                    return [(art_deep, good_hash, "routine", False, False, *own)]
                return [(clean_art, clean_hash, "routine", False, False, *clean_own)]
            if "SELECT inclusion_traces FROM spine.impact_snapshots" in sql:
                return [([{"reason_refs": [MEMBER_A]}],)]
            return []

        conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=False, handler=handler)
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", return_value=None),
            mock.patch.object(send_mod, "record_unsendable", return_value=True) as m_rec,
            mock.patch.object(send_mod, "_drive_queued", return_value={"accepted": 1}) as m_drive,
            mock.patch.object(send_mod, "_release_thaw_lease"),
        ):
            out = send_mod.release_deferred(
                conn, tenant_id=TENANT_A, adapter=_FakeAdapter(), send_clock=NOW_UTC
            )
        self.assertEqual(len(out), 2)
        self.assertEqual(out[0], {"notice_id": NOTICE_A, "words_refused": "malformed"})
        self.assertEqual(out[1], {"notice_id": NOTICE_B, "accepted": 1})
        m_rec.assert_called_once()
        m_drive.assert_called_once()

    def test_r1_p1_3_record_unsendable_non_fictional_commits_and_inerror_fails_closed(self) -> None:
        conn = _Psycopg3TxStateConn(session_tenant=TENANT_A, autocommit=False)
        wrote = send_mod.record_unsendable(
            conn,
            tenant_id=TENANT_A,
            notice_id=NOTICE_A,
            refused=send_mod.LegacySeal("legacy"),
            fictional_only=False,
        )
        self.assertTrue(wrote)
        self.assertEqual(conn.savepoints, 0)
        self.assertEqual(
            conn.committed_updates,
            1,
            "record_unsendable(fictional_only=False) left UPDATE uncommitted!",
        )
        self.assertEqual(
            conn.info.transaction_status,
            TransactionStatus.IDLE,
            "record_unsendable(fictional_only=False) leaked IDLE -> INTRANS!",
        )

        # Connection already in INERROR MUST fail closed with RuntimeError
        for label, fn in (
            ("check_sendable", lambda c: send_mod.check_sendable(c, tenant_id=TENANT_A, notice_id=NOTICE_A)),
            ("record_unsendable", lambda c: send_mod.record_unsendable(c, tenant_id=TENANT_A, notice_id=NOTICE_A, refused=send_mod.LegacySeal("legacy"))),
            ("record_dlr", lambda c: send_mod.record_dlr(c, tenant_id=TENANT_A, provider_ref="SM-1", status="delivered", channel="sms")),
        ):
            with self.subTest(inerror_entry=label):
                conn_err = _Psycopg3TxStateConn(
                    session_tenant=TENANT_A,
                    autocommit=False,
                    initial_status=TransactionStatus.INERROR,
                )
                with self.assertRaises(RuntimeError):
                    fn(conn_err)

    def test_r1_p2_1_bad_tz_utcoffset_and_tz_aware_quiet_hours_raise_value_error(self) -> None:
        for bad_tz in (_BadTzRaisesTypeError(), _BadTzReturnsWrongType()):
            bad_dt = datetime(2026, 8, 7, 9, 14, tzinfo=bad_tz)
            with self.subTest(bad_tz=type(bad_tz).__name__, target="send"):
                with self.assertRaises(ValueError):
                    send_mod._validate_exact_clock(bad_dt, label="send_clock")
            with self.subTest(bad_tz=type(bad_tz).__name__, target="cascade"):
                with self.assertRaises(ValueError):
                    cascade_mod.plan_channels(
                        urgency="routine", safety_adjacent=False, channels=("sms",),
                        tenant_timezone=TZ_LA, quiet_hours=QUIET,
                        cascade_window_minutes=15, now=bad_dt,
                    )

        for label, bad_quiet in (
            ("aware_start_offset", {"start": "21:00+05:00", "end": "08:00"}),
            ("aware_end_utc_z", {"start": "21:00", "end": "08:00Z"}),
            ("aware_both", {"start": "21:00-07:00", "end": "08:00-07:00"}),
        ):
            with self.subTest(quiet_case=label):
                with self.assertRaises(ValueError):
                    cascade_mod.plan_channels(
                        urgency="routine", safety_adjacent=False, channels=("sms",),
                        tenant_timezone=TZ_LA, quiet_hours=bad_quiet,
                        cascade_window_minutes=15, now=NOW_UTC,
                    )


if __name__ == "__main__":
    unittest.main()
