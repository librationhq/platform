"""Zero-DB regression tests for issue #2703: route/apply.py staging payload guards.

Guards two defects in `packages/spine/route/apply.py`:
  1. Permanent campus proof-export bricking (`_MAX_PAYLOAD_DEPTH = 128` exceeded
     the `MAX_DEPTH = 100` limit enforced by both `packages/spine/proof/verify.py`
     and `verifier/verify_libration_export.py` over the exported bundle root
     `{"events": [{"payload": ...}]}`, where `payload` sits at depth 4).
  2. Exponential shared-DAG amplification and memory/size DoS in
     `_materialize_json_dict()`, which tracked only active DFS ancestors with no
     materialized node/element or serialized byte budget.

Zero-DB by design (does not import `db_util`).
"""
from __future__ import annotations

import contextlib
import json
import resource
import time
import unittest
from unittest import mock

from packages.spine.proof import verify as proof_verify
from packages.spine.route import apply as apply_mod
from packages.spine.route.apply import (
    _materialize_json_dict,
    _prepare_staged_payload,
    commit_action,
)
from packages.spine.statespec.model import Base, CardState
from verifier import verify_libration_export as cli_verifier


TENANT = "00000000-0000-4000-8000-000000002703"
CARD = "00000000-0000-4000-8000-00000000c703"
ACTOR = {"type": "system_job", "ref": "route.resolve"}
HUMAN_ACTOR = {"type": "human", "ref": "dean-rivera"}

# Generous CI-safe wall-clock ceiling (in seconds) proving O(budget) rejection
# rather than exponential expansion (k=28 has 536,870,911 expanded nodes).
_DAG_REJECT_MAX_SECONDS = 0.5


def _marks():
    """The wall clock, this thread's CPU seconds, and how often it gave the CPU up by itself (None where the system does not say)."""
    thread = getattr(resource, "RUSAGE_THREAD", None)
    return (time.perf_counter(), time.thread_time(),
            None if thread is None else resource.getrusage(thread).ru_nvcsw)


def _waits_are_counted():
    """Whether this system's count can be trusted: a short sleep has to move it. Where it stands still, every wait would pass."""
    before = _marks()[2]
    time.sleep(0.001)
    return before is not None and _marks()[2] > before


def _seconds_since(start):
    """Seconds on the wall since `start`, with one exception: where the thread never gave the CPU up by itself, the machine
    took the rest, and its CPU seconds are the answer. A wait that sleeps or blocks gives the CPU up and counts in full. A
    loop that only asks again and again does not: with a CPU to itself its seconds are CPU seconds, on a shared one it can pass."""
    wall, cpu, gave_up = (None if b is None else b - a for a, b in zip(start, _marks()))
    return cpu if gave_up == 0 and _waits_are_counted() else wall


class _FakeCursor:
    """Minimal cursor double answering `_real_state`, `assert_session_tenant`,
    and the waiting-alarm lock/read queries while recording every SQL write."""

    def __init__(self, state: CardState):
        self.state = state
        self.writes: list[tuple[str, object]] = []
        self._result = None
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        if (
            norm == "SELECT spine.current_tenant()"
            or norm.startswith("SELECT current_setting('app.tenant_id'")
        ):
            self._result = (TENANT,)
        elif norm.startswith("SELECT base, resolve, protect, overlay"):
            s = self.state
            self._result = (
                s.base.value,
                s.resolve.value,
                s.protect.value,
                s.overlay.value,
                s.prior_terminal.value if s.prior_terminal else None,
                s.stale_pending,
            )
        elif norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._result = [
                (i, a.value) for i, a in enumerate(self.state.audiences)
            ]
        elif norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._result = [
                (n.state.value, n.audience) for n in self.state.notices
            ]
        elif norm.startswith(
            "SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"
        ):
            self._result = (self.state.stale_pending,)
        elif norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._result = (True,)
        elif norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._result = (False,)
        else:
            self.writes.append((norm, params))
            self.rowcount = 1
            self._result = None

    def fetchone(self):
        return self._result

    def fetchall(self):
        return list(self._result) if self._result is not None else []


