"""Issue #2716 — zero-DB offline witnesses for `page_delivery.py` (#2553 gaps).

Failure modes driven through the public entry points (`beat` and `deliver_due`)
before any database migration or live PostgreSQL dependency:
  1. `_valid_provider_ref()` must enforce 0107/0109 single-line visibility and
     a 256-character / 256-UTF-8-byte ceiling on an exact `str`:
       - Rejects C0 controls (`\\x00`-`\\x1f`, including `\\r`, `\\n`, `\\t`,
         `\\x1b`), DEL + C1 controls (`\\x7f`-`\\x9f`, including `\\x85`),
         Unicode line/paragraph separators (`\\u2028`, `\\u2029`), Unicode
         bidi embedding/override/isolate controls (`\\u202a`-`\\u202e`,
         `\\u2066`-`\\u2069`), lone UTF-16 surrogates, blank/invisible-only
         strings, `str` subclasses / non-`str` values, >256-char strings,
         multi-byte strings >256 UTF-8 bytes, and multi-MiB HTML/PII dumps.
       - Invalid refs settle cleanly as `outcome = 'unknown'` with
         `provider_ref = None` (never `'accepted'`, never persisting the bad
         value), leave `answered = False` for `Judgment`, and never abort
         subsequent due pages.
       - Lawful refs up to 256 UTF-8 bytes (including ASCII, valid non-ASCII,
         and non-reordering bidi marks `\\u200e`/`\\u200f`) settle as
         `outcome = 'accepted'` with exact `provider_ref` preserved.
  2. `_wire_name()` must never reflect untrusted `wire.wire` values/secrets in
     its `ValueError` message (neither via `beat()` nor `deliver_due()`),
     reporting only `type(name).__name__` (and safe length for `str`/subclasses
     without invoking untrusted `__repr__`, `__str__`, or `__len__`), before
     any database query or wire open.

Fictional data only (`example.edu`, `example.org`, `+12015550171`).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000002716"
CARD_ID = "11111111-2222-4333-8444-000000002716"
PAGE_1 = "22222222-3333-4444-8555-000000000001"
PAGE_2 = "22222222-3333-4444-8555-000000000002"
PRIMARY_SEAT = "oncall-2716-primary"
PRIMARY_ENDPOINT = "+12015550171"


class _VirtualClock:
    def __init__(self, start: float = 100.0, step: float = 0.0):
        self.t = start
        self.step = step

    def __call__(self) -> float:
        now = self.t
        self.t += self.step
        return now


class _SpoofRefStr(str):
    """Exact-str check witness: valid text wrapped in a `str` subclass."""


class _HostileWireStr(str):
    """`str` subclass whose dunders leak secrets or blow up if invoked."""

    def __repr__(self) -> str:
        return "LEAKED_REPR_SENTINEL_2716"

    def __str__(self) -> str:
        return "LEAKED_STR_SENTINEL_2716"

    def __len__(self) -> int:
        raise AssertionError("untrusted __len__ must not be called")


class _SpoofClassAsStr:
    """Non-`str` object spoofing `__class__ = str` to defeat `isinstance`."""

    @property
    def __class__(self):
        return str

    def __repr__(self) -> str:
        return "SPOOF_CLASS_SECRET_2716"


class _ExplodingClassObj:
    """Non-`str` object whose `__class__` property raises if accessed."""

    @property
    def __class__(self):
        raise RuntimeError("EXPLODING_CLASS_SECRET_2716")

    def __repr__(self) -> str:
        return "EXPLODING_REPR_SECRET_2716"


class _BadNameWire:
    def __init__(self, wire_name):
        self.wire = wire_name
        self.opened = 0

    def open_send(self, *, endpoint, body, client_ref):
        self.opened += 1
        raise AssertionError("wire.open_send must not be called")

    def send(self, *, endpoint, body, client_ref):
        self.opened += 1
        raise AssertionError("wire.send must not be called")


class _ScriptedWire:
    wire = "fake"

    def __init__(self, results):
        self._results = list(results)
        self.calls = []

    def send(self, *, endpoint, body, client_ref):
        self.calls.append((endpoint, body, client_ref))
        return self._results.pop(0)


class _StubCursor:
    def __init__(self, conn: _StubConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        self._conn.queries.append((sql, params))
        s = " ".join(sql.split())
        if "spine.current_tenant()" in s or "current_setting('app.tenant_id'" in s:
            self._rows = [(self._conn.tenant_id,)]
        elif "SELECT synthetic FROM spine.tenants" in s:
            self._rows = [(True,)]
        elif "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.slot = 'primary'" in s:
            self._rows = [(1, PRIMARY_SEAT, PRIMARY_ENDPOINT)]
        elif "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.revision = %s AND r.slot = 'backup'" in s:
            self._rows = []
        elif "global_send_freeze" in s or "tenant_send_freeze" in s:
            self._rows = [(False, False)]
        elif "SELECT p.page_id FROM spine.pages p WHERE p.tenant_id = %s AND p.acked_at IS NULL AND p.stale_sealed_at IS NOT NULL" in s:
            self._rows = []
        elif "SELECT d.page_id FROM spine.page_deliveries d" in s:
            self._rows = []
        elif "SELECT a.attempt_id FROM spine.page_delivery_attempts a" in s:
            self._rows = []
        elif "FROM spine.page_delivery_attempts a JOIN spine.pages p" in s:
            self._rows = []
        elif "SELECT d.page_id, d.roster_revision, r.endpoint FROM spine.page_deliveries d" in s:
            self._rows = []
        elif "SELECT p.page_id, p.subject_kind, p.contact_ref" in s:
            self._rows = [
                (pid, "escalation_task", PRIMARY_SEAT, True, False)
                for pid in self._conn.due_pages
            ]
        elif "SELECT acked_at, stale_sealed_at FROM spine.pages" in s:
            self._rows = [(None, None)]
        elif "INSERT INTO spine.page_delivery_attempts" in s:
            aid = params["attempt_id"]
            self._conn.attempts[aid] = {
                "page_id": params["page_id"],
                "slot": params["slot"],
                "try_no": params["try_no"],
                "wire": params["wire_name"],
                "revision": params["revision"],
                "state": "submitting",
                "provider_ref": None,
            }
            self._rows = [(aid,)]
        elif "UPDATE spine.page_delivery_attempts a SET state = %s" in s:
            outcome, provider_ref, _tid, attempt_id = params[:4]
            self._conn.settled_updates.append({
                "attempt_id": attempt_id,
                "page_id": self._conn.attempts[attempt_id]["page_id"],
                "outcome": outcome,
                "provider_ref": provider_ref,
            })
            rec = self._conn.attempts[attempt_id]
            rec["state"] = outcome
            rec["provider_ref"] = provider_ref
            self._rows = [(
                rec["page_id"], rec["slot"], rec["try_no"],
                rec["wire"], rec["revision"],
            )]
        elif "SELECT p.card_id, r.seat_ref FROM spine.pages p" in s:
            self._rows = [(CARD_ID, PRIMARY_SEAT)]
        elif "INSERT INTO spine.event_staging" in s:
            self._conn.staged_events.append({
                "literal": params[2],
                "payload": json.loads(params[3]),
            })
            self._rows = []
        else:
            raise AssertionError(f"Unexpected SQL in offline stub: {s}")

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows, self._rows = self._rows, []
        return rows


class _StubConn:
    def __init__(self, *, tenant_id: str = TENANT_ID,
                 due_pages: tuple[str, ...] = (PAGE_1, PAGE_2)):
        self.tenant_id = tenant_id
        self.due_pages = list(due_pages)
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(
            transaction_status=psycopg.pq.TransactionStatus.IDLE)
        self.queries: list[tuple[str, object]] = []
        self.attempts: dict[object, dict] = {}
        self.settled_updates: list[dict] = []
        self.staged_events: list[dict] = []

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return _StubCursor(self)


class PageDelivery2716Tests(unittest.TestCase):
    # ── Part 1: _valid_provider_ref & beat/deliver_due settlement ──────

    def test_valid_provider_ref_rejects_controls_separators_bidi_surrogates_and_oversized(self):
        large_html_pii_dump = (
            "<html><body>502 Bad Gateway for contact jane@example.edu "
            + ("details from campus.example.org " * 70_000)
            + "</body></html>"
        )
        self.assertGreater(len(large_html_pii_dump), 2 * 1024 * 1024)

        bad_cases = (
            ("c0_nul", "SM-1\x00"),
            ("c0_crlf", "SM-1\r\nFAKE"),
            ("c0_lf", "SM-1\nFAKE"),
            ("c0_cr", "SM-1\rFAKE"),
            ("c0_tab", "SM-1\tFAKE"),
            ("c0_esc_ansi", "\x1b[31mSM-1"),
            ("c0_us", "SM-1\x1f"),
            ("del", "SM-1\x7f"),
            ("c1_pad", "\x80SM-1"),
            ("c1_nel", "\x85SM-1"),
            ("c1_csi", "\x9b31mSM-1"),
            ("c1_apc", "SM-1\x9f"),
            ("unicode_line_sep", "SM-1\u2028FAKE"),
            ("unicode_para_sep", "SM-1\u2029FAKE"),
            ("bidi_lre", "SM-\u202a1234"),
            ("bidi_rle", "SM-\u202b1234"),
            ("bidi_pdf", "SM-\u202c1234"),
            ("bidi_lro", "SM-\u202d1234"),
            ("bidi_rlo", "SM-\u202e1234"),
            ("bidi_lri_pdi", "\u2066SM-1\u2069"),
            ("bidi_rli_pdi", "\u2067SM-1\u2069"),
            ("bidi_fsi_pdi", "\u2068SM-1\u2069"),
            ("lone_surrogate_high", "SM-\ud800"),
            ("lone_surrogate_low", "SM-\udfff"),
            ("empty", ""),
            ("spaces_only", "   "),
            ("zwsp_only", "\u200b"),
            ("zwj_only", "\u200d"),
            ("bom_only", "\ufeff"),
            ("ideographic_space_only", "\u3000"),
            ("nbsp_only", "\u00a0"),
            ("none", None),
            ("int", 12345),
            ("bytes", b"SM-fictional-001"),
            ("str_subclass", _SpoofRefStr("SM-fictional-001")),
            ("len_257_ascii", "a" * 257),
            ("utf8_258_bytes_129_chars", "\u00e9" * 129),
            ("utf8_260_bytes_65_emoji", "\U0001f600" * 65),
            ("multi_mb_html_pii_dump", large_html_pii_dump),
        )
        for label, bad_ref in bad_cases:
            with self.subTest(case=label):
                self.assertFalse(
                    page_delivery._valid_provider_ref(bad_ref),
                    f"expected _valid_provider_ref to reject {label}")

    def test_valid_provider_ref_accepts_lawful_single_line_refs_within_256_utf8_bytes(self):
        good_cases = (
            ("fictional_sm", "SM-fictional-001"),
            ("twilio_shape_34", "SM" + "a1b2c3d4" * 4),
            ("uuid_ref", str(uuid.uuid4())),
            ("exact_256_ascii", "a" * 256),
            ("exact_256_utf8_2byte", "\u00e9" * 128),
            ("exact_256_utf8_4byte", "\U0001f600" * 64),
            ("lawful_non_ascii", "ref-caf\u00e9-01"),
            ("bidi_mark_allowed", "SM-ref-\u200e1"),
        )
        for label, good_ref in good_cases:
            with self.subTest(case=label):
                self.assertTrue(
                    page_delivery._valid_provider_ref(good_ref),
                    f"expected _valid_provider_ref to accept {label}")

    def test_beat_and_deliver_due_settle_malicious_and_oversized_refs_as_unknown(self):
        large_html_pii_dump = (
            "<html><body>502 Bad Gateway for jane@example.edu "
            + ("contact ops@example.org " * 90_000)
            + "</body></html>"
        )
        self.assertGreater(len(large_html_pii_dump), 2 * 1024 * 1024)

        malicious_refs = (
            ("c0_crlf", "SM-1\r\nFAKE"),
            ("c0_esc", "\x1b[31mSM-1"),
            ("c0_nul", "SM-1\x00"),
            ("c1_nel", "\x85SM-1"),
            ("line_sep", "SM-1\u2028FAKE"),
            ("para_sep", "SM-1\u2029FAKE"),
            ("bidi_rlo", "SM-\u202e1234"),
            ("bidi_isolate", "\u2066SM-1\u2069"),
            ("lone_surrogate", "SM-\ud800"),
            ("over_256_ascii", "X" * 257),
            ("over_256_utf8_bytes", "\u00e9" * 129),
            ("multi_mb_html_pii", large_html_pii_dump),
        )
        for entry_name, call in (
            ("beat", lambda c, w: page_delivery.beat(
                c, tenant_id=TENANT_ID, wire=w,
                judgment=page_delivery.Judgment(clock=_VirtualClock()))),
            ("deliver_due", lambda c, w: page_delivery.deliver_due(
                c, tenant_id=TENANT_ID, wire=w,
                judgment=page_delivery.Judgment(clock=_VirtualClock()))),
        ):
            for label, bad_ref in malicious_refs:
                with self.subTest(entry=entry_name, case=label):
                    conn = _StubConn(due_pages=(PAGE_1, PAGE_2))
                    wire = _ScriptedWire([bad_ref, "SM-fictional-ok-2"])
                    out = call(conn, wire)

                    self.assertEqual(out["sent"], 2, out)
                    self.assertEqual(out["unknown"], 1, out)
                    self.assertEqual(out["accepted"], 1, out)
                    self.assertEqual(out["refused"], 0, out)

                    by_page = {u["page_id"]: u for u in conn.settled_updates}
                    self.assertEqual(by_page[PAGE_1]["outcome"], "unknown")
                    self.assertIsNone(by_page[PAGE_1]["provider_ref"])
                    self.assertEqual(by_page[PAGE_2]["outcome"], "accepted")
                    self.assertEqual(
                        by_page[PAGE_2]["provider_ref"], "SM-fictional-ok-2")

                    seals = {
                        e["payload"]["page_id"]: e["payload"]
                        for e in conn.staged_events
                        if e["literal"] == "page.delivery_attempted"
                    }
                    self.assertEqual(seals[PAGE_1]["outcome"], "unknown")
                    self.assertEqual(seals[PAGE_2]["outcome"], "accepted")

    def test_slow_invalid_provider_ref_trips_judgment_as_unanswered(self):
        conn = _StubConn(due_pages=(PAGE_1, PAGE_2))
        wire = _ScriptedWire(["SM-1\r\nFAKE", "SM-fictional-ok-2"])
        # Each clock tick advances by WIRE_BOUND so page 1's send reaches WIRE_BOUND.
        judgment = page_delivery.Judgment(
            clock=_VirtualClock(step=page_delivery.WIRE_BOUND))
        out = page_delivery.deliver_due(
            conn, tenant_id=TENANT_ID, wire=wire, judgment=judgment)

        self.assertTrue(judgment.found)
        self.assertEqual(out["sent"], 1, out)
        self.assertEqual(out["unknown"], 1, out)
        self.assertEqual(out["accepted"], 0, out)
        self.assertEqual(out.get("not_attempted"), 1, out)
        self.assertEqual(len(wire.calls), 1)

    def test_deliver_due_accepts_lawful_provider_ref_verbatim(self):
        for ref in ("SM-fictional-001", "a" * 256, "\u00e9" * 128,
                    "ref-caf\u00e9-01"):
            with self.subTest(ref_len=len(ref)):
                conn = _StubConn(due_pages=(PAGE_1,))
                wire = _ScriptedWire([ref])
                out = page_delivery.deliver_due(
                    conn, tenant_id=TENANT_ID, wire=wire,
                    judgment=page_delivery.Judgment(clock=_VirtualClock()))
                self.assertEqual(out["sent"], 1, out)
                self.assertEqual(out["accepted"], 1, out)
                self.assertEqual(out["unknown"], 0, out)
                self.assertEqual(len(conn.settled_updates), 1)
                self.assertEqual(conn.settled_updates[0]["outcome"], "accepted")
                self.assertEqual(conn.settled_updates[0]["provider_ref"], ref)

    # ── Part 2: _wire_name zero value reflection ───────────────────────

    def test_wire_name_never_reflects_untrusted_values_or_secrets(self):
        secret_cases = (
            ("secret_str", "SENTINEL_WIRE_SECRET_2716", "str",
             ("SENTINEL_WIRE_SECRET_2716",)),
            ("multiline_secret", "BAD\r\nWIRE_SECRET_2716", "str",
             ("BAD", "WIRE_SECRET_2716")),
            ("overlong_secret", "a" * 40 + "TAIL_SECRET_2716", "str",
             ("TAIL_SECRET_2716", "a" * 20)),
            ("secret_bytes", b"BYTES_SECRET_2716", "bytes",
             ("BYTES_SECRET_2716",)),
            ("secret_list", ["LIST_SECRET_2716"], "list",
             ("LIST_SECRET_2716",)),
            ("secret_dict", {"token": "DICT_SECRET_2716"}, "dict",
             ("DICT_SECRET_2716", "token")),
            ("none_wire", None, "NoneType", ()),
            ("int_wire", 987654321, "int", ("987654321",)),
            ("hostile_str_subclass", _HostileWireStr("fake"), "_HostileWireStr",
             ("fake", "LEAKED_REPR_SENTINEL_2716", "LEAKED_STR_SENTINEL_2716")),
            ("mock_spec_str", mock.Mock(spec=str), "Mock",
             ("Mock(",)),
            ("spoofed_dunder_class_str", _SpoofClassAsStr(),
             "_SpoofClassAsStr", ("SPOOF_CLASS_SECRET_2716",)),
            ("exploding_dunder_class", _ExplodingClassObj(),
             "_ExplodingClassObj",
             ("EXPLODING_CLASS_SECRET_2716", "EXPLODING_REPR_SECRET_2716")),
        )

        for label, bad_name, expected_type, forbidden_substrings in secret_cases:
            for entry_name, invoke in (
                ("beat", lambda c, w: page_delivery.beat(
                    c, tenant_id=TENANT_ID, wire=w,
                    judgment=page_delivery.Judgment(clock=_VirtualClock()))),
                ("deliver_due", lambda c, w: page_delivery.deliver_due(
                    c, tenant_id=TENANT_ID, wire=w,
                    judgment=page_delivery.Judgment(clock=_VirtualClock()))),
            ):
                with self.subTest(entry=entry_name, case=label):
                    conn = _StubConn(due_pages=(PAGE_1,))
                    wire = _BadNameWire(bad_name)
                    with self.assertRaises(ValueError) as ctx:
                        invoke(conn, wire)

                    msg = str(ctx.exception)
                    self.assertEqual(conn.queries, [],
                                     "must reject wire.wire before any SQL")
                    self.assertEqual(wire.opened, 0,
                                     "must reject wire.wire before wire open")
                    self.assertIn(expected_type, msg)
                    for secret in forbidden_substrings:
                        self.assertNotIn(
                            secret, msg,
                            f"ValueError reflected untrusted value {secret!r}")
                        self.assertNotIn(
                            secret, repr(ctx.exception),
                            f"ValueError repr reflected untrusted value {secret!r}")
                    if issubclass(type(bad_name), str):
                        self.assertIn(str(str.__len__(bad_name)), msg)

    def test_wire_name_accepts_valid_ascii_names(self):
        for valid in ("a", "fake", "twilio", "a" + "0" * 31, "wire_1_ok"):
            with self.subTest(wire=valid):
                self.assertEqual(
                    page_delivery._wire_name(SimpleNamespace(wire=valid)),
                    valid)


if __name__ == "__main__":
    unittest.main()
