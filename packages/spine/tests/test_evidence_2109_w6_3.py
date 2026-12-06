"""Issue #2109 (Floor-2 [P0]): W6-3 `implicated_refs` reporter shield on
`console/queue.py::read_evidence`, `console.card_evidence` (0153 atop 0124),
and `GET /api/console/cards/{card_id}/evidence`.

`0038_the_queue_owes_the_implicated_chain_its_silence.sql` closed the W6-3
existence-scoping window on `console.queue` and explicitly left
`console.card_evidence` as residue. Because `console.card_evidence` (0124) and
`read_evidence` omitted the W6-3 `implicated_refs` guard, an implicated
operator requesting `GET /api/console/cards/{card_id}/evidence` on an elevated
card received HTTP 200 with `evidence_withheld=true` rows — an existence and
elevation oracle.

This witness covers:
  1. Zero-DB canonicalization parity across all 29 Python `str.isspace()` code
     points, case folding, and `{}` / `urn:uuid:` / `uuid:` / compact-hex UUID
     forms, plus static SQL contract checks on migration `0153` and its ledger.
  2. Zero-DB `read_evidence` and HTTP `/api/console/cards/{card_id}/evidence`
     contract witnesses (flat 404 byte-identical across absent, cross-campus,
     and elevated+implicated cards; never 403/409/200-empty/200-withheld;
     non-implicated elevated -> 200 withheld; implicated default-shield -> 200
     visible preserving 0038's belt; transaction-local GUCs only).
  3. Live-PG18 end-to-end witnesses (under restricted `spine_app` role,
     `spine_console_reader`, `read_evidence`, and FastAPI `TestClient`)
     covering direct SQL, Python API, HTTP byte-identical 404 anti-oracle,
     `security_barrier` leaky-qual protection, cross-card elevated+implicated
     ancestry, and concurrent implication snapshot atomicity.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import threading
import unicodedata
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import session  # noqa: E402
from packages.spine.console import queue as console_queue  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402
from packages.spine.understand.runs import report_ref  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIG_0153 = REPO / "db" / "migrations" / "0153_card_evidence_w6_3_shield.sql"
LEDGER_0153 = REPO / "db" / "migrations" / "0153_card_evidence_w6_3_shield.ledger.toml"

TENANT_A = "00000000-0000-4000-8000-000000002109"
TENANT_B = "00000000-0000-4000-8000-00000000210a"
OP_UUID = "00000000-0000-4000-8000-0000000021b1"
OTHER_UUID = "00000000-0000-4000-8000-0000000021b2"
CARD_1 = "00000000-0000-4000-8000-0000000021c1"
CARD_2 = "00000000-0000-4000-8000-0000000021c2"
CARD_ABSENT = "00000000-0000-4000-8000-0000000021ff"
PW = "fictional-w63-password"
FIXED_TS = datetime(2026, 9, 15, 12, 0, tzinfo=timezone.utc)

ALL_29_ISSPACE = tuple(chr(cp) for cp in range(0x110000) if chr(cp).isspace())
ALL_CF_CHARS = tuple(
    chr(cp) for cp in range(0x110000) if unicodedata.category(chr(cp)) == "Cf"
)
CF_ONLY_PROBES = (
    "\u200b",
    "\ufeff",
    "\u200d",
    "\u202e",
    "\ufeff\u200b\u200d\u2060",
)


def _to_fullwidth(ascii_text: str) -> str:
    return "".join(
        chr(ord(ch) + 0xFEE0) if 0x21 <= ord(ch) <= 0x7E else ch
        for ch in ascii_text
    )


class TestCanonicalOperatorRefParity(unittest.TestCase):
    """Zero-DB verification of canonical_operator_ref & 0153 SQL contract."""

    def test_python_isspace_repertoire_is_exactly_29_chars(self):
        self.assertEqual(len(ALL_29_ISSPACE), 29)
        self.assertIn("\x1f", ALL_29_ISSPACE)
        self.assertIn("\u3000", ALL_29_ISSPACE)
        self.assertIn("\u0085", ALL_29_ISSPACE)

    def test_canonical_operator_ref_handles_all_29_isspace_and_case(self):
        fn = console_queue.canonical_operator_ref
        for ch in ALL_29_ISSPACE:
            with self.subTest(cp=hex(ord(ch))):
                self.assertEqual(fn(f"{ch}Dean-Rivera{ch}"), "dean-rivera")
                self.assertIsNone(fn(ch * 3))
        self.assertIsNone(fn(None))
        self.assertIsNone(fn(""))
        self.assertEqual(fn("  \x1fDEAN-RIVERA\u3000 "), "dean-rivera")

    def test_canonical_operator_ref_uuid_variants(self):
        fn = console_queue.canonical_operator_ref
        expected = OP_UUID.lower()
        compact = expected.replace("-", "")
        variants = (
            expected,
            expected.upper(),
            compact,
            compact.upper(),
            f"{{{expected}}}",
            f"{{{expected.upper()}}}",
            f"{{{compact}}}",
            f"urn:uuid:{expected}",
            f"URN:UUID:{expected.upper()}",
            f"urn:uuid:{compact}",
            f"uuid:{expected}",
            f"UUID:{expected.upper()}",
            f"uuid:{compact}",
            f"{{urn:uuid:{expected}}}",
            f"{{URN:UUID:{expected.upper()}}}",
            f"urn:uuid:{{{expected}}}",
            f"{{uuid:{expected}}}",
            f"uuid:{{{expected}}}",
            f"\x1f {{ \tURN:UUID: {expected.upper()}\u3000 }} \u202f",
            f"\x1c{{uuid:\x1f{compact.upper()}\u2009}}\x1e",
        )
        for raw in variants:
            with self.subTest(raw=raw):
                self.assertEqual(fn(raw), expected)

    def test_canonical_operator_ref_preserves_non_uuid_prefixed_handles(self):
        fn = console_queue.canonical_operator_ref
        self.assertEqual(fn("uuid:dean-rivera"), "uuid:dean-rivera")
        self.assertEqual(fn("{seat-facilities-lead}"), "{seat-facilities-lead}")
        self.assertEqual(fn("urn:uuid:not-a-uuid"), "urn:uuid:not-a-uuid")
        # Non-standard hyphen placement is NOT a canonical UUID -> preserved as-is.
        weird = "00000000-00004000-8000-0000000021b1"
        self.assertEqual(fn(weird), weird)

    def test_canonical_operator_ref_strips_all_unicode_cf_and_rejects_cf_only(self):
        """[P0-1]: Strip ALL Unicode Cf format chars before trim/unwrap; Cf-only -> None."""
        fn = console_queue.canonical_operator_ref
        self.assertEqual(len(ALL_CF_CHARS), 170)
        for ch in ALL_CF_CHARS:
            with self.subTest(cf_cp=hex(ord(ch))):
                self.assertEqual(fn(f"{ch}dean{ch}-rivera{ch}"), "dean-rivera")
                self.assertIsNone(fn(ch))
        for raw in CF_ONLY_PROBES:
            with self.subTest(cf_only=raw):
                self.assertIsNone(fn(raw))
                self.assertIsNone(fn(f" \x1f{raw}\u3000 "))

        cf_handle_uuid_probes = (
            ("\u200bdean-rivera", "dean-rivera"),
            ("dean\u200c-rivera\u200d", "dean-rivera"),
            ("\ufeffdean-rivera\u00ad", "dean-rivera"),
            ("dean\u2060-\u200erivera\u200f", "dean-rivera"),
            ("\u202adean\u202e-rivera\u2066\u2069", "dean-rivera"),
            (f"\u200b{{\ufeff{OP_UUID.upper()}\u200d}}", OP_UUID.lower()),
            (f"\u2060urn:uuid:\u00ad{OP_UUID}\u202e", OP_UUID.lower()),
            (f"\ufeffuuid:\u200c{OP_UUID.replace('-', '').upper()}\u200f", OP_UUID.lower()),
        )
        for raw, want in cf_handle_uuid_probes:
            with self.subTest(probe=raw):
                self.assertEqual(fn(raw), want)

    def test_canonical_operator_ref_unicode_casefold_and_nfkc_and_uuid_coercion(self):
        """[P0-2], [P1-3], [P2-1]: Unicode casefold, NFKC fullwidth, and uuid.UUID coercion."""
        fn = console_queue.canonical_operator_ref
        # [P0-2]: Unicode casefold parity ('AΣ' == 'aσ' == 'aς', 'İ-seat' == 'i\u0307-seat', 'ß' == 'ss').
        self.assertEqual(fn("AΣ"), "aσ")
        self.assertEqual(fn("aς"), "aσ")
        self.assertEqual(fn("İ-seat"), "i\u0307-seat")
        self.assertEqual(fn("i\u0307-seat"), "i\u0307-seat")
        self.assertEqual(fn("ß-seat"), "ss-seat")

        # [P1-3]: 4 fullwidth ASCII NFKC handle/UUID probes.
        fw_probes = (
            (_to_fullwidth("dean-rivera"), "dean-rivera"),
            (_to_fullwidth(OP_UUID), OP_UUID.lower()),
            (_to_fullwidth(f"{{{OP_UUID.upper()}}}"), OP_UUID.lower()),
            (_to_fullwidth(f"urn:uuid:{OP_UUID.upper()}"), OP_UUID.lower()),
        )
        for raw, want in fw_probes:
            with self.subTest(nfkc_probe=raw):
                self.assertEqual(fn(raw), want)

        # [P2-1]: uuid.UUID object coercion.
        self.assertEqual(fn(uuid.UUID(OP_UUID)), OP_UUID.lower())

        # [P2]: Strip Cf BEFORE NFKC so 'e\u200b\u0301' composes cleanly to 'é'.
        self.assertEqual(fn("e\u200b\u0301"), "é")
        self.assertEqual(fn("Caf\u200be\u200d\u0301-Seat"), "café-seat")

    def test_migration_0153_contract_and_ledger(self):
        self.assertTrue(MIG_0153.is_file(), f"missing {MIG_0153}")
        self.assertTrue(LEDGER_0153.is_file(), f"missing {LEDGER_0153}")
        raw_sql = MIG_0153.read_text(encoding="utf-8")
        sql = strip_comments(raw_sql)

        # Must record itself as 0153 and never use SECURITY DEFINER or GRANT.
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0153'", sql)
        self.assertNotRegex(sql, re.compile(r"\bSECURITY\s+DEFINER\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bGRANT\b", re.I))

        # Pure canonicalizer with pinned search_path = pg_catalog, pg_temp ([P2-3]),
        # NFKC ([P1-3]), Unicode Cf stripping ([P0-1]), casefold ([P0-2]),
        # OPERATOR(pg_catalog.~) ([P2-3]), and all 29 isspace escapes.
        self.assertRegex(
            sql,
            re.compile(r"CREATE\s+FUNCTION\s+spine\.canonical_operator_ref\s*\(", re.I),
        )
        self.assertRegex(
            sql,
            re.compile(r"SET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp\b", re.I),
        )
        self.assertIn("pg_catalog.normalize(", sql)
        self.assertIn("'NFKC'", sql)
        self.assertIn("pg_catalog.regexp_replace(", sql)
        self.assertLess(
            sql.index("pg_catalog.regexp_replace("),
            sql.index("pg_catalog.normalize("),
            "0153 must strip Unicode Cf BEFORE NFKC normalization",
        )
        self.assertIn("pg_catalog.casefold(", sql)
        self.assertIn('pg_catalog."pg_unicode_fast"', sql)
        self.assertIn("OPERATOR(pg_catalog.~)", sql)
        for ch in ALL_29_ISSPACE:
            esc = f"\\{ord(ch):04x}"
            self.assertIn(
                esc,
                sql.lower(),
                f"0153 SQL canonicalizer missing Python str.isspace() code point {esc}",
            )
        # Verify key Unicode Cf markers are present in SQL regex.
        for cf_marker in ("\\u00AD", "\\u200B-\\u200F", "\\u202A-\\u202E",
                          "\\u2060-\\u2064", "\\u2066-\\u206F", "\\uFEFF"):
            self.assertIn(cf_marker, sql)

        # View replacement must re-issue owner + both reloptions and enforce W6-3.
        self.assertRegex(
            sql,
            re.compile(r"CREATE\s+OR\s+REPLACE\s+VIEW\s+console\.card_evidence\b", re.I),
        )
        self.assertIn("ALTER VIEW console.card_evidence OWNER TO spine_console_owner;", sql)
        self.assertIn("ALTER VIEW console.card_evidence SET (security_invoker = false);", sql)
        self.assertIn("ALTER VIEW console.card_evidence SET (security_barrier = true);", sql)
        self.assertIn("implicated_refs", sql)
        self.assertIn("shield_level = 'elevated'", sql)
        self.assertIn("app.reader_seat", sql)
        self.assertIn("app.operator_ref", sql)
        self.assertIn("app.reader_operator_id", sql)
        self.assertIn("COALESCE(", sql.upper())
        # [P2]: cross-card ancestor c2 must check card-level elevation on c2,
        # not only rp.shield_level = 'elevated' on the single cited report.
        self.assertNotIn("rp.shield_level = 'elevated'\n                JOIN spine.cards c2", sql)
        self.assertRegex(
            sql,
            re.compile(
                r"FROM\s+spine\.reports\s+e2\s+WHERE\s+e2\.tenant_id\s*=\s*c2\.tenant_id"
                r"\s+AND\s+e2\.card_id\s*=\s*c2\.card_id"
                r"\s+AND\s+e2\.shield_level\s*=\s*'elevated'",
                re.I,
            ),
        )


class _FakeCol:
    def __init__(self, name: str):
        self.name = name


class _FakeInfo:
    def __init__(self, status):
        self.transaction_status = status


class _FakeEvidenceStore:
    """In-memory behavioral stand-in for zero-DB `read_evidence` tests."""

    def __init__(self, *, can_assume_reader: bool = True,
                 tx_status=psycopg.pq.TransactionStatus.IDLE):
        self.can_assume_reader = can_assume_reader
        self.info = _FakeInfo(tx_status)
        self.operators: dict[str, list[tuple[str, str]]] = {}
        # (tenant_id, card_id) -> {"implicated_refs": list[str] | None, "elevated": bool}
        self.cards: dict[tuple[str, str], dict] = {}
        # (tenant_id, card_id) -> list of evidence row tuples
        self.evidence: dict[tuple[str, str], list[tuple]] = {}
        # (tenant_id, card_id) -> list of (ancestor_card_id, ancestor_elevated)
        self.ancestors: dict[tuple[str, str], list[tuple[str, bool]]] = {}
        self.gucs: dict[str, str] = {}
        self.set_config_calls: list[tuple[str, str, bool]] = []
        self.executed_sql: list[str] = []
        self.assumed_reader = False
        self.isolation_set = False
        self.session_gucs: dict[str, str] = {}

    @contextmanager
    def transaction(self):
        saved_gucs = dict(self.gucs)
        saved_reader = self.assumed_reader
        try:
            yield self
        finally:
            self.gucs = saved_gucs
            self.assumed_reader = saved_reader

    @contextmanager
    def cursor(self):
        yield _FakeEvidenceCursor(self)


class _FakeEvidenceCursor:
    def __init__(self, store: _FakeEvidenceStore):
        self.store = store
        self.description = None
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=None):
        s = " ".join(sql.split())
        self.store.executed_sql.append(s)
        self.description = None
        self._rows = []

        if s.startswith("SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ"):
            self.store.isolation_set = True
            return

        if s.startswith("SET LOCAL ROLE "):
            if not self.store.can_assume_reader:
                raise psycopg.errors.InsufficientPrivilege("cannot assume role")
            self.store.assumed_reader = True
            return

        if "set_config(" in s:
            # Handle single or multi set_config calls.
            matches = re.findall(
                r"set_config\(\s*'([^']+)'\s*,\s*%s\s*,\s*(true|false)\s*\)",
                s,
                re.I,
            )
            vals = list(params or ())
            for (name, is_local), val in zip(matches, vals):
                local = is_local.lower() == "true"
                self.store.set_config_calls.append((name, val, local))
                self.store.gucs[name] = val
                if not local:
                    self.store.session_gucs[name] = val
            self._rows = [tuple(vals)]
            return

        if "spine.current_tenant()" in s:
            tid = self.store.gucs.get("app.tenant_id") or self.store.session_gucs.get("app.tenant_id")
            self._rows = [(tid,)]
            return

        if "current_setting('app.reader_seat'" in s:
            self._rows = [(
                self.store.gucs.get("app.reader_seat") or self.store.session_gucs.get("app.reader_seat"),
                self.store.gucs.get("app.operator_ref") or self.store.session_gucs.get("app.operator_ref"),
                self.store.gucs.get("app.reader_operator_id") or self.store.session_gucs.get("app.reader_operator_id"),
                self.store.gucs.get("app.operator_id") or self.store.session_gucs.get("app.operator_id"),
            )]
            return

        if "FROM spine.operators" in s:
            tid, claim_list, uuid_list = params
            claim_set = {
                c for x in claim_list
                if (c := console_queue.canonical_operator_ref(x)) is not None
            }
            uuid_set = set(uuid_list)
            out = []
            for handle, op_id in self.store.operators.get(tid, []):
                if (console_queue.canonical_operator_ref(handle) in claim_set
                        or op_id in uuid_set):
                    out.append((handle, op_id))
            self._rows = out
            return

        if "FROM spine.cards c" in s:
            tid, cid = params
            card = self.store.cards.get((tid, cid))
            if card is not None:
                self._rows = [(card["implicated_refs"], card["elevated"])]
            return

        if "FROM spine.ai_runs a" in s:
            tid, cid, claim_list = params
            # [P0-2]: require SQL-side spine.canonical_operator_ref on BOTH sides.
            sql_both_sides = "unnest(%s::text[])" in s
            claim_set = {
                c for x in claim_list
                if (c := console_queue.canonical_operator_ref(x)) is not None
            } if sql_both_sides else set(claim_list)
            card_level_c2 = (
                "e2.card_id = c2.card_id" in s and "rp.shield_level = 'elevated'" not in s
            )
            for anc_cid, report_elev in self.store.ancestors.get((tid, cid), []):
                anc = self.store.cards.get((tid, anc_cid))
                if not anc:
                    continue
                is_elev = anc["elevated"] if card_level_c2 else report_elev
                if not is_elev:
                    continue
                if anc["implicated_refs"]:
                    for ref in anc["implicated_refs"]:
                        c = console_queue.canonical_operator_ref(ref)
                        if c is not None and c in claim_set:
                            self._rows = [(1,)]
                            return
            return

        if "FROM console.card_evidence" in s:
            (cid,) = params
            tid = self.store.gucs.get("app.tenant_id")
            self.description = [
                _FakeCol(n)
                for n in (
                    "step",
                    "model_id",
                    "model_version",
                    "confidence",
                    "latency_ms",
                    "created_at",
                    "evidence_withheld",
                    "claim",
                    "prompt_hash",
                )
            ]
            # Also mirror SQL view W6-3 filtering in the stub.
            guc_claims = {
                c
                for k in (
                    "app.reader_seat",
                    "app.operator_ref",
                    "app.reader_operator_id",
                    "app.operator_id",
                )
                if (c := console_queue.canonical_operator_ref(
                    self.store.gucs.get(k) or self.store.session_gucs.get(k))) is not None
            }
            card = self.store.cards.get((tid, cid))
            if card and card["elevated"] and card["implicated_refs"] and guc_claims:
                for ref in card["implicated_refs"]:
                    c = console_queue.canonical_operator_ref(ref)
                    if c is not None and c in guc_claims:
                        self._rows = []
                        return
            self._rows = list(self.store.evidence.get((tid, cid), []))
            return

        raise AssertionError(f"unexpected SQL in zero-DB stub: {s}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class TestReadEvidenceZeroDbContract(unittest.TestCase):
    """Zero-DB tests driving `console/queue.py::read_evidence` directly."""

    def _seed_store(self) -> _FakeEvidenceStore:
        store = _FakeEvidenceStore()
        store.operators[TENANT_A] = [
            ("dean-rivera", OP_UUID),
            ("bystander-seat", OTHER_UUID),
        ]
        store.cards[(TENANT_A, CARD_1)] = {
            "implicated_refs": ["dean-rivera"],
            "elevated": True,
        }
        store.evidence[(TENANT_A, CARD_1)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
             True, None, None),
        ]
        store.cards[(TENANT_B, CARD_2)] = {
            "implicated_refs": None,
            "elevated": False,
        }
        store.evidence[(TENANT_B, CARD_2)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.9, 90, FIXED_TS,
             False, {"rationale": "other campus"}, "01" * 32),
        ]
        return store

    def test_implicated_elevated_card_returns_none_identical_to_absent_and_cross_tenant(self):
        store = self._seed_store()
        absent = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_ABSENT,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        cross = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_2,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        implicated = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_1,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        self.assertIsNone(absent)
        self.assertIsNone(cross)
        self.assertIsNone(implicated)
        self.assertTrue(store.isolation_set)

    def test_implicated_variants_handle_uuid_whitespace_urn_all_return_none(self):
        variants = (
            (["dean-rivera"], {"operator_ref": "  \x1fDEAN-RIVERA\u3000 "}),
            (["\x1fDEAN-RIVERA\u3000"], {"operator_ref": "dean-rivera"}),
            # Cross-form: handle in implicated_refs, only operator_id UUID passed!
            (["dean-rivera"], {"operator_ref": f"{{URN:UUID:{OP_UUID.upper()}}}"}),
            # Cross-form: UUID in implicated_refs, only handle passed!
            ([f"  \x1f{{urn:uuid:{OP_UUID.upper()}}}\u3000"], {"operator_ref": "dean-rivera"}),
            ([OP_UUID.replace("-", "").upper()], {"reader_seat": "dean-rivera"}),
            (["seat-facilities-lead"], {"reader_seat": "\x1fSEAT-FACILITIES-LEAD\u3000"}),
        )
        for imp_refs, kwargs in variants:
            with self.subTest(imp_refs=imp_refs, kwargs=kwargs):
                store = self._seed_store()
                store.cards[(TENANT_A, CARD_1)]["implicated_refs"] = imp_refs
                got = console_queue.read_evidence(
                    store, tenant_id=TENANT_A, card_id=CARD_1, **kwargs)
                self.assertIsNone(got)
                # All set_config calls must be transaction-local (is_local=True).
                self.assertTrue(store.set_config_calls)
                self.assertTrue(all(local for _, _, local in store.set_config_calls))

    def test_non_implicated_on_elevated_and_implicated_on_default_continue_working(self):
        store = self._seed_store()
        # Bystander on elevated card sees withheld row (not None).
        bystander = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_1,
            operator_ref="bystander-seat", operator_id=OTHER_UUID)
        self.assertIsNotNone(bystander)
        self.assertEqual(len(bystander), 1)
        self.assertTrue(bystander[0].evidence_withheld)

        # 0038 belt: default-shield card with implicated_refs stays visible.
        store.cards[(TENANT_A, CARD_1)]["elevated"] = False
        store.evidence[(TENANT_A, CARD_1)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
             False, {"rationale": "ordinary"}, "02" * 32),
        ]
        belt = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_1,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        self.assertIsNotNone(belt)
        self.assertEqual(len(belt), 1)
        self.assertFalse(belt[0].evidence_withheld)

    def test_unset_operator_preserves_0038_fail_direction(self):
        store = self._seed_store()
        no_claim = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_1)
        self.assertIsNotNone(no_claim)
        self.assertEqual(len(no_claim), 1)
        self.assertTrue(no_claim[0].evidence_withheld)

    def test_cross_card_elevated_implicated_ancestor_returns_none(self):
        store = self._seed_store()
        card_child = "00000000-0000-4000-8000-0000000021c9"
        store.cards[(TENANT_A, card_child)] = {
            "implicated_refs": None,
            "elevated": False,
        }
        store.ancestors[(TENANT_A, card_child)] = [(CARD_1, True)]
        store.evidence[(TENANT_A, card_child)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
             True, None, None),
        ]
        got = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=card_child,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        self.assertIsNone(got)

    def test_cross_card_multi_report_elevated_ancestor_blocks_via_default_report(self):
        """[P2]: If ancestor card c2 is elevated (via another report) and
        implicates the caller, citing a default-shield report attached to c2
        must still be suppressed."""
        store = self._seed_store()
        card_child = "00000000-0000-4000-8000-0000000021ca"
        store.cards[(TENANT_A, card_child)] = {
            "implicated_refs": None,
            "elevated": False,
        }
        # Cited report on CARD_1 is default-shield (report_elev=False), while
        # CARD_1 itself is elevated=True via a sibling elevated report.
        store.ancestors[(TENANT_A, card_child)] = [(CARD_1, False)]
        store.evidence[(TENANT_A, card_child)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
             False, {"rationale": "linked"}, "03" * 32),
        ]
        got = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=card_child,
            operator_ref="dean-rivera", operator_id=OP_UUID)
        self.assertIsNone(got)

    def test_blank_explicit_claim_does_not_wipe_session_w6_3_guc(self):
        """[P1]: Passing blank/whitespace explicit operator_ref / reader_seat /
        operator_id must fall back to pre-existing session W6-3 GUCs and never
        overwrite them with ''."""
        for session_key in ("app.reader_seat", "app.operator_ref"):
            for kw_name in ("operator_ref", "reader_seat", "operator_id"):
                for blank in ("", "   ", "\x1f\u3000"):
                    with self.subTest(session_key=session_key, kw=kw_name, blank=blank):
                        store = self._seed_store()
                        store.session_gucs[session_key] = "dean-rivera"
                        got = console_queue.read_evidence(
                            store,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            **{kw_name: blank},
                        )
                        self.assertIsNone(got)
                        # Session GUC must remain intact after the transaction.
                        self.assertEqual(store.session_gucs[session_key], "dean-rivera")
                        # None of the local W6-3 set_config calls may wipe
                        # reader_seat/operator_ref to '' when session held dean-rivera.
                        w63_sets = {
                            k: v
                            for k, v, _ in store.set_config_calls
                            if k in ("app.reader_seat", "app.operator_ref")
                        }
                        if w63_sets:
                            self.assertIn("dean-rivera", w63_sets.values())

    def test_cf_only_explicit_claim_does_not_wipe_session_w6_3_guc(self):
        """[P0-1]: All 5 Cf-only explicit strings must canonicalize to None,
        preserving pre-existing session W6-3 GUCs."""
        for session_key in ("app.reader_seat", "app.operator_ref"):
            for kw_name in ("operator_ref", "reader_seat", "operator_id"):
                for cf_only in CF_ONLY_PROBES:
                    with self.subTest(session_key=session_key, kw=kw_name, cf_only=cf_only):
                        store = self._seed_store()
                        store.session_gucs[session_key] = "dean-rivera"
                        got = console_queue.read_evidence(
                            store,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            **{kw_name: cf_only},
                        )
                        self.assertIsNone(got)
                        self.assertEqual(store.session_gucs[session_key], "dean-rivera")

    def test_partial_explicit_kwarg_preserves_session_reader_seat(self):
        """[P1-4]: Passing operator_ref with reader_seat=None must preserve
        pre-existing session app.reader_seat instead of clobbering it."""
        store = self._seed_store()
        store.cards[(TENANT_A, CARD_1)]["implicated_refs"] = ["seat-facilities-lead"]
        store.session_gucs["app.reader_seat"] = "seat-facilities-lead"
        got = console_queue.read_evidence(
            store,
            tenant_id=TENANT_A,
            card_id=CARD_1,
            operator_ref="bystander-seat",
        )
        self.assertIsNone(got)
        w63_sets = {
            k: v
            for k, v, _ in store.set_config_calls
            if k in ("app.reader_seat", "app.operator_ref", "app.reader_operator_id")
        }
        self.assertEqual(w63_sets.get("app.reader_seat"), "seat-facilities-lead")
        self.assertEqual(w63_sets.get("app.operator_ref"), "bystander-seat")

    def test_distinct_session_reader_seat_and_operator_ref_preserved_distinctly(self):
        """[P2-2]: When both app.reader_seat and app.operator_ref are distinct
        at session level and read_evidence() is called with no kwargs, BOTH
        transaction-local GUCs stay distinct and neither is collapsed."""
        store = self._seed_store()
        store.cards[(TENANT_A, CARD_1)]["elevated"] = False  # allow full query path
        store.session_gucs["app.reader_seat"] = "seat-facilities-lead"
        store.session_gucs["app.operator_ref"] = "bystander-seat"
        rows = console_queue.read_evidence(
            store, tenant_id=TENANT_A, card_id=CARD_1
        )
        self.assertIsNotNone(rows)
        w63_sets = {
            k: v
            for k, v, _ in store.set_config_calls
            if k in ("app.reader_seat", "app.operator_ref", "app.reader_operator_id")
        }
        self.assertEqual(w63_sets.get("app.reader_seat"), "seat-facilities-lead")
        self.assertEqual(w63_sets.get("app.operator_ref"), "bystander-seat")

    def test_cross_card_ancestor_sql_canonicalizes_both_sides_and_handles_casefold(self):
        """[P0-2]: Cross-card ancestor check evaluates spine.canonical_operator_ref
        on both sides and handles 'AΣ' and 'İ-seat' identically."""
        for ref in ("AΣ", "İ-seat"):
            with self.subTest(ref=ref):
                store = self._seed_store()
                card_child = "00000000-0000-4000-8000-0000000021cb"
                store.cards[(TENANT_A, CARD_1)]["implicated_refs"] = [ref]
                store.cards[(TENANT_A, card_child)] = {
                    "implicated_refs": None,
                    "elevated": False,
                }
                store.ancestors[(TENANT_A, card_child)] = [(CARD_1, True)]
                store.evidence[(TENANT_A, card_child)] = [
                    ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
                     True, None, None),
                ]
                got = console_queue.read_evidence(
                    store, tenant_id=TENANT_A, card_id=card_child,
                    reader_seat=ref,
                )
                self.assertIsNone(got)
                ai_sql = [q for q in store.executed_sql if "FROM spine.ai_runs a" in q]
                self.assertTrue(ai_sql)
                self.assertIn("unnest(%s::text[])", ai_sql[0])

    def test_order_by_has_deterministic_tiebreak_and_uuid_object_accepted(self):
        """[P1-5] & [P2-1]: read_evidence ORDER BY includes deterministic tiebreak
        columns beyond bare `step`, and accepts uuid.UUID for operator_id."""
        store = self._seed_store()
        store.cards[(TENANT_A, CARD_1)]["elevated"] = False
        rows = console_queue.read_evidence(
            store,
            tenant_id=TENANT_A,
            card_id=CARD_1,
            operator_id=uuid.UUID(OTHER_UUID),
        )
        self.assertIsNotNone(rows)
        ev_sql = [q for q in store.executed_sql if "FROM console.card_evidence" in q]
        self.assertEqual(len(ev_sql), 1)
        self.assertIn("ORDER BY step, created_at, model_id, model_version", ev_sql[0])
        self.assertIn("NULLS LAST", ev_sql[0])

    def test_explicit_operator_id_overrides_session_app_operator_id_without_split_oracle(self):
        """[P1]: When session holds app.operator_id=<IMPLICATED_UUID> and caller
        explicitly invokes read_evidence(..., operator_ref='bystander-seat',
        operator_id=<OTHER_UUID>), transaction-local app.operator_id must also be
        updated so console.card_evidence never produces a split-decision [] oracle;
        when exp_op_id is None, session app.operator_id stays preserved."""
        store = self._seed_store()
        store.cards[(TENANT_A, CARD_1)]["implicated_refs"] = [OP_UUID]
        store.session_gucs["app.operator_id"] = OP_UUID
        rows = console_queue.read_evidence(
            store,
            tenant_id=TENANT_A,
            card_id=CARD_1,
            operator_ref="bystander-seat",
            operator_id=OTHER_UUID,
        )
        self.assertIsNotNone(rows)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0].evidence_withheld)
        op_id_sets = [v for k, v, _ in store.set_config_calls if k == "app.operator_id"]
        self.assertEqual(op_id_sets, [OTHER_UUID])

        # Omitting operator_id preserves session app.operator_id (still shielded -> None).
        store2 = self._seed_store()
        store2.cards[(TENANT_A, CARD_1)]["implicated_refs"] = [OP_UUID]
        store2.session_gucs["app.operator_id"] = OP_UUID
        self.assertIsNone(
            console_queue.read_evidence(
                store2,
                tenant_id=TENANT_A,
                card_id=CARD_1,
                operator_ref="bystander-seat",
            )
        )
        self.assertEqual(
            [v for k, v, _ in store2.set_config_calls if k == "app.operator_id"], []
        )

    def test_busy_connection_and_non_uuid_and_q12_privilege_refusal(self):
        busy = _FakeEvidenceStore(tx_status=psycopg.pq.TransactionStatus.INTRANS)
        with self.assertRaises(RuntimeError) as caught:
            console_queue.read_evidence(busy, tenant_id=TENANT_A, card_id=CARD_1)
        self.assertIn("read_evidence", str(caught.exception))

        no_priv = _FakeEvidenceStore(can_assume_reader=False)
        with self.assertRaises(RuntimeError) as caught2:
            console_queue.read_evidence(no_priv, tenant_id=TENANT_A, card_id=CARD_1)
        self.assertIn("spine_console_reader", str(caught2.exception))

        store = self._seed_store()
        self.assertIsNone(
            console_queue.read_evidence(store, tenant_id=TENANT_A, card_id="not-a-uuid"))


class TestHttpEvidenceZeroDbContract(unittest.TestCase):
    """Zero-DB tests driving `GET /api/console/cards/{card_id}/evidence` via FastAPI."""

    def setUp(self):
        self._env = patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": "fictional-db",
                "SPINE_TENANT_ID": TENANT_A,
                "SPINE_SESSION_SECRET": "fictional-w63-secret",
            },
        )
        self._env.start()
        self.operator = session.WitnessedOperator(
            operator_id=OP_UUID,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        api_app.app.dependency_overrides[session.require_operator] = (
            lambda: self.operator
        )
        self.client = TestClient(api_app.app)

    def tearDown(self):
        api_app.app.dependency_overrides.clear()
        self._env.stop()

    def test_http_endpoint_forwards_operator_and_returns_flat_404_on_none(self):
        store = _FakeEvidenceStore()
        store.operators[TENANT_A] = [("dean-rivera", OP_UUID)]
        store.cards[(TENANT_A, CARD_1)] = {
            "implicated_refs": ["dean-rivera"],
            "elevated": True,
        }
        store.evidence[(TENANT_A, CARD_1)] = [
            ("u1", "claude-haiku-4-5", "20251001", 0.8, 120, FIXED_TS,
             True, None, None),
        ]
        store.cards[(TENANT_B, CARD_2)] = {
            "implicated_refs": None,
            "elevated": False,
        }

        sealed_calls: list[tuple] = []

        @contextmanager
        def fake_conn():
            yield store

        with (
            patch.object(api_app, "_conn", fake_conn),
            patch.object(
                api_app.access,
                "seal",
                side_effect=lambda *a, **kw: sealed_calls.append((a, kw)),
            ),
        ):
            r_absent = self.client.get(f"/api/console/cards/{CARD_ABSENT}/evidence")
            r_cross = self.client.get(f"/api/console/cards/{CARD_2}/evidence")
            r_implicated = self.client.get(f"/api/console/cards/{CARD_1}/evidence")

        for label, resp in (
            ("absent", r_absent),
            ("cross-campus", r_cross),
            ("implicated-elevated", r_implicated),
        ):
            with self.subTest(case=label):
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertNotIn("elevated", resp.text.lower())
                self.assertNotIn("implicated", resp.text.lower())
        # Byte-identical flat 404 across all three cases — zero oracle!
        self.assertEqual(r_absent.content, r_cross.content)
        self.assertEqual(r_absent.content, r_implicated.content)
        self.assertEqual(r_absent.json(), {"detail": api_app._FLAT_MISS_EVIDENCE})
        # No access.member_view staged on 404 refusal.
        self.assertEqual(sealed_calls, [])

    def test_http_endpoint_forwards_handle_and_uuid_kwargs_to_read_evidence(self):
        store = _FakeEvidenceStore()
        seen_kwargs: list[dict] = []

        @contextmanager
        def fake_conn():
            yield store

        def spy_read_evidence(conn, **kwargs):
            seen_kwargs.append(kwargs)
            return []

        with (
            patch.object(api_app, "_conn", fake_conn),
            patch.object(api_app, "read_evidence", side_effect=spy_read_evidence),
            patch.object(api_app.access, "seal"),
        ):
            res = self.client.get(f"/api/console/cards/{CARD_1}/evidence")

        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(res.json(), [])
        self.assertEqual(len(seen_kwargs), 1)
        self.assertEqual(seen_kwargs[0]["tenant_id"], TENANT_A)
        self.assertEqual(seen_kwargs[0]["card_id"], CARD_1)
        self.assertEqual(seen_kwargs[0]["operator_ref"], "dean-rivera")
        self.assertEqual(seen_kwargs[0]["operator_id"], OP_UUID)


class TestEvidenceW63LivePg(unittest.TestCase):
    """Live PG18 end-to-end witnesses under restricted `spine_app`,
    `spine_console_reader`, `read_evidence`, and HTTP `TestClient`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._prev_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT_A
        os.environ["SPINE_SESSION_SECRET"] = "fictional-w63-live-secret"

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.op_ids: dict[str, str] = {}
        with cls.conn.cursor() as cur:
            for tid, slug in ((TENANT_A, "w63-campus-a"), (TENANT_B, "w63-campus-b")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true)",
                    (tid, slug, f"{slug} College (synthetic)"),
                )
            for tid, handle in (
                (TENANT_A, "w63-implicated"),
                (TENANT_A, "w63-bystander"),
                (TENANT_B, "w63-rival"),
            ):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "RETURNING operator_id::text",
                    (tid, handle, handle.replace("-", " ").title(), PW),
                )
                cls.op_ids[handle] = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))

        cls.client = TestClient(api_app.app)
        cls.implicated_cookie = cls._sign_in("w63-implicated")
        cls.bystander_cookie = cls._sign_in("w63-bystander")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        for k, v in cls._prev_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    @classmethod
    def _sign_in(cls, handle: str) -> str:
        cls.client.cookies.clear()
        r = cls.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        assert r.status_code == 200, r.text
        cookie = r.cookies[session.SESSION_COOKIE]
        cls.client.cookies.clear()
        return cookie

    def _get_as(self, cookie: str, path: str):
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE, cookie)
        try:
            return self.client.get(path)
        finally:
            self.client.cookies.clear()

    def _seed_card_with_evidence(
        self,
        *,
        tenant_id: str = TENANT_A,
        shield_level: str = "elevated",
        implicated_refs: list[str] | None = None,
        with_run: bool = True,
        source_card_report: str | None = None,
    ) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, implicated_refs) "
                "VALUES (%s, %s) RETURNING card_id::text",
                (tenant_id, implicated_refs),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, shield_level, content_text, provenance, "
                "intake_priority) VALUES (%s, %s, 'member_web', 'unverified', %s, "
                "'fictional report content', '{}', 'normal') "
                "RETURNING report_id::text",
                (tenant_id, card_id, shield_level),
            )
            report_id = cur.fetchone()[0]
            if with_run:
                ref = report_ref(source_card_report or report_id)
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
                    "model_version, prompt_hash, input_refs, output, source_refs, "
                    "confidence) VALUES (%s, %s, 'u1', 'claude-haiku-4-5', "
                    "'20251001', %s, %s, %s, %s, 0.85)",
                    (
                        tenant_id,
                        card_id,
                        b"\x07" * 32,
                        json.dumps([ref]),
                        json.dumps({"rationale": "fictional rationale"}),
                        json.dumps([ref]),
                    ),
                )
        return card_id, report_id

    def _query_view_as(
        self,
        *,
        role: str,
        tenant_id: str | None,
        card_id: str,
        operator_ref: str | None = None,
        reader_seat: str | None = None,
        reader_operator_id: str | None = None,
    ) -> list[tuple]:
        with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
            with fresh.transaction():
                with fresh.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {role}")
                    if tenant_id is not None:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, true)",
                            (tenant_id,),
                        )
                    if operator_ref is not None:
                        cur.execute(
                            "SELECT set_config('app.operator_ref', %s, true)",
                            (operator_ref,),
                        )
                    if reader_seat is not None:
                        cur.execute(
                            "SELECT set_config('app.reader_seat', %s, true)",
                            (reader_seat,),
                        )
                    if reader_operator_id is not None:
                        cur.execute(
                            "SELECT set_config('app.reader_operator_id', %s, true)",
                            (reader_operator_id,),
                        )
                    cur.execute(
                        "SELECT step, evidence_withheld, claim, prompt_hash "
                        "FROM console.card_evidence WHERE card_id = %s "
                        "ORDER BY step",
                        (card_id,),
                    )
                    return cur.fetchall()

    def test_sql_and_python_canonical_operator_ref_exact_parity_all_29_isspace(self):
        imp_uuid = self.op_ids["w63-implicated"]
        samples = [
            None,
            "",
            "dean-rivera",
            "  \x1fDEAN-RIVERA\u3000 ",
            imp_uuid,
            imp_uuid.upper(),
            imp_uuid.replace("-", ""),
            f"{{{imp_uuid.upper()}}}",
            f"urn:uuid:{imp_uuid}",
            f"URN:UUID:{imp_uuid.upper()}",
            f"{{urn:uuid:{imp_uuid.upper()}}}",
            f"urn:uuid:{{{imp_uuid}}}",
            f"uuid:{imp_uuid.replace('-', '').upper()}",
            f"\x1f {{ URN:UUID: {imp_uuid.upper()} }} \u3000",
            "uuid:not-a-uuid",
            "{not-a-uuid}",
        ] + [f"{ch}Handle-X{ch}" for ch in ALL_29_ISSPACE] + [ch * 2 for ch in ALL_29_ISSPACE]

        with self.conn.cursor() as cur:
            for raw in samples:
                with self.subTest(raw=raw):
                    cur.execute("SELECT spine.canonical_operator_ref(%s)", (raw,))
                    sql_val = cur.fetchone()[0]
                    py_val = console_queue.canonical_operator_ref(raw)
                    self.assertEqual(sql_val, py_val)

    def test_direct_sql_as_spine_app_and_console_reader_enforces_w6_3(self):
        imp_uuid = self.op_ids["w63-implicated"]
        card_handle, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-implicated"]
        )
        card_uuid, _ = self._seed_card_with_evidence(
            shield_level="elevated",
            implicated_refs=[f"\x1f {{URN:UUID:{imp_uuid.upper()}}} \u3000"],
        )
        card_default, _ = self._seed_card_with_evidence(
            shield_level="default", implicated_refs=["w63-implicated", imp_uuid]
        )
        card_b, _ = self._seed_card_with_evidence(
            tenant_id=TENANT_B, shield_level="default", implicated_refs=None
        )

        for role in ("spine_app", console_queue.READER_ROLE):
            with self.subTest(role=role):
                # Implicated handle (plain + case + \x1f + \u3000) -> 0 rows on elevated card.
                for ref in (
                    "w63-implicated",
                    "W63-IMPLICATED",
                    " \x1fW63-Implicated\u3000\t",
                ):
                    self.assertEqual(
                        self._query_view_as(
                            role=role, tenant_id=TENANT_A, card_id=card_handle,
                            operator_ref=ref),
                        [],
                    )
                    self.assertEqual(
                        self._query_view_as(
                            role=role, tenant_id=TENANT_A, card_id=card_handle,
                            reader_seat=ref),
                        [],
                    )

                # Implicated operator UUID variants -> 0 rows on elevated card.
                for uref in (
                    imp_uuid,
                    imp_uuid.upper(),
                    imp_uuid.replace("-", ""),
                    f"{{{imp_uuid.upper()}}}",
                    f"urn:uuid:{imp_uuid}",
                    f"{{urn:uuid:{imp_uuid.upper()}}}",
                    f"\x1fuuid:{imp_uuid.replace('-', '').upper()}\u3000",
                ):
                    self.assertEqual(
                        self._query_view_as(
                            role=role, tenant_id=TENANT_A, card_id=card_uuid,
                            operator_ref=uref),
                        [],
                    )

                # Non-implicated operator -> sees withheld row on elevated card.
                bystander = self._query_view_as(
                    role=role, tenant_id=TENANT_A, card_id=card_handle,
                    operator_ref="w63-bystander")
                self.assertEqual(len(bystander), 1)
                self.assertTrue(bystander[0][1])
                self.assertIsNone(bystander[0][2])
                self.assertIsNone(bystander[0][3])

                # 0038 belt: default-shield card stays visible even to implicated operator.
                default_rows = self._query_view_as(
                    role=role, tenant_id=TENANT_A, card_id=card_default,
                    operator_ref="w63-implicated")
                self.assertEqual(len(default_rows), 1)
                self.assertFalse(default_rows[0][1])
                self.assertIsNotNone(default_rows[0][2])

                # Cross-tenant -> 0 rows.
                self.assertEqual(
                    self._query_view_as(
                        role=role, tenant_id=TENANT_A, card_id=card_b,
                        operator_ref="w63-bystander"),
                    [],
                )

                # Unset tenant -> 0 rows (fail-closed).
                self.assertEqual(
                    self._query_view_as(
                        role=role, tenant_id=None, card_id=card_default),
                    [],
                )

                # Unset operator_ref/reader_seat on elevated card -> matches 0038
                # fail direction (row visible with content withheld).
                unset_rows = self._query_view_as(
                    role=role, tenant_id=TENANT_A, card_id=card_handle)
                self.assertEqual(len(unset_rows), 1)
                self.assertTrue(unset_rows[0][1])

    def test_security_barrier_blocks_leaky_qual_on_implicated_elevated_card(self):
        card_elev, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-implicated"]
        )
        card_open, _ = self._seed_card_with_evidence(
            shield_level="default", implicated_refs=None
        )
        notices: list[str] = []
        with psycopg.connect(db_util.DSN, autocommit=True) as attacker:
            attacker.add_notice_handler(lambda d: notices.append(d.message_primary))
            with attacker.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION pg_temp.w63_leak(t text) RETURNS boolean "
                    "LANGUAGE plpgsql COST 0.0000001 AS "
                    "$$ BEGIN RAISE NOTICE 'W63:%', t; RETURN true; END $$"
                )
            with attacker.transaction():
                with attacker.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_A,))
                    cur.execute(
                        "SELECT set_config('app.operator_ref', 'w63-implicated', true)"
                    )
                    cur.execute(
                        "SELECT card_id FROM console.card_evidence "
                        "WHERE pg_temp.w63_leak(card_id::text)"
                    )
                    cur.fetchall()
        self.assertIn(f"W63:{card_open}", notices)
        self.assertNotIn(f"W63:{card_elev}", notices)

    def test_read_evidence_and_http_flat_404_anti_oracle_and_cross_card_ancestry(self):
        imp_uuid = self.op_ids["w63-implicated"]
        card_handle, rep_elev = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-implicated"]
        )
        card_uuid, _ = self._seed_card_with_evidence(
            shield_level="elevated",
            implicated_refs=[f"{{URN:UUID:{imp_uuid.upper()}}}"],
        )
        card_zero_runs, _ = self._seed_card_with_evidence(
            shield_level="elevated",
            implicated_refs=["  \x1fW63-IMPLICATED\u3000 "],
            with_run=False,
        )
        card_default, _ = self._seed_card_with_evidence(
            shield_level="default", implicated_refs=["w63-implicated"]
        )
        card_cross_tenant, _ = self._seed_card_with_evidence(
            tenant_id=TENANT_B, shield_level="default", implicated_refs=None
        )
        # Cross-card ancestry: default card whose run cites an elevated+implicated report.
        card_cross_anc, _ = self._seed_card_with_evidence(
            shield_level="default",
            implicated_refs=None,
            source_card_report=rep_elev,
        )
        missing_id = str(uuid.uuid4())

        # Direct read_evidence parity (including cross-form handle<->UUID resolution).
        for cid in (
            missing_id,
            card_cross_tenant,
            card_handle,
            card_uuid,
            card_zero_runs,
            card_cross_anc,
        ):
            with self.subTest(read_evidence_card=cid):
                self.assertIsNone(
                    console_queue.read_evidence(
                        self.conn,
                        tenant_id=TENANT_A,
                        card_id=cid,
                        operator_ref="w63-implicated",
                    )
                )
        # Passing ONLY operator_id UUID still shields a handle-implicated card!
        self.assertIsNone(
            console_queue.read_evidence(
                self.conn,
                tenant_id=TENANT_A,
                card_id=card_handle,
                operator_ref=f"{{urn:uuid:{imp_uuid.upper()}}}",
            )
        )
        # Non-implicated operator sees withheld evidence on elevated card.
        bystander_direct = console_queue.read_evidence(
            self.conn,
            tenant_id=TENANT_A,
            card_id=card_handle,
            operator_ref="w63-bystander",
            operator_id=self.op_ids["w63-bystander"],
        )
        self.assertIsNotNone(bystander_direct)
        self.assertEqual(len(bystander_direct), 1)
        self.assertTrue(bystander_direct[0].evidence_withheld)

        # HTTP byte-identical flat 404 across missing, cross-campus, and all implicated cases.
        r_missing = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{missing_id}/evidence"
        )
        self.assertEqual(r_missing.status_code, 404, r_missing.text)
        for label, cid in (
            ("cross-campus", card_cross_tenant),
            ("elevated-implicated-handle", card_handle),
            ("elevated-implicated-uuid", card_uuid),
            ("elevated-implicated-zero-runs", card_zero_runs),
            ("cross-card-elevated-implicated-ancestor", card_cross_anc),
        ):
            with self.subTest(http_case=label):
                resp = self._get_as(
                    self.implicated_cookie, f"/api/console/cards/{cid}/evidence"
                )
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertEqual(resp.content, r_missing.content)

        # Non-implicated operator gets HTTP 200 withheld row on elevated card.
        r_bystander = self._get_as(
            self.bystander_cookie, f"/api/console/cards/{card_handle}/evidence"
        )
        self.assertEqual(r_bystander.status_code, 200, r_bystander.text)
        body = r_bystander.json()
        self.assertEqual(len(body), 1)
        self.assertTrue(body[0]["evidence_withheld"])
        self.assertIsNone(body[0]["claim"])
        self.assertIsNone(body[0]["prompt_hash"])

        # Implicated operator on default-shield card (0038 belt) gets HTTP 200 visible row.
        r_belt = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{card_default}/evidence"
        )
        self.assertEqual(r_belt.status_code, 200, r_belt.text)
        belt_body = r_belt.json()
        self.assertEqual(len(belt_body), 1)
        self.assertFalse(belt_body[0]["evidence_withheld"])

    def test_concurrent_implication_race_never_yields_200_empty_oracle(self):
        """An elevated card implicated mid-flight must yield either pre-commit
        200 withheld rows OR post-commit flat 404 — NEVER 200 [] from split
        snapshots, and immediately flat 404 once implication commits."""
        card_race, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=None
        )
        # Before implication: operator sees 200 with 1 withheld row.
        before = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{card_race}/evidence"
        )
        self.assertEqual(before.status_code, 200, before.text)
        self.assertEqual(len(before.json()), 1)

        # Concurrent writer commits implication while a reader is active.
        writer_ready = threading.Event()
        writer_done = threading.Event()
        errors: list[BaseException] = []

        def implicate_concurrently():
            try:
                writer_ready.wait(timeout=5)
                with psycopg.connect(db_util.DSN, autocommit=True) as wconn:
                    with wconn.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (TENANT_A,),
                        )
                        cur.execute(
                            "UPDATE spine.cards SET implicated_refs = ARRAY['w63-implicated'] "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (TENANT_A, card_race),
                        )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)
            finally:
                writer_done.set()

        t = threading.Thread(target=implicate_concurrently)
        t.start()
        try:
            # Trigger writer and race 6 sequential HTTP reads across the commit boundary.
            writer_ready.set()
            seen = []
            for _ in range(6):
                r = self._get_as(
                    self.implicated_cookie, f"/api/console/cards/{card_race}/evidence"
                )
                seen.append((r.status_code, r.json()))
                if r.status_code == 404:
                    break
            writer_done.wait(timeout=5)
        finally:
            t.join(timeout=5)

        self.assertEqual(errors, [])
        for status, payload in seen:
            # Never HTTP 200 with [] (split-snapshot oracle)!
            if status == 200:
                self.assertEqual(len(payload), 1)
                self.assertTrue(payload[0]["evidence_withheld"])
            else:
                self.assertEqual(status, 404)
                self.assertEqual(payload, {"detail": api_app._FLAT_MISS_EVIDENCE})

        # Post-commit: must unconditionally answer flat 404.
        after = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{card_race}/evidence"
        )
        self.assertEqual(after.status_code, 404, after.text)
        self.assertEqual(after.json(), {"detail": api_app._FLAT_MISS_EVIDENCE})

    def test_live_blank_explicit_claim_preserves_session_w6_3_guc(self):
        """[P1] Live PG18: blank/whitespace explicit kwargs must NOT bypass or
        wipe a pre-existing session-scoped `app.reader_seat` / `app.operator_ref`."""
        card_elev, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-implicated"]
        )
        for session_guc in ("app.reader_seat", "app.operator_ref"):
            for blank in ("", "   ", "\x1f\u3000"):
                with self.subTest(session_guc=session_guc, blank=blank):
                    with psycopg.connect(db_util.DSN, autocommit=True) as sess:
                        with sess.cursor() as cur:
                            cur.execute(
                                f"SELECT set_config('{session_guc}', %s, false)",
                                ("w63-implicated",),
                            )
                        got = console_queue.read_evidence(
                            sess,
                            tenant_id=TENANT_A,
                            card_id=card_elev,
                            operator_ref=blank,
                        )
                        self.assertIsNone(got)
                        with sess.cursor() as cur:
                            cur.execute(
                                f"SELECT current_setting('{session_guc}', true)"
                            )
                            self.assertEqual(cur.fetchone()[0], "w63-implicated")

    def test_live_cross_card_multi_report_elevated_ancestor_blocks_default_report(self):
        """[P2] Live PG18: an elevated+implicated card c2 carrying a second
        default-shield report must still suppress evidence on a child card
        whose run cites only that default-shield report."""
        card_c2, _rep_elev = self._seed_card_with_evidence(
            shield_level="elevated",
            implicated_refs=["w63-implicated"],
            with_run=False,
        )
        # Attach a second, default-shield report to elevated+implicated c2.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, shield_level, content_text, provenance, "
                "intake_priority) VALUES (%s, %s, 'member_web', 'unverified', "
                "'default', 'second report on same card', '{}', 'normal') "
                "RETURNING report_id::text",
                (TENANT_A, card_c2),
            )
            rep_default_on_c2 = cur.fetchone()[0]

        card_child, _ = self._seed_card_with_evidence(
            shield_level="default",
            implicated_refs=None,
            source_card_report=rep_default_on_c2,
        )

        # Direct SQL as spine_app & spine_console_reader -> 0 rows for implicated.
        for role in ("spine_app", console_queue.READER_ROLE):
            with self.subTest(role=role):
                self.assertEqual(
                    self._query_view_as(
                        role=role,
                        tenant_id=TENANT_A,
                        card_id=card_child,
                        operator_ref="w63-implicated",
                    ),
                    [],
                )
                # Positive control: bystander still sees the row.
                bystander = self._query_view_as(
                    role=role,
                    tenant_id=TENANT_A,
                    card_id=card_child,
                    operator_ref="w63-bystander",
                )
                self.assertEqual(len(bystander), 1)

        # Python read_evidence -> None for implicated; row for bystander.
        self.assertIsNone(
            console_queue.read_evidence(
                self.conn,
                tenant_id=TENANT_A,
                card_id=card_child,
                operator_ref="w63-implicated",
            )
        )
        self.assertEqual(
            len(
                console_queue.read_evidence(
                    self.conn,
                    tenant_id=TENANT_A,
                    card_id=card_child,
                    operator_ref="w63-bystander",
                )
            ),
            1,
        )

        # HTTP endpoint -> byte-identical flat 404 for implicated; 200 for bystander.
        r_missing = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{uuid.uuid4()}/evidence"
        )
        r_child = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{card_child}/evidence"
        )
        self.assertEqual(r_child.status_code, 404, r_child.text)
        self.assertEqual(r_child.content, r_missing.content)

        r_bystander = self._get_as(
            self.bystander_cookie, f"/api/console/cards/{card_child}/evidence"
        )
        self.assertEqual(r_bystander.status_code, 200, r_bystander.text)
        self.assertEqual(len(r_bystander.json()), 1)

    def test_live_r2_cf_nfkc_casefold_partial_slots_and_deterministic_order(self):
        """Round-2 live PG18 witness for [P0-1], [P0-2], [P1-3], [P1-4], [P1-5],
        [P2-1], and [P2-2]."""
        imp_uuid = self.op_ids["w63-implicated"]

        # (1) SQL <-> Python exact parity on Cf, Cf-only, casefold ('AΣ', 'İ-seat', 'ß'), and NFKC fullwidth.
        parity_samples = (
            "AΣ",
            "aς",
            "İ-seat",
            "i\u0307-seat",
            "ß-seat",
            "e\u200b\u0301",
            "é",
            "Caf\u200be\u200d\u0301-Seat",
            _to_fullwidth("w63-implicated"),
            _to_fullwidth(imp_uuid),
            _to_fullwidth(f"{{{imp_uuid.upper()}}}"),
            _to_fullwidth(f"urn:uuid:{imp_uuid.upper()}"),
            "\u200bw63-implicated",
            "w63\u200c-implicated\u200d",
            "\ufeffw63-implicated\u00ad",
            "w63\u2060-\u200eimplicated\u200f",
            "\u202aw63\u202e-implicated\u2066\u2069",
            f"\u200b{{\ufeff{imp_uuid.upper()}\u200d}}",
            f"\u2060urn:uuid:\u00ad{imp_uuid}\u202e",
            *CF_ONLY_PROBES,
        )
        with self.conn.cursor() as cur:
            for raw in parity_samples:
                with self.subTest(parity_raw=raw):
                    cur.execute("SELECT spine.canonical_operator_ref(%s)", (raw,))
                    self.assertEqual(
                        cur.fetchone()[0],
                        console_queue.canonical_operator_ref(raw),
                    )

        # (2) [P0-1] 7+ Cf probes + [P1-3] 4 fullwidth NFKC probes across SQL, read_evidence, HTTP.
        cf_and_nfkc_refs = (
            "\u200bw63-implicated",
            "w63\u200c-implicated\u200d",
            "\ufeffw63-implicated\u00ad",
            "w63\u2060-\u200eimplicated\u200f",
            "\u202aw63\u202e-implicated\u2066\u2069",
            f"\u200b{{\ufeff{imp_uuid.upper()}\u200d}}",
            f"\u2060urn:uuid:\u00ad{imp_uuid}\u202e",
            _to_fullwidth("w63-implicated"),
            _to_fullwidth(imp_uuid),
            _to_fullwidth(f"{{{imp_uuid.upper()}}}"),
            _to_fullwidth(f"urn:uuid:{imp_uuid.upper()}"),
        )
        r_missing = self._get_as(
            self.implicated_cookie, f"/api/console/cards/{uuid.uuid4()}/evidence"
        )
        for imp_variant in cf_and_nfkc_refs:
            with self.subTest(imp_variant=imp_variant):
                card_v, _ = self._seed_card_with_evidence(
                    shield_level="elevated", implicated_refs=[imp_variant]
                )
                for role in ("spine_app", console_queue.READER_ROLE):
                    # Direct SQL with canonical handle or UUID matches decorated implicated_refs.
                    q_ref = imp_uuid if imp_uuid[:8] in console_queue.canonical_operator_ref(imp_variant) else "w63-implicated"
                    self.assertEqual(
                        self._query_view_as(
                            role=role, tenant_id=TENANT_A, card_id=card_v,
                            operator_ref=q_ref,
                        ),
                        [],
                    )
                self.assertIsNone(
                    console_queue.read_evidence(
                        self.conn, tenant_id=TENANT_A, card_id=card_v,
                        operator_ref="w63-implicated",
                        operator_id=uuid.UUID(imp_uuid),
                    )
                )
                resp = self._get_as(
                    self.implicated_cookie, f"/api/console/cards/{card_v}/evidence"
                )
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertEqual(resp.content, r_missing.content)

        # (3) [P0-1] 5 Cf-only strings never wipe session W6-3 GUCs.
        card_elev, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-implicated"]
        )
        for cf_only in CF_ONLY_PROBES:
            with self.subTest(cf_only_session=cf_only):
                with psycopg.connect(db_util.DSN, autocommit=True) as sess:
                    with sess.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.reader_seat', 'w63-implicated', false)"
                        )
                    self.assertIsNone(
                        console_queue.read_evidence(
                            sess, tenant_id=TENANT_A, card_id=card_elev,
                            operator_ref=cf_only,
                        )
                    )
                    with sess.cursor() as cur:
                        cur.execute("SELECT current_setting('app.reader_seat', true)")
                        self.assertEqual(cur.fetchone()[0], "w63-implicated")

        # (4) [P0-2] 'AΣ' and 'İ-seat' byte-identical cross-card ancestor W6-3 probes.
        for uni_seat in ("AΣ", "İ-seat"):
            with self.subTest(uni_seat=uni_seat):
                card_anc, rep_anc = self._seed_card_with_evidence(
                    shield_level="elevated",
                    implicated_refs=[uni_seat],
                    with_run=False,
                )
                card_ch, _ = self._seed_card_with_evidence(
                    shield_level="default",
                    implicated_refs=None,
                    source_card_report=rep_anc,
                )
                self.assertEqual(
                    self._query_view_as(
                        role="spine_app", tenant_id=TENANT_A, card_id=card_ch,
                        reader_seat=uni_seat,
                    ),
                    [],
                )
                self.assertIsNone(
                    console_queue.read_evidence(
                        self.conn, tenant_id=TENANT_A, card_id=card_ch,
                        reader_seat=uni_seat,
                    )
                )

        # (5) [P1-4] Partial explicit kwarg preserves session app.reader_seat.
        card_fac, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["seat-facilities-lead"]
        )
        with psycopg.connect(db_util.DSN, autocommit=True) as sess:
            with sess.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.reader_seat', 'seat-facilities-lead', false)"
                )
            self.assertIsNone(
                console_queue.read_evidence(
                    sess, tenant_id=TENANT_A, card_id=card_fac,
                    operator_ref="w63-bystander",
                )
            )

        # (6) [P2-2] Distinct session app.reader_seat & app.operator_ref preserved with no kwargs.
        card_bys, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["w63-bystander"]
        )
        with psycopg.connect(db_util.DSN, autocommit=True) as sess:
            with sess.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.reader_seat', 'seat-facilities-lead', false), "
                    "       set_config('app.operator_ref', 'w63-bystander', false)"
                )
            self.assertIsNone(
                console_queue.read_evidence(sess, tenant_id=TENANT_A, card_id=card_fac)
            )
            self.assertIsNone(
                console_queue.read_evidence(sess, tenant_id=TENANT_A, card_id=card_bys)
            )

        # (7) [P1-5] Deterministic ORDER BY tiebreak across multiple runs for one (card_id, step).
        card_multi, rep_multi = self._seed_card_with_evidence(
            shield_level="default", implicated_refs=None, with_run=False
        )
        t0 = FIXED_TS
        t1 = FIXED_TS + timedelta(seconds=10)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            # Insert out of chronological/model order to prove ORDER BY tiebreak governs.
            for ts, mv, ph, conf in (
                (t1, "20251002", b"\x02" * 32, 0.9),
                (t0, "20251002", b"\x03" * 32, 0.8),
                (t0, "20251001", b"\x01" * 32, 0.7),
            ):
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
                    "model_version, prompt_hash, input_refs, output, source_refs, "
                    "confidence, created_at) VALUES (%s, %s, 'u1', 'claude-haiku-4-5', "
                    "%s, %s, %s, %s, %s, %s, %s)",
                    (
                        TENANT_A,
                        card_multi,
                        mv,
                        ph,
                        json.dumps([report_ref(rep_multi)]),
                        json.dumps({"mv": mv}),
                        json.dumps([report_ref(rep_multi)]),
                        conf,
                        ts,
                    ),
                )
        ordered = console_queue.read_evidence(
            self.conn, tenant_id=TENANT_A, card_id=card_multi,
            operator_ref="w63-bystander",
        )
        self.assertIsNotNone(ordered)
        self.assertEqual(
            [(r.created_at, r.model_version, r.prompt_hash) for r in ordered],
            [
                (t0, "20251001", "01" * 32),
                (t0, "20251002", "03" * 32),
                (t1, "20251002", "02" * 32),
            ],
        )

        # (8) [P1] Explicit operator_id overrides session app.operator_id cleanly (no 200 [] split oracle).
        bys_uuid = self.op_ids["w63-bystander"]
        card_imp_uid, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=[imp_uuid]
        )
        with psycopg.connect(db_util.DSN, autocommit=True) as sess:
            with sess.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.operator_id', %s, false)", (imp_uuid,)
                )
            bystander_rows = console_queue.read_evidence(
                sess,
                tenant_id=TENANT_A,
                card_id=card_imp_uid,
                operator_ref="w63-bystander",
                operator_id=bys_uuid,
            )
            self.assertIsNotNone(bystander_rows)
            self.assertEqual(len(bystander_rows), 1)
            self.assertTrue(bystander_rows[0].evidence_withheld)
            # Without explicit operator_id, session app.operator_id stays in force -> None.
            self.assertIsNone(
                console_queue.read_evidence(
                    sess,
                    tenant_id=TENANT_A,
                    card_id=card_imp_uid,
                    operator_ref="w63-bystander",
                )
            )
            with sess.cursor() as cur:
                cur.execute("SELECT current_setting('app.operator_id', true)")
                self.assertEqual(cur.fetchone()[0], imp_uuid)

        # (9) [P2] Cf stripped BEFORE NFKC: 'e\u200b\u0301' composes to 'é' across SQL and Python.
        card_accent, _ = self._seed_card_with_evidence(
            shield_level="elevated", implicated_refs=["café-seat"]
        )
        self.assertEqual(
            self._query_view_as(
                role="spine_app", tenant_id=TENANT_A, card_id=card_accent,
                operator_ref="Caf\u200be\u200d\u0301-Seat",
            ),
            [],
        )
        self.assertIsNone(
            console_queue.read_evidence(
                self.conn, tenant_id=TENANT_A, card_id=card_accent,
                operator_ref="Caf\u200be\u200d\u0301-Seat",
            )
        )


if __name__ == "__main__":
    unittest.main()
