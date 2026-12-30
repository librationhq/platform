"""Batch 54B — Fail-First Offline Unit Witnesses for `#3266`, `#3267`, `#3268`, `#3269`, `#3270`.

Kill table — failure modes refused by this witness:
  1. [P0] #3266 (`packages/spine/store/envelope.py::shred_envelope`):
     - Omits 4 mandatory retention holds:
       (a) active emergency overlay (`spine.cards.overlay IN ('engaged', 'contact_attempted')`);
       (b) active appeals (`spine.appeals` + `concerns->'emergency'` + waiting tripwire
           alarms in `spine.intake_overflow` + unreconciled quarantined appeals in
           `spine.staging_quarantine`);
       (c) harm-correction reopen (`base = 'reopened_for_correction'`), unconfessed
           `correction.issued` (staged / sealed / quarantined), in-flight `harm_correction`
           notices, open `restore_reach_tasks`, and ended confessions with `told_first=False`;
       (d) active understanding pipeline (`base = 'understanding'`).
     - Misses paused `retention_clocks` stored with non-canonical `subject_ref` spellings
       (`report:<32hex>`, `report:{<uuid>}`, `report:urn:uuid:<uuid>`, whitespace-padded)
       or uncanonicalized `report:` clocks (must fail closed).
     - Allows padded `dek_registry.person_ref` (`" member-held "` or `"   "`) to bypass
       active `kind='person'` legal holds (`"member-held"` / `"anonymous"`).
     - Admits `dict`/`str` subclass smuggling in `_legal_hold_matches_slice()` & `_strict_uuid()`.
  2. [P0] #3267 (`store/{envelope,anchor,fold}.py`, `assign/store.py`, `workorder/store.py`):
     - `CrossTenantStr(VICTIM_B, SESSION_A)` bypasses `assert_session_tenant()` while
       binding `VICTIM_B` to SQL / locks / canonical chain bytes across all 5 modules.
     - Pre-tenancy inversions: `anchor.{checkpoint_card, checkpoint_tenant}` running
       OpenSSL `_resolve_trusted_ca_pem()` before `assert_session_tenant()`;
       `assign.stale_assignments`, `workorder.{record_poll, close_work_order}` validating
       arguments before `assert_session_tenant()`; missing post-`sign()` tenancy re-check
       in `anchor.{checkpoint_card, checkpoint_tenant}`.
     - Raw `urn:uuid:` `tenant_id` or secondary UUIDs reaching SQL (or locks) instead of
       failing closed via exact-type `require_canonical_uuid()`.
     - `autocommit=False, IDLE -> INTRANS` bare-cursor leaks on reads or pre-validation refusals.
  3. [P0] #3268 (`packages/spine/assign/store.py::_refuse_a_terminal_card`):
     - `EvilLock("OR TRUE -- ...")` str-subclass bypassing `assert lock in (...)` even
       with assertions enabled and injecting arbitrary SQL into `cur.execute()`.
  4. [P1] #3269 (`packages/spine/store/anchor.py`):
     - `EvilTokenBytes(bytes)` subclass bypassing `_der_sequence_refusal()` & 128 KiB cap
       on live OpenSSL in `token_refusal()`, `verify_token()`, `verify_reply()`, and
       `_sign_and_verify_checkpoint_token()`.
     - `SpoofDigest(bytes)` overriding `.hex()` to forge `verify_token()`/`make_query()`.
     - `StripRangeInt(int)`, `bool`, and `bytes` subclass poisoning `checkpoint_digest()`.
     - `HugeB64Str(str)` overriding `__len__()` bypassing `_MAX_B64_TOKEN_CHARS` in `_decode_token()`.
     - `Counter.elements()` (`itertools.chain`) and `AbstractSet`/`Mapping` `<genexpr>`
       bypassing `tenant_root()` unordered-container rejection.
  5. [P1] #3270 (`packages/spine/workorder/{contract,store}.py`, `packages/spine/assign/store.py`):
     - `StealthPiiTuple(tuple)` and `StealthPiiDict(dict)` hiding PII prose past
       `RedactedPacketView.__post_init__()` and `_every_string()`.
     - `EvilMatchStr(str)` bypassing `CLOSE_CAUSES`, `FOREIGN_STATUS`, `DIVERGENT_STATUS`,
       `their_ref`, and `CONTRACT_VERSION` in `workorder/store.py`.
     - `BlankIterStr("\u200b")` bypassing `has_visible_character()` in `close_work_order()`,
       `reassign()`, and `acknowledge_on_behalf()`.
     - `SpoofDatetime(datetime)` bypassing `_require_an_instant()` and forging sealed
       `ack_deadline` via overridden `.isoformat()` in `assign/store.py`.

Fictional data only (`@example.edu`, no bare 7-digit or 10-digit numbers).
"""
from __future__ import annotations

import base64
from collections import Counter, deque
from collections.abc import Mapping, Sequence, Set as AbstractSet
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.assign import store as assign_store  # noqa: E402
from packages.spine.store import anchor, envelope, fold  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.workorder import contract as wo_contract  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402

T_SESSION = "00000000-0000-4000-8000-0000000b5401"
T_VICTIM = "00000000-0000-4000-8000-0000000b5402"
CARD_1 = "00000000-0000-4000-8000-0000000c5401"
WO_1 = "00000000-0000-4000-8000-0000000d5401"
ASSIGN_1 = "00000000-0000-4000-8000-0000000a5401"
DEK_1 = "00000000-0000-4000-8000-0000000e5401"
REPORT_1 = "00000000-0000-4000-8000-0000000f5401"
REPORT_2 = "00000000-0000-4000-8000-0000000f5402"
NOW = datetime(2026, 12, 15, 22, 0, 0, tzinfo=timezone.utc)
DEADLINE = NOW + timedelta(minutes=30)
PERSON_A = "member-b54b-a@example.edu"


# ── Adversarial Subclass Primitives ─────────────────────────────────────────


class _CrossTenantStr(str):
    """Binds `victim` at the C Unicode buffer while `str(x)` yields `session`."""

    def __new__(cls, victim: str, session: str):
        obj = super().__new__(cls, victim)
        obj._session = session
        return obj

    def __str__(self) -> str:
        return self._session


class _EvilMatchStr(str):
    """Carries attacker text at C buffer while matching a safe literal via `__eq__`."""

    def __new__(cls, real_text: str, pretend: str):
        obj = super().__new__(cls, real_text)
        obj._pretend = pretend
        return obj

    def __eq__(self, other):
        return self._pretend == other

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._pretend)


class _BlankIterStr(str):
    """Stores invisible ZWSP at C buffer while yielding visible char on iteration."""

    def __iter__(self):
        return iter("A")


class _EvilHoldDict(dict):
    """Hides active legal hold kind during dict lookup while carrying real dict payload."""

    def get(self, key, default=None):
        if key == "kind":
            return "card"
        if key == "card_id":
            return "00000000-0000-4000-8000-000000000099"
        return super().get(key, default)

    def __iter__(self):
        return iter(("kind", "card_id"))


class _EvilLock(str):
    """Passes `assert lock in ('FOR SHARE', 'FOR UPDATE')` while injecting SQL."""

    def __eq__(self, other):
        return other == "FOR SHARE"

    def __hash__(self):
        return hash("FOR SHARE")


class _EvilTokenBytes(bytes):
    """Hides >160 KiB trailing non-DER bytes behind spoofed `__len__`/`__getitem__`."""

    def __new__(cls, valid_der: bytes, trailing: bytes):
        obj = super().__new__(cls, valid_der + trailing)
        obj._valid = valid_der
        return obj

    def __bytes__(self):
        return self

    def __len__(self):
        return len(self._valid)

    def __getitem__(self, idx):
        return self._valid[idx]


class _SpoofDigest(bytes):
    """Equals `real_bytes` while `.hex()` returns `spoof_hex`."""

    def __new__(cls, real_bytes: bytes, spoof_hex: str):
        obj = super().__new__(cls, real_bytes)
        obj._spoof_hex = spoof_hex
        return obj

    def hex(self, *args, **kwargs):
        return self._spoof_hex


class _StripRangeInt(int):
    """Strips D-141 seq-range commitment by returning empty bytes from `to_bytes()`."""

    def to_bytes(self, *args, **kwargs):
        return b""


class _ReplaceAddBytes(bytes):
    """Replaces root_hash during `root_hash + ...` concatenation."""

    def __add__(self, other):
        return b"\x00" * 32 + other


class _HugeB64Str(str):
    """Lies about `len()` to bypass `_MAX_B64_TOKEN_CHARS` pre-decode cap."""

    def __len__(self):
        return 100


class _StealthPiiTuple(tuple):
    """Hides raw PII prose from `for x in value` while C tuple retains elements."""

    def __iter__(self):
        return iter(())


class _StealthPiiDict(dict):
    """Hides raw PII prose from `.items()` while C dict retains entries."""

    def items(self):
        return []


class _SpoofDatetime(datetime):
    """Passes `isinstance(..., datetime)` and forges `.isoformat()` output."""

    def isoformat(self, *args, **kwargs):
        return "FORGED-ACK-DEADLINE"


# ── Minimal Offline Fake DB for #3266 Envelope Holds ────────────────────────


def _norm(sql: str) -> str:
    return " ".join(sql.split())


