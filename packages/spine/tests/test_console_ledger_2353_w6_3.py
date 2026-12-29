"""Issue #2353 — Floor-2 W6-3 existence-scoping on card ledger reads.

Witnesses BOTH defects closed by this change:
  1. `console/ledger.py::read_ledger` and `read_ledger_as_recorded` enforce
     W6-3 (`spine.cards.implicated_refs` + elevated `spine.reports` re-check)
     inside ONE `REPEATABLE READ READ ONLY` snapshot (when idle), across
     explicit `reader_seat` / `operator_id` arguments, all four session GUC
     slots (`app.reader_seat`, `app.operator_ref`, `app.reader_operator_id`,
     `app.operator_id`), full W6-3 canonicalization (all 170 Unicode 16.0 `Cf`
     chars stripped before NFKC, all 29 `str.isspace()` chars stripped,
     `.casefold()`, bounded recursive unwrap of `{...}` / `urn:uuid:` /
     `uuid:` / `urn:` for valid 32-hex/dashed UUIDs only), and tenant-scoped
     `spine.operators` handle <-> `operator_id` alias expansion.
  2. `api/console_api.py::console_card_ledger` and
     `console_card_ledger_as_recorded` wire BOTH `operator.handle` and
     `operator.operator_id` from `Depends(require_operator)` and collapse
     implicated elevated reads — including pre-birth `recorded_before`
     cutoffs — onto the exact byte-identical flat 404 `_FLAT_MISS` without
     emitting any `access.member_view` seal or leaking tenant `chain.entries`.

Zero-DB contract witnesses live in `ConsoleLedgerW63ContractTest`.
Live PG18 + restricted `spine_app` + FORCE-RLS + real `TestClient` session
witnesses live in `ConsoleLedgerW63LivePG18Test`.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sys
import unicodedata
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator, require_operator)
from packages.spine.console import ledger  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002353"
T2 = "00000000-0000-4000-8000-000000002354"
CARD_ELEV = "00000000-0000-4000-8000-00000000a101"
CARD_DEF = "00000000-0000-4000-8000-00000000a102"
CARD_ABSENT = "00000000-0000-4000-8000-00000000dead"
OP_DEAN_ID = "00000000-0000-4000-8000-00000000b101"
OP_OKAFOR_ID = "00000000-0000-4000-8000-00000000b102"
OP_VARIANT_ID = "00000000-0000-4000-8000-00000000b103"
OP_OPS_ID = "00000000-0000-4000-8000-00000000b104"
BASE_AT = datetime(2026, 8, 10, 12, 0, tzinfo=timezone.utc)
PRE_BIRTH = BASE_AT - timedelta(hours=1)
AFTER_EVENT = BASE_AT + timedelta(hours=1)
PW = "meridian-sandbox"


def _make_sealed_row(
    *,
    tenant_id: str,
    seq: int,
    card_id: str,
    literal: str,
    actor_type: str,
    actor_ref: str,
    payload: dict,
    prev_hash: bytes,
    recorded_at: datetime,
    observed_at: datetime,
) -> tuple[dict, bytes]:
    envelope = {
        "tenant_id": tenant_id,
        "seq": seq,
        "card_id": card_id,
        "literal": literal,
        "actor": {"type": actor_type, "ref": actor_ref},
        "payload": payload,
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
        "payload": payload,
        "canonical_bytes": canonical,
        "prev_hash": prev_hash if prev_hash else None,
        "row_hash": row_hash,
        "recorded_at": recorded_at,
    }
    return row, row_hash


class _FakeInfo:
    def __init__(self, status):
        self.transaction_status = status


class _FakeCol:
    def __init__(self, name: str):
        self.name = name


class _FakeCursor:
    def __init__(self, stub: "_FakeSnapshotConn"):
        self._stub = stub
        self.description = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._stub.executed.append((norm, params))
        if norm.startswith("SET TRANSACTION ISOLATION LEVEL"):
            self._stub.isolation_statements.append(norm)
            self.description = []
            self._rows = []
            return
        if "spine.current_tenant()" in norm:
            self.description = [_FakeCol("current_tenant")]
            self._rows = [(self._stub.session_tenant,)]
            return
        if "WITH reader_gucs AS" in norm:
            g = self._stub.gucs
            tid = str(params["t"])
            cid = str(params["card_id"])
            card = self._stub.cards.get((tid, cid))
            implicated_refs = (
                list(card["implicated_refs"])
                if card is not None and card["elevated"] and card["implicated_refs"]
                else None
            )
            operators = (
                [
                    [op_id, handle]
                    for op_tid, op_id, handle in self._stub.operators
                    if op_tid == tid
                ]
                if implicated_refs
                else []
            )
            cols = [
                "row_kind", "reader_gucs", "implicated_refs", "operators",
                "observed_at", "event_id", "tenant_id", "seq", "card_id",
                "literal", "actor_type", "actor_ref", "payload",
                "canonical_bytes", "prev_hash", "row_hash", "recorded_at",
            ]
            self.description = [_FakeCol(c) for c in cols]
            out = [(
                0,
                [
                    g.get("app.reader_seat"),
                    g.get("app.operator_ref"),
                    g.get("app.reader_operator_id"),
                    g.get("app.operator_id"),
                ],
                implicated_refs,
                operators,
                None, None, None, None, None, None, None, None,
                None, None, None, None, None,
            )]
            for r in self._stub.events:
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
            g = self._stub.gucs
            self.description = [
                _FakeCol("r1"), _FakeCol("r2"), _FakeCol("r3"), _FakeCol("r4")]
            self._rows = [(
                g.get("app.reader_seat"),
                g.get("app.operator_ref"),
                g.get("app.reader_operator_id"),
                g.get("app.operator_id"),
            )]
            return
        if "FROM spine.cards" in norm and "implicated_refs" in norm:
            self.description = [_FakeCol("implicated_refs")]
            cid = str(params["card_id"])
            tid = str(params["t"])
            card = self._stub.cards.get((tid, cid))
            if (card is not None and card["elevated"]
                    and card["implicated_refs"]):
                self._rows = [(list(card["implicated_refs"]),)]
            else:
                self._rows = [] if card is None else [(None,)]
            return
        if "FROM spine.operator_roles" in norm:
            self.description = [_FakeCol("exists")]
            self._rows = [(False,)]
            return
        if "FROM spine.operators" in norm:
            self.description = [_FakeCol("operator_id"), _FakeCol("handle")]
            tid = str(params["t"])
            self._rows = [
                (uuid.UUID(op_id), handle)
                for op_tid, op_id, handle in self._stub.operators
                if op_tid == tid
            ]
            return
        if "FROM spine.events" in norm:
            self._stub.events_queries += 1
            tid = str(params["t"])
            rows = [r for r in self._stub.events if str(r["tenant_id"]) == tid
                    and not norm.endswith("seq IS NULL")]
            if "statement_timestamp() AS observed_at" in norm:
                cols = [
                    "observed_at", "event_id", "tenant_id", "seq", "card_id",
                    "literal", "actor_type", "actor_ref", "payload",
                    "canonical_bytes", "prev_hash", "row_hash", "recorded_at",
                ]
            else:
                cols = [
                    "event_id", "tenant_id", "seq", "card_id", "literal",
                    "actor_type", "actor_ref", "payload", "canonical_bytes",
                    "prev_hash", "row_hash", "recorded_at",
                ]
            self.description = [_FakeCol(c) for c in cols]
            self._rows = [tuple(r[c] for c in cols) for r in rows]
            return
        raise AssertionError(f"Unexpected SQL in fake cursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeSnapshotConn:
    def __init__(
        self,
        *,
        session_tenant: str = T1,
        cards: dict | None = None,
        operators: list[tuple[str, str, str]] | None = None,
        events: list[dict] | None = None,
        gucs: dict[str, str | None] | None = None,
        tx_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.session_tenant = session_tenant
        self.cards = cards or {}
        self.operators = operators or []
        self.events = events or []
        self.gucs = gucs or {}
        self.info = _FakeInfo(tx_status)
        self.executed: list[tuple[str, object]] = []
        self.isolation_statements: list[str] = []
        self.transactions_opened = 0
        self.events_queries = 0

    @contextmanager
    def transaction(self):
        self.transactions_opened += 1
        prev = self.info.transaction_status
        self.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return _FakeCursor(self)


def _sample_events() -> list[dict]:
    r1, h1 = _make_sealed_row(
        tenant_id=T1, seq=1, card_id=CARD_ELEV, literal="report.received",
        actor_type="human", actor_ref="reporter-2353@example.edu",
        payload={"report_id": "r-1", "implicated_scope_basis": "presumed"},
        prev_hash=b"", recorded_at=BASE_AT, observed_at=AFTER_EVENT,
    )
    r2, h2 = _make_sealed_row(
        tenant_id=T1, seq=2, card_id=CARD_ELEV, literal="claim.ratified",
        actor_type="human", actor_ref="ops-lead",
        payload={"implicated_scope": ["dean-rivera"]},
        prev_hash=h1, recorded_at=BASE_AT + timedelta(minutes=5),
        observed_at=AFTER_EVENT,
    )
    r3, _h3 = _make_sealed_row(
        tenant_id=T1, seq=3, card_id=CARD_DEF, literal="notice.approved",
        actor_type="human", actor_ref="ops-lead",
        payload={"notice_id": "n-1", "approval_id": "a-1"},
        prev_hash=h2, recorded_at=BASE_AT + timedelta(minutes=10),
        observed_at=AFTER_EVENT,
    )
    return [r1, r2, r3]


def _make_stub_conn(
    *,
    implicated_refs=None,
    gucs: dict[str, str | None] | None = None,
    tx_status=psycopg.pq.TransactionStatus.IDLE,
) -> _FakeSnapshotConn:
    if implicated_refs is None:
        implicated_refs = [
            "dean-rivera",
            f"URN:UUID:{{{OP_OKAFOR_ID.replace('-', '').upper()}}}",
            "\u200bＳｈｉｅｌｄ－Ｖａｒｉａｎｔ－Ｏｐ\u3000",
        ]
    return _FakeSnapshotConn(
        session_tenant=T1,
        cards={
            (T1, CARD_ELEV): {
                "elevated": True,
                "implicated_refs": implicated_refs,
            },
            (T1, CARD_DEF): {
                "elevated": False,
                "implicated_refs": ["dean-rivera", OP_DEAN_ID],
            },
        },
        operators=[
            (T1, OP_DEAN_ID, "dean-rivera"),
            (T1, OP_OKAFOR_ID, "r-okafor"),
            (T1, OP_VARIANT_ID, "shield-variant-op"),
            (T1, OP_OPS_ID, "ops-lead"),
            (T2, "00000000-0000-4000-8000-00000000b299", "dean-rivera"),
        ],
        events=_sample_events(),
        gucs=gucs,
        tx_status=tx_status,
    )


class ConsoleLedgerW63ContractTest(unittest.TestCase):
    """Zero-DB contract witnesses for #2353 W6-3 canonicalization, snapshot
    enforcement, GUC coverage, alias expansion, and API flat-404 wiring."""

    def test_canonical_seat_ref_strips_all_170_cf_chars_before_nfkc(self):
        cf_chars = [
            chr(cp) for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cf"
        ]
        self.assertEqual(
            len(cf_chars), 170,
            "expected all 170 Unicode 16.0 Cf format code points")
        for ch in cf_chars:
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}dean{ch}-rivera{ch}"),
                "dean-rivera",
                f"Cf char U+{ord(ch):04X} survived handle canonicalization")
            self.assertEqual(
                ledger._canonical_seat_ref(
                    f"urn:{ch}uuid:{{{ch}{OP_DEAN_ID.upper()}{ch}}}"),
                OP_DEAN_ID,
                f"Cf char U+{ord(ch):04X} survived UUID canonicalization")
            self.assertIsNone(
                ledger._canonical_seat_ref(ch * 3),
                f"Cf-only string U+{ord(ch):04X} must canonicalize to None")

    def test_canonical_seat_ref_strips_all_29_isspace_chars_nfkc_and_casefold(self):
        spaces = [
            chr(cp) for cp in range(sys.maxunicode + 1)
            if chr(cp).isspace()
        ]
        self.assertEqual(
            len(spaces), 29,
            "expected all 29 Python str.isspace() code points")
        for ch in spaces:
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}Dean-Rivera{ch}"),
                "dean-rivera",
                f"isspace U+{ord(ch):04X} survived handle canonicalization")
            self.assertEqual(
                ledger._canonical_seat_ref(
                    f"{ch}urn:uuid:{ch}{{{ch}{OP_DEAN_ID}{ch}}}{ch}"),
                OP_DEAN_ID,
                f"isspace U+{ord(ch):04X} survived UUID canonicalization")
            self.assertIsNone(
                ledger._canonical_seat_ref(ch * 2),
                f"whitespace-only U+{ord(ch):04X} must canonicalize to None")
        # NFKC fullwidth ASCII + ligature + casefold
        self.assertEqual(
            ledger._canonical_seat_ref("Ｄｅａｎ－Ｒｉｖｅｒａ"),
            "dean-rivera")
        self.assertEqual(
            ledger._canonical_seat_ref("ﬁre-desk"),
            "fire-desk")
        self.assertEqual(
            ledger._canonical_seat_ref("STRASSE-SEAT"),
            ledger._canonical_seat_ref("straße-seat"))
        fullwidth_uuid = (
            "ＵＲＮ：ＵＵＩＤ：｛００００００００－００００－４０００－"
            "８０００－００００００００Ｂ１０１｝"
        )
        self.assertEqual(
            ledger._canonical_seat_ref(fullwidth_uuid), OP_DEAN_ID)

    def test_canonical_seat_ref_bounded_recursive_uuid_unwrap_preserves_non_uuid_handles(self):
        compact = OP_DEAN_ID.replace("-", "")
        for variant in (
            OP_DEAN_ID,
            OP_DEAN_ID.upper(),
            compact,
            compact.upper(),
            f"{{{OP_DEAN_ID.upper()}}}",
            f"urn:uuid:{OP_DEAN_ID.upper()}",
            f"UUID:{compact.upper()}",
            f"urn:{OP_DEAN_ID}",
            f"{{urn:uuid:{{{compact.upper()}}}}}",
            f"{{urn:{{uuid:{OP_DEAN_ID}}}}}",
            uuid.UUID(OP_DEAN_ID),
        ):
            with self.subTest(variant=variant):
                self.assertEqual(
                    ledger._canonical_seat_ref(variant), OP_DEAN_ID)
        # Non-UUID handles with prefixes/braces or misplaced hyphens MUST stay intact.
        for handle, expected in (
            ("urn:ops-desk", "urn:ops-desk"),
            ("uuid:not-a-uuid", "uuid:not-a-uuid"),
            ("{dean-rivera}", "{dean-rivera}"),
            ("urn:uuid:", "urn:uuid:"),
            ("0000-00000000-4000-8000-00000000b101",
             "0000-00000000-4000-8000-00000000b101"),
        ):
            with self.subTest(handle=handle):
                self.assertEqual(ledger._canonical_seat_ref(handle), expected)
        # Deeply nested wrappers unwrap cleanly to UUID in O(N) time without
        # RecursionError (#3167), while deeply nested non-UUID handles stay intact.
        deep = ("{" * 40) + OP_DEAN_ID + ("}" * 40)
        self.assertEqual(ledger._canonical_seat_ref(deep), OP_DEAN_ID)
        deep_handle = ("{" * 40) + "dean-rivera" + ("}" * 40)
        self.assertEqual(ledger._canonical_seat_ref(deep_handle), deep_handle)
        self.assertIsNone(ledger._canonical_seat_ref(None))
        self.assertIsNone(ledger._canonical_seat_ref(""))

    def test_read_ledger_and_as_recorded_reject_implicated_elevated_across_aliases_and_all_4_gucs(self):
        compact_dean = OP_DEAN_ID.replace("-", "").upper()
        cases = [
            ("direct_handle", {"reader_seat": "dean-rivera"}, {}),
            ("cf_nfkc_isspace_handle",
             {"reader_seat": "\u0085\u200bＤＥＡＮ－ＲＩＶＥＲＡ\u3000"}, {}),
            ("operator_id_alias_when_implicated_has_handle",
             {"operator_id": f"urn:uuid:{{{compact_dean}}}"}, {}),
            ("handle_alias_when_implicated_has_uuid",
             {"reader_seat": "r-okafor"}, {}),
            ("variant_stored_in_implicated_refs",
             {"reader_seat": "shield-variant-op"}, {}),
            ("variant_stored_matched_by_operator_id",
             {"operator_id": OP_VARIANT_ID}, {}),
            ("guc_app_reader_seat",
             {}, {"app.reader_seat": "DEAN-RIVERA"}),
            ("guc_app_operator_ref",
             {}, {"app.operator_ref": "r-okafor"}),
            ("guc_app_reader_operator_id",
             {}, {"app.reader_operator_id": OP_DEAN_ID}),
            ("guc_app_operator_id_overrides_non_implicated_kwarg",
             {"reader_seat": "ops-lead"}, {"app.operator_id": compact_dean}),
        ]
        for label, kwargs, gucs in cases:
            with self.subTest(case=label, fn="read_ledger"):
                stub = _make_stub_conn(gucs=gucs)
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        stub, tenant_id=T1, card_id=CARD_ELEV, **kwargs)
                self.assertEqual(stub.transactions_opened, 1)
                self.assertEqual(
                    stub.isolation_statements,
                    ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"])
                self.assertEqual(
                    stub.events_queries, 0,
                    "implicated elevated read must reject BEFORE querying spine.events")
            for cutoff_name, cutoff in (("after", AFTER_EVENT),
                                        ("pre_birth", PRE_BIRTH)):
                with self.subTest(case=label, fn="read_ledger_as_recorded",
                                  cutoff=cutoff_name):
                    stub = _make_stub_conn(gucs=gucs)
                    with self.assertRaises(LookupError):
                        ledger.read_ledger_as_recorded(
                            stub, tenant_id=T1, card_id=CARD_ELEV,
                            recorded_before=cutoff, **kwargs)
                    self.assertEqual(stub.transactions_opened, 1)
                    self.assertEqual(
                        stub.isolation_statements,
                        ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"])
                    self.assertEqual(
                        stub.events_queries, 0,
                        "as-recorded implicated read must reject BEFORE spine.events")
        # Already INTRANS (e.g., caller's rollback transaction): must still block
        # without issuing SET TRANSACTION ISOLATION LEVEL mid-transaction.
        intrans = _make_stub_conn(
            tx_status=psycopg.pq.TransactionStatus.INTRANS)
        with self.assertRaises(LookupError):
            ledger.read_ledger(
                intrans, tenant_id=T1, card_id=CARD_ELEV,
                reader_seat="dean-rivera")
        self.assertEqual(intrans.transactions_opened, 0)
        self.assertEqual(intrans.isolation_statements, [])
        self.assertEqual(intrans.events_queries, 0)

        # Non-canonical card_id spellings (uppercase / compact / braced) and
        # NULL entries in implicated_refs must never bypass W6-3.
        for card_variant in (CARD_ELEV.upper(), CARD_ELEV.replace("-", ""),
                             f"{{{CARD_ELEV.upper()}}}"):
            stub_var = _make_stub_conn(
                implicated_refs=[None, "dean-rivera"])
            with self.assertRaises(LookupError):
                ledger.read_ledger_as_recorded(
                    stub_var, tenant_id=T1, card_id=card_variant,
                    recorded_before=PRE_BIRTH, reader_seat="dean-rivera")
            self.assertEqual(stub_var.events_queries, 0)

    def test_read_ledger_and_as_recorded_allow_non_implicated_non_elevated_and_no_seat_context(self):
        # 1. Non-implicated operator on elevated card gets full ledger + pre-birth empty 200.
        stub = _make_stub_conn()
        res = ledger.read_ledger(
            stub, tenant_id=T1, card_id=CARD_ELEV,
            reader_seat="ops-lead", operator_id=OP_OPS_ID)
        self.assertEqual(res.card_id, CARD_ELEV)
        self.assertEqual(len(res.entries), 2)
        self.assertEqual(res.chain.entries, 3)
        self.assertEqual(res.chain.breaks, 0)

        stub_as = _make_stub_conn()
        res_as = ledger.read_ledger_as_recorded(
            stub_as, tenant_id=T1, card_id=CARD_ELEV,
            recorded_before=PRE_BIRTH,
            reader_seat="ops-lead", operator_id=OP_OPS_ID)
        self.assertEqual(res_as.entries, [])
        self.assertEqual(res_as.selection, "no matching sealed entries")

        # 2. Non-elevated (default shield) card with implicated_refs stays readable (0038 belt).
        stub_def = _make_stub_conn()
        res_def = ledger.read_ledger(
            stub_def, tenant_id=T1, card_id=CARD_DEF,
            reader_seat="dean-rivera", operator_id=OP_DEAN_ID)
        self.assertEqual(res_def.card_id, CARD_DEF)
        self.assertEqual(len(res_def.entries), 1)

        stub_def_as = _make_stub_conn()
        res_def_as = ledger.read_ledger_as_recorded(
            stub_def_as, tenant_id=T1, card_id=CARD_DEF,
            recorded_before=AFTER_EVENT,
            reader_seat="dean-rivera", operator_id=OP_DEAN_ID)
        self.assertEqual(len(res_def_as.entries), 1)

        # 3. No seat context (backward-compatible system caller, 0038 fail-direction).
        stub_sys = _make_stub_conn()
        res_sys = ledger.read_ledger(
            stub_sys, tenant_id=T1, card_id=CARD_ELEV)
        self.assertEqual(len(res_sys.entries), 2)

    def test_console_api_ledger_and_as_recorded_collapse_implicated_to_identical_flat_404_without_access_seal(self):
        mini_app = FastAPI()
        mini_app.include_router(console_api.router)
        active_op = WitnessedOperator(
            operator_id=OP_DEAN_ID, handle="dean-rivera",
            display_name="Dean Rivera", tenant_id=T1, campus="test-campus")
        mini_app.dependency_overrides[require_operator] = lambda: active_op

        @contextmanager
        def fake_conn():
            yield _make_stub_conn()

        client = TestClient(mini_app)
        self.addCleanup(client.close)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(console_api, "_conn", fake_conn),
            mock.patch.object(console_api, "_shield_conn", fake_conn),
            mock.patch.object(console_api.access, "seal") as seal_mock,
        ):
            # Implicated by handle on elevated card vs absent card: byte-identical 404.
            r_elev = client.get(f"/api/console/cards/{CARD_ELEV}/ledger")
            r_miss = client.get(f"/api/console/cards/{CARD_ABSENT}/ledger")
            self.assertEqual(r_elev.status_code, 404)
            self.assertEqual(r_miss.status_code, 404)
            self.assertEqual(r_elev.json(), {"detail": console_api._FLAT_MISS})
            self.assertEqual(r_elev.content, r_miss.content)

            # As-recorded (after AND pre-birth cutoff): byte-identical 404, killing oracle.
            for cutoff in (AFTER_EVENT.isoformat(), PRE_BIRTH.isoformat()):
                ra_elev = client.get(
                    f"/api/console/cards/{CARD_ELEV}/ledger/as-recorded",
                    params={"recorded_before": cutoff})
                ra_miss = client.get(
                    f"/api/console/cards/{CARD_ABSENT}/ledger/as-recorded",
                    params={"recorded_before": cutoff})
                self.assertEqual(ra_elev.status_code, 404)
                self.assertEqual(ra_miss.status_code, 404)
                self.assertEqual(ra_elev.content, ra_miss.content)
                self.assertEqual(ra_elev.content, r_miss.content)

            # ZERO access.seal calls on implicated 404 refusals.
            self.assertEqual(seal_mock.call_count, 0)

            # Implicated matched ONLY via operator_id (even if handle differs from implicated_refs).
            active_op = WitnessedOperator(
                operator_id=OP_OKAFOR_ID, handle="r-okafor",
                display_name="R. Okafor", tenant_id=T1, campus="test-campus")
            r_alias = client.get(f"/api/console/cards/{CARD_ELEV}/ledger")
            ra_alias = client.get(
                f"/api/console/cards/{CARD_ELEV}/ledger/as-recorded",
                params={"recorded_before": PRE_BIRTH.isoformat()})
            self.assertEqual(r_alias.status_code, 404)
            self.assertEqual(ra_alias.status_code, 404)
            self.assertEqual(r_alias.content, r_miss.content)
            self.assertEqual(ra_alias.content, r_miss.content)
            self.assertEqual(seal_mock.call_count, 0)

            # Non-elevated card with implicated_refs still returns 200.
            active_op = WitnessedOperator(
                operator_id=OP_DEAN_ID, handle="dean-rivera",
                display_name="Dean Rivera", tenant_id=T1, campus="test-campus")
            r_def = client.get(f"/api/console/cards/{CARD_DEF}/ledger")
            self.assertEqual(r_def.status_code, 200, r_def.text)
            self.assertEqual(seal_mock.call_count, 1)

            # Non-implicated operator gets 200 on BOTH routes (and empty pre-birth 200).
            active_op = WitnessedOperator(
                operator_id=OP_OPS_ID, handle="ops-lead",
                display_name="Operations Lead", tenant_id=T1,
                campus="test-campus")
            r_ok = client.get(f"/api/console/cards/{CARD_ELEV}/ledger")
            ra_ok = client.get(
                f"/api/console/cards/{CARD_ELEV}/ledger/as-recorded",
                params={"recorded_before": PRE_BIRTH.isoformat()})
            self.assertEqual(r_ok.status_code, 200, r_ok.text)
            self.assertEqual(len(r_ok.json()["entries"]), 2)
            self.assertEqual(ra_ok.status_code, 200, ra_ok.text)
            self.assertEqual(ra_ok.json()["entries"], [])
            self.assertEqual(ra_ok.json()["selection"],
                             "no matching sealed entries")
            self.assertEqual(seal_mock.call_count, 3)


class ConsoleLedgerW63LivePG18Test(unittest.TestCase):
    """Live PG18 integration witnesses under restricted `spine_app` + FORCE-RLS
    and real FastAPI `TestClient` with real operator sessions (`require_operator`)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(
            os.environ,
            SPINE_DATABASE_URL=db_util.DSN,
            SPINE_TENANT_ID=T1,
            SPINE_SESSION_SECRET="test-session-secret",
        )
        env.start()
        cls.addClassCleanup(env.stop)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

        for tid, slug, name in (
            (T1, "ledger-w63-one", "Ledger Shield College One"),
            (T2, "ledger-w63-two", "Ledger Shield College Two"),
        ):
            cls.conn.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                (tid, slug, name))

        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.op_ids: dict[str, str] = {}
        for handle, display in (
            ("dean-rivera", "Dean Rivera"),
            ("r-okafor", "R. Okafor"),
            ("shield-variant-op", "Shield Variant Operator"),
            ("ops-lead", "Operations Lead"),
        ):
            row = cls.conn.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (T1, handle, display, PW)).fetchone()
            cls.op_ids[handle] = str(row[0])

        # Second tenant operator with the same handle to prove cross-tenant isolation.
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        cls.t2_dean_id = str(cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, 'dean-rivera', 'Dean Rivera T2', "
            "crypt(%s, gen_salt('bf'))) RETURNING operator_id",
            (T2, PW)).fetchone()[0])
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Build elevated card implicating dean-rivera (handle), r-okafor (decorated UUID),
        # and shield-variant-op (Cf + NFKC + isspace + case variant).
        okafor_decorated = (
            f"URN:UUID:{{{cls.op_ids['r-okafor'].replace('-', '').upper()}}}"
        )
        variant_implicated = "\u0085\u200bＳｈｉｅｌｄ－Ｖａｒｉａｎｔ－Ｏｐ\u3000"
        cls.elevated_card = cls._seed_card(
            T1,
            shield_level="elevated",
            implicated_refs=[
                "dean-rivera",
                okafor_decorated,
                variant_implicated,
            ],
        )
        cls.default_card = cls._seed_card(
            T1,
            shield_level="default",
            implicated_refs=["dean-rivera", cls.op_ids["dean-rivera"]],
        )
        cls.foreign_card = cls._seed_card(
            T2,
            shield_level="elevated",
            implicated_refs=["dean-rivera"],
        )

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    @classmethod
    def _seed_card(
        cls,
        tenant_id: str,
        *,
        shield_level: str,
        implicated_refs: list[str],
    ) -> str:
        cls.conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        try:
            card_id = str(cls.conn.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (tenant_id, implicated_refs)).fetchone()[0])
            cls.conn.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'reporter-2353@example.edu', "
                "'unverified', %s, 'Fictional report for W6-3 ledger witness', "
                "'{}', 'normal')",
                (tenant_id, card_id, shield_level))
            cls._append_event(
                tenant_id, card_id, "report.received", "human",
                "reporter-2353@example.edu",
                {"report_id": "r-w63", "implicated_scope_basis": "presumed"},
                BASE_AT)
            cls._append_event(
                tenant_id, card_id, "claim.ratified", "human", "ops-lead",
                {"implicated_scope": ["dean-rivera"]},
                BASE_AT + timedelta(minutes=5))
            return card_id
        finally:
            cls.conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def _append_event(
        cls,
        tenant_id: str,
        card_id: str,
        literal: str,
        actor_type: str,
        actor_ref: str,
        payload: dict,
        recorded_at: datetime,
    ) -> int:
        row = cls.conn.execute(
            "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s "
            "ORDER BY seq DESC LIMIT 1",
            (tenant_id,)).fetchone()
        seq, prev = (row[0] + 1, bytes(row[1])) if row else (1, b"")
        envelope = {
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        }
        canonical = json.dumps(
            envelope, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode()
        row_hash = hashlib.sha256(prev + canonical).digest()
        cls.conn.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
            "row_hash, recorded_at) VALUES "
            "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (tenant_id, seq, card_id, literal, actor_type, actor_ref,
             json.dumps(payload), canonical, prev or None, row_hash,
             recorded_at))
        return seq

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _access_seal_count(self) -> int:
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.member_view'",
            (T1,)).fetchone()[0]

    def test_http_routes_return_byte_identical_flat_404_for_implicated_elevated_and_nonexistent(self):
        # Reference miss response as a witnessed operator against a nonexistent card.
        self._sign_in("ops-lead")
        miss_ledger = self.client.get(
            f"/api/console/cards/{CARD_ABSENT}/ledger")
        miss_as_rec = self.client.get(
            f"/api/console/cards/{CARD_ABSENT}/ledger/as-recorded",
            params={"recorded_before": PRE_BIRTH.isoformat()})
        self.assertEqual(miss_ledger.status_code, 404)
        self.assertEqual(miss_as_rec.status_code, 404)
        self.assertEqual(miss_ledger.content, miss_as_rec.content)
        self.assertEqual(
            miss_ledger.json(), {"detail": console_api._FLAT_MISS})

        # Every implicated seat — matched by handle, UUID alias, or Cf/NFKC variant —
        # receives the exact byte-identical 404 on BOTH endpoints (including pre-birth cutoff!)
        # and writes ZERO access seals.
        for handle in ("dean-rivera", "r-okafor", "shield-variant-op"):
            self._sign_in(handle)
            seals_before = self._access_seal_count()
            r_led = self.client.get(
                f"/api/console/cards/{self.elevated_card}/ledger")
            r_after = self.client.get(
                f"/api/console/cards/{self.elevated_card}/ledger/as-recorded",
                params={"recorded_before": AFTER_EVENT.isoformat()})
            r_pre = self.client.get(
                f"/api/console/cards/{self.elevated_card}/ledger/as-recorded",
                params={"recorded_before": PRE_BIRTH.isoformat()})
            for name, resp in (("ledger", r_led),
                               ("as_recorded_after", r_after),
                               ("as_recorded_pre_birth", r_pre)):
                with self.subTest(handle=handle, route=name):
                    self.assertEqual(resp.status_code, 404, resp.text)
                    self.assertEqual(resp.content, miss_ledger.content)
            self.assertEqual(
                self._access_seal_count(), seals_before,
                f"implicated 404 for {handle} must not emit access.member_view")

        # Non-implicated operator receives 200 on the exact same elevated card
        # (and 200 empty selection on pre-birth as-recorded).
        self._sign_in("ops-lead")
        seals_before = self._access_seal_count()
        ok_led = self.client.get(
            f"/api/console/cards/{self.elevated_card}/ledger")
        ok_after = self.client.get(
            f"/api/console/cards/{self.elevated_card}/ledger/as-recorded",
            params={"recorded_before": AFTER_EVENT.isoformat()})
        ok_pre = self.client.get(
            f"/api/console/cards/{self.elevated_card}/ledger/as-recorded",
            params={"recorded_before": PRE_BIRTH.isoformat()})
        self.assertEqual(ok_led.status_code, 200, ok_led.text)
        self.assertEqual(len(ok_led.json()["entries"]), 2)
        self.assertEqual(ok_after.status_code, 200, ok_after.text)
        self.assertEqual(len(ok_after.json()["entries"]), 2)
        self.assertEqual(ok_pre.status_code, 200, ok_pre.text)
        self.assertEqual(ok_pre.json()["entries"], [])
        self.assertEqual(ok_pre.json()["selection"],
                         "no matching sealed entries")
        self.assertEqual(self._access_seal_count(), seals_before + 3)

        # Non-elevated (default shield) card with implicated_refs stays readable (0038 belt).
        self._sign_in("dean-rivera")
        def_led = self.client.get(
            f"/api/console/cards/{self.default_card}/ledger")
        def_as = self.client.get(
            f"/api/console/cards/{self.default_card}/ledger/as-recorded",
            params={"recorded_before": AFTER_EVENT.isoformat()})
        self.assertEqual(def_led.status_code, 200, def_led.text)
        self.assertEqual(def_as.status_code, 200, def_as.text)

        # Cross-tenant card is always flat 404 (byte-identical).
        self._sign_in("ops-lead")
        for_led = self.client.get(
            f"/api/console/cards/{self.foreign_card}/ledger")
        for_as = self.client.get(
            f"/api/console/cards/{self.foreign_card}/ledger/as-recorded",
            params={"recorded_before": AFTER_EVENT.isoformat()})
        self.assertEqual(for_led.status_code, 404)
        self.assertEqual(for_as.status_code, 404)
        self.assertEqual(for_led.content, miss_ledger.content)
        self.assertEqual(for_as.content, miss_ledger.content)

    def test_restricted_spine_app_role_with_force_rls_enforces_w6_3_and_cross_tenant_isolation(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
            app_conn.execute("SET ROLE spine_app")
            app_conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))

            # 1. Direct kwargs (handle, UUID alias, Cf/NFKC variant) refused under spine_app.
            for label, kwargs in (
                ("handle", {"reader_seat": "dean-rivera"}),
                ("uuid_alias", {"operator_id": self.op_ids["dean-rivera"]}),
                ("decorated_uuid_alias", {
                    "operator_id": f"urn:uuid:{{{self.op_ids['dean-rivera'].replace('-', '').upper()}}}"
                }),
                ("handle_matching_uuid_implicated", {"reader_seat": "r-okafor"}),
                ("variant_handle", {"reader_seat": "shield-variant-op"}),
                ("variant_uuid", {"operator_id": self.op_ids["shield-variant-op"]}),
            ):
                with self.subTest(role="spine_app", case=label):
                    with self.assertRaises(LookupError):
                        ledger.read_ledger(
                            app_conn, tenant_id=T1, card_id=self.elevated_card,
                            **kwargs)
                    with self.assertRaises(LookupError):
                        ledger.read_ledger_as_recorded(
                            app_conn, tenant_id=T1, card_id=self.elevated_card,
                            recorded_before=PRE_BIRTH, **kwargs)

            # 2. All four session GUC slots enforced under spine_app.
            for guc, val in (
                ("app.reader_seat", "dean-rivera"),
                ("app.operator_ref", "r-okafor"),
                ("app.reader_operator_id", self.op_ids["dean-rivera"]),
                ("app.operator_id", self.op_ids["shield-variant-op"]),
            ):
                with self.subTest(role="spine_app", guc=guc):
                    app_conn.execute(
                        "SELECT set_config(%s, %s, false)", (guc, val))
                    try:
                        with self.assertRaises(LookupError):
                            ledger.read_ledger(
                                app_conn, tenant_id=T1,
                                card_id=self.elevated_card)
                        with self.assertRaises(LookupError):
                            ledger.read_ledger_as_recorded(
                                app_conn, tenant_id=T1,
                                card_id=self.elevated_card,
                                recorded_before=PRE_BIRTH)
                    finally:
                        app_conn.execute(
                            "SELECT set_config(%s, '', false)", (guc,))

            # 3. Non-implicated operator under spine_app succeeds.
            ok = ledger.read_ledger(
                app_conn, tenant_id=T1, card_id=self.elevated_card,
                reader_seat="ops-lead", operator_id=self.op_ids["ops-lead"])
            self.assertEqual(len(ok.entries), 2)
            self.assertEqual(ok.chain.breaks, 0)

            # 4. Non-elevated (default) card remains readable by implicated handle under spine_app.
            default_ok = ledger.read_ledger(
                app_conn, tenant_id=T1, card_id=self.default_card,
                reader_seat="dean-rivera",
                operator_id=self.op_ids["dean-rivera"])
            self.assertEqual(len(default_ok.entries), 2)

            # 5. Cross-tenant: T2's dean-rivera UUID does NOT bleed into T1 alias expansion,
            # and T1 session cannot read T2's card.
            t2_op_not_implicated_in_t1 = ledger.read_ledger(
                app_conn, tenant_id=T1, card_id=self.elevated_card,
                operator_id=self.t2_dean_id)
            self.assertEqual(len(t2_op_not_implicated_in_t1.entries), 2)
            with self.assertRaises(LookupError):
                ledger.read_ledger(
                    app_conn, tenant_id=T1, card_id=self.foreign_card,
                    reader_seat="ops-lead",
                    operator_id=self.op_ids["ops-lead"])
            with self.assertRaises(ValueError):
                ledger.read_ledger(
                    app_conn, tenant_id=T2, card_id=self.foreign_card,
                    reader_seat="ops-lead")


if __name__ == "__main__":
    unittest.main()