class _FakeConn:
    def __init__(self, state: CardState):
        self.cur = _FakeCursor(state)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


def _nested_payload(total_depth: int, kind: str, *, with_leaf: bool = True) -> dict:
    """Build a top-level dict payload whose deepest container is at `total_depth`
    (counting the root payload dict itself as depth 1)."""
    assert total_depth >= 1
    if total_depth == 1:
        return {"leaf": "ok", "_actor": dict(ACTOR)} if with_leaf else {}

    inner_levels = total_depth - 1
    if kind == "dict":
        cur: object = {"leaf": "ok"} if with_leaf else {}
        for _ in range(inner_levels - 1):
            cur = {"n": cur}
        return {"root": cur, "_actor": dict(ACTOR)}
    if kind == "list":
        cur = ["ok"] if with_leaf else []
        for _ in range(inner_levels - 1):
            cur = [cur]
        return {"root": cur, "_actor": dict(ACTOR)}
    if kind == "tuple":
        cur = ("ok",) if with_leaf else ()
        for _ in range(inner_levels - 1):
            cur = (cur,)
        return {"root": cur, "_actor": dict(ACTOR)}
    if kind == "mixed":
        cur = {"leaf": "ok"} if with_leaf else {}
        for i in range(inner_levels - 1):
            mode = i % 3
            if mode == 0:
                cur = [cur]
            elif mode == 1:
                cur = {"n": cur}
            else:
                cur = (cur,)
        return {"root": cur, "_actor": dict(ACTOR)}
    raise AssertionError(f"unknown kind: {kind!r}")


def _export_bundle(payload: dict) -> dict:
    """Minimal export-bundle shape matching `proof/export.py` (payload at depth 4)."""
    return {
        "format_version": proof_verify.FORMAT_VERSION,
        "events": [
            {
                "event_id": "00000000-0000-4000-8000-00000000e703",
                "tenant_id": TENANT,
                "seq": 1,
                "card_id": CARD,
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "route.resolve",
                "payload": payload,
            }
        ],
        "card_merkle": [],
        "checkpoints": [],
    }


def _binary_dag(k: int, kind: str) -> dict:
    """Build an acyclic shared binary DAG of height `k` (~2^(k+1)-1 expanded nodes,
    depth `k + 2`)."""
    if kind == "list":
        node: object = []
        for _ in range(k):
            node = [node, node]
    elif kind == "dict":
        node = {}
        for _ in range(k):
            node = {"l": node, "r": node}
    elif kind == "tuple":
        node = ()
        for _ in range(k):
            node = (node, node)
    elif kind == "mixed":
        node = "leaf"
        for i in range(k):
            mode = i % 3
            if mode == 0:
                node = [node, node]
            elif mode == 1:
                node = {"l": node, "r": node}
            else:
                node = (node, node)
    else:
        raise AssertionError(f"unknown kind: {kind!r}")
    return {"dag": node, "_actor": dict(ACTOR)}


class _SubDict(dict):
    pass


class _SubList(list):
    pass


class _SubStr(str):
    pass


class _SubInt(int):
    pass


class _SubFloat(float):
    pass