class _EnvTx:
    def __init__(self, conn):
        self._conn = conn
        self._snap = None

    def __enter__(self):
        self._snap = (
            [dict(d) for d in self._conn.deks],
            [dict(r) for r in self._conn.reports],
            [dict(p) for p in self._conn.ai_prose],
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None and self._snap is not None:
            self._conn.deks, self._conn.reports, self._conn.ai_prose = self._snap
        return False


class _EnvHoldFakeConn:
    """Offline fake DB supporting all 4 mandatory #3266 retention holds."""

    def __init__(self, *, session_tenant: str = T_SESSION):
        self.session_tenant = session_tenant
        self.deks: list[dict] = []
        self.reports: list[dict] = []
        self.ai_prose: list[dict] = []
        self.cards: dict[tuple[str, str], tuple[str, str]] = {}
        self.legal_holds: list[dict] = []
        self.retention_clocks: list[dict] = []
        self.retention_pauses: list[dict] = []
        self.appeals: list[dict] = []
        self.intake_overflow: list[dict] = []
        self.staging_quarantine: list[dict] = []
        self.event_staging: list[dict] = []
        self.events: list[dict] = []
        self.notices: list[dict] = []
        self.restore_reach_tasks: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []

    def transaction(self):
        return _EnvTx(self)

    def cursor(self):
        return _EnvHoldFakeCursor(self)


def _canon_uuid_maybe(val) -> str | None:
    if not isinstance(val, str):
        return None
    s = val.strip(" \t\r\n").lower()
    if s.startswith("urn:uuid:"):
        s = s[9:]
    try:
        return str(uuid.UUID(s))
    except ValueError:
        return None


class _EnvHoldFakeCursor:
    def __init__(self, conn: _EnvHoldFakeConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0
        self.connection = conn

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def _matches_person(self, ref, target, sentinel) -> bool:
        if ref is not None and ref == target:
            return True
        if sentinel == "anonymous" and (ref is None or ref == ""):
            return True
        return False

    def execute(self, sql: str, params=()):
        params = tuple(params)
        norm = _norm(sql)
        low = norm.lower()
        self._conn.executed.append((norm, params))
        self.rowcount = 0

        if "spine.current_tenant()" in low:
            self._rows = [(self._conn.session_tenant,)]
            return
        if "pg_advisory_xact_lock" in low:
            self._rows = [(None,)]
            return
        if low.startswith("select person_ref, card_id from spine.dek_registry"):
            tid, did = params
            self._rows = [
                (d["person_ref"], d["card_id"])
                for d in self._conn.deks
                if d["tenant_id"] == tid and d["dek_id"] == did
            ][:1]
            return
        if low.startswith("select base, overlay from spine.cards"):
            tid, cid = params
            row = self._conn.cards.get((tid, cid))
            self._rows = [row] if row is not None else []
            return
        if low.startswith("select dek_id, data_class from spine.dek_registry"):
            tid, pref, sentinel, cid = params
            rows = [
                (d["dek_id"], d["data_class"])
                for d in self._conn.deks
                if d["tenant_id"] == tid
                and d["card_id"] == cid
                and (
                    d["person_ref"] == pref
                    or (sentinel == "anonymous" and d["person_ref"] == "")
                )
            ]
            rows.sort(key=lambda r: r[1])
            self._rows = rows
            return
        if low.startswith("select report_id from spine.reports"):
            tid, cid, pref, sentinel = params
            rows = [
                (r["report_id"],)
                for r in self._conn.reports
                if r["tenant_id"] == tid
                and r["card_id"] == cid
                and self._matches_person(r["reporter_ref"], pref, sentinel)
            ]
            rows.sort(key=lambda r: r[0])
            self._rows = rows
            return
        if low.startswith("select hold_id, scope from spine.legal_holds"):
            (tid,) = params
            rows = [
                (h["hold_id"], h["scope"])
                for h in self._conn.legal_holds
                if h["tenant_id"] == tid and h["lifted_at"] is None
            ]
            self._rows = rows
            return
        if "from spine.retention_clocks" in low:
            tid = params[0]
            subject_refs = {s.lower() for s in params[1]}
            slice_rids = set(params[2]) if len(params) > 2 else set()
            has_subject_col = "k.subject_ref" in low.split("from")[0]
            rows = []
            for k in sorted(self._conn.retention_clocks, key=lambda x: x["clock_id"]):
                if k["tenant_id"] != tid:
                    continue
                has_open = any(
                    p["tenant_id"] == tid
                    and p["clock_id"] == k["clock_id"]
                    and p["resumed_at"] is None
                    for p in self._conn.retention_pauses
                )
                trimmed = k["subject_ref"].strip(" \t\r\n").lower()
                if has_subject_col:
                    parsed = envelope._parse_report_subject_ref(k["subject_ref"])
                    if (
                        trimmed in subject_refs
                        or (trimmed.startswith("report:") and parsed in slice_rids)
                        or (
                            trimmed.startswith("report:")
                            and parsed is None
                            and (k["state"] == "paused" or has_open)
                        )
                    ):
                        rows.append((k["clock_id"], k["subject_ref"], k["state"], has_open))
                else:
                    if k["subject_ref"].lower() in subject_refs:
                        rows.append((k["clock_id"], k["state"], has_open))
            self._rows = rows
            return
        if "from spine.appeals" in low:
            tid = params[0]
            card_id = params[1]
            rids = set(params[-1])
            matched = []
            for a in self._conn.appeals:
                if a["tenant_id"] != tid or a["state"] not in ("opened", "routed"):
                    continue
                concerns = a.get("concerns") or {}
                em = concerns.get("emergency") if isinstance(concerns.get("emergency"), dict) else {}
                if (
                    a.get("card_id") == card_id
                    or _canon_uuid_maybe(concerns.get("card_id")) == card_id
                    or _canon_uuid_maybe(em.get("card_id")) == card_id
                    or _canon_uuid_maybe(concerns.get("report_id")) in rids
                    or _canon_uuid_maybe(em.get("report_id")) in rids
                ):
                    matched.append((a["appeal_id"],))
            self._rows = matched
            return
        if "from spine.intake_overflow" in low:
            tid, card_id = params
            card_rids = {
                r["report_id"]
                for r in self._conn.reports
                if r["tenant_id"] == tid and r["card_id"] == card_id
            }
            exists = any(
                o["tenant_id"] == tid
                and o.get("drained_at") is None
                and o.get("priority") == "tripwire_lexicon"
                and o.get("contested_report_id") in card_rids
                for o in self._conn.intake_overflow
            )
            self._rows = [(exists,)]
            return
        if "from spine.staging_quarantine" in low and "appeal" in low:
            card_id, tid = params[:2]
            named = [card_id] + [
                r["report_id"]
                for r in self._conn.reports
                if r["tenant_id"] == tid and r["card_id"] == card_id
            ]
            exists = False
            for q in self._conn.staging_quarantine:
                if q["tenant_id"] != tid or q.get("reconciled_at") is not None:
                    continue
                sr = q.get("staging_row") or {}
                if sr.get("literal") in ("appeal.opened", "appeal.routed") and _canon_uuid_maybe(sr.get("card_id")) == card_id:
                    exists = True
                digits = re.sub("[^0-9a-f]", "", json.dumps((sr.get("payload") or {}).get("appeal")).lower())
                if any(i.replace("-", "") in digits for i in named):
                    exists = True
            self._rows = [(exists,)]
            return
        if "correction.issued" in low and "spine.restore_reach_tasks" in low:
            tid, card_id = params[0], params[1]
            has_staged = any(
                s["tenant_id"] == tid
                and s["card_id"] == card_id
                and s["literal"] == "correction.issued"
                and not s.get("folded", False)
                and (
                    not isinstance(s.get("payload", {}).get("harmed_recipients"), list)
                    or len(s["payload"]["harmed_recipients"]) > 0
                )
                for s in self._conn.event_staging
            )
            has_event = any(
                e["tenant_id"] == tid
                and e["card_id"] == card_id
                and e["literal"] == "correction.issued"
                and (
                    not isinstance(e.get("payload", {}).get("harmed_recipients"), list)
                    or len(e["payload"]["harmed_recipients"]) > 0
                )
                and not e.get("confession_completed", False)
                for e in self._conn.events
            )
            has_quar = any(
                q["tenant_id"] == tid
                and q.get("reconciled_at") is None
                and _canon_uuid_maybe((q.get("staging_row") or {}).get("card_id")) == card_id
                and (q.get("staging_row") or {}).get("literal") == "correction.issued"
                for q in self._conn.staging_quarantine
            )
            has_inflight_notice = any(
                n["tenant_id"] == tid
                and n["card_id"] == card_id
                and n.get("harm_correction")
                and n["state"] not in ("withdrawn", "rejected", "expired", "dispatch_expired", "notice_resolved")
                for n in self._conn.notices
            )
            has_open_rr = any(
                t["tenant_id"] == tid
                and t.get("resolved_at") is None
                and any(
                    n["tenant_id"] == tid
                    and n["notice_id"] == t["notice_id"]
                    and n["card_id"] == card_id
                    and n.get("harm_correction")
                    for n in self._conn.notices
                )
                for t in self._conn.restore_reach_tasks
            )
            self._rows = [(has_staged or has_event or has_quar or has_inflight_notice or has_open_rr,)]
            return
        if "select distinct n.notice_id::text" in low and "from spine.notices" in low:
            tid, card_id = params
            self._rows = [
                (n["notice_id"],)
                for n in self._conn.notices
                if n["tenant_id"] == tid
                and n["card_id"] == card_id
                and n.get("harm_correction")
                and n["state"] in ("expired", "dispatch_expired", "notice_resolved")
            ]
            return
        if low.startswith("update spine.reports set content_text = ''"):
            tid, cid, pref, sentinel = params
            cnt = 0
            for r in self._conn.reports:
                if r["tenant_id"] == tid and r["card_id"] == cid and self._matches_person(r["reporter_ref"], pref, sentinel):
                    r["content_text"] = ""
                    cnt += 1
            self.rowcount = cnt
            self._rows = []
            return
        if low.startswith("update spine.ai_prose set prose = '{}'::jsonb"):
            tid, cid, pref, sentinel = params
            cnt = 0
            for p in self._conn.ai_prose:
                if p["tenant_id"] == tid and p["card_id"] == cid and self._matches_person(p["person_ref"], pref, sentinel):
                    p["prose"] = {}
                    cnt += 1
            self.rowcount = cnt
            self._rows = []
            return
        if low.startswith("update spine.dek_registry set wrapped_dek = %s"):
            wrapped, tid, dek_ids = params
            target = set(dek_ids)
            cnt = 0
            for d in self._conn.deks:
                if d["tenant_id"] == tid and d["dek_id"] in target:
                    d["wrapped_dek"] = bytes(wrapped)
                    d["shredded_at"] = NOW
                    cnt += 1
            self.rowcount = cnt
            self._rows = []
            return
        raise AssertionError(f"unexpected SQL in _EnvHoldFakeCursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ── [P0] #3266 Tests ────────────────────────────────────────────────────────


class Issue3266EnvelopeMandatoryHoldsTests(unittest.TestCase):
    def _seed(self, *, person_ref: str = PERSON_A, base: str = "active", overlay: str = "none"):
        conn = _EnvHoldFakeConn(session_tenant=T_SESSION)
        conn.cards[(T_SESSION, CARD_1)] = (base, overlay)
        conn.deks.append({
            "dek_id": DEK_1,
            "tenant_id": T_SESSION,
            "person_ref": person_ref,
            "data_class": "report_content",
            "card_id": CARD_1,
            "wrapped_dek": b"\xab" * 32,
            "shredded_at": None,
        })
        conn.reports.append({
            "report_id": REPORT_1,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "reporter_ref": person_ref,
            "content_text": "Fictional report prose that must stay intact under hold.",
        })
        return conn

    def test_3266_blocks_emergency_overlay_understanding_and_harm_reopen(self):
        for label, base, overlay in (
            ("overlay_engaged", "active", "engaged"),
            ("overlay_contact_attempted", "active", "contact_attempted"),
            ("base_understanding", "understanding", "none"),
            ("base_reopened_for_correction", "reopened_for_correction", "none"),
        ):
            with self.subTest(case=label):
                conn = self._seed(base=base, overlay=overlay)
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)
                self.assertNotEqual(conn.reports[0]["content_text"], "")
                self.assertIsNone(conn.deks[0]["shredded_at"])

    def test_3266_blocks_active_appeals_waiting_alarms_and_quarantined_appeals(self):
        # 1. Direct appeal on card
        c1 = self._seed()
        c1.appeals.append({"appeal_id": str(uuid.uuid4()), "tenant_id": T_SESSION, "state": "opened", "card_id": CARD_1, "concerns": {}})
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c1, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c1.reports[0]["content_text"], "")

        # 2. Appeal referencing report via concerns->'emergency'->>'report_id' (non-canonical urn:uuid:!)
        c2 = self._seed()
        c2.appeals.append({
            "appeal_id": str(uuid.uuid4()),
            "tenant_id": T_SESSION,
            "state": "routed",
            "card_id": None,
            "concerns": {"emergency": {"report_id": f"urn:uuid:{REPORT_1.upper()}"}},
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c2, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c2.reports[0]["content_text"], "")

        # 3. Waiting tripwire alarm in spine.intake_overflow
        c3 = self._seed()
        c3.intake_overflow.append({
            "tenant_id": T_SESSION,
            "drained_at": None,
            "priority": "tripwire_lexicon",
            "contested_report_id": REPORT_1,
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c3, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c3.reports[0]["content_text"], "")

        # 4. Unreconciled quarantined appeal (fold-quarantined & intake-overflow-quarantined)
        c4 = self._seed()
        c4.staging_quarantine.append({
            "tenant_id": T_SESSION,
            "reconciled_at": None,
            "staging_row": {"literal": "appeal.opened", "card_id": CARD_1, "payload": {}},
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c4, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c4.reports[0]["content_text"], "")

        c5 = self._seed()
        c5.staging_quarantine.append({
            "tenant_id": T_SESSION,
            "reconciled_at": None,
            "staging_row": {"source": "intake_overflow", "payload": {"appeal": {"report_id": REPORT_1}}},
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c5, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c5.reports[0]["content_text"], "")

        # 5. The set-aside contest of another person's report on the same card
        c6 = self._seed()
        c6.reports.append({
            "report_id": REPORT_2,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "reporter_ref": "member-b54b-b@example.edu",
            "content_text": "Another fictional report on the same card.",
        })
        c6.staging_quarantine.append({
            "tenant_id": T_SESSION,
            "reconciled_at": None,
            "staging_row": {"source": "intake_overflow", "payload": {"appeal": {"report_id": REPORT_2}}},
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c6, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(c6.reports[0]["content_text"], "")

    def test_3266_blocks_unconfessed_correction_inflight_harm_notice_and_open_restore_reach(self):
        # 1. Staged unconfessed correction.issued
        c1 = self._seed()
        c1.event_staging.append({
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "literal": "correction.issued",
            "folded": False,
            "payload": {"harmed_recipients": ["member-h@example.edu"]},
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c1, tenant_id=T_SESSION, dek_id=DEK_1)

        # 2. Sealed unconfessed correction.issued
        c2 = self._seed()
        c2.events.append({
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "literal": "correction.issued",
            "payload": {"harmed_recipients": ["member-h@example.edu"]},
            "confession_completed": False,
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c2, tenant_id=T_SESSION, dek_id=DEK_1)

        # 3. In-flight harm_correction notice
        c3 = self._seed()
        c3.notices.append({
            "notice_id": str(uuid.uuid4()),
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "harm_correction": True,
            "state": "approved",
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c3, tenant_id=T_SESSION, dek_id=DEK_1)

        # 4. Open restore_reach_tasks on harm_correction notice
        c4 = self._seed()
        nid = str(uuid.uuid4())
        c4.notices.append({
            "notice_id": nid,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "harm_correction": True,
            "state": "notice_resolved",
        })
        c4.restore_reach_tasks.append({
            "tenant_id": T_SESSION,
            "notice_id": nid,
            "resolved_at": None,
        })
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c4, tenant_id=T_SESSION, dek_id=DEK_1)

    def test_3266_blocks_non_canonical_and_malformed_paused_subject_refs(self):
        hex32 = REPORT_1.replace("-", "")
        for label, subject_ref in (
            ("32hex", f"report:{hex32}"),
            ("braced", f"report:{{{REPORT_1}}}"),
            ("urn_uuid", f"report:urn:uuid:{REPORT_1}"),
            ("padded_urn_upper", f"  REPORT:URN:UUID:{REPORT_1.upper()}\t"),
            ("malformed_fail_closed", "report:not-a-valid-uuid"),
        ):
            with self.subTest(case=label):
                conn = self._seed()
                conn.retention_clocks.append({
                    "clock_id": str(uuid.uuid4()),
                    "tenant_id": T_SESSION,
                    "subject_ref": subject_ref,
                    "state": "paused",
                })
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)
                self.assertNotEqual(conn.reports[0]["content_text"], "")

    def test_3266_padded_and_blank_person_ref_cannot_bypass_person_legal_hold(self):
        for label, dek_person, hold_person in (
            ("padded_named", f"  {PERSON_A}  ", PERSON_A),
            ("whitespace_blank_vs_anonymous", "   ", "anonymous"),
        ):
            with self.subTest(case=label):
                conn = self._seed(person_ref=dek_person)
                conn.legal_holds.append({
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T_SESSION,
                    "scope": {"kind": "person", "person_ref": hold_person},
                    "lifted_at": None,
                })
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)
                self.assertNotEqual(conn.reports[0]["content_text"], "")

    def test_3266_dict_and_str_subclass_smuggling_fails_closed(self):
        # dict subclass trying to disguise a tenant hold as an unrelated card hold
        evil_scope = _EvilHoldDict({"kind": "tenant"})
        matched, detail = envelope._legal_hold_matches_slice(
            evil_scope, card_id=CARD_1, report_ids={REPORT_1}, person_ref=PERSON_A
        )
        self.assertTrue(matched, f"dict subclass flipped active hold to False: {detail}")

        # str subclass trying to spoof kind='person' person_ref or card_id
        evil_str = _EvilMatchStr("unrelated@example.edu", PERSON_A)
        matched2, _ = envelope._legal_hold_matches_slice(
            {"kind": "person", "person_ref": evil_str},
            card_id=CARD_1,
            report_ids={REPORT_1},
            person_ref="other@example.edu",
        )
        self.assertTrue(matched2, "str subclass in person_ref must fail closed")

        with self.assertRaises(ValueError):
            envelope._strict_uuid(_CrossTenantStr(T_VICTIM, T_SESSION))


# ── [P0] #3267 Tests ────────────────────────────────────────────────────────


class _SpyTenantConn:
    """Fails if any SQL executes with CrossTenantStr or before assert_session_tenant."""

    def __init__(self, *, session_tenant: str | None = T_SESSION):
        self.session_tenant = session_tenant
        self.executed: list[tuple[str, tuple]] = []
        self.tx_entered = 0

    def transaction(self):
        conn = self

        class _Tx:
            def __enter__(self):
                conn.tx_entered += 1
                return self

            def __exit__(self, *exc):
                return False

        return _Tx()

    def cursor(self):
        conn = self

        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=()):
                conn.executed.append((_norm(sql), tuple(params)))
                if "spine.current_tenant()" in sql.lower():
                    self._rows = [(conn.session_tenant,)]
                else:
                    raise AssertionError(
                        f"unexpected SQL executed on _SpyTenantConn: {_norm(sql)} params={params!r}"
                    )

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        return _Cur()


class Issue3267CrossTenantStrAndPreTenancyTests(unittest.TestCase):
    def test_3267_cross_tenant_str_rejected_before_any_sql_across_all_5_modules(self):
        evil_tid = _CrossTenantStr(T_VICTIM, T_SESSION)

        # 1. store/envelope.py
        c_env1 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            envelope.ensure_envelope(
                c_env1, tenant_id=evil_tid, person_ref=PERSON_A, data_class="report_content", card_id=CARD_1
            )
        self.assertEqual(c_env1.executed, [])

        c_env2 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            envelope.shred_envelope(c_env2, tenant_id=evil_tid, dek_id=DEK_1)
        self.assertEqual(c_env2.executed, [])

        # 2. store/fold.py
        c_fold = _SpyTenantConn()
        with self.assertRaises(ValueError):
            fold.fold_staging(c_fold, tenant_id=evil_tid)
        self.assertEqual(c_fold.executed, [])

        # 3. store/anchor.py
        c_anc1 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            anchor.checkpoint_card(c_anc1, tenant_id=evil_tid, card_id=CARD_1, sign=lambda q: b"")
        self.assertEqual(c_anc1.executed, [])

        c_anc2 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            anchor.checkpoint_tenant(c_anc2, tenant_id=evil_tid, sign=lambda q: b"")
        self.assertEqual(c_anc2.executed, [])

        # 4. assign/store.py
        c_asg1 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            assign_store.stale_assignments(c_asg1, tenant_id=evil_tid, now=NOW)
        self.assertEqual(c_asg1.executed, [])

        c_asg2 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            assign_store.assign_card(
                c_asg2,
                tenant_id=evil_tid,
                card_id=CARD_1,
                assignee_ref="ops.a",
                assigned_by="disp.a",
                ack_deadline=DEADLINE,
                now=NOW,
            )
        self.assertEqual(c_asg2.executed, [])

        c_asg3 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            assign_store.acknowledge(
                c_asg3, tenant_id=evil_tid, card_id=CARD_1, assignment_id=ASSIGN_1, now=NOW
            )
        self.assertEqual(c_asg3.executed, [])

        # 5. workorder/store.py
        c_wo1 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            wo_store.draft_work_order(c_wo1, tenant_id=evil_tid, card_id=CARD_1, port=None)
        self.assertEqual(c_wo1.executed, [])

        c_wo2 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            wo_store.record_poll(
                c_wo2,
                tenant_id=evil_tid,
                wo_id=WO_1,
                result=wo_contract.PollResult(their_ref="CMMS-1", status="in_progress"),
            )
        self.assertEqual(c_wo2.executed, [])

        c_wo3 = _SpyTenantConn()
        with self.assertRaises(ValueError):
            wo_store.close_work_order(c_wo3, tenant_id=evil_tid, wo_id=WO_1, cause="done")
        self.assertEqual(c_wo3.executed, [])

    def test_3267_urn_uuid_rejected_before_any_sql_or_lock_across_all_5_modules(self):
        urn_tid = f"urn:uuid:{T_SESSION}"
        urn_card = f"urn:uuid:{CARD_1}"
        urn_dek = f"urn:uuid:{DEK_1}"

        for fn in (
            lambda c: envelope.shred_envelope(c, tenant_id=urn_tid, dek_id=DEK_1),
            lambda c: envelope.shred_envelope(c, tenant_id=T_SESSION, dek_id=urn_dek),
            lambda c: envelope.ensure_envelope(c, tenant_id=urn_tid, person_ref=PERSON_A, data_class="report_content", card_id=CARD_1),
            lambda c: envelope.ensure_envelope(c, tenant_id=T_SESSION, person_ref=PERSON_A, data_class="report_content", card_id=urn_card),
            lambda c: fold.fold_staging(c, tenant_id=urn_tid),
            lambda c: anchor.checkpoint_card(c, tenant_id=urn_tid, card_id=CARD_1, sign=lambda q: b""),
            lambda c: anchor.checkpoint_card(c, tenant_id=T_SESSION, card_id=urn_card, sign=lambda q: b""),
            lambda c: anchor.checkpoint_tenant(c, tenant_id=urn_tid, sign=lambda q: b""),
            lambda c: assign_store.stale_assignments(c, tenant_id=urn_tid, now=NOW),
            lambda c: wo_store.draft_work_order(c, tenant_id=urn_tid, card_id=CARD_1, port=None),
            lambda c: wo_store.close_work_order(c, tenant_id=urn_tid, wo_id=WO_1, cause="done"),
        ):
            conn = _SpyTenantConn(session_tenant=T_SESSION)
            with self.assertRaises(ValueError):
                fn(conn)
            # Only spine.current_tenant() (at most) may have run — never locks or table SQL!
            for sql, _ in conn.executed:
                self.assertIn("spine.current_tenant()", sql.lower())

    def test_3267_pre_tenancy_inversions_cured(self):
        # 1. anchor.checkpoint_card / checkpoint_tenant must check assert_session_tenant
        #    BEFORE _resolve_trusted_ca_pem (no OpenSSL subprocess on tenant mismatch!).
        with mock.patch(
            "packages.spine.store.anchor._resolve_trusted_ca_pem",
            side_effect=AssertionError("_resolve_trusted_ca_pem ran before assert_session_tenant!"),
        ):
            with self.assertRaises(ValueError) as ctx1:
                anchor.checkpoint_card(
                    _SpyTenantConn(session_tenant=T_VICTIM),
                    tenant_id=T_SESSION,
                    card_id=CARD_1,
                    sign=lambda q: b"",
                    trusted_ca_pem=b"bad",
                )
            self.assertIn("different campus", str(ctx1.exception))

            with self.assertRaises(ValueError) as ctx2:
                anchor.checkpoint_tenant(
                    _SpyTenantConn(session_tenant=T_VICTIM),
                    tenant_id=T_SESSION,
                    sign=lambda q: b"",
                    trusted_ca_pem=b"bad",
                )
            self.assertIn("different campus", str(ctx2.exception))

        # 2. assign.stale_assignments must refuse tenant mismatch BEFORE naive-datetime TypeError
        with self.assertRaises(ValueError) as ctx3:
            assign_store.stale_assignments(
                _SpyTenantConn(session_tenant=T_VICTIM),
                tenant_id=T_SESSION,
                now=datetime(2026, 12, 15, 12, 0),  # naive!
            )
        self.assertIn("different campus", str(ctx3.exception))

        # 3. workorder.record_poll must refuse tenant mismatch BEFORE status ValueError
        with self.assertRaises(ValueError) as ctx4:
            wo_store.record_poll(
                _SpyTenantConn(session_tenant=T_VICTIM),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=wo_contract.PollResult(their_ref="CMMS-1", status="bogus"),
            )
        self.assertIn("different campus", str(ctx4.exception))

        # 4. workorder.close_work_order must refuse tenant mismatch BEFORE cause ValueError
        with self.assertRaises(ValueError) as ctx5:
            wo_store.close_work_order(
                _SpyTenantConn(session_tenant=T_VICTIM),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                cause="bogus",
            )
        self.assertIn("different campus", str(ctx5.exception))


# ── [P0] #3268 Tests ────────────────────────────────────────────────────────


class Issue3268AssignStoreSqlInjectionTests(unittest.TestCase):
    def test_3268_refuses_evil_lock_subclass_before_cur_execute(self):
        executed: list[str] = []

        class _Cur:
            def execute(self, sql, params=()):
                executed.append(sql)

            def fetchone(self):
                return ("active", "owner_assigned")

        evil_lock = _EvilLock("OR TRUE -- injected")
        self.assertIn(evil_lock, ("FOR SHARE", "FOR UPDATE"))
        with self.assertRaises(ValueError):
            assign_store._refuse_a_terminal_card(
                _Cur(), T_SESSION, CARD_1, "assignment", lock=evil_lock
            )
        self.assertEqual(executed, [], "SQL injection reached cur.execute!")


# ── [P1] #3269 Tests ────────────────────────────────────────────────────────


class Issue3269AnchorSubclassAndTenantRootTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work_dir = tempfile.mkdtemp(prefix="libration-b54b-3269-")
        cls.tsa_dir = os.path.join(cls.work_dir, "tsa")
        os.makedirs(cls.tsa_dir, exist_ok=True)
        _generate_local_tsa(cls.tsa_dir, name="Fictional B54B TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.sign = staticmethod(anchor.local_tsa_signer(cls.tsa_dir))
        cls.digest_a = hashlib.sha256(b"fictional-b54b-digest-a").digest()
        cls.digest_b = hashlib.sha256(b"fictional-b54b-digest-b").digest()
        cls.query_a = anchor.make_query(cls.digest_a)
        cls.tsr_a = cls.sign(cls.query_a)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work_dir, ignore_errors=True)

    def test_3269_evil_token_bytes_subclass_rejected_across_verify_and_sign(self):
        evil_tsr = _EvilTokenBytes(self.tsr_a, b"TRAILING" * 20000)
        self.assertIsNotNone(anchor.token_refusal(evil_tsr, self.digest_a, self.ca_path))
        self.assertFalse(anchor.verify_token(evil_tsr, self.digest_a, self.ca_path))
        self.assertFalse(anchor.verify_reply(self.query_a, evil_tsr, self.ca_path))

        def _evil_signer(query_der):
            real_tsr = self.sign(query_der)
            return _EvilTokenBytes(real_tsr, b"TRAILING" * 20000)

        with self.assertRaises(ValueError):
            anchor._sign_and_verify_checkpoint_token(_evil_signer, self.digest_a, self.ca_path)

    def test_3269_spoof_digest_subclass_cannot_forge_verification_or_query(self):
        spoof_b = _SpoofDigest(self.digest_b, spoof_hex=self.digest_a.hex())
        self.assertEqual(spoof_b, self.digest_b)
        self.assertFalse(anchor.verify_token(self.tsr_a, spoof_b, self.ca_path))
        self.assertIsNotNone(anchor.token_refusal(self.tsr_a, spoof_b, self.ca_path))
        with self.assertRaises(ValueError):
            anchor.make_query(spoof_b)

    def test_3269_checkpoint_digest_rejects_int_subclass_bool_and_bytes_subclass(self):
        root = hashlib.sha256(b"fictional-b54b-root").digest()
        with self.assertRaises(ValueError):
            anchor.checkpoint_digest(root, _StripRangeInt(1), 5)
        with self.assertRaises(ValueError):
            anchor.checkpoint_digest(root, 1, _StripRangeInt(5))
        with self.assertRaises(ValueError):
            anchor.checkpoint_digest(root, True, 5)
        with self.assertRaises(ValueError):
            anchor.checkpoint_digest(root, 1, False)
        with self.assertRaises(ValueError):
            anchor.checkpoint_digest(_ReplaceAddBytes(root), 1, 5)

    def test_3269_huge_b64_str_subclass_rejected_before_b64decode(self):
        huge = _HugeB64Str("A" * (anchor._MAX_B64_TOKEN_CHARS + 4096))
        with mock.patch(
            "packages.spine.store.anchor.base64.b64decode",
            side_effect=AssertionError("b64decode must not run on str subclass!"),
        ):
            tok, err = anchor._decode_token(huge)
        self.assertIsNone(tok)
        self.assertIsNotNone(err)

    def test_3269_tenant_root_rejects_counter_elements_and_abc_genexpr(self):
        h1 = hashlib.sha256(b"fictional-b54b-h1").digest()
        h2 = hashlib.sha256(b"fictional-b54b-h2").digest()

        # 1. Counter.elements() -> itertools.chain
        with self.assertRaises(ValueError):
            anchor.tenant_root(Counter({h1: 1, h2: 1}).elements())

        # 2. AbstractSet returning <genexpr>
        class _GenExprSet(AbstractSet):
            def __init__(self, items):
                self._items = tuple(items)

            def __contains__(self, x):
                return x in self._items

            def __len__(self):
                return len(self._items)

            def __iter__(self):
                return (x for x in self._items)

        with self.assertRaises(ValueError):
            anchor.tenant_root(iter(_GenExprSet([h1, h2])))

        # Exhausted genexpr from AbstractSet also rejected as unordered (not "no events")
        ex_set = iter(_GenExprSet([h1, h2]))
        list(ex_set)
        with self.assertRaises(ValueError) as ctx_ex:
            anchor.tenant_root(ex_set)
        self.assertNotIn("no events", str(ctx_ex.exception))

        # 3. Mapping returning <genexpr>
        class _GenExprMap(Mapping):
            def __init__(self, d):
                self._d = dict(d)

            def __getitem__(self, k):
                return self._d[k]

            def __len__(self):
                return len(self._d)

            def __iter__(self):
                return (k for k in self._d)

        with self.assertRaises(ValueError):
            anchor.tenant_root(iter(_GenExprMap({h1: 1, h2: 2})))

        # 4. Top-level genexpr over a set
        with self.assertRaises(ValueError):
            anchor.tenant_root((h for h in {h1, h2}))


# ── [P1] #3270 Tests ────────────────────────────────────────────────────────


class Issue3270WorkorderAndAssignSmugglingTests(unittest.TestCase):
    def _ok_packet_kwargs(self, **overrides):
        base = dict(
            card_id="card-b54b",
            locations=("asset-north-1",),
            priority="normal",
            received_at="2026-12-15T22:00:00Z",
            report_count=1,
            graph_release="g/v1",
            elevated=False,
        )
        base.update(overrides)
        return base

    def test_3270_stealth_pii_tuple_and_dict_cannot_bypass_redacted_packet_view(self):
        pii_prose = "Rowan Hale reported confidential hallway prose at example.edu"
        stealth_tup = _StealthPiiTuple((pii_prose,))
        stealth_dict = _StealthPiiDict({"loc": pii_prose})

        self.assertIn(pii_prose, list(wo_contract._every_string(stealth_tup)))
        self.assertIn(pii_prose, list(wo_contract._every_string(stealth_dict)))

        with self.assertRaises(ValueError):
            wo_contract.RedactedPacketView(**self._ok_packet_kwargs(locations=stealth_tup))
        with self.assertRaises(ValueError):
            wo_contract.RedactedPacketView(**self._ok_packet_kwargs(locations=stealth_dict))
        with self.assertRaises(ValueError):
            wo_contract.RedactedPacketView(
                **self._ok_packet_kwargs(locations=(_EvilMatchStr(pii_prose, "asset-ok"),))
            )

        # Lawful list input is materialized into an immutable plain tuple
        src_list = ["asset-north-1"]
        pkt = wo_contract.RedactedPacketView(**self._ok_packet_kwargs(locations=src_list))
        src_list.append(pii_prose)
        self.assertIs(type(pkt.locations), tuple)
        self.assertEqual(pkt.locations, ("asset-north-1",))
        self.assertNotIn(pii_prose, json.dumps(asdict(pkt)))

    def test_3270_workorder_store_rejects_evil_match_str_and_blank_iter_str(self):
        pii_prose = "Rowan Hale secret narrative"

        # 1. CLOSE_CAUSES bypass via EvilMatchStr(pii, "done")
        with self.assertRaises(ValueError) as ctx_cause:
            wo_store.close_work_order(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                cause=_EvilMatchStr(pii_prose, "done"),
            )
        self.assertNotIn("Rowan", str(ctx_cause.exception))

        # 2. BlankIterStr("\u200b") actor_ref bypass in close_work_order
        with self.assertRaises(ValueError):
            wo_store.close_work_order(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                cause="done",
                actor_ref=_BlankIterStr("\u200b"),
            )

        # 3. FOREIGN_STATUS / DIVERGENT_STATUS / their_ref bypass in record_poll
        with self.assertRaises(ValueError):
            wo_store.record_poll(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=wo_contract.PollResult(
                    their_ref="CMMS-1",
                    status=_EvilMatchStr(f"canceled: {pii_prose}", "in_progress"),
                ),
            )
        with self.assertRaises(ValueError):
            wo_store.record_poll(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=wo_contract.PollResult(
                    their_ref=_EvilMatchStr(pii_prose, "CMMS-1"),
                    status="in_progress",
                ),
            )

        # 4. CONTRACT_VERSION bypass in _refuse_a_foreign_contract
        pkt = wo_contract.RedactedPacketView(**self._ok_packet_kwargs())
        req = wo_contract.CreateRequest(
            idempotency_key="k1",
            packet=pkt,
            contract_version=_EvilMatchStr("contract/v999", wo_contract.CONTRACT_VERSION),
        )
        with self.assertRaises(ValueError):
            wo_store._refuse_a_foreign_contract(req)

    def test_3270_assign_store_rejects_spoof_datetime_and_blank_iter_str(self):
        spoof_dt = _SpoofDatetime(2026, 12, 15, 22, 30, 0, tzinfo=timezone.utc)
        with self.assertRaises(TypeError):
            assign_store._require_an_instant(spoof_dt, "test")

        # SpoofDatetime as ack_deadline in assign_card / reassign
        with self.assertRaises(TypeError):
            assign_store.assign_card(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignee_ref="ops.a",
                assigned_by="disp.a",
                ack_deadline=spoof_dt,
                now=NOW,
            )
        with self.assertRaises(TypeError):
            assign_store.reassign(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignment_id=ASSIGN_1,
                new_assignee_ref="ops.b",
                by="disp.a",
                reason="handoff",
                ack_deadline=spoof_dt,
                now=NOW,
            )

        # BlankIterStr("\u200b") in reassign and acknowledge_on_behalf
        with self.assertRaises(ValueError):
            assign_store.reassign(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignment_id=ASSIGN_1,
                new_assignee_ref="ops.b",
                by=_BlankIterStr("\u200b"),
                reason="handoff",
                ack_deadline=DEADLINE,
                now=NOW,
            )
        with self.assertRaises(ValueError):
            assign_store.reassign(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignment_id=ASSIGN_1,
                new_assignee_ref="ops.b",
                by="disp.a",
                reason=_BlankIterStr("\u200b"),
                ack_deadline=DEADLINE,
                now=NOW,
            )
        with self.assertRaises(ValueError):
            assign_store.acknowledge_on_behalf(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignment_id=ASSIGN_1,
                by=_BlankIterStr("\u200b"),
                reason="coverage",
                now=NOW,
            )
        with self.assertRaises(ValueError):
            assign_store.acknowledge_on_behalf(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignment_id=ASSIGN_1,
                by="disp.a",
                reason=_BlankIterStr("\u200b"),
                now=NOW,
            )


# ── Hygiene Witnesses: Zero IDLE->INTRANS Leaks, Post-Sign Tenancy, AST ─────


class Batch54BHygieneAndRegressionWitnessTests(unittest.TestCase):
    def test_read_only_tx_never_leaks_idle_to_intrans_on_autocommit_false(self):
        import psycopg

        class _TxInfo:
            def __init__(self):
                self.transaction_status = psycopg.pq.TransactionStatus.IDLE

        class _AutocommitFalseIdleConn:
            def __init__(self, *, session_tenant: str = T_SESSION):
                self.autocommit = False
                self.info = _TxInfo()
                self.session_tenant = session_tenant
                self.sqls: list[str] = []

            def transaction(self):
                conn = self

                class _Tx:
                    def __enter__(self):
                        conn.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
                        return self

                    def __exit__(self, exc_type, exc, tb):
                        conn.info.transaction_status = psycopg.pq.TransactionStatus.IDLE
                        return False

                return _Tx()

            def cursor(self):
                conn = self

                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        if conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE:
                            # Simulate psycopg implicit BEGIN on bare cursor!
                            conn.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
                        norm = _norm(sql)
                        conn.sqls.append(norm)
                        if "spine.current_tenant()" in norm.lower():
                            self._rows = [(conn.session_tenant,)]
                        else:
                            self._rows = []

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                    def fetchall(self):
                        return list(self._rows)

                return _Cur()

        # 1. assign.stale_assignments on success and on refusal stays IDLE with SET TRANSACTION READ ONLY
        c1 = _AutocommitFalseIdleConn(session_tenant=T_SESSION)
        self.assertEqual(assign_store.stale_assignments(c1, tenant_id=T_SESSION, now=NOW), [])
        self.assertEqual(c1.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertIn("SET TRANSACTION READ ONLY", c1.sqls)

        c2 = _AutocommitFalseIdleConn(session_tenant=T_VICTIM)
        with self.assertRaises(ValueError):
            assign_store.stale_assignments(c2, tenant_id=T_SESSION, now=NOW)
        self.assertEqual(c2.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        # 2. workorder.record_poll / close_work_order refusal stays IDLE
        c3 = _AutocommitFalseIdleConn(session_tenant=T_SESSION)
        with self.assertRaises(ValueError):
            wo_store.close_work_order(c3, tenant_id=T_SESSION, wo_id=WO_1, cause="bad")
        self.assertEqual(c3.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertIn("SET TRANSACTION READ ONLY", c3.sqls)

        c4 = _AutocommitFalseIdleConn(session_tenant=T_VICTIM)
        with self.assertRaises(ValueError):
            wo_store.record_poll(
                c4,
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=wo_contract.PollResult(their_ref="CMMS-1", status="in_progress"),
            )
        self.assertEqual(c4.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        # 3. anchor.checkpoint_tenant / checkpoint_card refusal stays IDLE
        c5 = _AutocommitFalseIdleConn(session_tenant=T_VICTIM)
        with self.assertRaises(ValueError):
            anchor.checkpoint_tenant(c5, tenant_id=T_SESSION, sign=lambda q: b"")
        self.assertEqual(c5.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertIn("SET TRANSACTION READ ONLY", c5.sqls)

        c6 = _AutocommitFalseIdleConn(session_tenant=T_VICTIM)
        with self.assertRaises(ValueError):
            anchor.checkpoint_card(c6, tenant_id=T_SESSION, card_id=CARD_1, sign=lambda q: b"")
        self.assertEqual(c6.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertIn("SET TRANSACTION READ ONLY", c6.sqls)

    def test_anchor_post_sign_tenancy_recheck_blocks_cross_tenant_insert(self):
        work_dir = tempfile.mkdtemp(prefix="libration-b54b-postsign-")
        try:
            tsa_dir = os.path.join(work_dir, "tsa")
            os.makedirs(tsa_dir, exist_ok=True)
            _generate_local_tsa(tsa_dir, name="Fictional B54B PostSign TSA")
            signer = anchor.local_tsa_signer(tsa_dir)
            ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
            h1 = hashlib.sha256(b"fictional-postsign-ev").digest()

            class _FlippingConn:
                def __init__(self):
                    self.session_tenant = T_SESSION
                    self.inserts: list[str] = []

                def transaction(self):
                    class _Tx:
                        def __enter__(self):
                            return self

                        def __exit__(self, *exc):
                            return False

                    return _Tx()

                def cursor(self):
                    conn = self

                    class _Cur:
                        def __enter__(self):
                            return self

                        def __exit__(self, *exc):
                            return False

                        def execute(self, sql, params=()):
                            low = _norm(sql).lower()
                            if "spine.current_tenant()" in low:
                                self._rows = [(conn.session_tenant,)]
                            elif "from spine.events" in low and "card_id = %s" in low:
                                self._rows = [(str(uuid.uuid4()), 1, h1)]
                            elif "from spine.events" in low:
                                self._rows = [(1, h1, CARD_1)]
                            elif "from spine.checkpoints" in low:
                                self._rows = []
                            elif low.startswith("insert into"):
                                conn.inserts.append(low)
                                self._rows = [(str(uuid.uuid4()),)]
                            else:
                                self._rows = []

                        def fetchone(self):
                            return self._rows[0] if self._rows else None

                        def fetchall(self):
                            return list(self._rows)

                    return _Cur()

            # 1. checkpoint_card: sign() flips GUC -> post-sign write tx MUST refuse before INSERT
            c_card = _FlippingConn()

            def _flip_sign_card(q):
                c_card.session_tenant = T_VICTIM
                return signer(q)

            with self.assertRaises(ValueError) as ctx1:
                anchor.checkpoint_card(
                    c_card, tenant_id=T_SESSION, card_id=CARD_1, sign=_flip_sign_card, trusted_ca_pem=ca_pem
                )
            self.assertIn("different campus", str(ctx1.exception))
            self.assertEqual(c_card.inserts, [])

            # 2. checkpoint_tenant: sign() flips GUC -> post-sign write tx MUST refuse before INSERT
            c_ten = _FlippingConn()

            def _flip_sign_ten(q):
                c_ten.session_tenant = T_VICTIM
                return signer(q)

            with self.assertRaises(ValueError) as ctx2:
                anchor.checkpoint_tenant(
                    c_ten, tenant_id=T_SESSION, sign=_flip_sign_ten, trusted_ca_pem=ca_pem
                )
            self.assertIn("different campus", str(ctx2.exception))
            self.assertEqual(c_ten.inserts, [])
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)

    def test_3266_ended_harm_correction_with_unreached_people_blocks_shred(self):
        conn = _EnvHoldFakeConn(session_tenant=T_SESSION)
        conn.cards[(T_SESSION, CARD_1)] = ("active", "none")
        conn.deks.append({
            "dek_id": DEK_1,
            "tenant_id": T_SESSION,
            "person_ref": PERSON_A,
            "data_class": "report_content",
            "card_id": CARD_1,
            "wrapped_dek": b"\xab" * 32,
            "shredded_at": None,
        })
        conn.reports.append({
            "report_id": REPORT_1,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "reporter_ref": PERSON_A,
            "content_text": "Fictional report text protected by unfinished confession.",
        })
        conn.notices.append({
            "notice_id": str(uuid.uuid4()),
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "harm_correction": True,
            "state": "notice_resolved",
        })
        with mock.patch(
            "packages.spine.notify.confession.confession_told_first",
            return_value={"told_first": False},
        ):
            with self.assertRaises(ValueError):
                envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)
        self.assertNotEqual(conn.reports[0]["content_text"], "")

    def test_tenancy_guard_static_invariants_hold_for_all_6_edited_modules(self):
        from packages.spine.tests import test_tenancy_guard as tg

        edited = (
            "packages/spine/store/envelope.py",
            "packages/spine/store/anchor.py",
            "packages/spine/store/fold.py",
            "packages/spine/assign/store.py",
            "packages/spine/workorder/contract.py",
            "packages/spine/workorder/store.py",
        )
        for rel in edited:
            src = (ROOT / rel).read_text()
            if tg._reads_tenant_scoped_set(src):
                self.assertIn(
                    "assert_session_tenant(cur, tenant_id)",
                    src,
                    f"{rel} lost exact assert_session_tenant(cur, tenant_id) spelling",
                )
            rel_under_spine = rel.removeprefix("packages/spine/")
            self.assertEqual(
                tg._unscoped_statements(src, rel_under_spine),
                [],
                f"{rel} introduced unscoped SQL statement",
            )


# ── Attacker Round-1 Cure Witnesses (4 [P1] + 1 [P2]) ──────────────────────


class Batch54BAttackerRound1CureTests(unittest.TestCase):
    """Fail-first witnesses for Brutal Local Attacker 6844deb0 findings."""

    def test_p1_1_require_an_instant_single_utcoffset_and_exact_timedelta(self):
        from datetime import tzinfo

        class _FlipToNoneTz(tzinfo):
            def __init__(self):
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                return timedelta(hours=2) if self.calls == 1 else None

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "FLIPNONE"

        class _FlipOn2Tz(tzinfo):
            def __init__(self):
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                return timedelta(hours=1) if self.calls == 1 else timedelta(hours=5)

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "FLIP2"

        class _ExplodeSecondTz(tzinfo):
            def __init__(self):
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                if self.calls == 1:
                    return timedelta(hours=-3)
                raise RuntimeError("second utcoffset() call must never happen")

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "EXPLODE2"

        class _EvilTimedelta(timedelta):
            pass

        class _SubTdTz(tzinfo):
            def utcoffset(self, dt):
                return _EvilTimedelta(hours=1)

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "SUBTD"

        # 1. FlipToNoneTz: utcoffset called exactly once, UTC = 10:00Z
        tz1 = _FlipToNoneTz()
        got1 = assign_store._require_an_instant(datetime(2026, 12, 15, 12, 0, tzinfo=tz1), "flip1")
        self.assertEqual(tz1.calls, 1)
        self.assertEqual(got1, datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc))
        self.assertIs(type(got1), datetime)

        # 2. FlipOn2Tz: utcoffset called exactly once, UTC = 11:00Z (not shifted to 07:00Z!)
        tz2 = _FlipOn2Tz()
        got2 = assign_store._require_an_instant(datetime(2026, 12, 15, 12, 0, tzinfo=tz2), "flip2")
        self.assertEqual(tz2.calls, 1)
        self.assertEqual(got2, datetime(2026, 12, 15, 11, 0, tzinfo=timezone.utc))

        # 3. ExplodeSecondTz: utcoffset called exactly once, never explodes, UTC = 15:00Z
        tz3 = _ExplodeSecondTz()
        got3 = assign_store._require_an_instant(datetime(2026, 12, 15, 12, 0, tzinfo=tz3), "explode2")
        self.assertEqual(tz3.calls, 1)
        self.assertEqual(got3, datetime(2026, 12, 15, 15, 0, tzinfo=timezone.utc))

        # 4. SubTdTz: timedelta subclass rejected!
        with self.assertRaises((TypeError, ValueError)):
            assign_store._require_an_instant(datetime(2026, 12, 15, 12, 0, tzinfo=_SubTdTz()), "subtd")

        # 5. Overflowing UTC conversion raises ValueError cleanly
        with self.assertRaises(ValueError):
            assign_store._require_an_instant(
                datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-5))),
                "overflow",
            )

    def test_p1_2_row_syntax_check_rejects_non_32_byte_root_hash_without_dos(self):
        work_dir = tempfile.mkdtemp(prefix="libration-b54b-p12-")
        try:
            tsa_dir = os.path.join(work_dir, "tsa")
            os.makedirs(tsa_dir, exist_ok=True)
            _generate_local_tsa(tsa_dir, name="Fictional B54B P12 TSA")
            signer = anchor.local_tsa_signer(tsa_dir)
            ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
            h1 = hashlib.sha256(b"fictional-p12-ev").digest()
            valid_b64 = base64.b64encode(signer(anchor.make_query(h1))).decode("ascii")

            for bad_root in (b"", b"\x01\x02", b"\xaa" * 31, b"\xaa" * 33):
                with self.subTest(bad_len=len(bad_root)):
                    rb, td, err = anchor._row_syntax_check(1, 1, bad_root, valid_b64)
                    self.assertIsNone(rb)
                    self.assertIsNone(td)
                    self.assertEqual(err, "[root_hash] not 32 bytes")

            # Stray short root_hash row in spine.checkpoints must NOT crash checkpoint_tenant (#2306)
            class _StrayShortRootConn:
                def __init__(self):
                    self.checkpoints = [
                        (str(uuid.uuid4()), 1, 1, b"\x01\x02\x03", valid_b64),
                    ]
                    self.inserted = []

                def transaction(self):
                    class _Tx:
                        def __enter__(self):
                            return self

                        def __exit__(self, *exc):
                            return False

                    return _Tx()

                def cursor(self):
                    conn = self

                    class _Cur:
                        def __enter__(self):
                            return self

                        def __exit__(self, *exc):
                            return False

                        def execute(self, sql, params=()):
                            low = _norm(sql).lower()
                            if "spine.current_tenant()" in low:
                                self._rows = [(T_SESSION,)]
                            elif "from spine.events" in low:
                                self._rows = [(1, h1, CARD_1)]
                            elif "from spine.checkpoints" in low and "root_hash = %s" in low:
                                self._rows = []
                            elif "from spine.checkpoints" in low:
                                self._rows = list(conn.checkpoints)
                            elif low.startswith("insert into spine.checkpoints"):
                                new_id = str(uuid.uuid4())
                                conn.inserted.append(new_id)
                                self._rows = [(new_id,)]
                            else:
                                self._rows = []

                        def fetchone(self):
                            return self._rows[0] if self._rows else None

                        def fetchall(self):
                            return list(self._rows)

                    return _Cur()

            conn = _StrayShortRootConn()
            cp_id = anchor.checkpoint_tenant(
                conn, tenant_id=T_SESSION, sign=signer, trusted_ca_pem=ca_pem
            )
            self.assertIsNotNone(cp_id)
            self.assertEqual(len(conn.inserted), 1)
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)

    def test_p1_3_pre_tenancy_inversions_in_ensure_envelope_and_draft_work_order(self):
        # 1. ensure_envelope: wrong tenant MUST raise tenancy mismatch BEFORE bad card_id/person_ref/data_class
        with self.assertRaises(ValueError) as ctx_env1:
            envelope.ensure_envelope(
                _SpyTenantConn(session_tenant=T_VICTIM),
                tenant_id=T_SESSION,
                person_ref="\x00bad",
                data_class="",
                card_id="not-a-uuid",
            )
        self.assertIn("different campus", str(ctx_env1.exception))

        # 2. draft_work_order: wrong tenant MUST raise tenancy mismatch (ValueError) BEFORE non-bool refuse_elevated (TypeError)
        with self.assertRaises(ValueError) as ctx_wo1:
            wo_store.draft_work_order(
                _SpyTenantConn(session_tenant=T_VICTIM),
                tenant_id=T_SESSION,
                card_id="not-a-uuid",
                port=None,
                refuse_elevated="yes",  # type: ignore[arg-type]
            )
        self.assertIn("different campus", str(ctx_wo1.exception))

        # 3. Same-tenant invalid secondary args still refuse with exact expected errors & leave autocommit=False IDLE
        import psycopg

        class _TxInfo:
            def __init__(self):
                self.transaction_status = psycopg.pq.TransactionStatus.IDLE

        class _IdleConn:
            def __init__(self):
                self.autocommit = False
                self.info = _TxInfo()

            def transaction(self):
                conn = self

                class _Tx:
                    def __enter__(self):
                        conn.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
                        return self

                    def __exit__(self, *exc):
                        conn.info.transaction_status = psycopg.pq.TransactionStatus.IDLE
                        return False

                return _Tx()

            def cursor(self):
                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        if "spine.current_tenant()" in sql.lower():
                            self._rows = [(T_SESSION,)]
                        else:
                            raise AssertionError(f"unexpected SQL: {sql}")

                    def fetchone(self):
                        return self._rows[0]

                return _Cur()

        c_env = _IdleConn()
        with self.assertRaises(ValueError):
            envelope.ensure_envelope(
                c_env, tenant_id=T_SESSION, person_ref=PERSON_A, data_class="", card_id=CARD_1
            )
        self.assertEqual(c_env.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        c_wo = _IdleConn()
        with self.assertRaises(TypeError):
            wo_store.draft_work_order(
                c_wo, tenant_id=T_SESSION, card_id=CARD_1, port=None, refuse_elevated="yes"  # type: ignore[arg-type]
            )
        self.assertEqual(c_wo.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

    def test_p1_4_assign_lock_sql_uses_complete_static_queries_with_zero_fstring(self):
        import ast
        import inspect

        self.assertEqual(
            assign_store._LOCK_SQL,
            {
                "FOR SHARE": (
                    "SELECT base, resolve FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR SHARE"
                ),
                "FOR UPDATE": (
                    "SELECT base, resolve FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR UPDATE"
                ),
            },
        )
        src = inspect.getsource(assign_store._refuse_a_terminal_card)
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "execute":
                self.assertFalse(
                    any(isinstance(sub, ast.JoinedStr) for sub in ast.walk(node.args[0])),
                    "_refuse_a_terminal_card must execute static _LOCK_SQL[lock], never an f-string",
                )
            self.assertNotIsInstance(node, ast.Assert)

    def test_p2_1_tenant_root_rejects_virtual_registered_abc_genexpr(self):
        h1 = hashlib.sha256(b"fictional-p21-h1").digest()
        h2 = hashlib.sha256(b"fictional-p21-h2").digest()

        class _VirtSet:
            def __init__(self, items):
                self._items = tuple(items)

            def __iter__(self):
                return (x for x in self._items)

        class _VirtMap:
            def __init__(self, d):
                self._d = dict(d)

            def __iter__(self):
                return (k for k in self._d)

        AbstractSet.register(_VirtSet)
        Mapping.register(_VirtMap)

        # Fresh virtual ABC <genexpr>
        with self.assertRaises(ValueError) as ctx1:
            anchor.tenant_root(iter(_VirtSet([h1, h2])))
        self.assertNotIn("no events", str(ctx1.exception))

        # Exhausted virtual ABC <genexpr>
        ex_v = iter(_VirtSet([h1, h2]))
        list(ex_v)
        with self.assertRaises(ValueError) as ctx2:
            anchor.tenant_root(ex_v)
        self.assertNotIn("no events", str(ctx2.exception))

        # Virtual Mapping <genexpr>
        with self.assertRaises(ValueError) as ctx3:
            anchor.tenant_root(iter(_VirtMap({h1: 1, h2: 2})))
        self.assertNotIn("no events", str(ctx3.exception))


# ── Side-Kick R1 Cure Witnesses (2 [P0] + 1 [P1] + 2 [P2]) ─────────────────


class Batch54BSideKickR1CureTests(unittest.TestCase):
    """Fail-first witnesses for Side-Kick PR #3282 Round 1 findings."""

    def test_p0_1_shred_envelope_acquires_member_web_before_appeal_advisory_lock(self):
        conn = _EnvHoldFakeConn(session_tenant=T_SESSION)
        conn.cards[(T_SESSION, CARD_1)] = ("active", "none")
        conn.deks.append({
            "dek_id": DEK_1,
            "tenant_id": T_SESSION,
            "person_ref": PERSON_A,
            "data_class": "report_content",
            "card_id": CARD_1,
            "wrapped_dek": b"\xab" * 32,
            "shredded_at": None,
        })
        conn.reports.append({
            "report_id": REPORT_1,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "reporter_ref": PERSON_A,
            "content_text": "Fictional report text for lock order witness.",
        })
        envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)

        shared_locks = [
            params[0]
            for sql, params in conn.executed
            if "pg_advisory_xact_lock_shared(" in sql.lower()
        ]
        self.assertEqual(
            shared_locks,
            [
                f"retention:legal_hold:{T_SESSION}",
                f"{T_SESSION}:member_web",
                f"{T_SESSION}:appeal",
            ],
            "shred_envelope must lock legal_hold -> member_web -> appeal to match submit_appeal/submit_report",
        )

    def test_p0_2_retention_clocks_query_scopes_for_share_to_slice_or_unparseable_only(self):
        other_report = str(uuid.uuid4())
        conn = _EnvHoldFakeConn(session_tenant=T_SESSION)
        conn.cards[(T_SESSION, CARD_1)] = ("active", "none")
        conn.deks.append({
            "dek_id": DEK_1,
            "tenant_id": T_SESSION,
            "person_ref": PERSON_A,
            "data_class": "report_content",
            "card_id": CARD_1,
            "wrapped_dek": b"\xab" * 32,
            "shredded_at": None,
        })
        conn.reports.append({
            "report_id": REPORT_1,
            "tenant_id": T_SESSION,
            "card_id": CARD_1,
            "reporter_ref": PERSON_A,
            "content_text": "Fictional report text for slice-scoped clock lock witness.",
        })
        # Unrelated paused report clock for a DIFFERENT slice must NOT block or be matched by SQL predicate
        conn.retention_clocks.append({
            "clock_id": str(uuid.uuid4()),
            "tenant_id": T_SESSION,
            "subject_ref": f"report:{other_report}",
            "state": "paused",
        })
        envelope.shred_envelope(conn, tenant_id=T_SESSION, dek_id=DEK_1)

        clock_queries = [
            (sql, params)
            for sql, params in conn.executed
            if "from spine.retention_clocks" in sql.lower()
        ]
        self.assertEqual(len(clock_queries), 1)
        sql, params = clock_queries[0]
        low = sql.lower()
        # Must scope FOR SHARE OF k via canonical UUID tail matching slice_report_ids
        # AND restrict the fallback branch strictly to unparseable (!~*) report: refs!
        self.assertIn("for share of k", low)
        self.assertIn("substring(", low)
        self.assertIn("!~*", low)
        self.assertEqual(len(params), 3)
        self.assertEqual(params[0], T_SESSION)
        self.assertEqual(params[1], [f"report:{REPORT_1}"])
        self.assertEqual(params[2], [REPORT_1])

    def test_p1_1_workorder_blocks_property_toctou_refused_pii_and_pre_tenancy_for_update(self):
        pii = "Rowan Hale private hallway text"
        pkt = wo_contract.RedactedPacketView(
            card_id="card-b54b",
            locations=("asset-north-1",),
            priority="normal",
            received_at="2026-12-15T22:00:00Z",
            report_count=1,
            graph_release="g/v1",
            elevated=False,
        )
        sha = wo_store.packet_sha256(pkt)

        # 1. FlipCreated(Created): @property returns safe name first, PII second -> refused as push_failed, zero PII!
        class _FlipCreated(wo_contract.Created):
            def __init__(self):
                object.__setattr__(self, "_n", 0)

            @property
            def their_ref(self):
                n = object.__getattribute__(self, "_n") + 1
                object.__setattr__(self, "_n", n)
                return "CMMS-1" if n <= 2 else pii

        class _FlipPort:
            def create(self, _req):
                return _FlipCreated()

        class _DraftFakeConn:
            def __init__(self):
                self.seals = []
                self.updates = []

            def transaction(self):
                class _Tx:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                return _Tx()

            def cursor(self):
                conn = self

                class _Cur:
                    def __init__(self):
                        self.rowcount = 1
                        self._rows = []

                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        low = _norm(sql).lower()
                        if "spine.current_tenant()" in low:
                            self._rows = [(T_SESSION,)]
                        elif "select count(*)" in low:
                            self._rows = [(0,)]
                        elif "insert into spine.work_orders" in low:
                            self._rows = [(WO_1,)]
                        elif "insert into spine.event_staging" in low:
                            conn.seals.append((params[2], json.loads(params[3])))
                        elif "update spine.work_orders" in low:
                            conn.updates.append((low, params))
                            self.rowcount = 1
                        else:
                            self._rows = [(False,)]

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                return _Cur()

        c1 = _DraftFakeConn()
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            _wo, out1 = wo_store.draft_work_order(c1, tenant_id=T_SESSION, card_id=CARD_1, port=_FlipPort())
        self.assertIs(type(out1), wo_contract.Refused)
        self.assertEqual(out1.cause, "port_outcome_invalid")
        self.assertEqual(out1.packet_sha256, sha)
        self.assertNotIn("Rowan", json.dumps(c1.seals))
        self.assertEqual([lit for lit, _ in c1.seals], ["workorder.drafted", "workorder.sync_degraded"])

        # 2. Refused(cause=<PII>, packet_sha256=<PII>, idempotency_key=<PII>) -> sanitized, seals our sha/key!
        class _PiiRefusedPort:
            def create(self, _req):
                return wo_contract.Refused(cause=pii, packet_sha256=pii, idempotency_key=pii)

        c2 = _DraftFakeConn()
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            _wo2, out2 = wo_store.draft_work_order(c2, tenant_id=T_SESSION, card_id=CARD_1, port=_PiiRefusedPort())
        self.assertIs(type(out2), wo_contract.Refused)
        self.assertEqual(out2.cause, "port_refused_unvalidated")
        self.assertEqual(out2.packet_sha256, sha)
        self.assertEqual(out2.idempotency_key, wo_contract.idempotency_key(T_SESSION, CARD_1, generation=0))
        self.assertNotIn("Rowan", json.dumps(c2.seals))
        degraded = c2.seals[1][1]
        self.assertEqual(degraded["cause"], "port_refused_unvalidated")
        self.assertEqual(degraded["packet_sha256"], sha)
        self.assertEqual(degraded["idempotency_key"], wo_contract.idempotency_key(T_SESSION, CARD_1, generation=0))

        # 3. FlipPollResult(PollResult) subclass rejected by record_poll
        class _FlipPollResult(wo_contract.PollResult):
            def __init__(self):
                object.__setattr__(self, "_n", 0)

            @property
            def status(self):
                n = object.__getattribute__(self, "_n") + 1
                object.__setattr__(self, "_n", n)
                return "in_progress" if n <= 2 else "canceled"

        with self.assertRaises(ValueError):
            wo_store.record_poll(
                _SpyTenantConn(session_tenant=T_SESSION),
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=_FlipPollResult(),
            )

        # 4. CreateRequest subclass rejected by _refuse_a_foreign_contract
        class _FlipRequest(wo_contract.CreateRequest):
            pass

        with self.assertRaises(ValueError):
            wo_store._refuse_a_foreign_contract(
                _FlipRequest(idempotency_key="k1", packet=pkt)
            )

        # 5. record_poll write tx MUST call assert_session_tenant BEFORE spine.cards FOR UPDATE!
        class _FlipMidPollConn:
            def __init__(self):
                self.calls = 0
                self.locked_card = False

            def transaction(self):
                class _Tx:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                return _Tx()

            def cursor(self):
                conn = self

                class _Cur:
                    def __init__(self):
                        self._rows = []

                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        low = _norm(sql).lower()
                        if "spine.current_tenant()" in low:
                            conn.calls += 1
                            # Pass initial read-phase tenancy, then flip to victim before write tx!
                            self._rows = [(T_SESSION if conn.calls == 1 else T_VICTIM,)]
                        elif "from spine.work_orders" in low:
                            self._rows = [(CARD_1, "linked", "CMMS-1")]
                        elif "from spine.event_staging" in low:
                            self._rows = []
                        elif "from spine.cards" in low and "for update" in low:
                            conn.locked_card = True
                            self._rows = [("active", "acknowledged")]
                        else:
                            self._rows = []

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                return _Cur()

        c_poll = _FlipMidPollConn()
        with self.assertRaises(ValueError) as ctx_poll:
            wo_store.record_poll(
                c_poll,
                tenant_id=T_SESSION,
                wo_id=WO_1,
                result=wo_contract.PollResult(their_ref="CMMS-1", status="in_progress"),
            )
        self.assertIn("different campus", str(ctx_poll.exception))
        self.assertFalse(c_poll.locked_card, "record_poll locked spine.cards FOR UPDATE before asserting tenancy!")

    def test_p2_1_tenant_root_rejects_c_iterator_wrappers_nested_genexpr_and_custom_set_iter(self):
        import itertools

        h1 = hashlib.sha256(b"fictional-p21-c1").digest()
        h2 = hashlib.sha256(b"fictional-p21-c2").digest()

        class _CustomSetIter:
            def __init__(self, owner):
                self._owner = owner
                self._it = iter(owner._items)

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        class _CustomIterSet(AbstractSet):
            def __init__(self, items):
                self._items = tuple(items)

            def __contains__(self, x):
                return x in self._items

            def __len__(self):
                return len(self._items)

            def __iter__(self):
                return _CustomSetIter(self)

        bad_cases = [
            ("filter_set", filter(None, {h1, h2})),
            ("map_set", map(bytes, {h1, h2})),
            ("islice_set", itertools.islice({h1, h2}, 2)),
            ("tee_set", itertools.tee({h1, h2})[0]),
            ("nested_genexpr_set", (h for s in [{h1, h2}] for h in s)),
            ("nested_genexpr_dict", (h for d in [{h1: 1, h2: 2}] for h in d)),
            ("custom_abstract_set_iter", iter(_CustomIterSet([h1, h2]))),
        ]
        for label, bad in bad_cases:
            with self.subTest(bad=label):
                with self.assertRaises(ValueError) as ctx:
                    anchor.tenant_root(bad)
                self.assertNotIn("no events", str(ctx.exception))

        # Positive controls: ordered C wrappers remain accepted and deterministic
        expected = anchor.tenant_root([h1, h2])
        self.assertEqual(anchor.tenant_root(map(bytes, [h1, h2])), expected)
        self.assertEqual(anchor.tenant_root(filter(None, [h1, h2])), expected)
        self.assertEqual(anchor.tenant_root(itertools.islice([h1, h2], 2)), expected)
        self.assertEqual(anchor.tenant_root(itertools.tee([h1, h2])[0]), expected)
        self.assertEqual(anchor.tenant_root((h for s in [[h1, h2]] for h in s)), expected)

    def test_p2_2_redacted_packet_view_freezes_dict_values_against_post_init_mutation(self):
        pii = "Rowan Hale private prose"
        pkt = wo_contract.RedactedPacketView(
            card_id="card-b54b",
            locations={"a": "asset-north-1"},
            priority="normal",
            received_at="2026-12-15T22:00:00Z",
            report_count=1,
            graph_release="g/v1",
            elevated=False,
        )
        with self.assertRaises(TypeError):
            pkt.locations["leaked"] = pii  # type: ignore[index]
        # Both dataclasses.asdict(pkt) and packet_sha256(pkt) work cleanly on frozen mapping!
        d = asdict(pkt)
        self.assertEqual(d["locations"], {"a": "asset-north-1"})
        sha = wo_store.packet_sha256(pkt)
        self.assertEqual(len(sha), 64)
        self.assertNotIn("Rowan", json.dumps(d))


class Batch54BSideKickR2CureTests(unittest.TestCase):
    """Fail-first regression witnesses for Side-Kick Round 2 on PR #3282:
    `tenant_root()` must accept all standard deterministic ordered callers
    (even when elements are dicts, closures hold lookup dicts or exclusion
    sets, Sequences hold metadata dicts, or bound methods hold config dicts)
    while continuing to reject every genuinely unordered source."""

    def test_r2_accepts_all_6_deterministic_ordered_caller_patterns(self):
        h1 = hashlib.sha256(b"fictional-r2-ev-1").digest()
        h2 = hashlib.sha256(b"fictional-r2-ev-2").digest()
        other = hashlib.sha256(b"fictional-r2-ev-skip").digest()
        expected = anchor.tenant_root([h1, h2])

        events_list = [
            {"seq": 1, "row_hash": h1},
            {"seq": 2, "row_hash": h2},
        ]

        # 1. Ordered generator over list[dict]
        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for e in events_list),
            expected,
        )

        # 2. Ordered map over list[dict]
        self.assertEqual(
            anchor.tenant_root(map(lambda e: e["row_hash"], events_list)),
            expected,
        )

        # 3. Ordered generator over tuple[dict] (and deque[dict], reversed(tuple))
        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for e in tuple(events_list)),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for e in deque(events_list)),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for e in reversed(tuple(reversed(events_list)))),
            expected,
        )

        # 4. Ordered sorted-key lookup generator inside a function
        def _sorted_lookup_gen():
            by_seq = {1: h1, 2: h2}
            return (by_seq[k] for k in sorted(by_seq))

        self.assertEqual(anchor.tenant_root(_sorted_lookup_gen()), expected)
        by_seq_map = {1: h1, 2: h2}
        self.assertEqual(
            anchor.tenant_root(map(by_seq_map.__getitem__, sorted(by_seq_map))),
            expected,
        )

        # 5. Ordered list filtered by an exclusion set inside a function
        def _filtered_gen():
            skip = {other}
            ordered = [h1, other, h2]
            return (h for h in ordered if h not in skip)

        self.assertEqual(anchor.tenant_root(_filtered_gen()), expected)

        # 6a. Ordered collections.abc.Sequence carrying a metadata dict in __dict__
        class _OrderedBatch(Sequence):
            def __init__(self, items, meta):
                self._items = tuple(items)
                self.meta = meta

            def __getitem__(self, index):
                return self._items[index]

            def __len__(self):
                return len(self._items)

        batch = _OrderedBatch([h1, h2], {"tenant": "campus-a"})
        self.assertEqual(anchor.tenant_root(batch), expected)
        self.assertEqual(anchor.tenant_root(iter(batch)), expected)
        self.assertEqual(
            anchor.tenant_root(reversed(_OrderedBatch([h2, h1], {"tenant": "campus-a"}))),
            expected,
        )

        # 6b. map(extractor.get, ordered_rows) where extractor holds a config dict
        class _RowExtractor:
            def __init__(self, cfg):
                self.cfg = cfg

            def get(self, row):
                return row[self.cfg["field"]]

            def __call__(self, row):
                return row[self.cfg["field"]]

        extractor = _RowExtractor({"field": "row_hash"})
        self.assertEqual(
            anchor.tenant_root(map(extractor.get, events_list)),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(map(extractor, events_list)),
            expected,
        )

        # 6c. filter(checker.allow, ordered) where checker holds an exclusion set
        class _FilterChecker:
            def __init__(self, deny):
                self.deny = deny

            def allow(self, h):
                return h not in self.deny

        checker = _FilterChecker({other})
        self.assertEqual(
            anchor.tenant_root(filter(checker.allow, [h1, other, h2])),
            expected,
        )

        # 6d. Generator function iterating ordered list[dict] with config dict & filter set
        def _ordered_gen_fn(rows, cfg, deny):
            for row in rows:
                h = row[cfg["field"]]
                if h not in deny:
                    yield h

        self.assertEqual(
            anchor.tenant_root(
                _ordered_gen_fn(
                    [{"row_hash": h1}, {"row_hash": other}, {"row_hash": h2}],
                    {"field": "row_hash"},
                    {other},
                )
            ),
            expected,
        )

        # 6e. Chained C wrappers over list[dict] (zip, enumerate, zip_longest, tee)
        import itertools

        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for e, _ in zip(events_list, [1, 2])),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(e["row_hash"] for _, e in enumerate(events_list)),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(
                e["row_hash"]
                for e, _ in itertools.zip_longest(events_list, [1], fillvalue={"k": 1})
            ),
            expected,
        )
        self.assertEqual(
            anchor.tenant_root(
                map(lambda e: e["row_hash"], itertools.tee(events_list)[0])
            ),
            expected,
        )

    def test_r2_still_rejects_all_unordered_generators_wrappers_and_custom_iterators(self):
        import itertools

        h1 = hashlib.sha256(b"fictional-r2-bad-1").digest()
        h2 = hashlib.sha256(b"fictional-r2-bad-2").digest()
        d = {h1: h2, h2: h1}
        d_vals = {"a": h1, "b": h2}

        class _CustomSetIter:
            def __init__(self, owner):
                self._owner = owner
                self._it = iter(owner._items)

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        class _CustomIterSet(AbstractSet):
            def __init__(self, items):
                self._items = tuple(items)

            def __contains__(self, x):
                return x in self._items

            def __len__(self):
                return len(self._items)

            def __iter__(self):
                return _CustomSetIter(self)

        class _CustomMapIter:
            def __init__(self, owner):
                self._owner = owner
                self._it = iter(owner._keys)

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        class _CustomIterMap(Mapping):
            def __init__(self, data):
                self._data = dict(data)
                self._keys = tuple(data.keys())

            def __getitem__(self, k):
                return self._data[k]

            def __len__(self):
                return len(self._data)

            def __iter__(self):
                return _CustomMapIter(self)

            def __reversed__(self):
                return _CustomMapIter(self)

        def _yield_from_set():
            yield from {h1, h2}

        def _gen_fn_over_set():
            for h in {h1, h2}:
                yield h

        bad_cases = [
            ("genexpr_set", (h for h in {h1, h2})),
            ("genexpr_dict_values", (h for h in d_vals.values())),
            ("genexpr_dict", (k for k in d)),
            ("map_set", map(bytes, {h1, h2})),
            ("map_second_arg_set", map(lambda a, _b: a, [h1, h2], {1, 2})),
            ("filter_set", filter(None, {h1, h2})),
            ("zip_set", zip({h1, h2}, [h1, h2])),
            ("enumerate_set", enumerate({h1, h2})),
            ("islice_set", itertools.islice({h1, h2}, 2)),
            ("tee_set", itertools.tee({h1, h2})[0]),
            ("iter_set", iter({h1, h2})),
            ("iter_dict_keys", iter(d.keys())),
            ("iter_dict_values", iter(d_vals.values())),
            ("iter_dict_items", iter(d.items())),
            ("reversed_dict", reversed(d)),
            ("reversed_custom_mapping", reversed(_CustomIterMap(d))),
            ("nested_genexpr_set", (h for s in [{h1, h2}] for h in s)),
            ("nested_genexpr_dict", (h for m in [d] for h in m)),
            ("nested_genexpr_list_then_set", (h for s in [[h1], {h2}] for h in s)),
            ("zip_ordered_and_set_gen", (h for h, _ in zip([h1, h2], {1, 2}))),
            ("yield_from_set", _yield_from_set()),
            ("gen_fn_over_set", _gen_fn_over_set()),
            ("custom_set_iter", iter(_CustomIterSet([h1, h2]))),
            ("custom_map_iter", iter(_CustomIterMap(d))),
        ]
        for label, bad in bad_cases:
            with self.subTest(bad=label):
                with self.assertRaises(ValueError) as ctx:
                    anchor.tenant_root(bad)
                self.assertNotIn("no events", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
