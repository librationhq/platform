"""Zero-DB contract tests pinning fold_staging/_resolve_verification_source
against proof/verify.py::_verify_leaf_sources (and the standalone CLI verifier).

Every invariant enforced by `_verify_leaf_sources()` must be enforced BEFORE
`fold_staging()` seals a row into immutable `spine.events`. A row that violates
any `_verify_leaf_sources()` invariant would permanently brick every subsequent
proof export of the campus as `RED [source]`.

Fictional data only (`example.edu`, synthetic UUIDs, synthetic slugs).
"""
from __future__ import annotations

import copy
import json
import pathlib
import re
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from runpy import run_path

from packages.spine.proof.verify import _verify_leaf_sources
from packages.spine.store.fold import (
    _Refused,
    _resolve_verification_source,
    fold_staging,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
STANDALONE_VERIFIER = REPO_ROOT / "verifier" / "verify_libration_export.py"

TENANT_A = "00000000-0000-4000-8000-00000000a001"
TENANT_B = "00000000-0000-4000-8000-00000000a002"
CARD_A = "00000000-0000-4000-8000-00000000c001"
CARD_B = "00000000-0000-4000-8000-00000000c002"
BASE_TIME = datetime(2026, 9, 15, 12, 0, 0, tzinfo=timezone.utc)
HUMAN_ACTOR = {"type": "human", "ref": "dean-rivera"}
SYSTEM_ACTOR = {"type": "system_job", "ref": "worker.routing"}


def _pg_jsonb_extract_text(payload, key: str) -> str | None:
    """Reproduce PostgreSQL's `payload->>key` text coercion semantics."""
    if not isinstance(payload, dict) or key not in payload:
        return None
    val = payload[key]
    if val is None:
        return None
    if isinstance(val, str):
        return val
    return json.dumps(val)


def _pg_jsonb_typeof(val) -> str | None:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "boolean"
    if isinstance(val, (int, float)):
        return "number"
    if isinstance(val, str):
        return "string"
    if isinstance(val, list):
        return "array"
    if isinstance(val, dict):
        return "object"
    return None


class _FakeSpineStore:
    """In-memory relational model of the four spine tables `fold_staging` uses,
    with real per-transaction savepoints and PostgreSQL JSONB `->>` semantics."""

    def __init__(self, *, clock: datetime = BASE_TIME):
        self.clock = clock
        self.chain_state: dict[str, list] = {}
        self.staging: list[dict] = []
        self.events: list[dict] = []
        self.quarantine: list[dict] = []
        self._seq_counter = 0
        self._uuid_counter = 0

    def _next_uuid(self) -> str:
        self._uuid_counter += 1
        return f"00000000-0000-4000-8000-{self._uuid_counter:012x}"

    def stage(
        self,
        tenant_id: str,
        card_id: str | None,
        literal: str,
        payload: dict,
        *,
        created_at: datetime | None = None,
        staging_id: str | None = None,
    ) -> str:
        self._seq_counter += 1
        sid = staging_id or self._next_uuid()
        ts = created_at if created_at is not None else (
            BASE_TIME + timedelta(seconds=self._seq_counter)
        )
        self.staging.append({
            "staging_id": sid,
            "tenant_id": tenant_id,
            "card_id": card_id,
            "literal": literal,
            "payload": copy.deepcopy(payload),
            "created_at": ts,
            "staging_seq": self._seq_counter,
            "folded": False,
        })
        return sid

    def seed_sealed_event(
        self,
        *,
        tenant_id: str,
        card_id: str | None,
        seq: int,
        literal: str,
        actor_type: str,
        actor_ref: str,
        payload,
        event_id: str | None = None,
    ) -> str:
        """Insert a pre-existing sealed event directly (e.g. a legacy/corrupt row)."""
        eid = event_id or self._next_uuid()
        self.events.append({
            "event_id": eid,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": copy.deepcopy(payload),
            "canonical_bytes": b"",
            "prev_hash": None,
            "row_hash": b"\x00" * 32,
        })
        state = self.chain_state.setdefault(tenant_id, [0, None])
        if isinstance(seq, int) and seq > state[0]:
            state[0] = seq
            state[1] = b"\x00" * 32
        return eid

    def snapshot(self):
        return (
            copy.deepcopy(self.chain_state),
            copy.deepcopy(self.staging),
            copy.deepcopy(self.events),
            copy.deepcopy(self.quarantine),
        )

    def restore(self, snap) -> None:
        self.chain_state, self.staging, self.events, self.quarantine = snap

    def events_for_verifier(self, tenant_id: str | None = None) -> list[dict]:
        rows = [
            e for e in self.events
            if tenant_id is None or e["tenant_id"] == tenant_id
        ]
        rows.sort(key=lambda e: e["seq"])
        return [
            {
                "seq": e["seq"],
                "tenant_id": e["tenant_id"],
                "card_id": e["card_id"],
                "literal": e["literal"],
                "actor_type": e["actor_type"],
                "actor_ref": e["actor_ref"],
                "payload": copy.deepcopy(e["payload"]),
            }
            for e in rows
        ]


class _FakeCursor:
    def __init__(self, store: _FakeSpineStore):
        self._store = store
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        if not self._rows:
            return None
        return self._rows.pop(0)

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._rows = []

        if q.startswith("INSERT INTO spine.chain_state"):
            (tenant_id,) = params
            self._store.chain_state.setdefault(tenant_id, [0, None])
            return

        if q.startswith("SELECT head_seq, head_hash FROM spine.chain_state"):
            (tenant_id,) = params
            head_seq, head_hash = self._store.chain_state[tenant_id]
            self._rows = [(head_seq, head_hash)]
            return

        if q.startswith("UPDATE spine.chain_state SET head_seq = %s, head_hash = %s"):
            head_seq, head_hash, tenant_id = params
            self._store.chain_state[tenant_id] = [head_seq, head_hash]
            return

        if q.startswith("SELECT staging_id, card_id, literal, payload FROM spine.event_staging"):
            (tenant_id,) = params
            due = [
                r for r in self._store.staging
                if r["tenant_id"] == tenant_id
                and not r["folded"]
                and r["created_at"] <= self._store.clock
            ]
            due.sort(key=lambda r: (r["created_at"], r["staging_seq"]))
            self._rows = [
                (r["staging_id"], r["card_id"], r["literal"], copy.deepcopy(r["payload"]))
                for r in due
            ]
            return

        if q.startswith("INSERT INTO spine.events"):
            (
                event_id, tenant_id, seq, card_id, literal,
                actor_type, actor_ref, payload_json, canonical, prev, row_hash,
            ) = params
            eid = event_id if event_id is not None else self._store._next_uuid()
            self._store.events.append({
                "event_id": eid,
                "tenant_id": tenant_id,
                "seq": seq,
                "card_id": card_id,
                "literal": literal,
                "actor_type": actor_type,
                "actor_ref": actor_ref,
                "payload": json.loads(payload_json),
                "canonical_bytes": canonical,
                "prev_hash": prev,
                "row_hash": row_hash,
            })
            return

        if q.startswith("UPDATE spine.event_staging SET folded = true"):
            tenant_id, staging_id = params
            for r in self._store.staging:
                if r["tenant_id"] == tenant_id and r["staging_id"] == staging_id:
                    r["folded"] = True
            return

        if q.startswith("INSERT INTO spine.staging_quarantine"):
            tenant_id, staging_row_json, reason = params
            self._store.quarantine.append({
                "tenant_id": tenant_id,
                "staging_row": json.loads(staging_row_json),
                "reason": reason,
            })
            return

        if q.startswith("SELECT ") and " FROM spine.events WHERE " in q:
            self._execute_events_select(q, params)
            return

        raise AssertionError(f"Unrecognized SQL in fake cursor: {q!r}")

    def _execute_events_select(self, q: str, params) -> None:
        head, _, where_tail = q.partition(" FROM spine.events WHERE ")
        select_expr = head[len("SELECT "):].strip()
        limit = None
        if " LIMIT " in where_tail:
            where_part, _, lim_str = where_tail.partition(" LIMIT ")
            limit = int(lim_str.strip())
        else:
            where_part = where_tail

        clauses = [c.strip() for c in where_part.split(" AND ")]
        p_idx = 0
        predicates = []

        for clause in clauses:
            if clause == "event_id = %s":
                val = params[p_idx]; p_idx += 1
                predicates.append(lambda e, v=val: v is not None and e["event_id"] == v)
            elif clause == "tenant_id = %s":
                val = params[p_idx]; p_idx += 1
                predicates.append(lambda e, v=val: v is not None and e["tenant_id"] == v)
            elif clause == "card_id = %s":
                val = params[p_idx]; p_idx += 1
                predicates.append(
                    lambda e, v=val: v is not None and e["card_id"] is not None and e["card_id"] == v
                )
            elif clause == "seq > 0":
                predicates.append(lambda e: isinstance(e["seq"], int) and e["seq"] > 0)
            elif clause == "seq < %s":
                val = params[p_idx]; p_idx += 1
                predicates.append(lambda e, v=val: e["seq"] < v)
            elif clause == "seq = %s":
                val = params[p_idx]; p_idx += 1
                predicates.append(lambda e, v=val: v is not None and e["seq"] == v)
            elif clause == "literal = ANY(%s)":
                val = params[p_idx]; p_idx += 1
                predicates.append(lambda e, v=val: e["literal"] in v)
            elif re.fullmatch(r"literal = '([^']+)'", clause):
                lit = clause.split("'")[1]
                predicates.append(lambda e, v=lit: e["literal"] == v)
            elif re.fullmatch(r"actor_type = '([^']+)'", clause):
                atype = clause.split("'")[1]
                predicates.append(lambda e, v=atype: e["actor_type"] == v)
            elif clause == "jsonb_typeof(payload) = 'object'":
                predicates.append(lambda e: _pg_jsonb_typeof(e["payload"]) == "object")
            elif m := re.fullmatch(r"jsonb_typeof\(payload->'([^']+)'\) = 'string'", clause):
                key = m.group(1)
                predicates.append(
                    lambda e, k=key: isinstance(e["payload"], dict)
                    and k in e["payload"]
                    and _pg_jsonb_typeof(e["payload"][k]) == "string"
                )
            elif m := re.fullmatch(r"payload->>'([^']+)' = %s", clause):
                key = m.group(1)
                val = params[p_idx]; p_idx += 1
                val_text = None if val is None else str(val)
                predicates.append(
                    lambda e, k=key, vt=val_text: (
                        vt is not None and _pg_jsonb_extract_text(e["payload"], k) == vt
                    )
                )
            else:
                raise AssertionError(f"Unrecognized WHERE clause: {clause!r}")

        if p_idx != len(params):
            raise AssertionError(f"Parameter count mismatch: consumed {p_idx}, got {len(params)}")

        matched = [e for e in self._store.events if all(p(e) for p in predicates)]
        if limit is not None:
            matched = matched[:limit]

        if select_expr == "seq":
            self._rows = [(e["seq"],) for e in matched]
        elif select_expr == "1":
            self._rows = [(1,) for _ in matched]
        else:
            raise AssertionError(f"Unrecognized SELECT expr: {select_expr!r}")


class _FakeConn:
    def __init__(self, store: _FakeSpineStore):
        self.store = store

    @contextmanager
    def transaction(self):
        snap = self.store.snapshot()
        try:
            yield
        except Exception:
            self.store.restore(snap)
            raise

    def cursor(self):
        return _FakeCursor(self.store)


class FoldVerificationSourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verifiers = {
            "in-process": _verify_leaf_sources,
            "standalone": run_path(str(STANDALONE_VERIFIER))["_verify_leaf_sources"],
        }

    def _new_store(self) -> tuple[_FakeSpineStore, _FakeConn]:
        store = _FakeSpineStore(clock=BASE_TIME + timedelta(hours=1))
        return store, _FakeConn(store)

    def _assert_chain_verifies_green(
        self, store: _FakeSpineStore, *, tenant_id: str = TENANT_A
    ) -> list[str]:
        events = store.events_for_verifier(tenant_id)
        last_lines = []
        for name, verify in self.verifiers.items():
            problem, lines = verify(events)
            self.assertIsNone(
                problem,
                f"{name} verifier rejected sealed chain as RED [source]: {problem}",
            )
            last_lines = lines
        return last_lines

    def _stage_route(
        self,
        store: _FakeSpineStore,
        *,
        tenant_id: str = TENANT_A,
        card_id: str = CARD_A,
        literal: str = "route.resolved",
        leaf: str = "condition.security_hardware",
        run: str = "fictional-run-01",
        actor: dict | None = None,
        created_at: datetime | None = None,
    ) -> str:
        payload = {
            "issue_class": leaf,
            "issue_class_run": run,
            "_actor": actor if actor is not None else dict(SYSTEM_ACTOR),
        }
        return store.stage(tenant_id, card_id, literal, payload, created_at=created_at)

    def _selection_payload(
        self,
        *,
        selection_class: str = "operator_attestation",
        leaf: str = "condition.security_hardware",
        leaf_source: str = "machine",
        run: str = "fictional-run-01",
        version=1,
        source_staging_id: str | None = None,
        leaf_seq=None,
        actor: dict | None = None,
    ) -> dict:
        payload: dict = {
            "class": selection_class,
            "leaf": leaf,
            "leaf_source": leaf_source,
            "issue_class_run": run,
            "leaf_proof_version": version,
            "_actor": actor if actor is not None else dict(HUMAN_ACTOR),
        }
        if source_staging_id is not None:
            payload["_leaf_source_staging_id"] = source_staging_id
        if leaf_seq is not None:
            payload["leaf_seq"] = leaf_seq
        return payload

    def _stage_confirmation(
        self,
        store: _FakeSpineStore,
        *,
        tenant_id: str = TENANT_A,
        card_id: str = CARD_A,
        selection_id: str | None,
        selection_class: str = "operator_attestation",
        leaf: str = "condition.security_hardware",
        include_key: bool = True,
    ) -> str:
        payload: dict = {
            "class": selection_class,
            "leaf": leaf,
            "_actor": dict(HUMAN_ACTOR),
        }
        if include_key:
            payload["_class_selection_staging_id"] = selection_id
        return store.stage(tenant_id, card_id, "verification.confirmed", payload)

    # ── POSITIVE CONTROLS ────────────────────────────────────────────────

    def test_valid_machine_selection_seals_and_verifies_via_staging_id_and_pre_resolved_seq(self):
        for route_literal in ("route.resolved", "route.exception"):
            for selection_class in ("operator_attestation", "reporter_ride_back"):
                for pre_resolved in (False, True):
                    with self.subTest(
                        route_literal=route_literal,
                        selection_class=selection_class,
                        pre_resolved=pre_resolved,
                    ):
                        store, conn = self._new_store()
                        route_sid = self._stage_route(store, literal=route_literal)
                        if pre_resolved:
                            self.assertEqual(
                                fold_staging(conn, tenant_id=TENANT_A),
                                {"sealed": 1, "quarantined": 0},
                            )
                            sel_payload = self._selection_payload(
                                selection_class=selection_class, leaf_seq=1,
                            )
                        else:
                            sel_payload = self._selection_payload(
                                selection_class=selection_class,
                                source_staging_id=route_sid,
                            )
                        sel_sid = store.stage(
                            TENANT_A, CARD_A, "verification.class_selected", sel_payload,
                        )
                        self._stage_confirmation(
                            store,
                            selection_id=sel_sid,
                            selection_class=selection_class,
                        )
                        result = fold_staging(conn, tenant_id=TENANT_A)
                        expected_sealed = 2 if pre_resolved else 3
                        self.assertEqual(
                            result, {"sealed": expected_sealed, "quarantined": 0},
                        )
                        lines = self._assert_chain_verifies_green(store)
                        self.assertEqual(
                            lines,
                            [f"verified source: {selection_class} seq 2 uses routing seq 1"],
                        )
                        sel_event, = [
                            e for e in store.events
                            if e["literal"] == "verification.class_selected"
                        ]
                        conf_event, = [
                            e for e in store.events
                            if e["literal"] == "verification.confirmed"
                        ]
                        self.assertNotIn("_leaf_source_staging_id", sel_event["payload"])
                        self.assertNotIn("_class_selection_staging_id", conf_event["payload"])

    def test_later_other_card_other_tenant_and_quarantined_ratifications_allow_machine_selection(self):
        store, conn = self._new_store()
        # Ratification on another card and another tenant
        store.stage(TENANT_A, CARD_B, "claim.ratified", {
            "issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR),
        })
        store.stage(TENANT_B, CARD_A, "claim.ratified", {
            "issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR),
        })
        # Quarantined (no human actor) ratification on CARD_A must never seal or block
        store.stage(TENANT_A, CARD_A, "claim.ratified", {
            "issue_class": "condition.security_hardware",
        })
        route_sid = self._stage_route(store)
        sel_sid = store.stage(
            TENANT_A, CARD_A, "verification.class_selected",
            self._selection_payload(source_staging_id=route_sid),
        )
        self._stage_confirmation(store, selection_id=sel_sid)
        # Later ratification on CARD_A after the selection
        store.stage(TENANT_A, CARD_A, "claim.ratified", {
            "issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR),
        })
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_B), {"sealed": 1, "quarantined": 0})
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_A), {"sealed": 5, "quarantined": 1})
        lines = self._assert_chain_verifies_green(store)
        self.assertEqual(
            lines,
            ["verified source: operator_attestation seq 3 uses routing seq 2"],
        )

    def test_unmarked_legacy_selection_and_unlinked_confirmation_keep_folding(self):
        store, conn = self._new_store()
        store.stage(TENANT_A, CARD_A, "claim.ratified", {
            "issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR),
        })
        store.stage(TENANT_A, CARD_A, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": "condition.security_hardware",
            "leaf_source": "machine",
            "_actor": {"type": "system_job", "ref": "legacy.worker"},
        })
        self._stage_confirmation(store, selection_id=None, include_key=False)
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_A), {"sealed": 3, "quarantined": 0})
        self._assert_chain_verifies_green(store)

    # ── GAP 1: EARLIER RATIFICATION PRECEDENCE ───────────────────────────

    def test_earlier_ratification_blocks_machine_selection_across_both_paths_and_batches(self):
        for rat_literal in ("claim.ratified", "claim.reratified"):
            for same_batch in (True, False):
                for pre_resolved in (False, True):
                    for rat_payload in (
                        {"issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR)},
                        # Leafless and system-actored ratifications still take precedence
                        {"_actor": {"type": "system_job", "ref": "worker.audit"}},
                    ):
                        with self.subTest(
                            rat_literal=rat_literal,
                            same_batch=same_batch,
                            pre_resolved=pre_resolved,
                            leafless="issue_class" not in rat_payload,
                        ):
                            store, conn = self._new_store()
                            route_sid = self._stage_route(store)
                            if pre_resolved:
                                self.assertEqual(
                                    fold_staging(conn, tenant_id=TENANT_A),
                                    {"sealed": 1, "quarantined": 0},
                                )
                            store.stage(TENANT_A, CARD_A, rat_literal, rat_payload)
                            if not same_batch:
                                res = fold_staging(conn, tenant_id=TENANT_A)
                                self.assertEqual(res["quarantined"], 0)
                            sel_payload = (
                                self._selection_payload(leaf_seq=1)
                                if pre_resolved
                                else self._selection_payload(source_staging_id=route_sid)
                            )
                            sel_sid = store.stage(
                                TENANT_A, CARD_A, "verification.class_selected", sel_payload,
                            )
                            self._stage_confirmation(store, selection_id=sel_sid)
                            res = fold_staging(conn, tenant_id=TENANT_A)
                            self.assertEqual(res["quarantined"], 2, res)
                            self._assert_chain_verifies_green(store)
                            sealed_lits = [e["literal"] for e in store.events]
                            self.assertNotIn("verification.class_selected", sealed_lits)
                            self.assertNotIn("verification.confirmed", sealed_lits)

    # ── GAP 2: PRE-RESOLVED leaf_seq VALIDATION ──────────────────────────

    def test_pre_resolved_leaf_seq_rejects_wrong_card_wrong_tenant_human_route_and_mismatches(self):
        def setup_wrong_tenant(s, c):
            self._stage_route(s, tenant_id=TENANT_B, card_id=CARD_A)
            fold_staging(c, tenant_id=TENANT_B)
            # Advance TENANT_A to head_seq == 1 so class_selected gets seq == 2
            # and reaches the pre-resolved SQL check instead of short-circuiting on seq <= 1.
            s.stage(TENANT_A, CARD_B, "report.received", {
                "channel": "member_web", "tier": "unverified",
                "_actor": dict(HUMAN_ACTOR),
            })
            fold_staging(c, tenant_id=TENANT_A)
            return self._selection_payload(leaf_seq=1)

        cases = [
            ("wrong_card", "the selected routing event does not supply this leaf and run",
             lambda s, c: (
                 self._stage_route(s, card_id=CARD_B),
                 fold_staging(c, tenant_id=TENANT_A),
                 self._selection_payload(leaf_seq=1),
             )[2]),
            ("wrong_tenant", "the selected routing event does not supply this leaf and run",
             setup_wrong_tenant),
            ("human_route_override", "the selected routing event does not supply this leaf and run",
             lambda s, c: (
                 self._stage_route(s, actor=dict(HUMAN_ACTOR)),
                 fold_staging(c, tenant_id=TENANT_A),
                 self._selection_payload(leaf_seq=1),
             )[2]),
            ("non_routing_literal", "the selected routing event does not supply this leaf and run",
             lambda s, c: (
                 s.stage(TENANT_A, CARD_A, "report.received", {
                     "issue_class": "condition.security_hardware",
                     "issue_class_run": "fictional-run-01",
                     "_actor": dict(SYSTEM_ACTOR),
                 }),
                 fold_staging(c, tenant_id=TENANT_A),
                 self._selection_payload(leaf_seq=1),
             )[2]),
            ("wrong_leaf", "the selected routing event does not supply this leaf and run",
             lambda s, c: (
                 self._stage_route(s, leaf="access.entrance"),
                 fold_staging(c, tenant_id=TENANT_A),
                 self._selection_payload(leaf="condition.security_hardware", leaf_seq=1),
             )[2]),
            ("wrong_run", "the selected routing event does not supply this leaf and run",
             lambda s, c: (
                 self._stage_route(s, run="fictional-run-other"),
                 fold_staging(c, tenant_id=TENANT_A),
                 self._selection_payload(run="fictional-run-01", leaf_seq=1),
             )[2]),
            ("missing_seq_at_chain_start", "invalid machine selection or routing link",
             lambda s, c: self._selection_payload(leaf_seq=1)),
        ]
        for name, expected_reason, setup in cases:
            with self.subTest(case=name):
                store, conn = self._new_store()
                sel_payload = setup(store, conn)
                sel_sid = store.stage(
                    TENANT_A, CARD_A, "verification.class_selected", sel_payload,
                )
                self._stage_confirmation(store, selection_id=sel_sid)
                res = fold_staging(conn, tenant_id=TENANT_A)
                self.assertEqual(res, {"sealed": 0, "quarantined": 2})
                self.assertEqual(store.quarantine[0]["reason"], expected_reason)
                self._assert_chain_verifies_green(store)

    def test_staging_id_path_rejects_wrong_card_wrong_tenant_human_route_and_non_routing_literal(self):
        route_payload = {
            "issue_class": "condition.security_hardware",
            "issue_class_run": "fictional-run-01",
        }
        cases = [
            ("wrong_card", dict(
                tenant_id=TENANT_A, card_id=CARD_B, literal="route.resolved",
                actor_type="system_job", actor_ref="worker.routing",
            ), False),
            ("wrong_tenant", dict(
                tenant_id=TENANT_B, card_id=CARD_A, literal="route.resolved",
                actor_type="system_job", actor_ref="worker.routing",
            ), True),
            ("human_route_override", dict(
                tenant_id=TENANT_A, card_id=CARD_A, literal="route.resolved",
                actor_type="human", actor_ref="dean-rivera",
            ), False),
            ("non_routing_literal", dict(
                tenant_id=TENANT_A, card_id=CARD_A, literal="report.received",
                actor_type="system_job", actor_ref="worker.routing",
            ), False),
        ]
        for name, seed_kwargs, advance_tenant_a in cases:
            with self.subTest(case=name):
                store, conn = self._new_store()
                source_eid = store.seed_sealed_event(
                    seq=1, payload=route_payload, **seed_kwargs,
                )
                if advance_tenant_a:
                    # Advance TENANT_A to head_seq == 1 so class_selected gets seq == 2
                    # and executes the staging-id SQL query instead of stopping on seq <= 1.
                    store.seed_sealed_event(
                        tenant_id=TENANT_A,
                        card_id=CARD_B,
                        seq=1,
                        literal="report.received",
                        actor_type="human",
                        actor_ref="dean-rivera",
                        payload={"channel": "member_web", "tier": "unverified"},
                    )
                sel_sid = store.stage(
                    TENANT_A, CARD_A, "verification.class_selected",
                    self._selection_payload(source_staging_id=source_eid),
                )
                self._stage_confirmation(store, selection_id=sel_sid)
                res = fold_staging(conn, tenant_id=TENANT_A)
                self.assertEqual(res, {"sealed": 0, "quarantined": 2})
                self.assertEqual(
                    store.quarantine[0]["reason"],
                    "the selected routing event has not sealed",
                )
                self._assert_chain_verifies_green(store)

    def test_pre_resolved_leaf_seq_rejects_invalid_types_and_bounds(self):
        bad_seqs = [None, 0, -1, 2, 99, True, False, 1.0, "1", [1]]
        for bad_seq in bad_seqs:
            with self.subTest(bad_seq=bad_seq):
                store, conn = self._new_store()
                self._stage_route(store)
                self.assertEqual(
                    fold_staging(conn, tenant_id=TENANT_A),
                    {"sealed": 1, "quarantined": 0},
                )
                payload = self._selection_payload(leaf_seq=1)
                if bad_seq is None:
                    payload.pop("leaf_seq")
                else:
                    payload["leaf_seq"] = bad_seq
                store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                res = fold_staging(conn, tenant_id=TENANT_A)
                self.assertEqual(res, {"sealed": 0, "quarantined": 1})
                self._assert_chain_verifies_green(store)

    # ── GAP 3: leaf_proof_version TYPE AND VALUE ─────────────────────────

    def test_invalid_leaf_proof_version_is_quarantined_on_both_paths(self):
        for bad_version in (0, 2, -1, None, True, False, 1.0, "1", [1]):
            for pre_resolved in (False, True):
                with self.subTest(bad_version=bad_version, pre_resolved=pre_resolved):
                    store, conn = self._new_store()
                    route_sid = self._stage_route(store)
                    if pre_resolved:
                        fold_staging(conn, tenant_id=TENANT_A)
                        payload = self._selection_payload(version=bad_version, leaf_seq=1)
                    else:
                        payload = self._selection_payload(
                            version=bad_version, source_staging_id=route_sid,
                        )
                    store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                    res = fold_staging(conn, tenant_id=TENANT_A)
                    self.assertEqual(res["quarantined"], 1, res)
                    self._assert_chain_verifies_green(store)

    # ── GAP 4: SELECTION CLASS AND leaf_source ───────────────────────────

    def test_invalid_selection_class_or_leaf_source_is_quarantined_on_both_paths(self):
        bad_combos = [
            ("affected_sample", "machine"),
            ("", "machine"),
            (None, "machine"),
            (["operator_attestation"], "machine"),
            ("operator_attestation", "ratified"),
            ("operator_attestation", ""),
            ("operator_attestation", None),
            ("operator_attestation", 1),
            ("reporter_ride_back", "ratified"),
        ]
        for sel_class, leaf_source in bad_combos:
            for pre_resolved in (False, True):
                with self.subTest(
                    sel_class=sel_class, leaf_source=leaf_source, pre_resolved=pre_resolved,
                ):
                    store, conn = self._new_store()
                    route_sid = self._stage_route(store)
                    if pre_resolved:
                        fold_staging(conn, tenant_id=TENANT_A)
                        payload = self._selection_payload(
                            selection_class=sel_class,
                            leaf_source=leaf_source,
                            leaf_seq=1,
                        )
                    else:
                        payload = self._selection_payload(
                            selection_class=sel_class,
                            leaf_source=leaf_source,
                            source_staging_id=route_sid,
                        )
                    store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                    res = fold_staging(conn, tenant_id=TENANT_A)
                    self.assertEqual(res["quarantined"], 1, res)
                    self._assert_chain_verifies_green(store)

    # ── GAP 5: HUMAN ACTOR REQUIRED FOR leaf_proof_version ───────────────

    def test_non_human_actor_is_quarantined_for_leaf_proof_version_on_both_paths(self):
        for pre_resolved in (False, True):
            with self.subTest(pre_resolved=pre_resolved):
                store, conn = self._new_store()
                route_sid = self._stage_route(store)
                if pre_resolved:
                    fold_staging(conn, tenant_id=TENANT_A)
                    payload = self._selection_payload(
                        leaf_seq=1,
                        actor={"type": "system_job", "ref": "worker.verification"},
                    )
                else:
                    payload = self._selection_payload(
                        source_staging_id=route_sid,
                        actor={"type": "system_job", "ref": "worker.verification"},
                    )
                sel_sid = store.stage(
                    TENANT_A, CARD_A, "verification.class_selected", payload,
                )
                self._stage_confirmation(store, selection_id=sel_sid)
                res = fold_staging(conn, tenant_id=TENANT_A)
                self.assertEqual(res["quarantined"], 2, res)
                self._assert_chain_verifies_green(store)

    # ── GAP 6: card_id, leaf, issue_class_run TYPES + PG ->> COERCION ────

    def test_null_card_id_is_quarantined_on_both_paths(self):
        for pre_resolved in (False, True):
            with self.subTest(pre_resolved=pre_resolved):
                store, conn = self._new_store()
                route_sid = self._stage_route(store, card_id=None)
                if pre_resolved:
                    fold_staging(conn, tenant_id=TENANT_A)
                    payload = self._selection_payload(leaf_seq=1)
                else:
                    payload = self._selection_payload(source_staging_id=route_sid)
                store.stage(TENANT_A, None, "verification.class_selected", payload)
                res = fold_staging(conn, tenant_id=TENANT_A)
                self.assertEqual(res["quarantined"], 1, res)
                self.assertEqual(
                    store.quarantine[-1]["reason"],
                    "invalid machine selection or routing link",
                )
                self._assert_chain_verifies_green(store)

    def test_non_string_or_empty_leaf_or_run_is_quarantined_on_both_paths(self):
        bad_values = [None, "", 42, True, ["x"]]
        for field in ("leaf", "issue_class_run"):
            for bad in bad_values:
                for pre_resolved in (False, True):
                    with self.subTest(field=field, bad=bad, pre_resolved=pre_resolved):
                        store, conn = self._new_store()
                        route_sid = self._stage_route(
                            store,
                            leaf=bad if field == "leaf" else "condition.security_hardware",
                            run=bad if field == "issue_class_run" else "fictional-run-01",
                        )
                        if pre_resolved:
                            fold_staging(conn, tenant_id=TENANT_A)
                            payload = self._selection_payload(leaf_seq=1)
                        else:
                            payload = self._selection_payload(source_staging_id=route_sid)
                        payload[field] = bad
                        store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                        res = fold_staging(conn, tenant_id=TENANT_A)
                        self.assertEqual(res["quarantined"], 1, res)
                        self._assert_chain_verifies_green(store)

    def test_pg_jsonb_text_coercion_of_non_string_route_fields_is_refused(self):
        coercion_cases = [
            ("non_string_run_int", {"issue_class": "condition.security_hardware", "issue_class_run": 42},
             "condition.security_hardware", "42"),
            ("non_string_run_bool", {"issue_class": "condition.security_hardware", "issue_class_run": True},
             "condition.security_hardware", "true"),
            ("non_string_leaf_int", {"issue_class": 7, "issue_class_run": "fictional-run-01"},
             "7", "fictional-run-01"),
            ("non_object_route_payload", ["not", "an", "object"],
             "condition.security_hardware", "fictional-run-01"),
        ]
        for name, route_payload, leaf, run in coercion_cases:
            for pre_resolved in (False, True):
                with self.subTest(case=name, pre_resolved=pre_resolved):
                    store, conn = self._new_store()
                    route_eid = store.seed_sealed_event(
                        tenant_id=TENANT_A,
                        card_id=CARD_A,
                        seq=1,
                        literal="route.resolved",
                        actor_type="system_job",
                        actor_ref="worker.routing",
                        payload=route_payload,
                    )
                    if pre_resolved:
                        payload = self._selection_payload(leaf=leaf, run=run, leaf_seq=1)
                    else:
                        payload = self._selection_payload(
                            leaf=leaf, run=run, source_staging_id=route_eid,
                        )
                    store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                    res = fold_staging(conn, tenant_id=TENANT_A)
                    self.assertEqual(res, {"sealed": 0, "quarantined": 1})
                    self._assert_chain_verifies_green(store)

    # ── GAP 7: STAGING LINK & CONFIRMATION EDGE CASES ────────────────────

    def test_staging_link_edge_cases_are_quarantined(self):
        # 1. _leaf_source_staging_id present without leaf_proof_version
        store, conn = self._new_store()
        route_sid = self._stage_route(store)
        payload = self._selection_payload(source_staging_id=route_sid)
        payload.pop("leaf_proof_version")
        store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_A), {"sealed": 1, "quarantined": 1})
        self._assert_chain_verifies_green(store)

        # 2. _leaf_source_staging_id explicitly None, empty, or non-string
        for bad_sid in (None, "", 123):
            with self.subTest(bad_sid=bad_sid):
                store, conn = self._new_store()
                self._stage_route(store)
                payload = self._selection_payload()
                payload["_leaf_source_staging_id"] = bad_sid
                store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
                self.assertEqual(
                    fold_staging(conn, tenant_id=TENANT_A), {"sealed": 1, "quarantined": 1},
                )
                self.assertEqual(
                    store.quarantine[-1]["reason"],
                    "invalid machine selection or routing link",
                )
                self._assert_chain_verifies_green(store)

        # 3. Ambiguous simultaneous _leaf_source_staging_id AND leaf_seq
        store, conn = self._new_store()
        route_sid = self._stage_route(store)
        payload = self._selection_payload(source_staging_id=route_sid, leaf_seq=1)
        store.stage(TENANT_A, CARD_A, "verification.class_selected", payload)
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_A), {"sealed": 1, "quarantined": 1})
        self._assert_chain_verifies_green(store)

        # 4. verification.confirmed with explicit None / empty / non-string selection id
        for bad_sel_id in (None, "", 123):
            with self.subTest(bad_sel_id=bad_sel_id):
                store, conn = self._new_store()
                self._stage_confirmation(store, selection_id=bad_sel_id, include_key=True)
                self.assertEqual(
                    fold_staging(conn, tenant_id=TENANT_A), {"sealed": 0, "quarantined": 1},
                )

        # 5. verification.confirmed with missing/non-string class or leaf, or non-string in sealed selection
        for bad_conf in (
            {"class": "", "leaf": "condition.security_hardware"},
            {"class": 1, "leaf": "condition.security_hardware"},
            {"class": "operator_attestation", "leaf": ""},
            {"class": "operator_attestation", "leaf": 2},
        ):
            with self.subTest(bad_conf=bad_conf):
                store, conn = self._new_store()
                sel_eid = store.seed_sealed_event(
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    seq=1,
                    literal="verification.class_selected",
                    actor_type="human",
                    actor_ref="dean-rivera",
                    payload={"class": str(bad_conf["class"]), "leaf": str(bad_conf["leaf"])},
                )
                store.stage(TENANT_A, CARD_A, "verification.confirmed", {
                    **bad_conf,
                    "_class_selection_staging_id": sel_eid,
                    "_actor": dict(HUMAN_ACTOR),
                })
                self.assertEqual(
                    fold_staging(conn, tenant_id=TENANT_A), {"sealed": 0, "quarantined": 1},
                )

        # 6. verification.confirmed pointing to sealed selection with non-string JSONB class or leaf
        for non_str_case, sealed_payload, conf_kwargs in (
            ("non_string_class", {"class": 99, "leaf": "condition.security_hardware"},
             {"selection_class": "99"}),
            ("non_string_leaf", {"class": "operator_attestation", "leaf": 99},
             {"leaf": "99"}),
        ):
            with self.subTest(case=non_str_case):
                store, conn = self._new_store()
                sel_eid = store.seed_sealed_event(
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    seq=1,
                    literal="verification.class_selected",
                    actor_type="human",
                    actor_ref="dean-rivera",
                    payload=sealed_payload,
                )
                self._stage_confirmation(store, selection_id=sel_eid, **conf_kwargs)
                self.assertEqual(
                    fold_staging(conn, tenant_id=TENANT_A), {"sealed": 0, "quarantined": 1},
                )

        # 7. verification.confirmed with null card_id
        store, conn = self._new_store()
        sel_eid = store.seed_sealed_event(
            tenant_id=TENANT_A,
            card_id=None,
            seq=1,
            literal="verification.class_selected",
            actor_type="human",
            actor_ref="dean-rivera",
            payload={"class": "operator_attestation", "leaf": "condition.security_hardware"},
        )
        self._stage_confirmation(store, card_id=None, selection_id=sel_eid)
        self.assertEqual(fold_staging(conn, tenant_id=TENANT_A), {"sealed": 0, "quarantined": 1})

    # ── DIRECT HELPER BOUNDARIES & POISON ISOLATION ──────────────────────

    def test_direct_resolve_boundaries_for_seq_and_returned_source_seq(self):
        store, conn = self._new_store()
        # Non-int or <= 1 seq on class_selected
        for bad_seq in (0, 1, -2, True, "2", 2.0, None):
            with self.subTest(bad_seq=bad_seq):
                payload = self._selection_payload(leaf_seq=1)
                payload.pop("_actor")
                with conn.cursor() as cur:
                    with self.assertRaises(_Refused):
                        _resolve_verification_source(
                            cur, TENANT_A, CARD_A, "verification.class_selected", payload, bad_seq,
                        )

        # Non-int or <= 1 seq on verification.confirmed
        for bad_seq in (0, 1, True, "2"):
            with self.subTest(confirmed_bad_seq=bad_seq):
                payload = {
                    "class": "operator_attestation",
                    "leaf": "condition.security_hardware",
                    "_class_selection_staging_id": "00000000-0000-4000-8000-00000000f001",
                }
                with conn.cursor() as cur:
                    with self.assertRaises(_Refused):
                        _resolve_verification_source(
                            cur, TENANT_A, CARD_A, "verification.confirmed", payload, bad_seq,
                        )

        # Route at seq 0 (violates 0 < source_seq < seq) on BOTH staging-id and pre-resolved paths
        store0, conn0 = self._new_store()
        route_eid = store0.seed_sealed_event(
            tenant_id=TENANT_A,
            card_id=CARD_A,
            seq=0,
            literal="route.resolved",
            actor_type="system_job",
            actor_ref="worker.routing",
            payload={"issue_class": "condition.security_hardware", "issue_class_run": "fictional-run-01"},
        )
        route_eid_eq = store0.seed_sealed_event(
            tenant_id=TENANT_A,
            card_id=CARD_A,
            seq=2,
            literal="route.resolved",
            actor_type="system_job",
            actor_ref="worker.routing",
            payload={"issue_class": "condition.security_hardware", "issue_class_run": "fictional-run-01"},
        )
        self.assertIsNotNone(route_eid_eq)
        payload0 = self._selection_payload(source_staging_id=route_eid)
        payload0.pop("_actor")
        with conn0.cursor() as cur:
            with self.assertRaises(_Refused) as ctx0:
                _resolve_verification_source(
                    cur, TENANT_A, CARD_A, "verification.class_selected", payload0, 2,
                )
            self.assertEqual(str(ctx0.exception), "the selected routing event has not sealed")
        for bad_bound in (0, 2):
            with self.subTest(preresolved_route_exists_at_bad_bound=bad_bound):
                p_bound = self._selection_payload(leaf_seq=bad_bound)
                p_bound.pop("_actor")
                with conn0.cursor() as cur:
                    with self.assertRaises(_Refused) as ctx_b:
                        _resolve_verification_source(
                            cur, TENANT_A, CARD_A, "verification.class_selected", p_bound, 2,
                        )
                    self.assertEqual(
                        str(ctx_b.exception), "invalid machine selection or routing link",
                    )

        # Sealed class selection at seq 0 must not satisfy verification.confirmed (seq > 0)
        sel_eid_zero = store0.seed_sealed_event(
            tenant_id=TENANT_A,
            card_id=CARD_A,
            seq=0,
            literal="verification.class_selected",
            actor_type="human",
            actor_ref="dean-rivera",
            payload={"class": "operator_attestation", "leaf": "condition.security_hardware"},
        )
        conf_payload_zero = {
            "class": "operator_attestation",
            "leaf": "condition.security_hardware",
            "_class_selection_staging_id": sel_eid_zero,
        }
        with conn0.cursor() as cur:
            with self.assertRaises(_Refused) as ctx_cz:
                _resolve_verification_source(
                    cur, TENANT_A, CARD_A, "verification.confirmed", conf_payload_zero, 2,
                )
            self.assertEqual(
                str(ctx_cz.exception), "the verification class selection has not sealed",
            )

        # Stub cursor returning invalid non-int source_seq (e.g. True or "1")
        for returned in (0, True, "1", 2):
            with self.subTest(returned_source_seq=returned):
                class _StubCursor:
                    def __init__(self):
                        self._calls = 0

                    def execute(self, _sql, _params=()):
                        self._calls += 1

                    def fetchone(self):
                        if self._calls == 1:
                            return None  # no earlier ratification
                        return (returned,)

                p = self._selection_payload(source_staging_id="00000000-0000-4000-8000-00000000f009")
                p.pop("_actor")
                with self.assertRaises(_Refused):
                    _resolve_verification_source(
                        _StubCursor(), TENANT_A, CARD_A, "verification.class_selected", p, 2,
                    )

    def test_refused_row_preserves_original_payload_and_does_not_stall_neighbor_card(self):
        store, conn = self._new_store()
        route_a = self._stage_route(store, card_id=CARD_A)
        store.stage(TENANT_A, CARD_A, "claim.ratified", {
            "issue_class": "condition.security_hardware", "_actor": dict(HUMAN_ACTOR),
        })
        bad_payload = self._selection_payload(source_staging_id=route_a)
        bad_sid = store.stage(TENANT_A, CARD_A, "verification.class_selected", bad_payload)
        self._stage_confirmation(store, card_id=CARD_A, selection_id=bad_sid)

        # Neighbor card in the same batch must still fold and verify cleanly
        route_b = self._stage_route(store, card_id=CARD_B, run="fictional-run-02")
        sel_b = store.stage(
            TENANT_A, CARD_B, "verification.class_selected",
            self._selection_payload(run="fictional-run-02", source_staging_id=route_b),
        )
        self._stage_confirmation(store, card_id=CARD_B, selection_id=sel_b)

        res = fold_staging(conn, tenant_id=TENANT_A)
        self.assertEqual(res, {"sealed": 5, "quarantined": 2})
        self.assertEqual(len(store.quarantine), 2)
        # Original staged payload preserved intact (including _actor and _leaf_source_staging_id)
        self.assertEqual(store.quarantine[0]["staging_row"]["payload"], bad_payload)
        self.assertIn("earlier ratification", store.quarantine[0]["reason"])
        self.assertEqual(
            store.quarantine[1]["reason"],
            "the verification class selection has not sealed",
        )
        lines = self._assert_chain_verifies_green(store)
        self.assertEqual(
            lines,
            ["verified source: operator_attestation seq 4 uses routing seq 3"],
        )


if __name__ == "__main__":
    unittest.main()