class Issue2703DepthCompatibilityTest(unittest.TestCase):
    """Defect 1: Every payload accepted by `_prepare_staged_payload()` must pass
    BOTH `proof.verify._too_deep` and `verifier.verify_libration_export.too_deep`."""

    def _assert_commit_rejected_before_write(self, payload):
        conn = _FakeConn(CardState(base=Base.TRIAGED))
        with mock.patch.object(
            apply_mod, "_write", wraps=apply_mod._write
        ) as write_spy:
            with self.assertRaises(ValueError):
                commit_action(conn, TENANT, CARD, "routing_success", payload)
            write_spy.assert_not_called()
        self.assertEqual(conn.cur.writes, [])

    def test_max_payload_depth_fits_inside_both_export_verifiers(self):
        # Export bundle wraps payload at depth 4 (`bundle` -> `events` ->
        # `event` -> `payload`), so container depth in bundle is `depth + 3`.
        self.assertEqual(proof_verify.MAX_DEPTH, cli_verifier.MAX_DEPTH)
        self.assertGreater(apply_mod._MAX_PAYLOAD_DEPTH, 0)
        self.assertLessEqual(
            apply_mod._MAX_PAYLOAD_DEPTH + 3,
            proof_verify.MAX_DEPTH,
        )
        self.assertLessEqual(
            apply_mod._MAX_PAYLOAD_DEPTH + 3,
            cli_verifier.MAX_DEPTH,
        )

    def test_previously_bricking_depths_98_to_128_are_rejected_before_write(self):
        for depth in (98, 100, 110, 128):
            payload = _nested_payload(depth, "dict", with_leaf=True)
            bundle = _export_bundle(payload)
            # Confirm these depths genuinely brick BOTH export verifiers.
            self.assertTrue(proof_verify._too_deep(bundle))
            self.assertTrue(cli_verifier.too_deep(bundle))
            with self.subTest(depth=depth):
                with self.assertRaises(ValueError):
                    _prepare_staged_payload("route.resolved", payload)
                self._assert_commit_rejected_before_write(payload)

    def test_exact_depth_limit_accepted_and_passes_both_export_verifiers(self):
        limit = apply_mod._MAX_PAYLOAD_DEPTH
        for kind in ("dict", "list", "tuple", "mixed"):
            for with_leaf in (False, True):
                payload = _nested_payload(limit, kind, with_leaf=with_leaf)
                with self.subTest(kind=kind, with_leaf=with_leaf):
                    materialized = _materialize_json_dict(payload)
                    encoded = _prepare_staged_payload("route.resolved", payload)
                    decoded = json.loads(encoded)
                    self.assertEqual(decoded, materialized)

                    # Minimal and full export shapes must pass BOTH verifiers.
                    for shape in (
                        {"events": [{"payload": materialized}]},
                        {"events": [{"payload": decoded}]},
                        _export_bundle(decoded),
                    ):
                        self.assertFalse(proof_verify._too_deep(shape))
                        self.assertFalse(cli_verifier.too_deep(shape))

                    conn = _FakeConn(CardState(base=Base.TRIAGED))
                    after = commit_action(
                        conn, TENANT, CARD, "routing_success", payload
                    )
                    self.assertEqual(after.base, Base.ACTIVE)
                    self.assertEqual(len(conn.cur.writes), 2)

    def test_depth_limit_plus_one_rejected_before_write(self):
        over = apply_mod._MAX_PAYLOAD_DEPTH + 1
        for kind in ("dict", "list", "tuple", "mixed"):
            for with_leaf in (False, True):
                payload = _nested_payload(over, kind, with_leaf=with_leaf)
                with self.subTest(kind=kind, with_leaf=with_leaf):
                    with self.assertRaises(ValueError):
                        _materialize_json_dict(payload)
                    with self.assertRaises(ValueError):
                        _prepare_staged_payload("route.resolved", payload)
                    self._assert_commit_rejected_before_write(payload)

    def test_callable_payload_over_depth_rejected_before_write(self):
        over = apply_mod._MAX_PAYLOAD_DEPTH + 1
        self._assert_commit_rejected_before_write(
            lambda _before: _nested_payload(over, "dict", with_leaf=True)
        )


