"""Zero-DB regression witnesses for issue #2654: folded human `appeal.answered`
events backed by `spine.events` stay visible and keep escalations closed even
when `_ans.created_at > clock_timestamp()` (0143 monotonic drag or NTP clock
step-back), while unfolded future rows and unbacked `folded = true` rows remain
strictly rejected.

RED-FIRST: before the cure in `packages/spine/escalation.py`, both
`_SEALED_ANSWER_ROW_SQL` and `_SEALED_APPEAL_ANSWER_SQL` enforce an
unconditional `AND _ans.created_at <= clock_timestamp()` without exempting
already-folded chain-backed rows (`_ans.folded`).

Stdlib-only (runs on both Python 3.12 and Python 3.14). Every identity,
campus, and UUID here is fictional.
"""
from __future__ import annotations

import ast
import pathlib
import re
import unittest
from contextlib import nullcontext
from decimal import Decimal
from unittest import mock

from packages.spine import escalation

REPO = pathlib.Path(__file__).resolve().parents[3]
ESCALATION_PATH = REPO / "packages" / "spine" / "escalation.py"

T1 = "00000000-0000-4000-8000-000000000001"
APPEAL_ID = "00000000-0000-4000-8000-000000002654"
CARD_ID = "00000000-0000-4000-8000-000000002655"
SEAT = "ops-lead"


class _RecordingCursor:
    def __init__(self, *, ones=None, alls=None):
        self.calls: list[tuple[str, object]] = []
        self._ones = list(ones or [])
        self._alls = list(alls or [])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))

    def fetchone(self):
        return self._ones.pop(0) if self._ones else None

    def fetchall(self):
        return self._alls.pop(0) if self._alls else []


class _RecordingConn:
    def __init__(self, cur: _RecordingCursor):
        self._cur = cur

    def cursor(self):
        return self._cur

    def transaction(self):
        return nullcontext()


def _normalize_ws(sql: str) -> str:
    return re.sub(r"\s+", " ", sql).strip()


