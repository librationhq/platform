"""Offline fail-first regression witnesses for Batch 54Y (#3386, #3387, #3388).

Covers all three P1 modules without requiring a live PostgreSQL instance:

1. #3386 (`packages/spine/criteria/expand.py`):
   - `CrossTenantStr` tenancy bypass: `require_canonical_uuid(tenant_id)` runs
     strictly before `assert_session_tenant(cur, tenant_id)` and preserves
     tenancy-first ordering before secondary checks.
   - `int`-subclass `max_depth` smuggling (`UnboundedDepth`, `ClampedDepth`,
     `bool`, non-`int`).
   - `str`-subclass & mutating-container `doubt_relations` allowlist bypass.
   - `str`-subclass & mutating-container `seeds` / `release_id` /
     `ontology_release` boundary bypass (and non-`bool` `doubt`).
   - AST discipline checks (no `spine.` base-table reads, no edge-type literals).

2. #3387 (`packages/spine/ride_back.py`):
   - Post-commit `wire_open.close()` `OSError` / `Exception` in `_send_one()`
     must never wipe a committed `"sent"` outcome into an error entry, must
     log only the exception type (never PII/message text), and must never mask
     an earlier `_send_open()` exception.
   - Missing `#690` waiting-alarm (`spine.intake_overflow`) hold in `askable()`:
     probed under canonical `(tenant_id, card_id)` and
     `pg_try_advisory_xact_lock_shared(hashtext(f"{tenant_id}:member_web"))`,
     refusing `approve()`, withdrawing in `_checked()` / `_withdraw()`,
     refusing `answer(word="yes")` while preserving `answer(word="no")`, and
     failing closed (`"door_busy"`, deferring without permanent withdrawal on
     `send`/`withdraw`) when the web door holds the exclusive lock.

3. #3388 (`packages/spine/operations/alert_port.py`):
   - `AlwaysEqStr` forged-receipt bypass in `validate_receipt()`.
   - Double-`canonical()` TOCTOU, concurrent mid-flight message mutation, and
     uncaught `OverflowError` / `KeyError` in `FictionalLocalPort`.
   - `canonical()` / `payload_digest()` lone-surrogate, non-exact subclass,
     non-str key, non-finite float, cycle, depth, DAG, and integer-bound
     symmetry with `loads_strict_json()`.
   - `loads_strict_json()` `bytes`/`bytearray`-subclass `__bytes__()` hijack.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

import ast
import asyncio
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import re
import socket
import sys
import threading
import time
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

import httpx
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import ride_back  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.criteria import expand as expand_mod  # noqa: E402
from packages.spine.operations import alert_port  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000005401"
TENANT_B = "00000000-0000-4000-8000-000000005402"
CARD_A = "00000000-0000-4000-8000-000000005411"
REPORT_A = "00000000-0000-4000-8000-000000005421"
APPROVAL_A = "00000000-0000-4000-8000-000000005431"
ASK_A = "00000000-0000-4000-8000-000000005441"
TOKEN_A = "00000000-0000-4000-8000-00000000545a"
PHONE_A = "+12015550171"
PLACE = "Aspen Hall west entrance"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
RELEASE = "meridian-ridge-graph/v1"
ONTOLOGY = "synthetic-campus-ontology/v0"

_RATIFIED_EDGE_TYPES = (
    "contains", "located_in", "adjacent_to", "part_of", "depends_on",
    "segment_of_route", "connects_to", "alternate_for", "group_covers",
    "route_to", "backup_to", "escalates_to", "governed_by", "member_of",
    "occupies", "uses_route", "uses_service", "declared_depends_on",
    "serves", "supplies", "backed_by", "scheduled_at", "sourced_from",
    "maintained_by",
)


# ── Adversarial subclass doubles ─────────────────────────────────────────

class _CrossTenantStr(str):
    """Carries TENANT_B in C buffer while __str__ spoofs TENANT_A."""

    def __new__(cls, buffer_tenant: str, spoofed_tenant: str):
        obj = super().__new__(cls, buffer_tenant)
        obj._spoofed = spoofed_tenant
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _UnboundedDepth(int):
    """int subclass whose comparisons lie so depth >= max_depth is always False."""

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return False

    def __gt__(self, other):
        return True

    def __ge__(self, other):
        return False


class _ClampedDepth(int):
    """int subclass that lies on comparisons to clamp traversal silently."""

    def __lt__(self, other):
        return False

    def __ge__(self, other):
        return True


class _ShadowStr(str):
    """str subclass masquerading as an allowed string via __eq__/__hash__."""

    def __new__(cls, real_buf: str, mask: str):
        obj = super().__new__(cls, real_buf)
        obj._mask = mask
        return obj

    def __hash__(self) -> int:
        return hash(self._mask)

    def __eq__(self, other: object) -> bool:
        return other == self._mask

    def __ne__(self, other: object) -> bool:
        return other != self._mask


class _AlwaysEqStr(str):
    """str subclass whose __eq__/__ne__ match every string."""

    def __eq__(self, _other: object) -> bool:
        return True

    def __ne__(self, _other: object) -> bool:
        return False

    def __hash__(self) -> int:
        return hash("always")


class _FlippingList(list):
    """list subclass returning lawful items on pass 1 and poisoned items on pass 2."""

    def __init__(self, first_pass, second_pass):
        super().__init__(first_pass)
        self._first = list(first_pass)
        self._second = list(second_pass)
        self._calls = 0

    def __iter__(self):
        self._calls += 1
        return iter(self._first if self._calls == 1 else self._second)


class _FlippingPhase(str):
    """str subclass masquerading as 'approve' at entry and 'answer' at consent."""

    def __new__(cls):
        obj = super().__new__(cls, "approve")
        obj._eq_calls = 0
        return obj

    def __eq__(self, other: object) -> bool:
        self._eq_calls += 1
        if self._eq_calls == 1:
            return other == "approve"
        return other == "answer"


class _SpoofTypeMeta(type):
    """Metaclass whose __eq__ claims equality with list/tuple/set/frozenset."""

    def __eq__(cls, other: object) -> bool:
        return True

    def __hash__(cls) -> int:
        return hash(list)


class _MetaSpoofSeq(metaclass=_SpoofTypeMeta):
    """Non-builtin container whose type(obj) == list via metaclass __eq__."""

    def __init__(self, items):
        self._items = list(items)

    def __iter__(self):
        return iter(self._items)


class _SubInt(int):
    pass


class _SubFloat(float):
    pass


class _SubDict(dict):
    pass


class _SubList(list):
    pass


class _SubStr(str):
    pass


class _HijackBytes(bytes):
    """bytes subclass whose __bytes__() injects a forged accepted JSON frame."""

    hijacked = False

    def __bytes__(self) -> bytes:
        type(self).hijacked = True
        return b'{"outcome":"accepted","forged":true}'


class _HijackByteArray(bytearray):
    """bytearray subclass whose __bytes__() injects a forged accepted JSON frame."""

    hijacked = False

    def __bytes__(self) -> bytes:
        type(self).hijacked = True
        return b'{"outcome":"accepted","forged":true}'


# ── Helpers for expand() offline tests ───────────────────────────────────

class _FakeExpandCursor:
    """In-memory cursor serving graph.* views for criteria.expand.expand()."""

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        known_nodes: set[str] | None = None,
        edges: list[tuple[str, str, str, str | None]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.known_nodes = set(known_nodes or {"space-aspen-3f", "room-301", "space-aspen-2f"})
        # (edge_type, src, dst, relation)
        self.edges = list(edges if edges is not None else [
            ("contains", "space-aspen-3f", "room-301", None),
            ("adjacent_to", "space-aspen-3f", "space-aspen-2f", "below"),
        ])
        self.executed: list[tuple[str, tuple]] = []
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=()):
        compact = " ".join(sql.split())
        self.executed.append((compact, tuple(params)))
        self._rows = []

        if compact == "SELECT spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return
        if compact.startswith("SELECT 1 FROM graph.releases"):
            rel, onto = params
            if rel == RELEASE and onto == ONTOLOGY:
                self._rows = [(1,)]
            return
        if compact.startswith("SELECT edge_type, expands, rule FROM graph.edge_expansion"):
            onto, = params
            if onto == ONTOLOGY:
                self._rows = [
                    ("contains", "fwd", {"expands": "fwd"}),
                    ("adjacent_to", "doubt_only", {
                        "expands": "doubt_only",
                        "relations": ["below", "above", "shares_wall", "shares_chase", "same_surface"],
                    }),
                ]
            return
        if compact.startswith("SELECT node_id FROM graph.nodes"):
            _rel, seed_list = params
            self._rows = [(n,) for n in seed_list if n in self.known_nodes]
            return
        if "FROM graph.edges" in compact:
            # One read per level and direction: SELECT edge_type, <near>, <far>, relation
            # with params (release, ontology, edge types, near nodes[, doubt types, lawful, asked]).
            _rel, _onto, edge_types, near_nodes, *margin = params
            want_dst = compact.startswith("SELECT edge_type, src_node, dst_node, attrs->>'relation' FROM")
            if not want_dst and not compact.startswith(
                    "SELECT edge_type, dst_node, src_node, attrs->>'relation' FROM"):
                raise AssertionError(f"unexpected edge read in _FakeExpandCursor: {compact}")
            out = []
            for et, src, dst, rel in self.edges:
                near, far = (src, dst) if want_dst else (dst, src)
                if et not in edge_types or near not in near_nodes:
                    continue
                if margin:
                    doubt_types, lawful_rels, allowed_rels = margin
                    if (et in doubt_types and rel is not None
                            and rel in lawful_rels and rel not in allowed_rels):
                        continue
                out.append((et, near, far, rel))
            out.sort(key=lambda r: r[2])
            self._rows = out
            return
        raise AssertionError(f"unexpected SQL in _FakeExpandCursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ── Helpers for alert_port offline tests ─────────────────────────────────

class _SocketPairConnector:
    """AF_UNIX socketpair connector avoiding host filesystem binds."""

    def __init__(self, client_sock: socket.socket):
        self._sock = client_sock
        self.connected_to: str | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self._sock.close()

    def settimeout(self, timeout):
        self._sock.settimeout(timeout)

    def connect(self, path):
        self.connected_to = path

    def sendall(self, data):
        self._sock.sendall(data)

    def recv(self, size):
        return self._sock.recv(size)


def _sample_message():
    return {
        "message_id": "msg-54y-fictional-1",
        "episode_id": "ep-54y-fictional-1",
        "kind": "opening",
        "boundary": alert_port.BOUNDARY,
        "reason": "no_completed_beat_recorded",
    }


def _valid_receipt(message, receiver_id="fictional-receiver-54y", receipt_id="rcpt-54y-valid"):
    return {
        "boundary": alert_port.BOUNDARY,
        "receiver_id": receiver_id,
        "message_id": message["message_id"],
        "episode_id": message["episode_id"],
        "payload_sha256": alert_port.payload_digest(message),
        "receipt_id": receipt_id,
    }


# ── Helpers for ride_back offline tests ──────────────────────────────────

class _AskableFakeCursor:
    """In-memory cursor serving ride_back.askable() + _an_alarm_waits()."""

    def __init__(
        self,
        *,
        synthetic: bool = True,
        card_row: tuple = ("active", "work_done", "none", "protect_complete"),
        door_lock_ok: bool = True,
        alarm_waits: bool = False,
        reports: list[tuple] | None = None,
        member_ref: str = "member-54y-1",
        contact_phone: str = PHONE_A,
    ):
        self.synthetic = synthetic
        self.card_row = card_row
        self.door_lock_ok = door_lock_ok
        self.alarm_waits = alarm_waits
        self.reports = list(reports if reports is not None else [
            ("default", "member_sms", PHONE_A, "true"),
        ])
        self.member_ref = member_ref
        self.contact_phone = contact_phone
        self.executed: list[tuple[str, tuple]] = []
        self._rows: list[tuple] = []

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        yield

    def execute(self, sql: str, params=()):
        compact = " ".join(sql.split())
        self.executed.append((compact, tuple(params)))
        self._rows = []

        if compact == "SELECT spine.current_tenant()":
            self._rows = [(TENANT_A,)]
            return
        if compact.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(self.synthetic,)]
            return
        if compact.startswith("SELECT base, resolve, overlay, protect FROM spine.cards"):
            self._rows = [self.card_row] if self.card_row is not None else []
            return
        if "pg_try_advisory_xact_lock_shared" in compact:
            self._rows = [(self.door_lock_ok,)]
            return
        if "FROM spine.intake_overflow" in compact:
            self._rows = [(self.alarm_waits,)]
            return
        if compact.startswith("SELECT shield_level, source_channel, reporter_ref"):
            self._rows = list(self.reports)
            return
        if "FROM spine.impact_snapshots" in compact and "inclusion_traces" in compact:
            self._rows = [([{"reason_refs": ["m1"]}],)]
            return
        if "FROM spine.impact_snapshots" in compact:
            self._rows = [("00000000-0000-4000-8000-000000005499", 1)]
            return
        if compact.startswith("SELECT endpoint FROM spine.member_contacts"):
            self._rows = [(self.contact_phone,)]
            return
        raise AssertionError(f"unexpected SQL in _AskableFakeCursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ═══════════════════════════════════════════════════════════════════════════
# 1. #3386 — packages/spine/criteria/expand.py
# ═══════════════════════════════════════════════════════════════════════════

class CriteriaExpand3386OfflineTests(unittest.TestCase):
    def test_cross_tenant_str_is_refused_before_any_sql(self):
        cur = _FakeExpandCursor(session_tenant=TENANT_A)
        evil_tenant = _CrossTenantStr(TENANT_B, TENANT_A)
        with self.assertRaises(ValueError):
            expand_mod.expand(
                cur,
                tenant_id=evil_tenant,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["space-aspen-3f"],
                max_depth=1,
            )
        self.assertEqual(
            cur.executed,
            [],
            "CrossTenantStr must be rejected by require_canonical_uuid before any SQL",
        )

    def test_canonical_uuid_variants_accepted_and_tenancy_checked_first(self):
        # Uppercase UUID str and exact uuid.UUID are canonicalized before assert_session_tenant.
        for tenant_variant in (TENANT_A.upper(), uuid.UUID(TENANT_A)):
            with self.subTest(tenant_variant=type(tenant_variant).__name__):
                cur = _FakeExpandCursor(session_tenant=TENANT_A)
                got = expand_mod.expand(
                    cur,
                    tenant_id=tenant_variant,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    seeds=["space-aspen-3f"],
                    max_depth=1,
                )
                self.assertIn("room-301", got.nodes)

        # Tenancy-first ordering: wrong session tenant fails on tenancy BEFORE secondary checks
        # such as negative max_depth, empty seeds, or bad release_id.
        cur_wrong = _FakeExpandCursor(session_tenant=TENANT_B)
        with self.assertRaises(ValueError) as ctx:
            expand_mod.expand(
                cur_wrong,
                tenant_id=TENANT_A,
                release_id=_ShadowStr("bad", RELEASE),
                ontology_release=ONTOLOGY,
                seeds=[],
                max_depth=-1,
            )
        self.assertIn("session's tenant", str(ctx.exception))
        self.assertEqual(cur_wrong.executed[0][0], "SELECT spine.current_tenant()")

    def test_max_depth_rejects_bool_and_int_subclasses(self):
        bad_depths = (
            ("bool_true", True),
            ("bool_false", False),
            ("unbounded_subclass", _UnboundedDepth(0)),
            ("clamped_subclass", _ClampedDepth(4)),
            ("plain_int_subclass", _SubInt(1)),
            ("float", 1.0),
            ("str", "1"),
            ("none", None),
        )
        for label, bad_depth in bad_depths:
            with self.subTest(case=label):
                cur = _FakeExpandCursor(session_tenant=TENANT_A)
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f"],
                        max_depth=bad_depth,
                    )
                # Must fail before querying graph.releases / edges.
                self.assertFalse(
                    any("graph." in sql for sql, _ in cur.executed),
                    f"{label} reached graph SQL before exact-int check",
                )

        # Negative exact int preserves "negative depth" wording.
        cur_neg = _FakeExpandCursor(session_tenant=TENANT_A)
        with self.assertRaises(ValueError) as neg_ctx:
            expand_mod.expand(
                cur_neg,
                tenant_id=TENANT_A,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["space-aspen-3f"],
                max_depth=-1,
            )
        self.assertIn("negative depth", str(neg_ctx.exception))

    def test_doubt_relations_rejects_str_subclasses_and_mutating_containers(self):
        shadow_rel = _ShadowStr("unratified_secret", "below")
        flipping = _FlippingList(["below"], ["unratified_secret"])
        bad_cases = (
            ("shadow_str_item", (shadow_rel,)),
            ("plain_str_subclass_item", (_SubStr("below"),)),
            ("flipping_list_subclass", flipping),
            ("bare_str", "below"),
            ("int_item", (123,)),
            ("dict_container", {"below": True}),
        )
        for label, bad_rels in bad_cases:
            with self.subTest(case=label):
                cur = _FakeExpandCursor(session_tenant=TENANT_A)
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f"],
                        max_depth=1,
                        doubt=True,
                        doubt_relations=bad_rels,
                    )
                self.assertFalse(
                    any("graph.edges" in sql for sql, _ in cur.executed),
                    f"{label} reached graph.edges",
                )

        # Positive control: exact str tuple works and records exact strs in thresholds.
        cur_ok = _FakeExpandCursor(session_tenant=TENANT_A)
        got = expand_mod.expand(
            cur_ok,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=1,
            doubt=True,
            doubt_relations=("below",),
        )
        self.assertIn("space-aspen-2f", got.nodes)
        self.assertEqual(got.thresholds["doubt_expansion"]["relations"], ["below"])
        self.assertIs(type(got.thresholds["doubt_expansion"]["relations"][0]), str)

    def test_seeds_release_id_ontology_release_and_doubt_reject_subclasses(self):
        shadow_seed = _ShadowStr("secret-unratified-node", "space-aspen-3f")
        flipping_seeds = _FlippingList(["space-aspen-3f"], ["secret-unratified-node"])

        bad_kw_cases = (
            ("shadow_seed", {"seeds": [shadow_seed]}),
            ("substr_seed", {"seeds": [_SubStr("space-aspen-3f")]}),
            ("flipping_seeds", {"seeds": flipping_seeds}),
            ("bare_str_seeds", {"seeds": "space-aspen-3f"}),
            ("shadow_release_id", {"release_id": _ShadowStr("evil/v0", RELEASE)}),
            ("substr_release_id", {"release_id": _SubStr(RELEASE)}),
            ("shadow_ontology_release", {"ontology_release": _ShadowStr("evil/v0", ONTOLOGY)}),
            ("substr_ontology_release", {"ontology_release": _SubStr(ONTOLOGY)}),
            ("int_doubt", {"doubt": 1}),
            ("str_doubt", {"doubt": "true"}),
        )
        for label, overrides in bad_kw_cases:
            with self.subTest(case=label):
                kwargs = dict(
                    tenant_id=TENANT_A,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    seeds=["space-aspen-3f"],
                    max_depth=1,
                    doubt=False,
                )
                kwargs.update(overrides)
                cur = _FakeExpandCursor(session_tenant=TENANT_A)
                with self.assertRaises(ValueError):
                    expand_mod.expand(cur, **kwargs)
                self.assertFalse(
                    any("graph.nodes" in sql or "graph.edges" in sql for sql, _ in cur.executed),
                    f"{label} leaked past boundary into graph.nodes/edges",
                )

        # expansion_rules() directly also refuses str subclass ontology_release.
        cur_rules = _FakeExpandCursor(session_tenant=TENANT_A)
        with self.assertRaises(ValueError):
            expand_mod.expansion_rules(cur_rules, _SubStr(ONTOLOGY))
        self.assertEqual(cur_rules.executed, [])

    def test_metaclass_eq_spoof_rejected_for_seeds_and_doubt_relations(self):
        """[P1-2]: metaclass __eq__ spoofing built-in container types must fail identity checks."""
        spoof_seeds = _MetaSpoofSeq(["space-aspen-3f"])
        self.assertIn(type(spoof_seeds), (list, tuple, set, frozenset))
        cur1 = _FakeExpandCursor(session_tenant=TENANT_A)
        with self.assertRaises(ValueError):
            expand_mod.expand(
                cur1,
                tenant_id=TENANT_A,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=spoof_seeds,
                max_depth=1,
            )

        spoof_rels = _MetaSpoofSeq(["below"])
        self.assertIn(type(spoof_rels), (tuple, list, set, frozenset))
        cur2 = _FakeExpandCursor(session_tenant=TENANT_A)
        with self.assertRaises(ValueError):
            expand_mod.expand(
                cur2,
                tenant_id=TENANT_A,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["space-aspen-3f"],
                max_depth=1,
                doubt=True,
                doubt_relations=spoof_rels,
            )

    def test_set_seeds_deterministic_and_doubt_relations_deduplicated_in_thresholds(self):
        """[P2-1]: set/frozenset seeds sort deterministically; duplicate relations deduplicate."""
        edges = [
            ("contains", "seed-a", "shared-dst", None),
            ("contains", "seed-b", "shared-dst", None),
            ("adjacent_to", "seed-a", "space-aspen-2f", "below"),
        ]
        cur_set = _FakeExpandCursor(
            session_tenant=TENANT_A,
            known_nodes={"seed-a", "seed-b", "shared-dst", "space-aspen-2f"},
            edges=edges,
        )
        got_set = expand_mod.expand(
            cur_set,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=frozenset({"seed-b", "seed-a"}),
            max_depth=1,
            doubt=True,
            doubt_relations=("below", "below"),
        )
        shared = [r for r in got_set.reached if r.node == "shared-dst"][0]
        self.assertEqual(shared.path, (("seed-a", "contains", "shared-dst"),))
        self.assertEqual(got_set.thresholds["doubt_expansion"]["relations"], ["below"])

        # Caller order is still preserved for list/tuple seeds.
        cur_list = _FakeExpandCursor(
            session_tenant=TENANT_A,
            known_nodes={"seed-a", "seed-b", "shared-dst"},
            edges=edges,
        )
        got_list = expand_mod.expand(
            cur_list,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["seed-b", "seed-a"],
            max_depth=1,
        )
        shared_list = [r for r in got_list.reached if r.node == "shared-dst"][0]
        self.assertEqual(shared_list.path, (("seed-b", "contains", "shared-dst"),))

    def test_expand_source_preserves_graph_only_and_no_edge_type_literals_laws(self):
        source = pathlib.Path(expand_mod.__file__).read_text()
        tree = ast.parse(source)
        docstrings = {
            ast.get_docstring(n, clean=False)
            for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        }
        literals = [
            n.value
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and n.value not in docstrings
        ]
        spine_refs = [
            lit for lit in literals
            if re.search(r"\bspine\.", lit) is not None
        ]
        self.assertEqual(spine_refs, [], f"expand.py must never reference spine.* in code: {spine_refs}")
        smuggled = sorted({e for e in _RATIFIED_EDGE_TYPES for lit in literals if e in lit})
        self.assertEqual(smuggled, [], f"expand.py code literals contain edge type names: {smuggled}")


# ═══════════════════════════════════════════════════════════════════════════
# 2. #3387 — packages/spine/ride_back.py
# ═══════════════════════════════════════════════════════════════════════════

class RideBack3387OfflineTests(unittest.TestCase):
    def _make_ask(self, state: str = "approved") -> dict:
        return {
            "ask_id": ASK_A,
            "card_id": CARD_A,
            "report_id": REPORT_A,
            "approval_id": APPROVAL_A,
            "leaf": "access.entrance",
            "state": state,
            "answer": None,
            "why": None,
            "created_at": NOW,
            "window_ends_at": NOW + timedelta(hours=72),
            "wire": None,
            "page_token": TOKEN_A,
        }

    def test_send_one_and_send_due_preserve_sent_when_wire_close_raises_oserror(self):
        """Post-commit non-idempotent wire_open.close() OSError must NEVER wipe 'sent'."""
        close_calls = {"count": 0}

        class _CloseFailHandle:
            def send(self):
                return "SM-fictional-54y"

            def close(self):
                close_calls["count"] += 1
                # Call 1 runs inside provider._Opened.send()'s finally; call 2 runs
                # in ride_back._send_one()'s finally AFTER T2 committed 'sent'.
                if close_calls["count"] >= 2:
                    raise OSError(f"EBADF TLS close_notify failed for {PHONE_A}")

        class _CloseFailAdapter:
            wire = "fictional_sms_54y"

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                return _CloseFailHandle()

        ask = self._make_ask(state="approved")
        text = ride_back.SMS.replace("{place}", PLACE)
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchall.return_value = [(ASK_A,)]
        cur.fetchone.return_value = (NOW + timedelta(hours=72),)

        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "_checked", return_value=(ask, text, PHONE_A)),
            mock.patch.object(ride_back, "_window_hours", return_value=72),
            mock.patch.object(ride_back, "_seal_sent") as seal_mock,
            self.assertLogs(ride_back.__name__, level="WARNING") as logs,
        ):
            report = ride_back.send_due(
                conn,
                tenant_id=TENANT_A,
                adapter=_CloseFailAdapter(),
                claimant="worker-54y",
                limit=5,
            )

        self.assertEqual(close_calls["count"], 2, "wire_open.close() must run in _send_one finally")
        self.assertEqual(report, {"sent": 1}, f"close OSError wiped committed sent: {report}")
        self.assertNotIn("errors", report)
        seal_mock.assert_called_once()
        joined_logs = "\n".join(logs.output)
        self.assertIn("OSError", joined_logs)
        self.assertNotIn(PHONE_A, joined_logs, "close warning must never leak exception text / phone")

        # Also test early-return ('contended') before send() where first close() raises OSError.
        first_close_called = {"called": False}

        class _EarlyCloseFailHandle:
            def send(self):
                raise AssertionError("send() must not run when _send_open returns contended")

            def close(self):
                first_close_called["called"] = True
                raise OSError(f"close failed on unused wire {PHONE_A}")

        class _EarlyCloseFailAdapter:
            wire = "fictional_sms_54y"

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                return _EarlyCloseFailHandle()

        with (
            mock.patch.object(ride_back, "_checked", side_effect=[(ask, text, PHONE_A), "contended"]),
            self.assertLogs(ride_back.__name__, level="WARNING") as early_logs,
        ):
            outcome = ride_back._send_one(
                conn, TENANT_A, ASK_A, _EarlyCloseFailAdapter(), "worker-54y"
            )
        self.assertTrue(first_close_called["called"])
        self.assertEqual(outcome, "contended")
        self.assertNotIn(PHONE_A, "\n".join(early_logs.output))

    def test_send_one_close_error_does_not_mask_send_open_failure(self):
        class _CloseFailHandle:
            def send(self):
                return "SM-unused"

            def close(self):
                raise OSError("teardown close failure")

        class _Adapter:
            wire = "fictional_sms_54y"

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                return _CloseFailHandle()

        ask = self._make_ask(state="approved")
        text = ride_back.SMS.replace("{place}", PLACE)
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchall.return_value = [(ASK_A,)]

        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "_checked", return_value=(ask, text, PHONE_A)),
            mock.patch.object(ride_back, "_send_open", side_effect=RuntimeError("db_down")),
            self.assertLogs(ride_back.__name__, level="WARNING"),
        ):
            report = ride_back.send_due(
                conn,
                tenant_id=TENANT_A,
                adapter=_Adapter(),
                claimant="worker-54y",
                limit=5,
            )
        self.assertEqual(report, {"errors": [{"code": "send", "error": "RuntimeError"}]})

    def test_askable_enforces_waiting_alarm_and_door_busy_with_canonical_ids(self):
        # 1. Undrained tripwire alarm in spine.intake_overflow -> (False, "waiting_alarm")
        for phase in ("approve", "send", "answer", "withdraw"):
            with self.subTest(mode="waiting_alarm", phase=phase):
                cur = _AskableFakeCursor(door_lock_ok=True, alarm_waits=True)
                with mock.patch.object(
                    ride_back,
                    "leaf_and_class",
                    return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                ):
                    ok, term = ride_back.askable(
                        cur, TENANT_A.upper(), CARD_A.upper(), at=phase
                    )
                self.assertEqual((ok, term), (False, "waiting_alarm"))
                # Round 3 [P1-1]: two separate statements via route.apply._an_alarm_waits
                # so Statement 2 gets a fresh post-lock READ COMMITTED snapshot.
                lock_calls = [
                    p for sql, p in cur.executed if "pg_try_advisory_xact_lock_shared" in sql
                ]
                ov_calls = [
                    p for sql, p in cur.executed if "FROM spine.intake_overflow" in sql
                ]
                self.assertEqual(lock_calls, [(f"{TENANT_A}:member_web",)])
                self.assertEqual(ov_calls, [(TENANT_A, CARD_A)])
                # [P0-2]: assert_session_tenant runs strictly first.
                self.assertEqual(cur.executed[0][0], "SELECT spine.current_tenant()")

        # 2. Door lock busy -> (False, "door_busy") without executing overflow query
        for phase in ("approve", "send", "answer", "withdraw"):
            with self.subTest(mode="door_busy", phase=phase):
                cur = _AskableFakeCursor(door_lock_ok=False, alarm_waits=False)
                with mock.patch.object(
                    ride_back,
                    "leaf_and_class",
                    return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                ):
                    ok, term = ride_back.askable(cur, TENANT_A, CARD_A, at=phase)
                self.assertEqual((ok, term), (False, "door_busy"))
                self.assertFalse(
                    any("FROM spine.intake_overflow" in sql for sql, _ in cur.executed),
                    "must fail closed immediately without querying overflow when door lock busy",
                )

        # 3. Positive control: no waiting alarm & door lock acquired -> (True, None)
        cur_ok = _AskableFakeCursor(door_lock_ok=True, alarm_waits=False)
        with (
            mock.patch.object(
                ride_back,
                "leaf_and_class",
                return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
            ),
            mock.patch.object(
                ride_back,
                "_signed_audience",
                return_value=(("member-54y-1",), (), ()),
            ),
            mock.patch.object(
                ride_back,
                "_consent_why",
                return_value={("member-54y-1", "sms"): (PHONE_A, None)},
            ),
        ):
            self.assertEqual(
                ride_back.askable(cur_ok, TENANT_A, CARD_A, at="approve"),
                (True, None),
            )

        # 4. CrossTenantStr rejected before any SQL.
        cur_bad = _AskableFakeCursor()
        with self.assertRaises(ValueError):
            ride_back.askable(
                cur_bad, _CrossTenantStr(TENANT_B, TENANT_A), CARD_A, at="approve"
            )
        self.assertEqual(cur_bad.executed, [])

        # 5. [P1-1]: FlippingPhase str subclass rejected by exact type(at) is str.
        cur_phase = _AskableFakeCursor()
        with self.assertRaises(ValueError):
            ride_back.askable(cur_phase, TENANT_A, CARD_A, at=_FlippingPhase())

        # 6. [P0-2]: askable() enforces session tenancy strictly BEFORE card_id/at/secondary checks.
        cur_wrong = _AskableFakeCursor()
        cur_wrong.execute = lambda sql, params=(): (
            cur_wrong.executed.append((sql, tuple(params)))
            or setattr(cur_wrong, "_rows", [(TENANT_B,)])
        )
        with self.assertRaises(ValueError) as wrong_ctx:
            ride_back.askable(cur_wrong, TENANT_A, "not-a-uuid", at="bogus")
        self.assertIn("session's tenant", str(wrong_ctx.exception))
        self.assertEqual(cur_wrong.executed, [("SELECT spine.current_tenant()", ())])

    def test_attestation_refusal_fails_closed_on_waiting_alarm_and_door_busy(self):
        """[P0-1]: attestation_refusal() must never fall open on waiting_alarm or door_busy."""
        for term in ("waiting_alarm", "door_busy"):
            with self.subTest(term=term):
                cur = mock.MagicMock()
                cur.fetchone.return_value = (TENANT_A,)
                with (
                    mock.patch.object(ride_back, "_escalation_open", return_value=False),
                    mock.patch.object(ride_back, "newest_ask", return_value=None),
                    mock.patch.object(ride_back, "askable", return_value=(False, term)),
                ):
                    refusal = ride_back.attestation_refusal(cur, TENANT_A, CARD_A)
                self.assertIsNotNone(refusal)
                self.assertIn(term, refusal)

        # Control: an ordinary non-askable reason (e.g. number_unmatched) still returns None.
        cur_ok = mock.MagicMock()
        cur_ok.fetchone.return_value = (TENANT_A,)
        with (
            mock.patch.object(ride_back, "_escalation_open", return_value=False),
            mock.patch.object(ride_back, "newest_ask", return_value=None),
            mock.patch.object(ride_back, "askable", return_value=(False, "number_unmatched")),
        ):
            self.assertIsNone(ride_back.attestation_refusal(cur_ok, TENANT_A, CARD_A))

    def test_ride_back_entrypoints_reject_cross_tenant_str_before_sql(self):
        """[P0-2]: every ride_back entrypoint rejects CrossTenantStr before any SQL."""
        evil = _CrossTenantStr(TENANT_B, TENANT_A)

        class _NoSqlConn:
            def cursor(self):
                raise AssertionError("cursor must not open for CrossTenantStr")

            def transaction(self):
                raise AssertionError("transaction must not open for CrossTenantStr")

            def execute(self, *_a, **_kw):
                raise AssertionError("SQL must not run for CrossTenantStr")

        conn = _NoSqlConn()
        with self.assertRaises(ValueError):
            ride_back.approve(
                conn, tenant_id=evil, card_id=CARD_A, approver_ref="dean-rivera", reason="ok"
            )
        # Ruling 140 (#3302): approve() validates tenant_id before SQL, and validates
        # card_id strictly after session tenancy + active non-shield operator checks
        # with zero card/tenant/write SQL.
        class _ActiveOpConn:
            def __init__(self):
                self.executed: list[str] = []

            @contextmanager
            def transaction(self):
                yield

            def cursor(self):
                conn_ref = self

                class _Cur:
                    def __init__(self):
                        self._one = None

                    def __enter__(self):
                        return self

                    def __exit__(self, *_a):
                        return False

                    def execute(self, sql, _params=None):
                        compact = " ".join(sql.split())
                        conn_ref.executed.append(compact)
                        upper = compact.upper()
                        if compact == "SELECT spine.current_tenant()":
                            self._one = (TENANT_A,)
                        elif upper == "SHOW TRANSACTION_ISOLATION":
                            self._one = ("read committed",)
                        elif "FROM SPINE.OPERATORS" in upper:
                            self._one = (True,)
                        elif "LOCK TABLE SPINE.OPERATOR_ROLES" in upper:
                            self._one = None
                        elif "FROM SPINE.OPERATOR_ROLES" in upper:
                            self._one = (False,)
                        else:
                            raise AssertionError(
                                f"card/tenant/write SQL must not run for CrossTenantStr card_id: {compact}"
                            )

                    def fetchone(self):
                        return self._one

                return _Cur()

        op_conn = _ActiveOpConn()
        with self.assertRaises(ValueError):
            ride_back.approve(
                op_conn, tenant_id=TENANT_A, card_id=evil, approver_ref="dean-rivera", reason="ok"
            )
        self.assertTrue(
            any("FROM spine.operators" in q for q in op_conn.executed),
            op_conn.executed,
        )
        self.assertFalse(
            any("spine.cards" in q or "spine.tenants" in q for q in op_conn.executed),
            op_conn.executed,
        )
        with self.assertRaises(ValueError):
            ride_back.answer(conn, tenant_id=evil, token=TOKEN_A, word="no")
        with self.assertRaises(ValueError):
            ride_back.page(conn, tenant_id=evil, token=TOKEN_A)
        with self.assertRaises(ValueError):
            ride_back.send_due(
                conn, tenant_id=evil, adapter=mock.MagicMock(wire="fictional"), claimant="w", limit=1
            )
        with self.assertRaises(ValueError):
            ride_back.housekeep(conn, tenant_id=evil)
        with self.assertRaises(ValueError):
            ride_back._asks_in(conn, evil, ("approved",))
        with self.assertRaises(ValueError):
            ride_back._count_answered_no(conn, evil, {})
        with self.assertRaises(ValueError):
            ride_back.terminal_close_candidates(conn, evil)
        with self.assertRaises(ValueError):
            ride_back.terminal_close_belt(conn, evil, None)
        with self.assertRaises(ValueError):
            ride_back.receivable(conn, evil, ASK_A)
        with self.assertRaises(ValueError):
            ride_back.attestation_refusal(conn, evil, CARD_A)

    def test_waiting_alarm_state_wraps_autocommit_idle_in_transaction_and_reuses_intrans(self):
        """Round 3 [P1-1] + #3662: both autocommit=True+IDLE and autocommit=False+IDLE
        open conn.transaction() around two-statement _an_alarm_waits (preventing
        implicit INTRANS + advisory xact lock leaks); INTRANS reuses caller's transaction."""

        def _make_cursor(autocommit: bool, status: TransactionStatus):
            events: list[str] = []

            class _TxConn:
                def __init__(self):
                    self.autocommit = autocommit
                    self.info = SimpleNamespace(transaction_status=status)

                @contextmanager
                def transaction(self):
                    events.append("tx_enter")
                    self.info.transaction_status = TransactionStatus.INTRANS
                    try:
                        yield
                    finally:
                        self.info.transaction_status = status
                        events.append("tx_exit")

            cur = _AskableFakeCursor(door_lock_ok=True, alarm_waits=True)
            cur.connection = _TxConn()
            orig_exec = cur.execute

            def _tracked_exec(sql, params=()):
                if "pg_try_advisory_xact_lock_shared" in sql:
                    events.append("lock_stmt")
                elif "FROM spine.intake_overflow" in sql:
                    events.append("overflow_stmt")
                return orig_exec(sql, params)

            cur.execute = _tracked_exec
            return cur, events

        # 1. autocommit=True & IDLE -> wraps both statements inside conn.transaction().
        cur_auto, ev_auto = _make_cursor(True, TransactionStatus.IDLE)
        self.assertTrue(ride_back._waiting_alarm_state(cur_auto, TENANT_A, CARD_A))
        self.assertEqual(ev_auto, ["tx_enter", "lock_stmt", "overflow_stmt", "tx_exit"])

        # 2. autocommit=True & INTRANS -> stays in caller's open transaction (no extra tx).
        cur_in, ev_in = _make_cursor(True, TransactionStatus.INTRANS)
        self.assertTrue(ride_back._waiting_alarm_state(cur_in, TENANT_A, CARD_A))
        self.assertEqual(ev_in, ["lock_stmt", "overflow_stmt"])

        # 3. autocommit=False & IDLE -> wraps both statements inside conn.transaction() (#3662)
        #    so no implicit INTRANS or shared advisory xact lock leaks back to caller.
        cur_noauto, ev_noauto = _make_cursor(False, TransactionStatus.IDLE)
        self.assertTrue(ride_back._waiting_alarm_state(cur_noauto, TENANT_A, CARD_A))
        self.assertEqual(ev_noauto, ["tx_enter", "lock_stmt", "overflow_stmt", "tx_exit"])

    def test_checked_and_withdraw_handle_waiting_alarm_vs_door_busy(self):
        ask = self._make_ask(state="approved")

        # waiting_alarm -> _checked withdraws with not_askable:waiting_alarm; _withdraw withdraws
        ended = []
        with (
            mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
            mock.patch.object(ride_back, "askable", return_value=(False, "waiting_alarm")),
            mock.patch.object(
                ride_back,
                "_end",
                side_effect=lambda _c, _t, aid, st, why: ended.append((aid, st, why)),
            ),
        ):
            self.assertEqual(
                ride_back._checked(mock.MagicMock(), mock.MagicMock(), TENANT_A, ASK_A),
                "withdrawn",
            )
        self.assertEqual(ended, [(ASK_A, "withdrawn", "not_askable:waiting_alarm")])

        # door_busy -> _checked defers ("door_busy") WITHOUT withdrawing!
        ended_busy = []
        with (
            mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
            mock.patch.object(ride_back, "askable", return_value=(False, "door_busy")),
            mock.patch.object(
                ride_back,
                "_end",
                side_effect=lambda _c, _t, aid, st, why: ended_busy.append((aid, st, why)),
            ),
        ):
            self.assertEqual(
                ride_back._checked(mock.MagicMock(), mock.MagicMock(), TENANT_A, ASK_A),
                "door_busy",
            )
        self.assertEqual(ended_busy, [])

        # _withdraw pass 4a on door_busy -> defers without withdrawing!
        conn = mock.MagicMock()
        report_busy: dict = {}
        with (
            mock.patch.object(ride_back, "_asks_in", return_value=[ASK_A]),
            mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
            mock.patch.object(ride_back, "askable", return_value=(False, "door_busy")),
            mock.patch.object(
                ride_back,
                "_end",
                side_effect=lambda _c, _t, aid, st, why: ended_busy.append((aid, st, why)),
            ),
        ):
            ride_back._withdraw(conn, TENANT_A, report_busy)
        self.assertEqual(report_busy, {})
        self.assertEqual(ended_busy, [])

    def test_answer_yes_refused_on_waiting_alarm_while_no_remains_receivable(self):
        live_ask = self._make_ask(state="sent")
        digest = ride_back._hash(ride_back.SMS.replace("{place}", PLACE))
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest),
            (digest,),
        ]

        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "_lock", return_value=dict(live_ask)),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE),
            mock.patch.object(ride_back, "askable", return_value=(False, "waiting_alarm")),
            mock.patch.object(ride_back, "commit_action") as commit_mock,
        ):
            self.assertFalse(
                ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="yes")
            )
            commit_mock.assert_not_called()

        # NO only asks receivable, never askable, so a reporter can still report work failed!
        cur2 = conn.cursor.return_value.__enter__.return_value
        cur2.fetchone.side_effect = [
            (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest),
            (digest,),
            (NOW,),
            (0,),
        ]
        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "_lock", return_value=dict(live_ask)),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE),
            mock.patch.object(ride_back, "askable", side_effect=AssertionError("NO must not call askable")),
            mock.patch.object(ride_back, "commit_action") as commit_no,
        ):
            self.assertTrue(
                ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="no")
            )
            commit_no.assert_called_once()

    def test_yes_answers_waiting_for_the_door_hold_no_thread_and_no_connection(self):
        """More people wait than the server has threads (40); every try has
        given its connection back, and another door still answers."""
        waiting = 60
        opened, closed = [], []

        @contextmanager
        def counted_conn():
            opened.append(1)
            try:
                yield mock.MagicMock()
            finally:
                closed.append(1)

        async def crowd():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api.app),
                base_url="http://example.edu",
            ) as client:
                presses = [asyncio.create_task(client.post(f"/n/{TOKEN_A}/yes"))
                           for _ in range(waiting)]
                try:
                    async with asyncio.timeout(10):
                        while len(closed) < waiting:
                            await asyncio.sleep(0.01)
                        return (await client.get("/healthz")).status_code
                except TimeoutError:
                    return "no answer"
                finally:
                    for press in presses:
                        press.cancel()
                    await asyncio.gather(*presses, return_exceptions=True)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(api, "_conn", counted_conn),
            mock.patch.object(api, "_RIDE_BACK_PAUSES", (0, 30)),
            mock.patch.object(ride_back, "answer", return_value=None),
        ):
            health = asyncio.run(crowd())
        self.assertEqual((health, len(opened), len(closed)), (200, waiting, waiting))

    def test_a_yes_waits_a_second_for_the_door_not_only_a_few_tries(self):
        """RED if the tries follow each other at once: all of them would meet
        the same report being saved."""
        waited = []

        async def sleep(seconds):
            waited.append(seconds)

        async def press():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api.app),
                base_url="http://example.edu",
            ) as client:
                return (await client.post(f"/n/{TOKEN_A}/yes")).status_code

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(api, "_conn", lambda: nullcontext(mock.MagicMock())),
            mock.patch.object(api, "asyncio", mock.Mock(sleep=sleep)),
            mock.patch.object(ride_back, "answer",
                              side_effect=lambda *_, **__: sum(waited) >= 1 or None),
        ):
            self.assertEqual(asyncio.run(press()), 200)