class Issue2703DagAndResourceBudgetTest(unittest.TestCase):
    """Defect 2: Shared-DAG amplification and memory/size DoS must raise
    `ValueError` in milliseconds with zero writes."""

    def _assert_commit_rejected_before_write(self, payload):
        conn = _FakeConn(CardState(base=Base.TRIAGED))
        with mock.patch.object(
            apply_mod, "_write", wraps=apply_mod._write
        ) as write_spy:
            with self.assertRaises(ValueError):
                commit_action(conn, TENANT, CARD, "routing_success", payload)
            write_spy.assert_not_called()
        self.assertEqual(conn.cur.writes, [])

    def test_k18_shared_binary_dags_rejected_quickly_before_write(self):
        for kind in ("list", "dict", "tuple", "mixed"):
            payload = _binary_dag(18, kind)
            with self.subTest(k=18, kind=kind):
                t0 = _marks()
                with self.assertRaises(ValueError):
                    _prepare_staged_payload("route.resolved", payload)
                elapsed = _seconds_since(t0)
                self.assertLess(
                    elapsed,
                    _DAG_REJECT_MAX_SECONDS,
                    f"k=18 {kind} DAG took {elapsed:.3f}s",
                )
                self._assert_commit_rejected_before_write(payload)

    def test_k28_shared_binary_dags_rejected_quickly_before_write(self):
        for kind in ("list", "dict", "tuple", "mixed"):
            payload = _binary_dag(28, kind)
            with self.subTest(k=28, kind=kind):
                t0 = _marks()
                with self.assertRaises(ValueError):
                    _prepare_staged_payload("route.resolved", payload)
                elapsed = _seconds_since(t0)
                self.assertLess(
                    elapsed,
                    _DAG_REJECT_MAX_SECONDS,
                    f"k=28 {kind} DAG took {elapsed:.3f}s",
                )
                self._assert_commit_rejected_before_write(payload)

    def test_high_fanout_shallow_dag_rejected_quickly(self):
        leaf = [0] * 100
        lvl2 = [leaf] * 100
        lvl3 = [lvl2] * 100
        lvl4 = [lvl3] * 100
        payload = {"dag": lvl4, "_actor": dict(ACTOR)}

        t0 = _marks()
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", payload)
        elapsed = _seconds_since(t0)
        self.assertLess(elapsed, _DAG_REJECT_MAX_SECONDS)
        self._assert_commit_rejected_before_write(payload)

    def test_exact_node_budget_boundary(self):
        max_nodes = apply_mod._MAX_PAYLOAD_NODES
        self.assertGreaterEqual(max_nodes, 1000)

        # Count: root (1) + "items" list (1) + N scalar items = N + 2 nodes.
        at_limit = {"items": [0] * (max_nodes - 2)}
        encoded = _prepare_staged_payload("route.resolved", at_limit)
        decoded = json.loads(encoded)
        self.assertEqual(len(decoded["items"]), max_nodes - 2)
        self.assertFalse(
            proof_verify._too_deep({"events": [{"payload": decoded}]})
        )
        self.assertFalse(
            cli_verifier.too_deep({"events": [{"payload": decoded}]})
        )

        over_limit = {"items": [0] * (max_nodes - 1)}
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", over_limit)
        self._assert_commit_rejected_before_write(over_limit)

    def test_shared_string_memory_amplification_rejected_quickly(self):
        # Only ~200 nodes, yet ~40 MB when serialized without a byte budget.
        big = "a" * 200_000
        payload = {"items": [big] * 200, "_actor": dict(ACTOR)}

        t0 = _marks()
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", payload)
        elapsed = _seconds_since(t0)
        self.assertLess(elapsed, _DAG_REJECT_MAX_SECONDS)
        self._assert_commit_rejected_before_write(payload)

    def test_unicode_escape_expansion_and_oversized_string_rejected(self):
        max_bytes = apply_mod._MAX_PAYLOAD_BYTES
        # Single ASCII string exceeding byte cap.
        oversized = {"note": "x" * max_bytes, "_actor": dict(ACTOR)}
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", oversized)
        self._assert_commit_rejected_before_write(oversized)

        # Non-BMP characters expand to 12 ASCII bytes each (`\ud83d\ude00`)
        # under `json.dumps(..., ensure_ascii=True)`.
        count = (max_bytes // 12) + 100
        escaped_bomb = {"note": "\U0001f600" * count, "_actor": dict(ACTOR)}
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", escaped_bomb)
        self._assert_commit_rejected_before_write(escaped_bomb)

    def test_exact_byte_budget_boundary(self):
        max_bytes = apply_mod._MAX_PAYLOAD_BYTES
        # `{"a": "<filler>"}` has length 2 + 3 + 2 + (len(filler) + 2) = len + 9.
        filler_len = max_bytes - 9
        at_limit = {"a": "x" * filler_len}
        encoded = _prepare_staged_payload("route.resolved", at_limit)
        self.assertEqual(len(encoded), max_bytes)

        over_limit = {"a": "x" * (filler_len + 1)}
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", over_limit)
        self._assert_commit_rejected_before_write(over_limit)

    def test_oversized_and_amplified_integers_rejected_before_write(self):
        # Exceeds Python's 4300-digit int stringification ceiling.
        huge_int_payload = {"n": 10**5000, "_actor": dict(ACTOR)}
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", huge_int_payload)
        self._assert_commit_rejected_before_write(huge_int_payload)

        # Under 4300 digits individually, but repeated to exceed byte budget.
        big_int = 10**4000
        amplified_ints = {"nums": [big_int] * 300, "_actor": dict(ACTOR)}
        t0 = _marks()
        with self.assertRaises(ValueError):
            _prepare_staged_payload("route.resolved", amplified_ints)
        self.assertLess(_seconds_since(t0), _DAG_REJECT_MAX_SECONDS)
        self._assert_commit_rejected_before_write(amplified_ints)

    def test_small_lawful_shared_dag_and_sibling_invariants_preserved(self):
        # Small shared references remain lawful and materialize independently.
        shared_list = ["asset-1", ("nested", 2, -0.0, 3.5, True, False, None)]
        shared_dict = {"seat": "facilities@example.edu", "phone": "+12015550142"}
        payload = {
            "a": shared_list,
            "b": shared_list,
            "d1": shared_dict,
            "d2": shared_dict,
            "label": "caf\u00e9",
            "_actor": dict(HUMAN_ACTOR),
        }
        mat = _materialize_json_dict(payload)
        self.assertIsNot(mat["a"], mat["b"])
        self.assertIsNot(mat["d1"], mat["d2"])
        self.assertEqual(mat["a"], mat["b"])
        self.assertEqual(mat["d1"], mat["d2"])

        encoded = _prepare_staged_payload("report.dispositioned", payload)
        decoded = json.loads(encoded)
        self.assertEqual(decoded["a"], decoded["b"])
        self.assertFalse(proof_verify._too_deep(_export_bundle(decoded)))
        self.assertFalse(cli_verifier.too_deep(_export_bundle(decoded)))

        # Sibling #2601 invariants stay intact.
        cyclic: dict = {"_actor": dict(ACTOR)}
        cyclic["self"] = cyclic
        bad_cases = [
            ("nan", {"x": float("nan"), "_actor": dict(ACTOR)}),
            ("pos_inf", {"x": float("inf"), "_actor": dict(ACTOR)}),
            ("neg_inf", {"x": float("-inf"), "_actor": dict(ACTOR)}),
            ("nul_val", {"x": "a\x00b", "_actor": dict(ACTOR)}),
            ("nul_key", {"a\x00b": "ok", "_actor": dict(ACTOR)}),
            ("surrogate_val", {"x": "\ud800", "_actor": dict(ACTOR)}),
            ("surrogate_key", {"\udfff": "ok", "_actor": dict(ACTOR)}),
            ("non_str_key", {1: "ok", "_actor": dict(ACTOR)}),
            ("sub_dict", {"x": _SubDict({"k": 1}), "_actor": dict(ACTOR)}),
            ("sub_list", {"x": _SubList([1]), "_actor": dict(ACTOR)}),
            ("sub_str", {"x": _SubStr("ok"), "_actor": dict(ACTOR)}),
            ("sub_int", {"x": _SubInt(1), "_actor": dict(ACTOR)}),
            ("sub_float", {"x": _SubFloat(1.0), "_actor": dict(ACTOR)}),
            ("cycle", cyclic),
        ]
        for label, bad in bad_cases:
            with self.subTest(case=label):
                self._assert_commit_rejected_before_write(bad)


if __name__ == "__main__":
    unittest.main()
