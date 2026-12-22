"""Fail-first zero-DB witness for #2098: W6-3 `implicated_refs` monotonicity in `route/apply.py::_write`.

`spine.cards.implicated_refs` holds the W6-3 existence-scoping shield for elevated cards.
Once a duty seat is implicated on a card, re-routing or any subsequent `commit_action`
call MUST NEVER wipe `implicated_refs` with `[]`, shrink it to a newer subset, or drop
existing refs on concurrent updates. It must monotonically union, strip NULL/blank
entries, deduplicate, and preserve deterministic ordering at the SQL layer.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.route.apply import _write, commit_action  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    Base, CardState, Overlay, Protect, Resolve)

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000209"


def _eval_implicated_refs_sql(sql: str, existing, incoming):
    """Emulate PostgreSQL's evaluation of `_write`'s `implicated_refs = ...` expression.

    Supports both the buggy `COALESCE(%s, implicated_refs)` (which fails these tests on
    purpose on the unpatched base) and the fixed SQL-level monotonic array union.
    """
    normalized_sql = " ".join(sql.split())
    if "implicated_refs = COALESCE(%s, implicated_refs)" in normalized_sql:
        # Exact PostgreSQL COALESCE semantics: non-NULL `[]` wipes `existing`;
        # non-NULL `['op_c']` overwrites `['op_a', 'op_b']`.
        return existing if incoming is None else incoming

    has_union = all(
        token in normalized_sql
        for token in (
            "implicated_refs = COALESCE(",
            "NULLIF(",
            "ARRAY(",
            "FROM unnest(COALESCE(implicated_refs, ARRAY[]::text[])) AS u(raw_ref) WHERE u.raw_ref IS NOT NULL",
            "UNION",
            "FROM unnest(COALESCE(%s::text[], ARRAY[]::text[])) AS v(raw_ref) WHERE v.raw_ref IS NOT NULL AND btrim(v.raw_ref) <> ''",
            'ORDER BY',
            'COLLATE "C"',
            "ARRAY[]::text[])",
            ", implicated_refs)",
        )
    )
    if not has_union:
        raise AssertionError(f"unexpected implicated_refs SQL shape: {normalized_sql}")

    # Exact PostgreSQL semantics for the two-branch UNION:
    # - ALL non-NULL elements from OLD.implicated_refs are preserved verbatim
    #   (required by Migration 0160's `cards_monotonic_state_guard` trigger).
    # - Incoming `%s::text[]` filters out NULL and blank (`btrim(...) = ''`).
    existing_kept = [
        r for r in (existing or ())
        if r is not None and isinstance(r, str)
    ]
    incoming_kept = [
        r for r in (incoming or ())
        if r is not None and isinstance(r, str) and r.strip() != ""
    ]
    cleaned = sorted(set(existing_kept) | set(incoming_kept))
    return cleaned if cleaned else existing


class _FakeCardStore:
    """In-memory connection/cursor driving `commit_action` through its public entry."""

    def __init__(self, *, base="triaged", implicated_refs=None):
        self.state = (base, "none", "none", "none", None)
        self.implicated_refs = (
            list(implicated_refs) if isinstance(implicated_refs, list)
            else implicated_refs
        )
        self.rowcount = 0
        self.rows = []
        self.updates = []
        self.events = []

    @contextlib.contextmanager
    def transaction(self):
        yield

    @contextlib.contextmanager
    def cursor(self):
        yield self

    def execute(self, sql, params=None):
        self.rows = []
        if sql.startswith("SELECT spine.current_tenant()"):
            self.rows = [(TENANT,)]
        elif sql.startswith("SELECT base, resolve, protect, overlay"):
            self.rows = [self.state + (False,)]
        elif sql.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
            self.rows = []
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
        elif sql.startswith("UPDATE spine.cards SET base"):
            self.updates.append((sql, params))
            self.state = params[:5]
            self.implicated_refs = _eval_implicated_refs_sql(
                sql, self.implicated_refs, params[5]
            )
            self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.events.append((params[2], json.loads(params[3])))
            self.rowcount = 1
        else:
            raise AssertionError(f"unexpected statement: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


class ImplicatedRefsMonotonicityUnitTest(unittest.TestCase):
    """Fail-first unit and SQL-contract witnesses for W6-3 `implicated_refs`."""

    def _ratify(self, store, implicated_refs, *, literal="claim.ratified"):
        return commit_action(
            store, TENANT, CARD, "operator_ratify",
            {"_actor": {"type": "system_job", "ref": "route.witness"}},
            expect_base="triaged", implicated_refs=implicated_refs,
            literal=literal,
        )

    def test_empty_list_never_wipes_existing_implicated_refs(self):
        store = _FakeCardStore(implicated_refs=["op_a", "op_b"])
        self._ratify(store, implicated_refs=[])
        self.assertEqual(
            store.implicated_refs, ["op_a", "op_b"],
            "passing implicated_refs=[] wiped existing W6-3 implicated_refs",
        )

    def test_new_chain_unions_instead_of_shrinking_or_overwriting(self):
        store = _FakeCardStore(implicated_refs=["op_a", "op_b"])
        self._ratify(store, implicated_refs=["op_c"])
        self.assertEqual(
            store.implicated_refs, ["op_a", "op_b", "op_c"],
            "re-routing overwrote existing W6-3 implicated_refs instead of unioning",
        )

    def test_subset_never_shrinks_existing_implicated_refs(self):
        store = _FakeCardStore(implicated_refs=["op_a", "op_b"])
        self._ratify(store, implicated_refs=["op_a"])
        self.assertEqual(
            store.implicated_refs, ["op_a", "op_b"],
            "re-routing with a subset shrank existing W6-3 implicated_refs",
        )

    def test_none_preserves_existing_implicated_refs(self):
        store = _FakeCardStore(implicated_refs=["op_a"])
        self._ratify(store, implicated_refs=None)
        self.assertEqual(store.implicated_refs, ["op_a"])

    def test_null_column_with_empty_list_or_only_nulls_stays_null(self):
        for incoming in (None, [], [None], ["", "   ", "\u200b"]):
            with self.subTest(incoming=incoming):
                store = _FakeCardStore(implicated_refs=None)
                self._ratify(store, implicated_refs=incoming)
                self.assertIsNone(
                    store.implicated_refs,
                    f"NULL implicated_refs turned into {store.implicated_refs!r} for {incoming!r}",
                )

    def test_deduplicates_strips_null_and_blank_and_orders_deterministically(self):
        for initial in (None, []):
            with self.subTest(initial=initial):
                store = _FakeCardStore(implicated_refs=initial)
                self._ratify(
                    store,
                    implicated_refs=["op_b", "op_a", "op_a", None, "", "   ", "\u200b"],
                )
                self.assertEqual(store.implicated_refs, ["op_a", "op_b"])

    def test_accepts_non_list_iterables_and_refuses_bare_string_or_non_str(self):
        class _StrSub(str):
            pass

        store = _FakeCardStore(implicated_refs=["op_a"])
        self._ratify(store, implicated_refs=("op_c", "op_b"))
        self.assertEqual(store.implicated_refs, ["op_a", "op_b", "op_c"])

        for bad in (
            "op_a",
            b"op_a",
            bytearray(b"op_a"),
            memoryview(b"op_a"),
            {"op_a": 1},
            [123],
            [_StrSub("op_a")],
        ):
            with self.subTest(bad=type(bad).__name__):
                bad_store = _FakeCardStore(implicated_refs=["op_a"])
                with self.assertRaises(TypeError):
                    self._ratify(bad_store, implicated_refs=bad)
                self.assertEqual(bad_store.implicated_refs, ["op_a"])
                self.assertEqual(bad_store.updates, [])

        for bad_val in (["op_a\x00evil"], ["op_\ud800bad"]):
            with self.subTest(bad_val=bad_val):
                bad_store = _FakeCardStore(implicated_refs=["op_a"])
                with self.assertRaises(ValueError):
                    self._ratify(bad_store, implicated_refs=bad_val)
                self.assertEqual(bad_store.implicated_refs, ["op_a"])
                self.assertEqual(bad_store.updates, [])

    def test_preserves_existing_blank_strings_verbatim_for_migration_0160(self):
        """Migration 0160 (`cards_monotonic_state_guard`) requires every non-NULL
        element in OLD.implicated_refs (including '' or '   ') to remain in
        NEW.implicated_refs, while filtering blanks from incoming refs only."""
        store = _FakeCardStore(implicated_refs=["op_a", "   "])
        self._ratify(store, implicated_refs=None)
        self.assertEqual(store.implicated_refs, ["   ", "op_a"])

        self._ratify(store, implicated_refs=["op_b", "", "   "], literal="claim.reratified")
        self.assertEqual(store.implicated_refs, ["   ", "op_a", "op_b"])

    def test_sql_performs_atomic_db_level_union_not_coalesce_overwrite(self):
        store = _FakeCardStore(implicated_refs=["op_a", "op_b"])
        before = CardState(base=Base.TRIAGED, resolve=Resolve.NONE,
                           protect=Protect.NONE, overlay=Overlay.NONE)
        after = CardState(base=Base.ROUTING_EXCEPTION, resolve=Resolve.NONE,
                          protect=Protect.NONE, overlay=Overlay.NONE)
        _write(store, TENANT, CARD, "routing_exception", before, after,
               ["op_c"], 0)
        self.assertEqual(len(store.updates), 1)
        sql, params = store.updates[0]
        compact = " ".join(sql.split())
        self.assertNotIn(
            "implicated_refs = COALESCE(%s, implicated_refs)", compact,
            "_write still uses destructive COALESCE(%s, implicated_refs)",
        )
        self.assertRegex(
            compact,
            re.compile(
                r"FROM unnest\(COALESCE\(implicated_refs,\s*ARRAY\[\]::text\[\]\)\) AS u\(raw_ref\)\s*"
                r"WHERE u\.raw_ref IS NOT NULL\s+UNION\s+"
                r"SELECT v\.raw_ref AS ref FROM unnest\(COALESCE\(%s::text\[\],\s*ARRAY\[\]::text\[\]\)\) AS v\(raw_ref\)\s*"
                r"WHERE v\.raw_ref IS NOT NULL AND btrim\(v\.raw_ref\) <> ''"
            ),
            "_write must preserve all non-NULL OLD implicated_refs verbatim and filter blanks only on incoming refs",
        )
        self.assertIn('COLLATE "C"', compact)
        self.assertEqual(params[5], ["op_c"])
        self.assertEqual(store.implicated_refs, ["op_a", "op_b", "op_c"])


if __name__ == "__main__":
    unittest.main()
