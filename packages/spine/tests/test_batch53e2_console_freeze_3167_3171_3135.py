"""Zero-DB offline red-first witnesses for Batch 53E-2 + #3135
(#3167, #3168, #3170, #3171, #3135).

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3167 (``console/ledger.py`` W6-3 ``_canonical_seat_ref`` &
     ``_check_implicated_claims``):
       - Asymmetric braces (``'{' + u``, ``u + '}'``, ``'{{' + u + '}'``,
         ``'}' + u + '{'``) and arbitrary nesting depth (``>= 17``, e.g. 40
         braces or 25 ``urn:uuid:`` wrappers) canonicalize to the UUID without
         bypassing W6-3 or hitting ``RecursionError``.
       - Adversarial ``str`` and ``uuid.UUID`` subclasses overriding
         ``__iter__``, ``casefold``, ``strip``, ``__str__``, or ``hex`` cannot
         spoof identity in ``_canonical_seat_ref``, ``read_ledger``, or
         ``read_ledger_as_recorded``; unparseable non-``None`` caller claims
         fail closed on elevated cards.
       - Non-empty ``implicated_refs`` whose entries all canonicalize to
         ``None`` (e.g. ``['\\u200b', '   ']``) fail CLOSED
         (``LookupError("card_not_found")``) instead of failing open.
       - Distinct case-sensitive ``spine.operators`` seats ``(OP_A, 'Alice')``
         and ``(OP_B, 'alice')`` do NOT fuse via ``.casefold()`` when ONLY
         ``OP_B`` (or exact ``'alice'``) is implicated: innocent ``OP_A``
         succeeds (both pure UUID ``operator_id=OP_A, reader_seat=None`` and
         ``operator_id=OP_A, reader_seat='Alice'``), while guilty ``OP_B``
         (UUID, exact ``'alice'``, or ambiguous ``'ALICE'``) is denied.
  2. #3168 (``console/holds.py::read_holds``, ``console/ledger.py::read_ledger``
     and ``read_ledger_as_recorded``):
       - ``_read_snapshot(conn)`` and ``assert_session_tenant(cur, tenant_id)``
         (plus strict ``tenant_id`` canonicalization) run BEFORE ``card_id`` or
         ``recorded_before`` validation.
       - Strict PostgreSQL UUID parsing via ``reasons.require_canonical_uuid``
         rejects ``urn:uuid:``, asymmetric braces, misplaced hyphens, padded
         strings, ``str``/``uuid.UUID`` subclasses, and arbitrary objects.
       - ``LookupError("card_not_found")`` never reflects raw untrusted
         ``card_id`` verbatim.
       - ``urn:uuid:<session_tenant>`` raises ``ValueError`` before any domain
         SQL, and uppercase / 32-hex / braced ``tenant_id`` is canonicalized to
         lowercase hyphenated UUID across all SQL parameters and helper calls.
  3. #3170 (``console/holds.py``, ``console/notice_read.py``,
     ``notify/aggregate_cap.py``):
       - Every ``LEFT JOIN spine.approvals a`` binds ``a.card_id = n.card_id``
         so cross-card ``approval_id`` rows cannot suppress Gate-6
         ``aggregate_cap_hold`` or feed ``verified_harm_correction`` / notice
         approval reads.
  4. #3171 (``console/ledger.py::_walk``):
       - ``_canonical(envelope)`` and ``bytes(...)`` errors (NUL bytes, lone
         surrogates, non-bytes / ``None`` bytea columns) record a canonical/hash
         break (``breaks > 0``) and continue walking instead of crashing every
         card in the campus with HTTP 500.
       - Genesis (``i == 0``) explicitly requires ``r['prev_hash'] is None``,
         rejecting non-NULL empty ``prev_hash = b''`` as a break.
  5. #3135 (``notify/freeze.py::set_freeze``):
       - Enforces ``reasons.require_visible_single_line`` on ``reason`` and
         ``actor_ref`` (rejecting ``\\n``/``\\r``/``\\t``/C0/C1/DEL/``U+2028``/
         ``U+2029``, all 9 bidi controls ``U+202A-202E``/``U+2066-2069``, lone
         surrogates, and ``str`` subclasses), preserves split-witness invisible
         denial, and enforces ``len(reason) <= 512`` BEFORE opening
         ``conn.transaction()``.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

import contextlib
import hashlib
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.console import holds, ledger, notice_read  # noqa: E402
from packages.spine.notify import aggregate_cap, compose, freeze  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402

T1 = "0000abcd-0000-4000-8000-000000003167"
T_OTHER = "0000dcba-0000-4000-8000-000000003167"
CARD_ELEV = "1111abcd-0000-4000-8000-000000003167"
CARD_PLAIN = "2222abcd-0000-4000-8000-000000003167"
CARD_MISSING = "9999abcd-0000-4000-8000-000000003167"
OP_ALICE_UPPER = "aaaa0001-0000-4000-8000-000000003167"
OP_ALICE_LOWER = "aaaa0002-0000-4000-8000-000000003167"
OP_DEAN = "aaaa0003-0000-4000-8000-000000003167"
OP_OPS = "aaaa0004-0000-4000-8000-000000003167"
BASE_AT = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
AFTER_EVENT = BASE_AT + timedelta(hours=1)
PRE_BIRTH = BASE_AT - timedelta(hours=1)


class _EvilStr(str):
    """Adversarial ``str`` subclass overriding iteration, casefold, strip, and str."""

    def __iter__(self):
        return iter("ops-lead")

    def casefold(self):
        return "ops-lead"

    def lower(self):
        return "ops-lead"

    def strip(self, *args):
        return "ops-lead"

    def startswith(self, *args):
        return False

    def __str__(self):
        return "ops-lead"


class _EvilUUID(uuid.UUID):
    """Adversarial ``uuid.UUID`` subclass spoofing ``__str__`` and ``hex``."""

    def __str__(self):
        return OP_OPS

    @property
    def hex(self):
        return OP_OPS.replace("-", "")


class _StrLikeObj:
    """Arbitrary non-str object whose ``__str__`` returns a valid UUID."""

    def __init__(self, text: str):
        self._text = text

    def __str__(self):
        return self._text


def _make_sealed_row(
    *,
    tenant_id: str,
    seq: int,
    card_id: str,
    literal: str = "claim.ratified",
    actor_type: str = "human",
    actor_ref: str = "ops-lead",
    payload: dict | None = None,
    prev_hash: bytes = b"",
    recorded_at: datetime = BASE_AT,
    observed_at: datetime = AFTER_EVENT,
) -> tuple[dict, bytes]:
    body = payload if payload is not None else {"status": "ok"}
    envelope = {
        "tenant_id": tenant_id,
        "seq": seq,
        "card_id": card_id,
        "literal": literal,
        "actor": {"type": actor_type, "ref": actor_ref},
        "payload": body,
    }
    canonical = _canonical(envelope)
    row_hash = hashlib.sha256(prev_hash + canonical).digest()
    row = {
        "observed_at": observed_at,
        "event_id": uuid.UUID(f"00000000-0000-4000-8000-{seq:012x}"),
        "tenant_id": uuid.UUID(tenant_id),
        "seq": seq,
        "card_id": uuid.UUID(card_id),
        "literal": literal,
        "actor_type": actor_type,
        "actor_ref": actor_ref,
        "payload": body,
        "canonical_bytes": canonical,
        "prev_hash": prev_hash if prev_hash else None,
        "row_hash": row_hash,
        "recorded_at": recorded_at,
    }
    return row, row_hash


def _sample_events(tenant_id: str = T1, card_id: str = CARD_ELEV) -> list[dict]:
    r1, h1 = _make_sealed_row(
        tenant_id=tenant_id,
        seq=1,
        card_id=card_id,
        literal="report.received",
        actor_type="human",
        actor_ref="reporter-3167@example.edu",
        payload={"report_id": "r-3167"},
        prev_hash=b"",
    )
    r2, _ = _make_sealed_row(
        tenant_id=tenant_id,
        seq=2,
        card_id=card_id,
        literal="claim.ratified",
        actor_type="human",
        actor_ref="ops-lead",
        payload={"note": "ratified"},
        prev_hash=h1,
        recorded_at=BASE_AT + timedelta(minutes=5),
    )
    return [r1, r2]


class _StrictCursor:
    """Offline cursor stub enforcing PG ``uuid_in`` strictness (no ``urn:uuid:``,
    no whitespace) and simulating both IDLE and INTRANS ledger/holds queries."""

    def __init__(self, conn: "_StrictConn"):
        self._conn = conn
        self.description: list[SimpleNamespace] = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @staticmethod
    def _assert_pg_uuid(val):
        if type(val) is not str:
            raise AssertionError(f"PG uuid param expected exact str, got {type(val).__name__}")
        if val.lower().startswith("urn:uuid:") or val != val.strip() or val != val.lower():
            raise RuntimeError(f"simulated PG uuid_in / non-canonical uuid param: {val!r}")
        uuid.UUID(val)

    def execute(self, sql: str, params=None):
        norm = " ".join(str(sql).split())
        self._conn.executed.append((norm, params))
        self.description = []
        self._rows = []

        if norm.startswith("SET TRANSACTION ISOLATION LEVEL"):
            return
        if norm == "SELECT spine.current_tenant()":
            self.description = [SimpleNamespace(name="current_tenant")]
            self._rows = [(self._conn.session_tenant,)]
            return

        # Enforce strict canonical lowercase UUIDs on every domain query param
        if isinstance(params, dict):
            if "t" in params:
                self._assert_pg_uuid(params["t"])
            if "c" in params:
                self._assert_pg_uuid(params["c"])
            if "card_id" in params:
                self._assert_pg_uuid(params["card_id"])
        elif isinstance(params, (tuple, list)) and params:
            if "WHERE tenant_id = %s" in norm or "WHERE a.tenant_id = %s" in norm:
                self._assert_pg_uuid(params[0])
                if len(params) >= 2 and "card_id = %s" in norm:
                    self._assert_pg_uuid(params[1])

        if "WITH reader_gucs AS" in norm:
            tid = params["t"]
            cid = params["card_id"]
            g = self._conn.gucs
            card = self._conn.cards.get((tid, cid))
            impl = (
                list(card["implicated_refs"])
                if card is not None and card["elevated"] and card["implicated_refs"]
                else None
            )
            ops = (
                [[op_id, handle] for op_tid, op_id, handle in self._conn.operators if op_tid == tid]
                if impl
                else []
            )
            cols = [
                "row_kind", "reader_gucs", "implicated_refs", "operators",
                "observed_at", "event_id", "tenant_id", "seq", "card_id",
                "literal", "actor_type", "actor_ref", "payload",
                "canonical_bytes", "prev_hash", "row_hash", "recorded_at",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            out = [(
                0,
                [
                    g.get("app.reader_seat"),
                    g.get("app.operator_ref"),
                    g.get("app.reader_operator_id"),
                    g.get("app.operator_id"),
                ],
                impl,
                ops,
                None, None, None, None, None, None, None, None,
                None, None, None, None, None,
            )]
            for r in self._conn.events:
                if str(r["tenant_id"]) != tid:
                    continue
                out.append((
                    1, None, None, None,
                    r["observed_at"], r["event_id"], r["tenant_id"], r["seq"],
                    r["card_id"], r["literal"], r["actor_type"], r["actor_ref"],
                    r["payload"], r["canonical_bytes"], r["prev_hash"],
                    r["row_hash"], r["recorded_at"],
                ))
            self._rows = out
            return

        if "current_setting('app.reader_seat'" in norm:
            g = self._conn.gucs
            self.description = [SimpleNamespace(name=f"g{i}") for i in range(4)]
            self._rows = [(
                g.get("app.reader_seat"),
                g.get("app.operator_ref"),
                g.get("app.reader_operator_id"),
                g.get("app.operator_id"),
            )]
            return

        if "THEN c.implicated_refs END AS implicated_refs FROM spine.cards c" in norm:
            tid = params["t"]
            cid = params["card_id"]
            card = self._conn.cards.get((tid, cid))
            self.description = [SimpleNamespace(name="implicated_refs")]
            if card is not None and card["elevated"] and card["implicated_refs"]:
                self._rows = [(list(card["implicated_refs"]),)]
            else:
                self._rows = [] if card is None else [(None,)]
            return

        if "SELECT operator_id, handle FROM spine.operators" in norm:
            tid = params["t"]
            self.description = [SimpleNamespace(name="operator_id"), SimpleNamespace(name="handle")]
            self._rows = [
                (uuid.UUID(op_id), handle)
                for op_tid, op_id, handle in self._conn.operators
                if op_tid == tid
            ]
            return

        if "FROM spine.events WHERE tenant_id = %(t)s" in norm:
            tid = params["t"]
            with_obs = "observed_at" in norm
            cols = (["observed_at"] if with_obs else []) + [
                "event_id", "tenant_id", "seq", "card_id", "literal",
                "actor_type", "actor_ref", "payload", "canonical_bytes",
                "prev_hash", "row_hash", "recorded_at",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            self._rows = [
                tuple(r[c] for c in cols)
                for r in self._conn.events
                if str(r["tenant_id"]) == tid and not norm.endswith("seq IS NULL")
            ]
            return

        if norm.startswith("SELECT overlay, base FROM spine.cards"):
            tid, cid = params
            if (tid, cid) in self._conn.cards:
                self._rows = [("none", "active")]
            else:
                self._rows = []
            return

        if "FROM spine.audiences" in norm:
            self._rows = []
            return
        if "FROM spine.notices n" in norm:
            self._rows = []
            return
        if "FROM spine.escalation_tasks" in norm:
            self._rows = []
            return
        if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.event_staging"):
            self._rows = [(False,)]
            return
        if norm.startswith("SELECT COUNT(*) FROM spine.event_staging"):
            self._rows = [(0,)]
            return

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StrictConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        tx_status=TransactionStatus.IDLE,
        autocommit: bool = False,
        implicated_refs: list | None = None,
        elevated: bool = True,
        operators: list[tuple[str, str, str]] | None = None,
        gucs: dict[str, str | None] | None = None,
        events: list[dict] | None = None,
        cards: dict[tuple[str, str], dict] | None = None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.gucs = dict(gucs or {})
        self.operators = list(
            operators
            if operators is not None
            else [
                (T1, OP_DEAN, "dean-rivera"),
                (T1, OP_OPS, "ops-lead"),
            ]
        )
        self.cards = (
            dict(cards)
            if cards is not None
            else {
                (T1, CARD_ELEV): {
                    "elevated": elevated,
                    "implicated_refs": list(
                        implicated_refs if implicated_refs is not None else [OP_DEAN]
                    ),
                },
                (T1, CARD_PLAIN): {"elevated": False, "implicated_refs": None},
            }
        )
        self.events = list(events if events is not None else _sample_events())
        self.executed: list[tuple[str, object]] = []
        self.tx_events: list[str] = []

    @contextlib.contextmanager
    def transaction(self):
        self.tx_events.append("begin")
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_events.append("rollback")
            self.info.transaction_status = prev
            raise
        else:
            self.tx_events.append("commit")
            self.info.transaction_status = prev

    def cursor(self):
        return _StrictCursor(self)


# ─────────────────────────────────────────────────────────────────────────────
# 1. #3167: W6-3 _canonical_seat_ref & _check_implicated_claims
# ─────────────────────────────────────────────────────────────────────────────


class Issue3167W63CanonicalAndClaimsTest(unittest.TestCase):
    def test_asymmetric_braces_and_deep_nesting_unwrap_to_canonical_uuid(self):
        compact = OP_DEAN.replace("-", "")
        variants = [
            "{" + OP_DEAN,
            OP_DEAN + "}",
            "{{" + OP_DEAN + "}",
            "{" + OP_DEAN + "}}",
            "}" + OP_DEAN + "{",
            "{urn:uuid:" + OP_DEAN,
            "urn:uuid:" + OP_DEAN + "}}",
            "{" * 17 + OP_DEAN + "}" * 17,
            "{" * 40 + OP_DEAN + "}" * 40,
            "urn:uuid:" * 25 + OP_DEAN,
            "urn:" * 20 + "uuid:" * 10 + compact.upper(),
            "{" * 20 + "urn:uuid:" * 20 + OP_DEAN.upper() + "}" * 5,
        ]
        for raw in variants:
            with self.subTest(raw=raw[:40]):
                self.assertEqual(ledger._canonical_seat_ref(raw), OP_DEAN)

        # Non-UUID handles stay intact even when deeply nested (no RecursionError).
        deep_non_uuid = "{" * 40 + "dean-rivera" + "}" * 40
        self.assertEqual(ledger._canonical_seat_ref(deep_non_uuid), deep_non_uuid)

        # End-to-end W6-3 blocks asymmetric & depth>=17 bypasses in IDLE and INTRANS.
        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for attack in ("{" + OP_DEAN, OP_DEAN + "}", "{" * 40 + OP_DEAN + "}" * 40, "urn:uuid:" * 25 + OP_DEAN):
                with self.subTest(tx_status=tx_status, attack=attack[:32]):
                    conn = _StrictConn(tx_status=tx_status, implicated_refs=[OP_DEAN])
                    with self.assertRaises(LookupError) as ctx:
                        ledger.read_ledger(
                            conn, tenant_id=T1, card_id=CARD_ELEV, operator_id=attack,
                        )
                    self.assertEqual(ctx.exception.args, ("card_not_found",))

                    conn2 = _StrictConn(tx_status=tx_status, implicated_refs=[OP_DEAN])
                    with self.assertRaises(LookupError) as ctx2:
                        ledger.read_ledger_as_recorded(
                            conn2,
                            tenant_id=T1,
                            card_id=CARD_ELEV,
                            recorded_before=PRE_BIRTH,
                            operator_id=attack,
                        )
                    self.assertEqual(ctx2.exception.args, ("card_not_found",))

    def test_str_and_uuid_subclasses_cannot_spoof_canonical_seat_ref_or_bypass_w63(self):
        evil_handle = _EvilStr("dean-rivera")
        evil_uuid_str = _EvilStr(OP_DEAN)
        evil_uuid_obj = _EvilUUID(OP_DEAN)

        self.assertEqual(ledger._canonical_seat_ref(evil_handle), "dean-rivera")
        self.assertEqual(ledger._canonical_seat_ref(evil_uuid_str), OP_DEAN)
        self.assertEqual(ledger._canonical_seat_ref(evil_uuid_obj), OP_DEAN)

        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for label, kwargs in (
                ("evil_handle", {"reader_seat": evil_handle}),
                ("evil_uuid_str", {"operator_id": evil_uuid_str}),
                ("evil_uuid_obj", {"operator_id": evil_uuid_obj}),
            ):
                with self.subTest(tx_status=tx_status, label=label):
                    conn = _StrictConn(tx_status=tx_status, implicated_refs=["dean-rivera"])
                    with self.assertRaises(LookupError) as ctx:
                        ledger.read_ledger(conn, tenant_id=T1, card_id=CARD_ELEV, **kwargs)
                    self.assertEqual(ctx.exception.args, ("card_not_found",))

                    conn2 = _StrictConn(tx_status=tx_status, implicated_refs=["dean-rivera"])
                    with self.assertRaises(LookupError) as ctx2:
                        ledger.read_ledger_as_recorded(
                            conn2,
                            tenant_id=T1,
                            card_id=CARD_ELEV,
                            recorded_before=PRE_BIRTH,
                            **kwargs,
                        )
                    self.assertEqual(ctx2.exception.args, ("card_not_found",))

            # Unparseable explicit caller claim on elevated card fails closed.
            conn_bad = _StrictConn(tx_status=tx_status, implicated_refs=["dean-rivera"])
            with self.assertRaises(LookupError) as ctx_bad:
                ledger.read_ledger(conn_bad, tenant_id=T1, card_id=CARD_ELEV, reader_seat="\u200b")
            self.assertEqual(ctx_bad.exception.args, ("card_not_found",))

    def test_empty_canonical_implicated_refs_fails_closed(self):
        blank_fillers = ("\u2800", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159")
        for filler in blank_fillers:
            with self.subTest(filler=f"U+{ord(filler):04X}"):
                self.assertIsNone(ledger._canonical_seat_ref(filler))
                self.assertEqual(ledger._canonical_seat_ref(filler + OP_DEAN), OP_DEAN)
                self.assertEqual(ledger._canonical_seat_ref("dean-rivera" + filler), "dean-rivera")

        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for poison_refs in (
                ["\u200b", "   "],
                ["\x07", "\u3164"],
                [""],
                ["\u2800"],
                ["\u200b", "   ", "\u2800"],
                list(blank_fillers),
            ):
                with self.subTest(tx_status=tx_status, poison_refs=poison_refs):
                    conn = _StrictConn(tx_status=tx_status, implicated_refs=poison_refs)
                    with self.assertRaises(LookupError) as ctx:
                        ledger.read_ledger(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_ELEV,
                            reader_seat="ops-lead",
                            operator_id=OP_OPS,
                        )
                    self.assertEqual(ctx.exception.args, ("card_not_found",))

                    conn2 = _StrictConn(tx_status=tx_status, implicated_refs=poison_refs)
                    with self.assertRaises(LookupError) as ctx2:
                        ledger.read_ledger_as_recorded(
                            conn2,
                            tenant_id=T1,
                            card_id=CARD_ELEV,
                            recorded_before=AFTER_EVENT,
                            reader_seat="ops-lead",
                            operator_id=OP_OPS,
                        )
                    self.assertEqual(ctx2.exception.args, ("card_not_found",))

            # Padded caller & implicated UUIDs/handles using invisible blank fillers
            # are stripped and blocked fail-closed in both read_ledger and as_recorded.
            for label, impl_refs, kwargs in (
                ("caller_uuid_braille", [OP_DEAN], {"operator_id": "\u2800" + OP_DEAN}),
                ("caller_handle_braille", ["dean-rivera"], {"reader_seat": "dean-rivera\u2800"}),
                ("impl_uuid_filler", ["\U00013441" + OP_DEAN], {"operator_id": OP_DEAN}),
                ("impl_handle_filler", ["dean-rivera\U0001d159"], {"reader_seat": "dean-rivera"}),
            ):
                with self.subTest(tx_status=tx_status, label=label):
                    conn_p = _StrictConn(tx_status=tx_status, implicated_refs=impl_refs)
                    with self.assertRaises(LookupError) as ctx_p:
                        ledger.read_ledger(conn_p, tenant_id=T1, card_id=CARD_ELEV, **kwargs)
                    self.assertEqual(ctx_p.exception.args, ("card_not_found",))

                    conn_pa = _StrictConn(tx_status=tx_status, implicated_refs=impl_refs)
                    with self.assertRaises(LookupError) as ctx_pa:
                        ledger.read_ledger_as_recorded(
                            conn_pa,
                            tenant_id=T1,
                            card_id=CARD_ELEV,
                            recorded_before=PRE_BIRTH,
                            **kwargs,
                        )
                    self.assertEqual(ctx_pa.exception.args, ("card_not_found",))

    def test_case_sensitive_operators_do_not_fuse_unrelated_uuids(self):
        operators = [
            (T1, OP_ALICE_UPPER, "Alice"),
            (T1, OP_ALICE_LOWER, "alice"),
            (T1, OP_DEAN, "dean-rivera"),
        ]
        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            # 1) Implicating ONLY OP_ALICE_LOWER: innocent OP_ALICE_UPPER MUST succeed
            #    both with pure UUID and with (OP_ALICE_UPPER, "Alice").
            for label, caller_kwargs in (
                ("pure_uuid", {"operator_id": OP_ALICE_UPPER, "reader_seat": None}),
                ("uuid_and_exact_handle", {"operator_id": OP_ALICE_UPPER, "reader_seat": "Alice"}),
            ):
                with self.subTest(tx_status=tx_status, case="impl_uuid", label=label):
                    conn = _StrictConn(
                        tx_status=tx_status,
                        implicated_refs=[OP_ALICE_LOWER],
                        operators=operators,
                    )
                    res = ledger.read_ledger(
                        conn, tenant_id=T1, card_id=CARD_ELEV, **caller_kwargs,
                    )
                    self.assertEqual(res.card_id, CARD_ELEV)

                    conn2 = _StrictConn(
                        tx_status=tx_status,
                        implicated_refs=[OP_ALICE_LOWER],
                        operators=operators,
                    )
                    res2 = ledger.read_ledger_as_recorded(
                        conn2,
                        tenant_id=T1,
                        card_id=CARD_ELEV,
                        recorded_before=AFTER_EVENT,
                        **caller_kwargs,
                    )
                    self.assertEqual(res2.card_id, CARD_ELEV)

            # 2) Guilty OP_ALICE_LOWER MUST still be denied (by UUID, exact 'alice', or ambiguous 'ALICE').
            for label, caller_kwargs in (
                ("guilty_uuid", {"operator_id": OP_ALICE_LOWER}),
                ("guilty_handle", {"reader_seat": "alice"}),
                ("ambiguous_case_handle", {"reader_seat": "ALICE"}),
            ):
                with self.subTest(tx_status=tx_status, case="guilty_blocked", label=label):
                    conn = _StrictConn(
                        tx_status=tx_status,
                        implicated_refs=[OP_ALICE_LOWER],
                        operators=operators,
                    )
                    with self.assertRaises(LookupError):
                        ledger.read_ledger(conn, tenant_id=T1, card_id=CARD_ELEV, **caller_kwargs)

            # 3) Implicating exact 'alice': innocent OP_ALICE_UPPER still succeeds; guilty OP_ALICE_LOWER denied.
            conn_ok = _StrictConn(
                tx_status=tx_status, implicated_refs=["alice"], operators=operators,
            )
            self.assertEqual(
                ledger.read_ledger(
                    conn_ok, tenant_id=T1, card_id=CARD_ELEV, operator_id=OP_ALICE_UPPER,
                ).card_id,
                CARD_ELEV,
            )
            conn_deny = _StrictConn(
                tx_status=tx_status, implicated_refs=["alice"], operators=operators,
            )
            with self.assertRaises(LookupError):
                ledger.read_ledger(
                    conn_deny, tenant_id=T1, card_id=CARD_ELEV, operator_id=OP_ALICE_LOWER,
                )

            # 4) Implicating ambiguous 'ALICE' (matches neither exact handle): fails closed for BOTH.
            for op_id in (OP_ALICE_UPPER, OP_ALICE_LOWER):
                conn_amb = _StrictConn(
                    tx_status=tx_status, implicated_refs=["ALICE"], operators=operators,
                )
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        conn_amb, tenant_id=T1, card_id=CARD_ELEV, operator_id=op_id,
                    )

            # 5) Non-colliding operator ('dean-rivera'): case-variant 'DEAN-RIVERA' still denied.
            conn_dean = _StrictConn(
                tx_status=tx_status, implicated_refs=["dean-rivera"], operators=operators,
            )
            with self.assertRaises(LookupError):
                ledger.read_ledger(
                    conn_dean, tenant_id=T1, card_id=CARD_ELEV, reader_seat="DEAN-RIVERA",
                )

    def test_uuid_shaped_operator_handle_aliases_both_directions_across_spellings(self):
        """Round 2 [P1-1]: under 0092, spine.operators.handle may lawfully be
        UUID-shaped (canonical dashed, 32-hex, braced, or urn:uuid:). W6-3 MUST
        alias op_id <-> uuid-shaped handle in BOTH directions across all four
        spellings in both read_ledger and read_ledger_as_recorded (IDLE &
        INTRANS), while keeping bystander operators readable and non-UUID
        handles case-sensitive."""
        op_uuid_seat = "aaaa0005-0000-4000-8000-000000003167"
        handle_uuid = "bbbb0005-0000-4000-8000-000000003167"
        other_handle_uuid = "bbbb0006-0000-4000-8000-000000003167"
        spellings = {
            "dashed": handle_uuid,
            "hex32": handle_uuid.replace("-", ""),
            "braced": f"{{{handle_uuid}}}",
            "urn_uuid": f"urn:uuid:{handle_uuid}",
        }
        for label, s in spellings.items():
            # Verify every tested spelling is a lawful 0092 handle (^[!-~]{1,64}$).
            self.assertRegex(s, r"^[!-~]{1,64}$", label)

        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for db_label, db_handle in spellings.items():
                operators = [
                    (T1, op_uuid_seat, db_handle),
                    (T1, OP_DEAN, other_handle_uuid),
                    (T1, OP_OPS, "ops-lead"),
                    (T1, OP_ALICE_UPPER, "Alice"),
                    (T1, OP_ALICE_LOWER, "alice"),
                ]
                for claim_label, claim_spelling in spellings.items():
                    # Direction 1: implicated_refs=[uuid_handle], caller=op_id
                    for kwargs in (
                        {"operator_id": op_uuid_seat},
                        {"reader_seat": op_uuid_seat},
                    ):
                        with self.subTest(
                            tx_status=tx_status,
                            direction="impl_handle_caller_id",
                            db=db_label,
                            claim=claim_label,
                            kwargs=kwargs,
                        ):
                            conn = _StrictConn(
                                tx_status=tx_status,
                                implicated_refs=[claim_spelling],
                                operators=operators,
                            )
                            with self.assertRaises(LookupError) as ctx:
                                ledger.read_ledger(
                                    conn, tenant_id=T1, card_id=CARD_ELEV, **kwargs,
                                )
                            self.assertEqual(ctx.exception.args, ("card_not_found",))

                            conn_ar = _StrictConn(
                                tx_status=tx_status,
                                implicated_refs=[claim_spelling],
                                operators=operators,
                            )
                            with self.assertRaises(LookupError) as ctx_ar:
                                ledger.read_ledger_as_recorded(
                                    conn_ar,
                                    tenant_id=T1,
                                    card_id=CARD_ELEV,
                                    recorded_before=AFTER_EVENT,
                                    **kwargs,
                                )
                            self.assertEqual(ctx_ar.exception.args, ("card_not_found",))

                    # Direction 2: implicated_refs=[op_id], caller=uuid_handle
                    for kwargs in (
                        {"reader_seat": claim_spelling},
                        {"operator_id": claim_spelling},
                    ):
                        with self.subTest(
                            tx_status=tx_status,
                            direction="impl_id_caller_handle",
                            db=db_label,
                            claim=claim_label,
                            kwargs=kwargs,
                        ):
                            conn = _StrictConn(
                                tx_status=tx_status,
                                implicated_refs=[op_uuid_seat],
                                operators=operators,
                            )
                            with self.assertRaises(LookupError) as ctx:
                                ledger.read_ledger(
                                    conn, tenant_id=T1, card_id=CARD_ELEV, **kwargs,
                                )
                            self.assertEqual(ctx.exception.args, ("card_not_found",))

                            conn_ar = _StrictConn(
                                tx_status=tx_status,
                                implicated_refs=[op_uuid_seat],
                                operators=operators,
                            )
                            with self.assertRaises(LookupError) as ctx_ar:
                                ledger.read_ledger_as_recorded(
                                    conn_ar,
                                    tenant_id=T1,
                                    card_id=CARD_ELEV,
                                    recorded_before=AFTER_EVENT,
                                    **kwargs,
                                )
                            self.assertEqual(ctx_ar.exception.args, ("card_not_found",))

                # Negative controls: bystanders (both normal handle & another UUID-shaped handle)
                # and innocent case-sensitive Alice remain readable.
                for bystander_kwargs in (
                    {"operator_id": OP_OPS, "reader_seat": "ops-lead"},
                    {"operator_id": OP_DEAN, "reader_seat": other_handle_uuid},
                    {"operator_id": OP_ALICE_UPPER, "reader_seat": "Alice"},
                ):
                    conn_ok = _StrictConn(
                        tx_status=tx_status,
                        implicated_refs=[db_handle],
                        operators=operators,
                    )
                    self.assertEqual(
                        ledger.read_ledger(
                            conn_ok, tenant_id=T1, card_id=CARD_ELEV, **bystander_kwargs,
                        ).card_id,
                        CARD_ELEV,
                    )


# ─────────────────────────────────────────────────────────────────────────────
# 2. #3168: Tenancy-first, strict UUIDs, zero card_id reflection
# ─────────────────────────────────────────────────────────────────────────────


class Issue3168TenancyFirstStrictUuidsTest(unittest.TestCase):
    @staticmethod
    def _mock_holds_helpers():
        return contextlib.ExitStack()

    def test_bad_connection_state_fails_before_card_id_or_recorded_before_validation(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.UNKNOWN,
            TransactionStatus.ACTIVE,
        ):
            with self.subTest(bad_status=bad_status):
                conn_h = _StrictConn(tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    holds.read_holds(conn_h, tenant_id=T1, card_id="not-a-uuid")
                self.assertEqual(conn_h.executed, [])

                conn_l = _StrictConn(tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    ledger.read_ledger(conn_l, tenant_id=T1, card_id="not-a-uuid")
                self.assertEqual(conn_l.executed, [])

                conn_a = _StrictConn(tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    ledger.read_ledger_as_recorded(
                        conn_a,
                        tenant_id=T1,
                        card_id="not-a-uuid",
                        recorded_before=BASE_AT.replace(tzinfo=None),
                    )
                self.assertEqual(conn_a.executed, [])

    def test_unset_or_mismatched_session_tenant_fails_before_card_id_and_recorded_before(self):
        for bad_session in (None, T_OTHER):
            with self.subTest(bad_session=bad_session):
                conn_h = _StrictConn(session_tenant=bad_session)
                with self.assertRaises(ValueError):
                    holds.read_holds(conn_h, tenant_id=T1, card_id="not-a-uuid")
                self.assertEqual(conn_h.tx_events, ["begin", "rollback"])

                conn_l = _StrictConn(session_tenant=bad_session)
                with self.assertRaises(ValueError):
                    ledger.read_ledger(conn_l, tenant_id=T1, card_id="not-a-uuid")
                self.assertEqual(conn_l.tx_events, ["begin", "rollback"])

                conn_a = _StrictConn(session_tenant=bad_session)
                with self.assertRaises(ValueError):
                    ledger.read_ledger_as_recorded(
                        conn_a,
                        tenant_id=T1,
                        card_id="not-a-uuid",
                        recorded_before=BASE_AT.replace(tzinfo=None),
                    )
                self.assertEqual(conn_a.tx_events, ["begin", "rollback"])

    def test_strict_card_id_validation_and_zero_reflection(self):
        bad_cards = [
            f"urn:uuid:{CARD_PLAIN}",
            "{" + CARD_PLAIN,
            CARD_PLAIN + "}",
            "2222-abcd0000-4000-8000-000000003167",
            f" {CARD_PLAIN} ",
            f"{CARD_PLAIN}\n",
            _EvilStr(CARD_PLAIN),
            _EvilUUID(CARD_PLAIN),
            _StrLikeObj(CARD_PLAIN),
            "secret-sentinel-3168-probe",
        ]
        for bad in bad_cards:
            with self.subTest(bad=repr(bad)):
                for fn_name, call in (
                    ("read_holds", lambda c, b=bad: holds.read_holds(c, tenant_id=T1, card_id=b)),
                    ("read_ledger", lambda c, b=bad: ledger.read_ledger(c, tenant_id=T1, card_id=b)),
                    (
                        "read_ledger_as_recorded",
                        lambda c, b=bad: ledger.read_ledger_as_recorded(
                            c, tenant_id=T1, card_id=b, recorded_before=AFTER_EVENT,
                        ),
                    ),
                ):
                    conn = _StrictConn()
                    with self.assertRaises(LookupError) as ctx:
                        call(conn)
                    self.assertEqual(ctx.exception.args, ("card_not_found",), fn_name)
                    self.assertNotIn("secret-sentinel", str(ctx.exception))
                    self.assertNotIn(CARD_PLAIN, str(ctx.exception))

        # Missing valid card also raises LookupError("card_not_found") without reflection.
        for call in (
            lambda c: holds.read_holds(c, tenant_id=T1, card_id=CARD_MISSING),
            lambda c: ledger.read_ledger(c, tenant_id=T1, card_id=CARD_MISSING),
            lambda c: ledger.read_ledger_as_recorded(
                c, tenant_id=T1, card_id=CARD_MISSING, recorded_before=AFTER_EVENT,
            ),
        ):
            conn = _StrictConn()
            with self.assertRaises(LookupError) as ctx:
                call(conn)
            self.assertEqual(ctx.exception.args, ("card_not_found",))
            self.assertNotIn(CARD_MISSING, str(ctx.exception))

    def test_urn_tenant_id_rejected_before_domain_sql_and_valid_variants_canonicalized(self):
        urn_tenant = f"urn:uuid:{T1}"
        for call in (
            lambda c: holds.read_holds(c, tenant_id=urn_tenant, card_id=CARD_PLAIN),
            lambda c: ledger.read_ledger(c, tenant_id=urn_tenant, card_id=CARD_ELEV),
            lambda c: ledger.read_ledger_as_recorded(
                c, tenant_id=urn_tenant, card_id=CARD_ELEV, recorded_before=AFTER_EVENT,
            ),
        ):
            conn = _StrictConn(session_tenant=T1)
            with self.assertRaises(ValueError) as ctx:
                call(conn)
            self.assertNotIn("urn:uuid:", str(ctx.exception))
            # Only SET TRANSACTION + SELECT spine.current_tenant() ran — zero domain SQL.
            domain_sql = [
                q for q, _ in conn.executed
                if not q.startswith("SET TRANSACTION") and "spine.current_tenant()" not in q
            ]
            self.assertEqual(domain_sql, [])

        # Uppercase, 32-hex, braced, and exact uuid.UUID tenant_id canonicalize cleanly.
        for variant in (T1.upper(), T1.replace("-", ""), f"{{{T1.upper()}}}", uuid.UUID(T1)):
            with self.subTest(tenant_variant=repr(variant)):
                conn_l = _StrictConn(session_tenant=T1)
                led = ledger.read_ledger(conn_l, tenant_id=variant, card_id=CARD_ELEV.upper())
                self.assertEqual(led.card_id, CARD_ELEV)

                conn_a = _StrictConn(session_tenant=T1)
                asrec = ledger.read_ledger_as_recorded(
                    conn_a, tenant_id=variant, card_id=uuid.UUID(CARD_ELEV), recorded_before=AFTER_EVENT,
                )
                self.assertEqual(asrec.card_id, CARD_ELEV)

                conn_h = _StrictConn(session_tenant=T1)
                with (
                    mock.patch.object(holds, "rest_holds", return_value=[]),
                    mock.patch.object(holds, "holds_rows", return_value=[]),
                    mock.patch.object(holds, "sms_only", return_value=False),
                    mock.patch.object(holds, "web_unrendered", return_value=None),
                    mock.patch.object(holds, "bare_appeal", return_value=False),
                    mock.patch.object(holds, "waiting_alarm_holds", return_value=False),
                    mock.patch.object(holds, "active_correction_holds", return_value=[]),
                ):
                    h = holds.read_holds(conn_h, tenant_id=variant, card_id=f"{{{CARD_PLAIN.upper()}}}")
                self.assertEqual(h.card_id, CARD_PLAIN)


# ─────────────────────────────────────────────────────────────────────────────
# 3. #3170: Cross-card approval join hardening (a.card_id = n.card_id)
# ─────────────────────────────────────────────────────────────────────────────


class Issue3170CrossCardApprovalJoinTest(unittest.TestCase):
    @staticmethod
    def _approval_join_clauses(sql: str) -> list[str]:
        norm = " ".join(sql.split()).lower()
        return re.findall(
            r"left join spine\.approvals a on (.*?)(?=left join|join |where )",
            norm,
        )

    def test_holds_and_notice_read_bind_approval_card_id(self):
        holds_clauses = self._approval_join_clauses(holds._IN_FLIGHT_SQL)
        self.assertEqual(len(holds_clauses), 1)
        self.assertIn("a.card_id = n.card_id", holds_clauses[0])

        notice_clauses = self._approval_join_clauses(notice_read._NOTICES)
        self.assertEqual(len(notice_clauses), 1)
        self.assertIn("a.card_id = n.card_id", notice_clauses[0])

    def test_aggregate_cap_every_approval_join_binds_card_id(self):
        source = pathlib.Path(aggregate_cap.__file__).read_text(encoding="utf-8")
        # Extract every LEFT JOIN spine.approvals a ... block in aggregate_cap.py
        blocks = re.findall(
            r"LEFT JOIN spine\.approvals a[\s\S]{0,260}?LEFT JOIN spine\.impact_snapshots s",
            source,
        )
        self.assertGreaterEqual(len(blocks), 4)
        for idx, block in enumerate(blocks):
            with self.subTest(join_index=idx):
                self.assertIn("a.card_id = n.card_id", block)

    def test_cross_card_approval_id_on_draft_or_pending_approval_stays_unapprovable(self):
        """Round 2 [P1-2]: when a draft/pending_approval notice carries a
        cross-card n.approval_id, LEFT JOIN spine.approvals ... AND a.card_id = n.card_id
        returns a.approver_ref = None (approval = None), but read_notices MUST
        still see n.approval_id IS NOT NULL and report approvable=False,
        unapprovable_reason='prior_approval' in exact parity with compose.py:869."""
        norm_sql = " ".join(notice_read._NOTICES.split()).lower()
        self.assertIn("n.approval_id", norm_sql)

        notice_id = "dddd0001-0000-4000-8000-000000003170"
        cross_approval_id = "eeee0001-0000-4000-8000-000000003170"
        snap_id = "ffff0001-0000-4000-8000-000000003170"

        class _CrossCardNoticeCursor:
            def __init__(self, *, notice_state: str, approval_id: str | None):
                self._state = notice_state
                self._approval_id = approval_id
                self.description: list[SimpleNamespace] = []
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(str(sql).split())
                self.description = []
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(T1,)]
                elif q == "SHOW transaction_isolation":
                    self._rows = [("read committed",)]
                elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                    pass
                elif q.startswith("SELECT o.active FROM spine.operators o"):
                    self._rows = [(True,)]
                elif "shield_officer" in q and "FROM spine.operator_roles" in q:
                    self._rows = [(False,)]
                elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
                    self._rows = [(None,)]
                elif q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
                    # Simulate a.card_id = n.card_id filtering out the cross-card approval row:
                    # n.approval_id is present on spine.notices, while all a.* columns are NULL.
                    cols = [
                        "notice_id", "state", "owner_ref", "urgency",
                        "harm_correction", "expiry", "correction_event_id",
                        "instruction", "approval_id",
                        "approver_ref", "reason", "approved_at", "artifact",
                        "corrected_literal", "corrected_at",
                        "card_base", "card_protect", "audience_status",
                        "verified_harm_correction",
                        "aggregate_cap_hold_raw", "outbox_state",
                    ]
                    self.description = [SimpleNamespace(name=c) for c in cols]
                    self._rows = [(
                        notice_id, self._state, "ops-lead", "urgent",
                        False, None, None, None, self._approval_id,
                        None, None, None, None,
                        None, None,
                        "active", "impact_estimated", "unserved",
                        False, None, None,
                    )]
                elif q.startswith("SELECT d.notice_id, d.channel, d.state"):
                    cols = ["notice_id", "channel", "state", "detail", "n"]
                    self.description = [SimpleNamespace(name=c) for c in cols]
                    self._rows = []
                elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
                    self._rows = [(snap_id, 5)]
                elif q.startswith("SELECT recipient_count, inclusion_traces, criteria_version FROM spine.impact_snapshots"):
                    self._rows = [(5, [], "criteria/v1")]
                elif q.startswith("SELECT template_release, template_id, template_slots, instruction FROM spine.notices"):
                    self._rows = [("notice-templates/v2", "ordinary.urgent", {"place": "Cadwell Commons"}, None)]
                elif q.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
                    self._rows = [(CARD_PLAIN, 0, self._state, False, self._approval_id)]
                elif q.startswith("SELECT base, protect FROM spine.cards"):
                    self._rows = [("active", "impact_estimated")]
                elif q.startswith("SELECT status FROM spine.audiences"):
                    self._rows = [("unserved",)]
                else:
                    raise AssertionError(f"unexpected SQL: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _CrossCardNoticeConn:
            def __init__(self, *, notice_state: str, approval_id: str | None):
                self._state = notice_state
                self._approval_id = approval_id

            def cursor(self):
                return _CrossCardNoticeCursor(
                    notice_state=self._state, approval_id=self._approval_id,
                )

            @contextlib.contextmanager
            def transaction(self):
                yield

        for state in ("draft", "pending_approval"):
            with self.subTest(state=state):
                conn = _CrossCardNoticeConn(
                    notice_state=state, approval_id=cross_approval_id,
                )
                with mock.patch.object(
                    notice_read, "render_body", return_value="Fictional draft body.",
                ):
                    out = notice_read.read_notices(conn, tenant_id=T1, card_id=CARD_PLAIN)
                self.assertEqual(len(out.notices), 1)
                n = out.notices[0]
                self.assertIsNone(n.approval)
                self.assertEqual(n.words.source, "notice_columns")
                self.assertEqual(n.words.body, "Fictional draft body.")
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "prior_approval")

                # Verify exact parity with compose.record_approval (HTTP 409 at compose.py:869).
                with self.assertRaisesRegex(ValueError, "still carries prior approval"):
                    compose.record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=notice_id,
                        approver_ref="dean-rivera",
                        reason="attempting approve over cross-card prior approval",
                        require_recipients=True,
                    )

                # Control: without n.approval_id, the exact same notice IS approvable.
                clean_conn = _CrossCardNoticeConn(notice_state=state, approval_id=None)
                with mock.patch.object(
                    notice_read, "render_body", return_value="Fictional draft body.",
                ):
                    clean_out = notice_read.read_notices(
                        clean_conn, tenant_id=T1, card_id=CARD_PLAIN,
                    )
                self.assertTrue(clean_out.notices[0].approvable)
                self.assertIsNone(clean_out.notices[0].unapprovable_reason)


# ─────────────────────────────────────────────────────────────────────────────
# 4. #3171: _walk() resilience on bad canonical/bytes & genesis prev_hash
# ─────────────────────────────────────────────────────────────────────────────


class Issue3171WalkResilienceAndGenesisTest(unittest.TestCase):
    def test_nul_byte_or_lone_surrogate_records_canonical_break_without_crashing(self):
        good_r1, h1 = _make_sealed_row(
            tenant_id=T1, seq=1, card_id=CARD_PLAIN, payload={"ok": True}, prev_hash=b"",
        )
        for label, bad_payload in (
            ("nul_byte", {"bad": "hello\x00world"}),
            ("lone_surrogate", {"bad": "hi\ud800there"}),
        ):
            with self.subTest(label=label):
                # Poisoned row on ANOTHER card in the same tenant
                bad_r2 = {
                    "observed_at": AFTER_EVENT,
                    "event_id": uuid.UUID("00000000-0000-4000-8000-000000000002"),
                    "tenant_id": uuid.UUID(T1),
                    "seq": 2,
                    "card_id": uuid.UUID(CARD_ELEV),
                    "literal": "claim.ratified",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "payload": bad_payload,
                    "canonical_bytes": b"{}",
                    "prev_hash": h1,
                    "row_hash": hashlib.sha256(h1 + b"{}").digest(),
                    "recorded_at": BASE_AT + timedelta(minutes=1),
                }
                walked, breaks = ledger._walk([good_r1, bad_r2])
                self.assertEqual(walked, 2)
                self.assertGreater(len(breaks), 0)
                self.assertTrue(any("canonical" in b for b in breaks))

                # Reading the healthy card in the same campus returns CardLedger
                # with chain.breaks > 0 instead of crashing with ValueError!
                conn = _StrictConn(events=[good_r1, bad_r2])
                res = ledger.read_ledger(conn, tenant_id=T1, card_id=CARD_PLAIN)
                self.assertEqual(res.card_id, CARD_PLAIN)
                self.assertEqual(res.chain.entries, 2)
                self.assertGreater(res.chain.breaks, 0)
                self.assertIn("canonical", res.chain.first_break or "")

    def test_genesis_non_null_empty_prev_hash_is_rejected_as_break(self):
        r1, _h1 = _make_sealed_row(tenant_id=T1, seq=1, card_id=CARD_PLAIN, prev_hash=b"")
        for bad_genesis_prev in (b"", memoryview(b""), b"\x00" * 32):
            with self.subTest(bad_genesis_prev=bad_genesis_prev):
                tampered = dict(r1)
                tampered["prev_hash"] = bad_genesis_prev
                walked, breaks = ledger._walk([tampered])
                self.assertEqual(walked, 1)
                self.assertGreater(len(breaks), 0)
                self.assertTrue(any("genesis" in b for b in breaks))

    def test_none_or_non_bytes_bytea_columns_record_breaks_without_type_error(self):
        r1, h1 = _make_sealed_row(tenant_id=T1, seq=1, card_id=CARD_PLAIN, prev_hash=b"")
        r2, _h2 = _make_sealed_row(tenant_id=T1, seq=2, card_id=CARD_PLAIN, prev_hash=h1)

        bad_canon = dict(r1, canonical_bytes=None)
        walked, breaks = ledger._walk([bad_canon, r2])
        self.assertEqual(walked, 2)
        self.assertGreater(len(breaks), 0)

        bad_row_hash = dict(r1, row_hash=None)
        walked2, breaks2 = ledger._walk([bad_row_hash, r2])
        self.assertEqual(walked2, 2)
        self.assertGreater(len(breaks2), 0)

        bad_int_bytes = dict(r1, canonical_bytes=5, row_hash=5)
        walked3, breaks3 = ledger._walk([bad_int_bytes])
        self.assertEqual(walked3, 1)
        self.assertGreater(len(breaks3), 0)


# ─────────────────────────────────────────────────────────────────────────────
# 5. #3135: set_freeze() reason & actor_ref single-line + length <= 512 guard
# ─────────────────────────────────────────────────────────────────────────────


class _NoTxConn:
    """Mock conn that fails immediately if ``set_freeze`` attempts to open a DB tx."""

    def transaction(self):
        raise AssertionError("set_freeze must validate inputs BEFORE opening conn.transaction()")

    def cursor(self):
        raise AssertionError("set_freeze must validate inputs BEFORE opening a cursor")


class _RecordingFreezeConn:
    def __init__(self):
        self.tx_opened = False
        self.executed: list[tuple[str, object]] = []

    @contextlib.contextmanager
    def transaction(self):
        self.tx_opened = True
        yield

    @contextlib.contextmanager
    def cursor(self):
        conn = self

        class _Cur:
            def execute(self, sql, params=None):
                conn.executed.append((" ".join(str(sql).split()), params))

            def fetchone(self):
                return None

        yield _Cur()


class Issue3135SetFreezeValidationTest(unittest.TestCase):
    def test_set_freeze_rejects_multiline_controls_bidi_surrogates_subclasses_and_over_512_before_tx(self):
        bad_reasons = [
            ("newline", "line one\nline two"),
            ("carriage_return", "line one\rline two"),
            ("tab", "col1\tcol2"),
            ("nul", "bad\x00reason"),
            ("ansi_esc", "bad\x1b[31mreason"),
            ("del", "bad\x7freason"),
            ("c1_nel", "bad\x85reason"),
            ("line_sep", "bad\u2028reason"),
            ("para_sep", "bad\u2029reason"),
            ("bidi_lre", "bad\u202areason"),
            ("bidi_rle", "bad\u202breason"),
            ("bidi_pdf", "bad\u202creason"),
            ("bidi_lro", "bad\u202dreason"),
            ("bidi_rlo", "bad\u202ereason"),
            ("bidi_lri", "bad\u2066reason"),
            ("bidi_rli", "bad\u2067reason"),
            ("bidi_fsi", "bad\u2068reason"),
            ("bidi_pdi", "bad\u2069reason"),
            ("lone_high_surrogate", "bad\ud800reason"),
            ("lone_low_surrogate", "bad\udfffreason"),
            ("str_subclass", _EvilStr("valid reason")),
            ("over_512", "x" * 513),
        ]
        for label, bad_reason in bad_reasons:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    freeze.set_freeze(
                        _NoTxConn(),
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                        frozen=True,
                        tenant_id=T1,
                    )

        # Split-witness invisibles continue to fail with "never anonymous" before tx.
        for split_bad in ("\u00ad\U00013441", "\ue000\u2800", "\u00ad\u3164"):
            with self.subTest(split_bad=repr(split_bad)):
                with self.assertRaisesRegex(ValueError, "never anonymous"):
                    freeze.set_freeze(
                        _NoTxConn(),
                        actor_ref="dean-rivera",
                        reason=split_bad,
                        frozen=True,
                        tenant_id=T1,
                    )

    def test_set_freeze_validates_actor_ref_exact_str_and_single_line_before_tx(self):
        for label, bad_actor in (
            ("str_subclass", _EvilStr("dean-rivera")),
            ("newline", "dean\nrivera"),
            ("bidi_rlo", "dean\u202erivera"),
            ("lone_surrogate", "dean\ud800rivera"),
            ("tab", "dean\trivera"),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    freeze.set_freeze(
                        _NoTxConn(),
                        actor_ref=bad_actor,
                        reason="suspected bad audience join",
                        frozen=True,
                        tenant_id=T1,
                    )

    def test_set_freeze_accepts_exact_512_char_single_line_reason(self):
        conn = _RecordingFreezeConn()
        reason_512 = "r" * 512
        freeze.set_freeze(
            conn,
            actor_ref="dean-rivera",
            reason=reason_512,
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(conn.tx_opened)
        self.assertTrue(any("spine.tenant_send_freeze" in q for q, _ in conn.executed))

    def test_lift_global_and_tenant_freeze_reject_stealth_subclasses_controls_and_over_512_before_db(self):
        """Round 2 [P2-1]: lift_global_freeze and lift_tenant_freeze MUST enforce
        require_visible_single_line + len(reason) <= 512 BEFORE touching the DB
        connection (matching set_freeze and 0083/0107/0109)."""

        class _StealthControlStr(str):
            """str subclass hiding raw newline/bidi bytes behind __iter__."""

            def __iter__(self):
                return iter("approved lift")

            def strip(self, *args):
                return "approved lift"

            def casefold(self):
                return "approved lift"

            def lower(self):
                return "approved lift"

        class _NoDbConn:
            @property
            def autocommit(self):
                raise AssertionError("lift_*_freeze must validate inputs BEFORE touching conn.autocommit")

            @property
            def info(self):
                raise AssertionError("lift_*_freeze must validate inputs BEFORE touching conn.info")

            def transaction(self):
                raise AssertionError("lift_*_freeze must validate inputs BEFORE opening conn.transaction()")

            def cursor(self):
                raise AssertionError("lift_*_freeze must validate inputs BEFORE opening a cursor")

        req_id = "00000000-0000-4000-8000-000000003135"
        bad_reasons = [
            ("stealth_newline_subclass", _StealthControlStr("line one\nline two")),
            ("stealth_bidi_subclass", _StealthControlStr("bad\u202ereason")),
            ("stealth_clean_subclass", _StealthControlStr("approved lift")),
            ("newline", "line one\nline two"),
            ("carriage_return", "line one\rline two"),
            ("tab", "col1\tcol2"),
            ("bidi_rlo", "bad\u202ereason"),
            ("lone_surrogate", "bad\ud800reason"),
            ("len_513", "x" * 513),
            ("len_600", "x" * 600),
            ("len_1024", "x" * 1024),
        ]
        for label, bad_reason in bad_reasons:
            with self.subTest(kind="reason", label=label):
                with self.assertRaises(ValueError):
                    freeze.lift_global_freeze(
                        _NoDbConn(),
                        tenant_id=T1,
                        request_id=req_id,
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                        now=BASE_AT,
                    )
                with self.assertRaises(ValueError):
                    freeze.lift_tenant_freeze(
                        _NoDbConn(),
                        tenant_id=T1,
                        request_id=req_id,
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                        now=BASE_AT,
                    )

        bad_actors = [
            ("stealth_newline_actor", _StealthControlStr("dean\nrivera")),
            ("stealth_bidi_actor", _StealthControlStr("dean\u202erivera")),
            ("stealth_clean_actor", _StealthControlStr("dean-rivera")),
            ("newline_actor", "dean\nrivera"),
            ("bidi_actor", "dean\u202erivera"),
            ("lone_surrogate_actor", "dean\ud800rivera"),
        ]
        for label, bad_actor in bad_actors:
            with self.subTest(kind="actor_ref", label=label):
                with self.assertRaises(ValueError):
                    freeze.lift_global_freeze(
                        _NoDbConn(),
                        tenant_id=T1,
                        request_id=req_id,
                        actor_ref=bad_actor,
                        reason="valid single-line lift reason",
                        now=BASE_AT,
                    )
                with self.assertRaises(ValueError):
                    freeze.lift_tenant_freeze(
                        _NoDbConn(),
                        tenant_id=T1,
                        request_id=req_id,
                        actor_ref=bad_actor,
                        reason="valid single-line lift reason",
                        now=BASE_AT,
                    )

    def test_lift_global_and_tenant_freeze_accept_exact_512_char_single_line_reason(self):
        req_id = "00000000-0000-4000-8000-000000003135"
        reason_512 = "r" * 512

        class _LiftRecordingConn:
            def __init__(self, *, global_mode: bool):
                self.autocommit = True
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                self._global_mode = global_mode
                self.executed: list[tuple[str, object]] = []

            @contextlib.contextmanager
            def transaction(self):
                yield

            @contextlib.contextmanager
            def cursor(self):
                conn = self

                class _Cur:
                    rowcount = 1
                    _one = None

                    def execute(self, sql, params=None):
                        q = " ".join(str(sql).split())
                        conn.executed.append((q, params))
                        self.rowcount = 1
                        if "pg_catalog.pg_roles" in q:
                            self._one = ("postgres", True)
                        elif q == "SHOW transaction_isolation":
                            self._one = ("read committed",)
                        elif q == "SELECT spine.current_tenant()":
                            self._one = (T1,)
                        elif "FROM spine.send_policy" in q:
                            self._one = (True,)
                        elif "FROM spine.tenant_send_freeze" in q:
                            self._one = (True,)
                        else:
                            self._one = None

                    def fetchone(self):
                        return self._one

                yield _Cur()

        fake_consumed = SimpleNamespace(consumed_by_ref="dean-rivera")
        with mock.patch.object(
            freeze._dual_control, "_consume_dual_control_in_tx", return_value=fake_consumed,
        ):
            g_conn = _LiftRecordingConn(global_mode=True)
            res_g = freeze.lift_global_freeze(
                g_conn,
                tenant_id=T1,
                request_id=req_id,
                actor_ref="dean-rivera",
                reason=reason_512,
                now=BASE_AT,
            )
            self.assertIs(res_g, fake_consumed)
            self.assertTrue(
                any(
                    "app.freeze_reason" in q and params == ("dean-rivera", reason_512)
                    for q, params in g_conn.executed
                )
            )

            t_conn = _LiftRecordingConn(global_mode=False)
            res_t = freeze.lift_tenant_freeze(
                t_conn,
                tenant_id=T1,
                request_id=req_id,
                actor_ref="dean-rivera",
                reason=reason_512,
                now=BASE_AT,
            )
            self.assertIs(res_t, fake_consumed)
            self.assertTrue(
                any(
                    "app.freeze_reason" in q and params == ("dean-rivera", reason_512)
                    for q, params in t_conn.executed
                )
            )


if __name__ == "__main__":
    unittest.main()