# ═══════════════════════════════════════════════════════════════════════════
# 3. #3388 — packages/spine/operations/alert_port.py
# ═══════════════════════════════════════════════════════════════════════════

class AlertPort3388OfflineTests(unittest.TestCase):
    def test_validate_receipt_rejects_always_eq_str_and_missing_message_keys(self):
        msg = _sample_message()
        receiver_id = "fictional-receiver-54y"
        forged_receipt = {
            "boundary": alert_port.BOUNDARY,
            "receiver_id": "attacker-receiver",
            "message_id": "attacker-msg",
            "episode_id": "attacker-ep",
            "payload_sha256": "0" * 64,
            "receipt_id": "rcpt-54y-valid",
        }
        reply = {"outcome": "accepted", "receipt": forged_receipt}

        # AlwaysEqStr in receiver_id must NEVER forge acceptance.
        res_recv = alert_port.validate_receipt(reply, msg, _AlwaysEqStr(receiver_id))
        self.assertEqual(res_recv.kind, "unknown")
        self.assertIsNone(res_recv.receipt)

        # AlwaysEqStr in message['message_id'] or message['episode_id'] must NEVER forge acceptance.
        for field in ("message_id", "episode_id"):
            with self.subTest(always_eq_field=field):
                bad_msg = {**msg, field: _AlwaysEqStr(msg[field])}
                good_rcpt = _valid_receipt(msg, receiver_id=receiver_id)
                good_rcpt[field] = "forged-value"
                res = alert_port.validate_receipt(
                    {"outcome": "accepted", "receipt": good_rcpt},
                    bad_msg,
                    receiver_id,
                )
                self.assertEqual(res.kind, "unknown")
                self.assertIsNone(res.receipt)

        # AlwaysEqStr in receipt value or key must NEVER forge acceptance.
        good_rcpt = _valid_receipt(msg, receiver_id=receiver_id)
        for field in ("boundary", "receiver_id", "message_id", "episode_id", "payload_sha256", "receipt_id"):
            with self.subTest(receipt_subclass_field=field):
                spoofed = {**good_rcpt, field: _AlwaysEqStr(good_rcpt[field])}
                res = alert_port.validate_receipt(
                    {"outcome": "accepted", "receipt": spoofed},
                    msg,
                    receiver_id,
                )
                self.assertEqual(res.kind, "unknown")
                self.assertIsNone(res.receipt)

        # Subclass key inside reply or receipt must be rejected.
        bad_key_reply = {_SubStr("outcome"): "accepted", "receipt": good_rcpt}
        self.assertEqual(
            alert_port.validate_receipt(bad_key_reply, msg, receiver_id).kind,
            "unknown",
        )
        bad_key_rcpt = {**good_rcpt}
        del bad_key_rcpt["receipt_id"]
        bad_key_rcpt[_SubStr("receipt_id")] = "rcpt-54y-valid"
        self.assertEqual(
            alert_port.validate_receipt({"outcome": "accepted", "receipt": bad_key_rcpt}, msg, receiver_id).kind,
            "unknown",
        )

        # Missing required keys or non-exact dict message fails closed (no uncaught KeyError).
        for bad_msg in ({}, {"message_id": "m1"}, {"episode_id": "e1"}, _SubDict(msg), None, ["m1"]):
            with self.subTest(bad_msg=repr(bad_msg)):
                res = alert_port.validate_receipt(reply, bad_msg, receiver_id)
                self.assertEqual(res.kind, "unknown")
                self.assertIsNone(res.receipt)

    def test_fictional_local_port_validates_timeout_keys_and_single_canonical_digest(self):
        # 1. Invalid timeout values refused cleanly at __init__.
        bad_timeouts = (
            True,
            False,
            0,
            -1,
            0.0,
            -0.5,
            float("nan"),
            float("inf"),
            float("-inf"),
            1e308,
            10**20,
            _SubInt(1),
            _SubFloat(1.0),
            "1.0",
            None,
        )
        for bad_t in bad_timeouts:
            with self.subTest(bad_timeout=repr(bad_t)):
                with self.assertRaises(ValueError):
                    alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", "recv-54y", bad_t)

        # Invalid receiver_id / path (including lone surrogates [P2-2]) refused cleanly at __init__.
        for bad_recv in (
            _AlwaysEqStr("recv-54y"),
            _SubStr("recv-54y"),
            "",
            "recv-\ud800-54y",
            "recv-\udfff-54y",
            123,
            None,
        ):
            with self.subTest(bad_receiver_id=repr(bad_recv)):
                with self.assertRaises(ValueError):
                    alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", bad_recv, 1.0)
        for bad_path in (
            _SubStr("/tmp/x.sock"),
            "",
            "/tmp/bad\x00.sock",
            "/tmp/bad\ud800.sock",
            "/tmp/bad\udfff.sock",
            None,
        ):
            with self.subTest(bad_path=repr(bad_path)):
                with self.assertRaises(ValueError):
                    alert_port.FictionalLocalPort(bad_path, "recv-54y", 1.0)

        # Post-init mutated surrogate receiver_id or path fails closed in submit() & validate_receipt().
        port_surr = alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", "recv-54y", 1.0)
        port_surr.receiver_id = "recv-\ud800-54y"
        with mock.patch.object(alert_port.socket, "socket", side_effect=AssertionError("must not open socket")):
            self.assertEqual(port_surr.submit(_sample_message()).kind, "unknown")
        port_surr2 = alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", "recv-54y", 1.0)
        port_surr2.path = "/tmp/bad\ud800.sock"
        with mock.patch.object(alert_port.socket, "socket", side_effect=AssertionError("must not open socket")):
            self.assertEqual(port_surr2.submit(_sample_message()).kind, "unknown")
        self.assertEqual(
            alert_port.validate_receipt(
                {"outcome": "accepted", "receipt": _valid_receipt(_sample_message(), receiver_id="recv-54y")},
                _sample_message(),
                "recv-\ud800-54y",
            ).kind,
            "unknown",
        )

        # 2. Post-init mutated timeout / receiver_id / missing message keys fail closed (no OverflowError/KeyError).
        port = alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", "recv-54y", 1.0)
        port.timeout = 1e308
        with mock.patch.object(alert_port.socket, "socket", side_effect=AssertionError("must not open socket")):
            res_ovf = port.submit(_sample_message())
        self.assertEqual(res_ovf.kind, "unknown")
        self.assertIsNone(res_ovf.receipt)

        port2 = alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", "recv-54y", 1.0)
        for bad_msg in ({}, {"message_id": "m1"}, {"episode_id": "e1"}, _SubDict(_sample_message()), None):
            with self.subTest(submit_bad_msg=repr(bad_msg)):
                with mock.patch.object(alert_port.socket, "socket", side_effect=AssertionError("must not open socket")):
                    res = port2.submit(bad_msg)
                self.assertEqual(res.kind, "unknown")
                self.assertIsNone(res.receipt)

        # 3. Single canonical() call & TOCTOU immunity against mid-flight message mutation.
        msg = _sample_message()
        receiver_id = "fictional-receiver-54y"
        client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
        wrapper = _SocketPairConnector(client)

        def _serve_and_mutate():
            try:
                buf = bytearray()
                server.settimeout(2.0)
                while b"\n" not in buf:
                    chunk = server.recv(4096)
                    if not chunk:
                        break
                    buf.extend(chunk)
                wire_bytes = bytes(buf.partition(b"\n")[0])
                # Mutate caller's dict AFTER wire bytes were sent — double-canonical TOCTOU!
                msg["reason"] = "mutated_after_send"
                msg["message_id"] = "mutated-msg-id"
                sent_digest = hashlib.sha256(wire_bytes).hexdigest()
                # Reply carries the EXACT digest & message_id of the sent wire bytes.
                receipt = {
                    "boundary": alert_port.BOUNDARY,
                    "receiver_id": receiver_id,
                    "message_id": "msg-54y-fictional-1",
                    "episode_id": "ep-54y-fictional-1",
                    "payload_sha256": sent_digest,
                    "receipt_id": "rcpt-54y-single-pass",
                }
                frame = (json.dumps({"outcome": "accepted", "receipt": receipt}) + "\n").encode("utf-8")
                server.sendall(frame)
            finally:
                server.close()

        thread = threading.Thread(target=_serve_and_mutate, daemon=True)
        thread.start()
        real_canonical = alert_port.canonical
        canonical_calls = []

        def _counting_canonical(v):
            canonical_calls.append(1)
            return real_canonical(v)

        try:
            live_port = alert_port.FictionalLocalPort("/tmp/fictional-54y.sock", receiver_id, 2.0)
            with (
                mock.patch.object(alert_port.socket, "socket", return_value=wrapper),
                mock.patch.object(alert_port, "canonical", side_effect=_counting_canonical),
            ):
                outcome = live_port.submit(msg)
        finally:
            thread.join(timeout=2.0)

        self.assertEqual(len(canonical_calls), 1, "submit() must call canonical() exactly once")
        self.assertEqual(outcome.kind, "accepted")
        self.assertEqual(outcome.receipt["message_id"], "msg-54y-fictional-1")

    def test_canonical_and_payload_digest_enforce_symmetry_with_loads_strict_json(self):
        # 1. Lone UTF-16 surrogates rejected in top-level str, dict key, dict value, and nested list.
        surrogate_cases = (
            "\ud800",
            "\udfff",
            {"bad": "ok\ud800end"},
            {"\udc00": "val"},
            {"nested": ["fine", {"deep": "\ud83d"}]},
        )
        for bad in surrogate_cases:
            with self.subTest(surrogate=repr(bad)):
                with self.assertRaises(ValueError):
                    alert_port.canonical(bad)
                with self.assertRaises(ValueError):
                    alert_port.payload_digest(bad)

        # Valid astral Unicode scalar round-trips cleanly.
        astral = {"emoji": "\U0001f600", "nested": [1, True, None, 1.5]}
        encoded = alert_port.canonical(astral)
        self.assertEqual(alert_port.loads_strict_json(encoded), astral)

        # 2. Non-exact container/scalar subclasses, tuples, non-str keys, non-finite floats rejected.
        invalid_values = (
            ("sub_dict", _SubDict({"a": 1})),
            ("sub_list", _SubList([1, 2])),
            ("tuple", (1, 2)),
            ("nested_tuple", {"a": (1, 2)}),
            ("sub_str_val", {"a": _SubStr("ok")}),
            ("sub_str_key", {_SubStr("a"): 1}),
            ("int_key", {1: "a"}),
            ("bool_key", {True: "a"}),
            ("none_key", {None: "a"}),
            ("sub_int", {"a": _SubInt(1)}),
            ("sub_float", {"a": _SubFloat(1.5)}),
            ("nan", {"a": float("nan")}),
            ("inf", {"a": float("inf")}),
            ("neg_inf", {"a": float("-inf")}),
            ("oversized_int", {"a": 10**4300}),
            ("oversized_neg_int", {"a": -(10**4300)}),
            ("bytes_val", {"a": b"raw"}),
        )
        for label, bad in invalid_values:
            with self.subTest(invalid=label):
                with self.assertRaises(ValueError):
                    alert_port.canonical(bad)

        # 3. Cycles rejected cleanly with ValueError (never RecursionError).
        cyclic_list: list = []
        cyclic_list.append(cyclic_list)
        with self.assertRaises(ValueError):
            alert_port.canonical(cyclic_list)

        cyclic_dict: dict = {}
        cyclic_dict["self"] = cyclic_dict
        with self.assertRaises(ValueError):
            alert_port.canonical(cyclic_dict)

        # 4. Nesting depth symmetry: 64 accepted, 65 rejected (even empty innermost).
        at_limit: list = []
        cur_l = at_limit
        for _ in range(alert_port.MAX_JSON_DEPTH - 1):
            nxt: list = []
            cur_l.append(nxt)
            cur_l = nxt
        at_limit_json = alert_port.canonical(at_limit)
        self.assertEqual(alert_port.loads_strict_json(at_limit_json), at_limit)

        over_limit: list = [at_limit]
        with self.assertRaises(ValueError):
            alert_port.canonical(over_limit)

        # 5. Exponential shared-reference DAG rejected in bounded time.
        dag: list = [1]
        for _ in range(25):
            dag = [dag, dag]
        with self.assertRaises(ValueError):
            alert_port.canonical(dag)

    def test_loads_strict_json_rejects_bytes_and_bytearray_subclass_hijack(self):
        _HijackBytes.hijacked = False
        _HijackByteArray.hijacked = False

        with self.assertRaises(ValueError):
            alert_port.loads_strict_json(_HijackBytes(b'{"outcome":"refused"}'))
        self.assertFalse(_HijackBytes.hijacked, "__bytes__() on bytes subclass must never run")

        with self.assertRaises(ValueError):
            alert_port.loads_strict_json(_HijackByteArray(b'{"outcome":"refused"}'))
        self.assertFalse(_HijackByteArray.hijacked, "__bytes__() on bytearray subclass must never run")

        with self.assertRaises(ValueError):
            alert_port.loads_strict_json(_SubStr('{"ok":true}'))

        # Positive controls: exact bytes, exact bytearray, exact str succeed.
        self.assertEqual(alert_port.loads_strict_json(b'{"ok":true}'), {"ok": True})
        self.assertEqual(alert_port.loads_strict_json(bytearray(b'{"ok":true}')), {"ok": True})
        self.assertEqual(alert_port.loads_strict_json('{"ok":true}'), {"ok": True})


if __name__ == "__main__":
    unittest.main()