class FoldedSealedAnswerPredicate2654(unittest.TestCase):
    """Contract witnesses for #2654 on `_SEALED_ANSWER_ROW_SQL` and
    `_SEALED_APPEAL_ANSWER_SQL`."""

    def test_both_canonical_predicates_exempt_folded_rows_from_clock_gate(self):
        """Both `_SEALED_ANSWER_ROW_SQL` and `_SEALED_APPEAL_ANSWER_SQL` must
        replace bare `AND _ans.created_at <= clock_timestamp()` with
        `AND (_ans.folded OR _ans.created_at <= clock_timestamp())`."""
        row_pred = escalation._sealed_answer_row_sql("a", "_ans")
        appeal_pred = escalation.sealed_appeal_answer_sql("a")
        unanswered_pred = escalation.appeal_unanswered_sql("a")

        expected_clause = "AND (_ans.folded OR _ans.created_at <= clock_timestamp())"
        for name, sql in (
            ("_sealed_answer_row_sql", row_pred),
            ("sealed_appeal_answer_sql", appeal_pred),
            ("appeal_unanswered_sql", unanswered_pred),
        ):
            norm = _normalize_ws(sql)
            self.assertIn(
                expected_clause,
                norm,
                f"{name} must exempt folded chain-backed answers from the "
                "clock_timestamp() gate (#2654)",
            )
            self.assertNotIn(
                "AND _ans.created_at <= clock_timestamp()",
                norm,
                f"{name} still carries unconditional created_at <= clock_timestamp()",
            )

    def test_row_and_appeal_predicates_stay_100_percent_consistent(self):
        """The `event_staging` WHERE body inside `_SEALED_APPEAL_ANSWER_SQL`
        must be identical to `_SEALED_ANSWER_ROW_SQL` so receipt readers and
        escalation/paging readers can never drift."""
        row_norm = _normalize_ws(escalation._SEALED_ANSWER_ROW_SQL)
        appeal_norm = _normalize_ws(escalation._SEALED_APPEAL_ANSWER_SQL)
        marker = "AND EXISTS (SELECT 1 FROM spine.event_staging _ans WHERE "
        self.assertIn(marker, appeal_norm)
        extracted = appeal_norm.split(marker, 1)[1]
        # Strip the two closing parens of EXISTS(...) and outer (...).
        self.assertTrue(extracted.endswith("))"))
        inner_where = extracted[:-2]
        self.assertEqual(
            inner_where,
            row_norm,
            "_SEALED_APPEAL_ANSWER_SQL's event_staging WHERE body drifted "
            "from _SEALED_ANSWER_ROW_SQL",
        )

    def test_alias_rewriting_preserves_folded_exemption_and_leaves_no_stale_alias(self):
        """Rewriting `(appeal_alias, stage_alias)` rewrites both `_ans.folded`
        and `_ans.created_at <= clock_timestamp()` cleanly with zero leftover
        `_ans` tokens."""
        custom_row = _normalize_ws(escalation._sealed_answer_row_sql("ap", "s"))
        self.assertIn(
            "AND (s.folded OR s.created_at <= clock_timestamp())",
            custom_row,
        )
        self.assertIn("AND isfinite(s.created_at)", custom_row)
        self.assertIn(
            "AND (NOT s.folded OR EXISTS (SELECT 1 FROM spine.events s_ev",
            custom_row,
        )
        self.assertNotIn("_ans", custom_row)

        custom_appeal = _normalize_ws(escalation.sealed_appeal_answer_sql("ap"))
        self.assertIn(
            "AND (_ans.folded OR _ans.created_at <= clock_timestamp())",
            custom_appeal,
        )
        self.assertIn("ap.state = 'answered'", custom_appeal)
        self.assertNotRegex(custom_appeal, r"\ba\.")

    def test_security_invariants_remain_strictly_bound(self):
        """Exempting `_ans.folded` keeps every #696 security guard intact:
        finite timestamps unconditionally, strict `<= clock_timestamp()` for
        unfolded rows with zero future-interval slack, quarantine exclusion,
        and `spine.events` chain-backing whenever `_ans.folded` is true."""
        for name, sql in (
            ("_sealed_answer_row_sql", escalation._sealed_answer_row_sql("a", "_ans")),
            ("sealed_appeal_answer_sql", escalation.sealed_appeal_answer_sql("a")),
        ):
            norm = _normalize_ws(sql)
            # isfinite stays outside the OR (applies even if folded = true)
            finite_pos = norm.index("AND isfinite(_ans.created_at)")
            clock_pos = norm.index(
                "AND (_ans.folded OR _ans.created_at <= clock_timestamp())"
            )
            self.assertLess(finite_pos, clock_pos, name)
            # No arbitrary future slack
            self.assertNotIn("clock_timestamp() + interval", norm, name)
            # Quarantine and spine.events chain verification still enforced
            self.assertIn(
                "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine _ans_q",
                norm,
                name,
            )
            self.assertIn(
                "AND (NOT _ans.folded OR EXISTS (SELECT 1 FROM spine.events _ans_ev",
                norm,
                name,
            )

    def test_canonical_sql_constants_stay_single_contiguous_ast_literals_for_tenancy_guard(self):
        """Both `_SEALED_ANSWER_ROW_SQL` and `_SEALED_APPEAL_ANSWER_SQL` stay
        single contiguous string constants in the AST so `test_tenancy_guard`
        sees every `FROM spine.<table>` alongside its tenant join-leg."""
        tree = ast.parse(ESCALATION_PATH.read_text(encoding="utf-8"))
        assigned = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name) and target.id in (
                    "_SEALED_ANSWER_ROW_SQL",
                    "_SEALED_APPEAL_ANSWER_SQL",
                ):
                    assigned[target.id] = node.value
        self.assertEqual(
            set(assigned),
            {"_SEALED_ANSWER_ROW_SQL", "_SEALED_APPEAL_ANSWER_SQL"},
        )
        for name, val in assigned.items():
            self.assertIsInstance(
                val,
                ast.Constant,
                f"{name} must remain a single contiguous string literal",
            )
            self.assertIsInstance(val.value, str, name)
            self.assertIn(
                "(_ans.folded OR _ans.created_at <= clock_timestamp())",
                val.value,
                name,
            )

    def test_read_stale_tasks_and_sweep_appeal_clocks_emit_folded_exemption(self):
        """Public escalation entry points emit the cured predicate."""
        stale_cur = _RecordingCursor(alls=[[], []])
        with mock.patch.object(escalation, "assert_session_tenant"):
            self.assertEqual(
                escalation.read_stale_tasks(_RecordingConn(stale_cur), tenant_id=T1),
                [],
            )
        self.assertIn(
            "(_ans.folded OR _ans.created_at <= clock_timestamp())",
            _normalize_ws(stale_cur.calls[1][0]),
        )

        sweep_cur = _RecordingCursor(
            ones=[(Decimal(240), 1), (SEAT,), (SEAT,), (1,)],
            alls=[[(APPEAL_ID, CARD_ID)]],
        )
        with mock.patch.object(escalation, "assert_session_tenant"):
            out = escalation.sweep_appeal_clocks(
                _RecordingConn(sweep_cur), tenant_id=T1
            )
        self.assertEqual(out, {"escalated": 1})
        self.assertIn(
            "(_ans.folded OR _ans.created_at <= clock_timestamp())",
            _normalize_ws(sweep_cur.calls[1][0]),
        )
        self.assertIn(
            "(_ans.folded OR _ans.created_at <= clock_timestamp())",
            _normalize_ws(sweep_cur.calls[3][0]),
        )


if __name__ == "__main__":
    unittest.main()
